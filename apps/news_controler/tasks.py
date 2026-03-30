import ast
import asyncio
import urllib.parse
from celery import shared_task
from .models import NewsReport, Tags, Categories
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
import httpx
from asgiref.sync import sync_to_async
import requests
from redis import Redis
import json

@shared_task
def process_news_report(report_id):
    try:
        report = NewsReport.objects.get(id=report_id)
        report.status = 'pending'
        report.save()
    except NewsReport.DoesNotExist:
        pass

@shared_task
def get_image(id):
    data = NewsReport.objects.get(id=id)
    status_code = {'document': f'{data.title}\n{data.content}', 'id': id}
    response = requests.post('http://localhost:5000/GenerateImage', json=status_code, headers={'Content-Type': 'application/json'})

    if response.status_code == 200:
        image_path = response.json().get('image_path')
        data.img = image_path
        data.prompt = response.json().get('prompt')
        data.save()
        notify_progress(id, 'Correctly received&stored image', 100)

    else:
        notify_progress(id, 'Error store it Image', 60)

@shared_task
def get_image_prompt(id, prompt):
    data = NewsReport.objects.get(id=id)
    data.prompt = prompt
    status_code = {'prompt': prompt, 'id': id}
    response = requests.post('http://localhost:5000/GetImage', json=status_code, headers={'Content-Type': 'application/json'})

    if response.status_code == 200:
        image_path = response.json().get('image_path')
        data.img = image_path
        data.save()
        notify_progress(id, 'Correctly received&stored image', 100)

    else:
        notify_progress(id, 'Error store it Image', 60)

@shared_task
def stream_connection(post_id, group_name=None):
    redis = Redis(host='127.0.0.1', port=6380)
    last_id = '0'
    group_name = f'progress-{post_id}' if group_name is None else group_name
    while True:
        try:
            l = redis.xread(streams={group_name: last_id}, block=5000)
            if l:
                for messages in l:
                    message_id, message = messages[1][0]
                    data = json.loads(message[b'data'].decode('utf-8')).get('data')
                    advanced = data.get('advanced')
                    last_id = message_id.decode('utf-8')
                    notify_progress(post_id, data.get('message'), advanced)

                    if advanced == 50:
                        deletion = redis.delete(group_name)
                        if deletion == 1:
                            notify_progress(post_id, f'Stream deleted {group_name}', 55)
                        else:
                            notify_progress(post_id, f'Error deleted stream {group_name}', 55)
                        redis.close()
                        break
            else:
                continue

        except Exception as e:
            notify_progress(post_id,'Error reading from stream: '+ str(e), 60)

@shared_task
def notify_progress(post_id, message, advanced, group_name=None):
    group_name = f'progress-{post_id}' if group_name is None else group_name
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        group_name,
        {
            'type': 'post_progress',
            'message': message,
            'advanced': advanced,
        }
    )
