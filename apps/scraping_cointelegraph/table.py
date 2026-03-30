from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import JsonResponse, Http404
from django.views.decorators.http import require_GET
import urllib.parse
from django.db import transaction
from django.db.models import Count, Min, Max
from django.shortcuts import render
from .models import News, Sitemapchild
from django.utils.dateformat import format
from django.db.models.expressions import RawSQL
from asgiref.sync import sync_to_async

@login_required(login_url="/login/")
def news_table(request):
    news_list = News.objects.all().order_by('-updated_at')
    not_in_process = News.objects.filter(in_process=True).count()
    new_generated = News.objects.filter(processed=True).count()
    paginator = Paginator(news_list, 100)
    page = request.GET.get('page')
    try:
        form_page = paginator.page(page)
    except PageNotAnInteger:
        form_page = paginator.page(1)
    except EmptyPage:
        form_page = paginator.page(paginator.num_pages)

    segment = request.path.split('/')[-1]
    start_date = News.objects.aggregate(Min('updated_at'))['updated_at__min']
    end_date = News.objects.aggregate(Max('updated_at'))['updated_at__max']
    return render(request, "scraping_cointelegraph/news_form.html",
                  {'segment': segment,
                           'form': form_page,
                           'start_date': format(start_date, 'c'),
                           'end_date': format(end_date, 'c'),
                           'form_count': News.objects.count(),
                           'new_generated': new_generated,
                           'not_in_process': not_in_process})

@login_required(login_url="/login/")
def sitemapchild_table(request):
    news_list = Sitemapchild.objects.all().order_by('-updatedat')
    not_in_process = Sitemapchild.objects.filter(isprocessed=True).count()
    new_generated = Sitemapchild.objects.filter(isvalid=True).count()
    paginator = Paginator(news_list, 100)
    page = request.GET.get('page')
    try:
        form_page = paginator.page(page)
    except PageNotAnInteger:
        form_page = paginator.page(1)
    except EmptyPage:
        form_page = paginator.page(paginator.num_pages)
    start_date = Sitemapchild.objects.aggregate(Min('updatedat'))['updatedat__min']
    end_date = Sitemapchild.objects.aggregate(Max('updatedat'))['updatedat__max']
    segment = request.path.split('/')[-1]
    return render(request, "scraping_cointelegraph/sitemapchild_form.html", {'segment': segment, "form": form_page, 'start_date': format(start_date, 'c'), 'end_date': format(end_date, 'c'), 'form_count': Sitemapchild.objects.count(),'new_generated': new_generated, 'not_in_process': not_in_process })

@login_required(login_url="/login/")
def search_relatedNT(request, news_id):
    try:
        news_queryset = News.objects.filter(url_hash=news_id)
        if not news_queryset.exists():
            raise Http404("No News matches the given query.")

        primary_news = news_queryset.first()
        sitemapchild_queryset = Sitemapchild.objects.filter(url=primary_news.url)
        if not sitemapchild_queryset.exists():
            raise Http404("No Sitemapchild matches the given query.")

        sitemapchild_record = sitemapchild_queryset.first()


        context = {
            'primary_news': primary_news,
            'sitemapchild_record': sitemapchild_record,
        }
        return render(request, 'scraping_cointelegraph/related_records.html', context)

    except Http404 as e:
        context = {
            'message': str(e),
        }
        return render(request, 'scraping_cointelegraph/related_records.html', context)

@login_required(login_url="/login/")
def tags_detail(request):
    tags_count = (News.objects
                  .annotate(tag=RawSQL("jsonb_array_elements_text(post->'tags')", ()))
                  .values('tag')
                  .annotate(cantidad=Count('url'))
                  .order_by('-cantidad'))

    total = sum(i['cantidad'] for i in tags_count) or 1
    percentage = lambda _: round((_*100)/total, 2)
    context =[
            {'label': i['tag'],
             'amount':i['cantidad'],
             'percentage':percentage(i['cantidad'])
             } for i in tags_count
        ]
    return render(request, 'scraping_cointelegraph/tags_form.html', context={'form': context, 'length': len(context)})

@require_GET
def search_records_newsTable(request, field, value):
    value_decode = 'https://cointelegraph.com/news/' + urllib.parse.unquote(value) if field == 'url' else urllib.parse.unquote(value)
    try:
        if field in ['title', 'tags', 'author', 'content', 'time_ago', 'publish_date']:
            filter_kwargs = {f'{field}__icontains': value_decode}
        else:
            filter_kwargs = {field: value_decode}

        records = News.objects.filter(**filter_kwargs)
        results = list(records.values())
        paginator = Paginator(results, 100)
        page = request.GET.get('page')

        try:
            form_page = paginator.page(page)
        except PageNotAnInteger:
            form_page = paginator.page(1)
        except EmptyPage:
            form_page = paginator.page(paginator.num_pages)
        return JsonResponse(list(form_page), safe=False)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

# SitemapChild Specific requests: Detail, Search Bar
# Same Detail That News
def search_relatedSCT(request, url):
    sitemapchild_id = 'https://cointelegraph.com/news/' + urllib.parse.unquote(url)
    duplicated_query = False

    try:
        sitemapchild_queryset = Sitemapchild.objects.filter(url=sitemapchild_id)
        if not sitemapchild_queryset.exists():
            raise Http404("No News matches the given query.")
        if sitemapchild_queryset.count() > 1:
            duplicated_query = True

        primary_news = sitemapchild_queryset.first()
        news_queryset = News.objects.filter(url=primary_news.url).first()

        context = {
            'primary_news': news_queryset,
            'sitemapchild_record': primary_news,
            'duplicated_query': duplicated_query if duplicated_query else False,
        }
        return render(request, 'scraping_cointelegraph/related_records_smc.html', context)

    except Http404 as e:
        context = { 'message': str(e)}
        return render(request, 'scraping_cointelegraph/related_records_smc.html', context)

@login_required(login_url="/login/")
def search_records_stcTable(request, field, value):
    value_decode = urllib.parse.unquote(value)
    try:
        if not hasattr(Sitemapchild, field):
            return JsonResponse({'error': f"Invalid field: {field}"}, status=400)

        filter_kwargs = {field: value_decode}
        records = Sitemapchild.objects.filter(**filter_kwargs)

        paginator = Paginator(records, 100)
        page = request.GET.get('page', 1)

        try:
            form_page = paginator.page(page)
        except PageNotAnInteger:
            form_page = paginator.page(1)
        except EmptyPage:
            form_page = paginator.page(paginator.num_pages)

        results = list(form_page.object_list.values())
        response = {
            'form': results,
            'current_page': form_page.number,
            'num_pages': paginator.num_pages,
            'has_previous': form_page.has_previous(),
            'has_next': form_page.has_next(),
            'previous_page_number': form_page.previous_page_number() if form_page.has_previous() else None,
            'next_page_number': form_page.next_page_number() if form_page.has_next() else None,
            'count': records.count()
        }
        return JsonResponse(response, status=200)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@login_required(login_url='/login/')
async def change_state(request, news_id):
    if request.method == 'GET':
        try:
            new = await sync_to_async(News.objects.get)(url_hash=news_id)
            def update_news_state():
                with transaction.atomic():
                    new.processed = True
                    new.in_process = False
                    new.save()

            await sync_to_async(update_news_state)()

            return JsonResponse({'success': True, 'message': 'State updated successfully'}, status=200)

        except News.DoesNotExist:
            return JsonResponse({'error': 'News item not found'}, status=404)

        except Exception as e:
            return JsonResponse({'error': 'An unexpected error occurred'}, status=500)


@login_required(login_url='/login/')
def change_state_delete(request, news_id):
    try:
        new = News.objects.get(url_hash=news_id)
        new.processed=False
        new.in_process=False
        new.save()
        return JsonResponse({'success': 'states deleted K'}, status=200)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
