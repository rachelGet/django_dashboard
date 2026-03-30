from collections import defaultdict
from datetime import datetime
from itertools import groupby
from operator import itemgetter
import random
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import JsonResponse, Http404
from django.views.decorators.http import require_GET
import urllib.parse
from django.db.models import QuerySet, CharField, Count, Min, Max
from django.db.models.functions import Cast
from django.shortcuts import render
from django.views import View
from django.db.models.functions import TruncMonth, TruncWeek
from .models import News, Sitemap, Sitemapchild
from django.utils.dateformat import format
from django.db.models.expressions import RawSQL

class GraphsMain(View):
    def get(self, request):
        self.request = request
        self.news = News.objects
        self.sitemap = Sitemap.objects
        self.sitemapchild = Sitemapchild.objects
        self.colors =  {'blues': ['#cae3f0','#b3d6e8','#a5d1e9','#97cce9','#84c6e9','#76c1e9', '#6cb5ea','#62a7ec','#5394ee','#4885f0','#4480f1','#455dfc'],
                        'positive-negative': [' #2dce89', '#f5365c'],
                        'gradient':['#ffe94a','#dee166','#c0d97f', '#a2d198','#76c6be','#76c6be', '#46bae8','#42a7eb','#3e91ef','#366df5','#3257f9','#2d41fd'],
                        'randoms':['#f8c43a', '#fc644e', '#723cc8', '#2a4bff', '#ff1f5c','#ffd82a', '#a332a3']
                        }
        def pie_charts_maker(values: list, labels: list, colors_type: str = 'positive-negative') -> dict:
            colors =self.colors.get(colors_type)
            pie_data = {'labels': [label for label in labels],
                        'datasets': [{
                            'data': [value for value in values],
                            'backgroundColor': (colors * ((len(labels) // len(colors)) + 1))[:len(labels)]
                                    if colors_type == 'positive-negative'
                                    else [colors[random.randrange(0, len(colors))] for _ in range(len(labels))],
                            'borderColor': 'transparent',
                            'borderWidth': 2,
                            'cutout': '80%',
                        }]}

            return pie_data

        def search_tags(tags: list) -> list[dict]:
            results = []
            for tag in tags:
                tag_count = self.news.filter(post__tags__icontains='#'+tag) \
                    .aggregate(cantidad=Count('url'))['cantidad']
                dict_tag= {tag:tag_count}
                results.append(dict_tag)
            return results

        def line_charts_maker(data_query: QuerySet, type_colors:str = 'randoms') -> dict:
            colors = self.colors.get(type_colors)
            if data_query[0].get('week_start') is not None:
                months = [datetime(2023, i, 1).strftime("%b") for i in range(1, 9)]
                data = {"labels": months,
                        "datasets": []}
                meses = defaultdict(int)
                for item in data_query:
                    mes = item['week_start'].month
                    meses[mes] += item['count']
                values = [meses[i] for i in range(1, 9)]
                dataset = {
                    'label':'2024',
                    'data': values,
                    'borderColor': '#455dfc',
                    'backgroundColor':'rgba(69,93,252,0.47)',
                    'borderWidth': 2,
                    'fill': True
                }
                data['datasets'].append(dataset)

            else:
                months = [datetime(2023, i, 1).strftime("%b") for i in range(1, 13)]
                data = {"labels": months,
                        "datasets": []}
                month_objects = [x for x in data_query if x is not None and x.get('month') is not None]
                datasets_labels = sorted(list(set([entry['month'].year for entry in month_objects])), reverse=True)

                for year in datasets_labels:
                    color = colors[random.randint(0, len(colors)-1)]
                    values = list(map(lambda x: x['count'], filter(lambda x: x['month'].year == year and x['month'].month in range(1, 13), month_objects)))
                    dataset = {
                        'label': str(year),
                        'data': values,
                        'borderColor':color,
                        'backgroundColor':color,
                        'borderWidth': 2,
                        'fill': False,
                    }
                    data['datasets'].append(dataset)
            return data

        def bar_charts_maker(values, labels, type_colors = 'blues') -> dict:
            data = {
                'labels': labels,
                'datasets': []
            }
            colors = self.colors.get(type_colors)
            if not any(isinstance(value, list) for value in values):
                datasets = {
                        'label': 'Dataset 1',
                        'data': values,
                        'backgroundColor':[colors[random.randrange(0, len(colors))] for _ in range(len(labels))],
                        'borderColor': [colors[random.randrange(0, len(colors))] for _ in range(len(labels))],
                        'borderWidth': 1
                    }
                data['datasets'].append(datasets)
            else:
                datasets = [
                            {
                                'backgroundColor': "transparent",
                                'data':  [i[1] for i in values], # min
                                'label': ""
                            },
                            {
                                'fill': True,
                                'backgroundColor': [colors[random.randrange(0, len(colors))] for _ in range(len(labels))],
                                'data': [i[0] for i in values],  # max
                                'label': "Value"
                            }
                    ]
                data['datasets'].extend(datasets)

            return data

        def get_relatives(obj, field: str, label):
            filter_column = {field: 'True'}
            positive_count = obj.filter(**filter_column).count()
            count = obj.all().count()
            return ([positive_count, count - positive_count], [label, 'Not' + label]), count

        urls_duplicadas = (Sitemapchild.objects.values('url')
                           .annotate(cantidad=Count('url'))
                           .filter(cantidad__gt=1))

        processed_sitemapchild, sitemapchild_count = get_relatives(self.sitemapchild.all(), 'isprocessed', 'Processed')
        processed_sitemap, sitemap_count = get_relatives(self.sitemap.all(), 'isprocessed', 'Processed')

        authors_news = (self.news
                        .annotate(author=Cast('post__author', CharField()))
                        .values('author')
                        .annotate(cantidad=Count('author'))
                        .filter(cantidad__gt=500)
                        .order_by('-cantidad'))

        processed_news = (self.sitemapchild
                          .filter(updatedat__year=2024)
                          .annotate(week_start=TruncWeek('updatedat'))
                          .values('week_start')
                          .annotate(count=Count('url'))
                          .order_by('week_start'))

        month_count = (self.sitemapchild
                       .annotate(month=TruncMonth('updatedat'))
                       .values('month')
                       .annotate(count=Count('url'))
                       .order_by('month'))


        month_count_data = line_charts_maker(month_count)
        month_objects = sorted(list(filter(lambda x: x is not None and x.get('month') is not None, month_count)), key=lambda x: x['month'].month)
        month_values_count = [list(map(itemgetter('count'), group)) for _, group in groupby(month_objects, key=lambda x: x['month'].month)]
        mean_per_month = bar_charts_maker(
            [[max(month_data), min(month_data)] for month_data in month_values_count],
            [datetime(2023, i, 1).strftime("%b") for i in range(1, 13)]
        )

        author_news_count = bar_charts_maker(
            [value for value in authors_news.values_list('cantidad', flat=True)],
            [author.strip('"') for author in authors_news.values_list('author', flat=True)]
        )
        segment = self.request.path.split('/')[-1]
        data = {
            'segment': segment,
            'pie_charts': [
                {'processed_sitemap': pie_charts_maker(processed_sitemap[0], processed_sitemap[1])},
                {'processed_sitemapchild': pie_charts_maker(processed_sitemapchild[0], processed_sitemapchild[1])},
                {'authors_news': pie_charts_maker([value for value in authors_news.values_list('cantidad', flat=True)],
                                                       [author.strip('"') for author in authors_news.values_list('author', flat=True)], 'gradient')},
            ],
            'line_charts': [
                {'processed_news2024': line_charts_maker(processed_news)},
                {'month_count': month_count_data}
            ],
            'bar_charts': [
                {'mean_per_month': mean_per_month},
                {'author_news_count': author_news_count}
            ],
        'widget': [{'duplicated':urls_duplicadas.count()}, {'news':self.news.all().count()}, {'sitemap':sitemap_count}, {'sitemapChild':sitemapchild_count}],
        'topics': search_tags(['Bitcoin','Litecoin','Ethereum','Blockchain','Cryptocurrencies']),  # Change this
        'country': search_tags(['Japan','China','Ireland','European Union','United States', 'India'])  # Change this
        }

        return render(self.request, "scraping_coinnews/coinnews_main.html", data)

# main connection tables views
@login_required(login_url="/login/")
def news_table(request):
    news_list = News.objects.all()  # Fetch all news objects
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
    return render(request, "scraping_coinnews/news_form.html", {'segment': segment, "form": form_page, 'start_date': format(start_date, 'c'), 'end_date': format(end_date, 'c') })


@login_required(login_url="/login/")
def sitemap_table(request):
    news_list = Sitemap.objects.all()  # Fetch all news objects

    paginator = Paginator(list(news_list), 100)
    page = request.GET.get('page')
    try:
        form_page = paginator.page(page)
    except PageNotAnInteger:
        form_page = paginator.page(1)
    except EmptyPage:
        form_page = paginator.page(paginator.num_pages)

    start_date = Sitemap.objects.aggregate(Min('updatedat'))['updatedat__min']
    end_date = Sitemap.objects.aggregate(Max('updatedat'))['updatedat__max']
    segment = request.path.split('/')[-1]
    return render(request, "scraping_coinnews/sitemap_form.html", {'segment': segment, "form": form_page, 'start_date': format(start_date, 'c'), 'end_date': format(end_date, 'c') })


@login_required(login_url="/login/")
def sitemapchild_table(request):
    news_list = Sitemapchild.objects.all()  # Fetch all news objects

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
    return render(request, "scraping_coinnews/sitemapchild_form.html", {'segment': segment, "form": form_page, 'start_date': format(start_date, 'c'), 'end_date': format(end_date, 'c') })

# News Especific Requests: Details, Search Bar
@login_required(login_url="/login/")
def search_relatedNT(request, news_id):
    try:
        news_queryset = News.objects.filter(id=news_id)
        if not news_queryset.exists():
            raise Http404("No News matches the given query.")

        primary_news = news_queryset.first()
        sitemapchild_queryset = Sitemapchild.objects.filter(url=primary_news.url)
        if not sitemapchild_queryset.exists():
            raise Http404("No Sitemapchild matches the given query.")

        sitemapchild_record = sitemapchild_queryset.first()

        sitemap_queryset = Sitemap.objects.filter(url=sitemapchild_record.sitemap_id)
        if not sitemap_queryset.exists():
            raise Http404("No Sitemap matches the given query.")

        sitemap_record = sitemap_queryset.first()

        context = {
            'primary_news': primary_news,
            'sitemapchild_record': sitemapchild_record,
            'sitemap_record': sitemap_record,
        }
        return render(request, 'scraping_coinnews/related_records.html', context)

    except Http404 as e:
        context = {
            'message': str(e),
        }
        return render(request, 'scraping_coinnews/related_records.html', context)

@login_required(login_url="/login/")
def tags_detail(request):
    tags_count = (News.objects
                  .annotate(tag=RawSQL("jsonb_array_elements_text(post->'tagss')", ()))
                  .values('tag')
                  .annotate(cantidad=Count('id'))
                  .order_by('-cantidad'))

    total = sum(i['cantidad'] for i in tags_count) or 1
    percentage = lambda _: round((_*100)/total, 2)
    context =[
            {'label': i['tag'],
             'amount':i['cantidad'],
             'percentage':percentage(i['cantidad'])
             } for i in tags_count
        ]
    return render(request, 'scraping_coinnews/tags_form.html', context={'form': context, 'length': len(context)})

@require_GET
def search_records_newsTable(request, field, value):
    value_decode = 'https://news.bitcoin.com/' + urllib.parse.unquote(value) if field == 'url' else urllib.parse.unquote(value)
    try:
        if field in ['title', 'tagss', 'author', 'content', 'publish_date']:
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

# Sitemap Specific Request: Detail, Search Bar
def search_relatedST(request, url):
    sitemap_id = 'https://news.bitcoin.com/' + urllib.parse.unquote(url)
    try:
        sitemap_queryset = Sitemap.objects.filter(url=sitemap_id)

        if not sitemap_queryset.exists():
            raise Http404("No News matches the given query.")

        primary_news = sitemap_queryset.first()
        sitemap_duplicated = sitemap_queryset.count() if sitemap_queryset.count() > 1 else False
        sitemapchild_queryset = Sitemapchild.objects.filter(sitemap_id=primary_news.url)

        context = {
            'sitemap_record': primary_news,
            'sitemapchild_record': sitemapchild_queryset,
            'sitemap_duplicated': sitemap_duplicated,
        }
        return render(request, 'scraping_coinnews/related_records_smp.html', context)

    except Http404 as e:
        context = { 'message': str(e) }
        return render(request, 'scraping_coinnews/related_records_smp.html', context)


def search_records_siteTable(request, field, value):
    value_decode ='https://news.bitcoin.com/' + urllib.parse.unquote(value) if field == 'url' else urllib.parse.unquote(value)
    try:
        filter_kwargs = {field: value_decode}
        records = Sitemap.objects.filter(**filter_kwargs)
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
        return JsonResponse({'error': str(e.__context__)}, status=400)

# SitemapChild Specific requests: Detail, Search Bar
# Same Detail That News
def search_relatedSCT(request, url):
    sitemapchild_id = 'https://news.bitcoin.com/' + urllib.parse.unquote(url)
    duplicated_query = False

    try:
        sitemapchild_queryset = Sitemapchild.objects.filter(url=sitemapchild_id)
        if not sitemapchild_queryset.exists():
            raise Http404("No News matches the given query.")
        if sitemapchild_queryset.count() > 1:
            duplicated_query = True

        primary_news = sitemapchild_queryset.first()
        sitemap_queryset = Sitemap.objects.filter(url=primary_news.sitemap_id).first()
        news_queryset = News.objects.filter(url=primary_news.url).first()

        context = {
            'primary_news': news_queryset,
            'sitemapchild_record': primary_news,
            'sitemap_record': sitemap_queryset,
            'duplicated_query': duplicated_query if duplicated_query else False,
        }
        return render(request, 'scraping_coinnews/related_records_smc.html', context)

    except Http404 as e:
        context = { 'message': str(e)}
        return render(request, 'scraping_coinnews/related_records_smc.html', context)

#
def search_records_stcTable(request, field, value):
    value_decode = 'https://news.bitcoin.com/' + urllib.parse.unquote(value) if field in ['sitemap_id', 'url'] else urllib.parse.unquote(value)

    try:
        filter_kwargs = {field: value_decode}
        records = Sitemapchild.objects.filter(**filter_kwargs)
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
        return JsonResponse({'error': str(e.__context__)}, status=400)
