import json
from channels.generic.websocket import AsyncWebsocketConsumer
import asyncio

class PostProgressConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.post_id = self.scope['url_route']['kwargs']['post_id']
        self.group_name = f'progress-{self.post_id}'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def post_progress(self, event):
        message = event['message']
        advanced = event['advanced']
        await asyncio.sleep(1)
        await self.send(text_data=json.dumps({
            'message': message,
            'advanced': advanced,
        }))

class DataLoading(AsyncWebsocketConsumer):
    async def connect(self):
        groups = ["news_new", "sitemap_new", "report_new", "tag_new", "category_new"]
        for group in groups:
            await self.channel_layer.group_add(group, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        groups = ["news_new", "sitemap_new", "report_new", "tag_new", "category_new"]
        for group in groups:
            await self.channel_layer.group_discard(group, self.channel_name)

    async def send_notification(self, event):
        await self.send(text_data=json.dumps({
            "group": event.get("type"),
            "message": event.get("message")
        }))
