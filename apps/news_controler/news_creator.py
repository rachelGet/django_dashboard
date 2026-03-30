import ast
from datetime import datetime
from bs4 import BeautifulSoup
from django.shortcuts import render
from django.views.decorators.http import require_GET
from .models import NewsReport, Tags, Categories
from django.contrib.auth.decorators import login_required
from .tasks import get_image, stream_connection, get_image_prompt
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import JsonResponse
import requests
from django.db.models import Count, F, Q
import base64
import os
from dotenv import load_dotenv
from urllib.parse import unquote
import random
import re
load_dotenv()
URL_WPSERVER = os.getenv('URL_WPSERVER')

@login_required(login_url="/login/")
def report_list(request):
    reports = NewsReport.objects.filter(is_publish=True).order_by(F('date_publish').asc(nulls_last=True))
    reports_pending = NewsReport.objects.filter(is_publish=False).order_by(F('date_created').asc(nulls_last=True))
    paginator = Paginator(reports, 20)
    paginator_pending = Paginator(reports_pending, 20)

    page = request.GET.get('page')

    try:
        form_page = paginator.page(page)
        form_page_pending = paginator_pending.page(page)
    except PageNotAnInteger:
        form_page = paginator.page(1)
        form_page_pending = paginator_pending.page(1)
    except EmptyPage:
        form_page = paginator.page(paginator.num_pages)
        form_page_pending = paginator_pending.page(paginator_pending.num_pages)

    objects_count = NewsReport.objects.count()
    publish_reports = NewsReport.objects.filter(is_publish=True).count()
    duplicated = NewsReport.objects.filter(
        url_old__in=NewsReport.objects.values('url_old')
        .annotate(url_count=Count('url_old'))
        .filter(url_count__gt=1)
        .values('url_old')
    ).count()

    return render(request, 'news_controler/report_list.html', {
        'reports': form_page,
        'objects_count': objects_count,
        'publish_reports': publish_reports,
        'pending_reports': objects_count - publish_reports,
        'duplicated': duplicated,
        'reports_pending': form_page_pending
    })

@login_required(login_url="/login/")
def make_img(request):
    if request.method == 'POST':
        post_id = request.POST.get('postId')
        if post_id:
            get_image.delay(post_id)
            stream_connection.delay(post_id)
            return JsonResponse({'status': 'success', 'message': 'Procesamiento iniciado'})
    else:
        return JsonResponse({'status': 'error', 'message': 'No se seleccionaron posts.'})

# Load a report's image
@login_required(login_url="/login/")
def load_img(request):
    if request.method == 'POST':
        post_id = request.POST.get('postId')
        try:
            post = NewsReport.objects.get(id=post_id)
            format = "jpeg" if post.img.startswith("/9j/") else "png"
            return JsonResponse({'status': 'success', 'image': f"data:image/{format};base64,{post.img}", 'prompt': post.prompt})
        except NewsReport.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Post no encontrado.'})

    else:
        return JsonResponse({'status': 'error', 'message': 'Método no permitido.'})

# Show details About Report
@login_required(login_url="/login/")
def reports_detail(request, report_id):
    try:
        report = NewsReport.objects.get(id=report_id)
        response = requests.get(f'http://127.0.0.1:8000/scraping/news/search/url_hash/{report.id}/')

        if response.status_code == 200:
            parent_report = response.json()
            duplicate = True if len(parent_report) > 1 else False
            message = 'All correctly Extracted' if duplicate else 'Duplicate Parent News'
            error = False
        else:
            message = 'Error Searching'
            parent_report = None
            duplicate = False
            error = True

    except Exception as e:
        report, duplicate, error, message, parent_report = None, False, True, str(e), None

    context = {
        'report': report,
        'message': message,
        'error': error,
        'duplicated': duplicate,
        'parent_report': parent_report,
    }

    return render(request, 'news_controler/report_detail.html', context)

# Generate Image from a prompt
@login_required(login_url="/login/")
def make_img_prompt(request):
    if request.method == 'POST':
        post_id = request.POST.get('postId')
        prompt = request.POST.get('prompt')
        if post_id:
            get_image_prompt.delay(post_id, prompt)
            stream_connection.delay(post_id)
            return JsonResponse({'status': 'success', 'message': 'Procesamiento iniciado'})
    else:
        return JsonResponse({'status': 'error', 'message': 'No se seleccionaron posts.'})

# Upload a image form local
@login_required(login_url="/login/")
def upload_image(request):
    if request.method == 'POST':
        post_id = request.POST.get('postId')
        image = request.POST.get('image')
        if not post_id or not image:
            return JsonResponse({'status': 'error', 'message': 'Missing postId or image'}, status=400)
        data = NewsReport.objects.get(id=post_id)
        data.img = image
        data.save()
        return JsonResponse({'status': 'success', 'message': 'Image uploaded successfully'})
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)

# Publicar post
def get_token():
    credentials = {
        'username': 'Ruthtrenard',
        'password': '28021979Rt.'
    }
    response = requests.post(f'{URL_WPSERVER}?rest_route=/secure-jwt-login/v1/auth', data=credentials)
    if response.status_code == 200:
        token = response.json()['data']['jwt']
        return token

    else:
        raise f'Problem Getting Token {response.status_code} {response.status_code}'

def save_image(token, id, img):
    image_data = base64.b64decode(img)
    header = {
        'Authorization': 'Bearer ' + token,
        'Content-Type': 'image/png',
        'Content-Disposition': f'attachment; filename=imagen{id}.png'
    }
    response = requests.post(f'{URL_WPSERVER}wp-json/wp/v2/media', headers=header, data=image_data)
    if response.status_code in (200, 201):
        return response.json()['id']
    else:
        raise f'Problems Uploading Image: {response.status_code} {response.content}'

def save_post(token, object, date_published, image_id=None):
    header = {'Authorization': 'Bearer ' + token}
    if object.categories and object.tags:
        categories = ast.literal_eval(object.categories)
        categories = Categories.objects.filter(name__in=categories)
        tags = ast.literal_eval('['+object.tags[1:-1]+']')
        tags = Tags.objects.filter(name__in=tags)
        post = {
            'title': BeautifulSoup(object.content, 'html.parser').find('h1').get_text() if BeautifulSoup(object.content, 'html.parser').find('h1') else object.title,
            'status': 'draft',
            'content': object.content,
            'categories': list(categories.values_list('id', flat=True)),
            'tags': list(tags.values_list('id', flat=True)),
            'date': date_published.strftime('%Y-%m-%d %H:%M:%S')}
    else :
        post = {
            'title': BeautifulSoup(object.content, 'html.parser').find('h1').get_text() if BeautifulSoup(object.content, 'html.parser').find('h1') else object.title,
            'status': 'draft',
            'content': object.content,
            'date': date_published.strftime('%Y-%m-%d %H:%M:%S')}\

    if image_id is not None:
        post['featured_media'] = image_id

    response = requests.post(f"{URL_WPSERVER}wp-json/wp/v2/posts", headers=header, json=post)
    if response.status_code in (200, 201):
        return response.json()['id'], date_published
    else:
        raise f'Problems Sending Post: {response.status_code} {response.content}'

@login_required(login_url="/login/")
def publish_report(request):
    if request.method == 'POST':
        post_id = request.POST.get('postId')
        try:
            token = get_token()
            data = NewsReport.objects.get(id=post_id)

            data.content = re.sub(r"```html\s*|\s*```", '', data.content, flags=re.DOTALL) if re.findall(r"```html\s*|\s*```", data.content) else data.content
            if not data.categories and data.tags:
                data.save()

            image_id=save_image(token, post_id, data.img) if data.img else None
            post_id, date_publish = save_post(token, data, datetime.now(), image_id)

            data.date_publish = date_publish
            data.is_publish = True
            data.save()

            return JsonResponse({'success': True, 'message': 'State updated successfully'}, status=200)

        except NewsReport.DoesNotExist:
            return JsonResponse({'error': 'News item not found'}, status=404)

        except Exception as e:
            return JsonResponse({'error': 'An unexpected error occurred'}, status=500)

@require_GET
def load_report (request, report_id):
    report = NewsReport.objects.get(id=report_id)
    if report:
        report_data = {
            'id': report.id,
            'url_old': report.url_old,
            'date_created': report.date_created.strftime('%Y-%m-%d %H:%M:%S') if report.date_created else None,
            'date_publish': report.date_publish.strftime('%Y-%m-%d %H:%M:%S') if report.date_publish else None,
            'title': report.title,
            'content': report.content,
            'categories': ast.literal_eval(report.categories) if report.categories else report.categories,
            'tags': ast.literal_eval('['+report.tags[1:-1]+']') if report.tags else report.tags,
            'is_publish': report.is_publish,
            'img': report.img,
            'prompt': report.prompt,
        }

        return JsonResponse({'status': 'success', 'report': report_data})

@login_required(login_url="/login/")
def delete_data(request, report_id):
    new = NewsReport.objects.get(id=report_id)
    new.delete()
    return JsonResponse({'success': 'states deleted K'}, status=200)

@login_required(login_url="/login/")
def delete_media(request, report_id):
    new = NewsReport.objects.get(id=report_id)
    new.img = None # -> null
    new.save()
    return JsonResponse({'success': 'states deleted K'}, status=200)

# TAGS
@login_required(login_url='login')
def main_template(request):
    tags = Tags.objects.all()
    categories = Categories.objects.all()

    categories_count = categories.count()
    tags_count = tags.count()

    related_category_ids = tags.values_list('relation', flat=True)
    categories_countx = categories.exclude(id__in=related_category_ids).count()

    tags_countx = tags.filter(Q(relation__isnull=True) | Q(relation='')).count()
    categories_with_tags = []
    for category in categories:
        related_tags = tags.filter(relation__contains=f"'{category.id}'")
        categories_with_tags.append({
            'id': category.id,
            'name': category.name,
            'tags': list(related_tags.values_list('name', flat=True))
        })
    context = {
        'categories_count': categories_count,
        'tags_count': tags_count,
        'categories_countx': categories_count-categories_countx,
        'tags_countx': tags_countx,
        'categories': categories_with_tags,
    }
    return render(request, 'tags_manager/main.html', context)

def get_token():
    credentials = {
        'username': 'Ruthtrenard',
        'password': '28021979Rt.'
    }
    response = requests.post(f'{URL_WPSERVER}?rest_route=/secure-jwt-login/v1/auth', data=credentials)
    if response.status_code == 200:
        token = response.json()['data']['jwt']
        return token

    else:
        raise f'Problem Getting Token {response.status_code} {response.status_code}'

def get_color():
    a = random.choices(range(256), k=3)
    return f'rgb({a[0]},{a[1]},{a[2]})'

@login_required(login_url='login')
def create_data(request, type, name, relation:str=None):
    relation =ast.literal_eval(unquote(relation)) if relation != None else None
    token = get_token()
    header = {'Authorization': 'Bearer ' + token}
    # type: tags or categories
    response = requests.post(f'{URL_WPSERVER}wp-json/wp/v2/{type}', headers=header, json={'name': name})

    if response.status_code == 201 and relation != None:
        id = response.json().get('id')
        if type == 'tags':
            Tags.objects.create(id=id, name=name, relation=relation, color=get_color())
        elif type == 'categories':
            Categories.objects.create(id=id, name=name, color=get_color())
            tags = Tags.objects.filter(name__in=relation)
            for tag in tags:
                tags.relation = str(ast.literal_eval(tag.relation).append(name))
        return JsonResponse({'status': 'success', 'message': 'No se seleccionaron posts.'})

    elif response.status_code == 400:  # Bad request
        return JsonResponse({'status': 'warning', 'message': f'Type {type}: Already exist'})

    else:
        return JsonResponse({'status': 'error', 'message': 'No se seleccionaron posts.'})

def get_categories(request, list_tags:str):
    try:
        if request.method == 'GET':
            decoded_tags = unquote(list_tags)
            list_tags = ast.literal_eval(decoded_tags)
            tags = Tags.objects.filter(name__in=list_tags)
            related_categories = set()
            for tag in tags:
                if tag.relation:
                    relation = ast.literal_eval(tag.relation)
                    related_categories.update(relation)

            categories = Categories.objects.filter(id__in=related_categories)

            return JsonResponse({
                'status': 'success',
                'categories': list(categories.values('id', 'name')),
                'tags': list(tags.values('id', 'name')),
                'message': 'Se encontraron categorías en común.'
            })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': e})
