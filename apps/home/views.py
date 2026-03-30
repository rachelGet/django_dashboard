# -*- encoding: utf-8 -*-
"""
Copyright (c) 2019 - present AppSeed.us
"""

from django import template
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.template import loader
from django.urls import reverse
from apps.news_controler.models import NewsReport
from apps.scraping_cointelegraph.models import News, Sitemapchild
from django.utils.timezone import now
from datetime import timedelta
from django.db.models import Count
from django.db.models.functions import ExtractWeekDay, ExtractMonth
import json

@login_required(login_url="/login/")
def index(request):
    count_news = News.objects.all().count()
    count_sitemapchild = Sitemapchild.objects.all().count()
    count_newsreport = NewsReport.objects.all().count()

    count_processed = News.objects.filter(processed=True).count()
    count_process = News.objects.filter(in_process=True).count()
    count_published = NewsReport.objects.filter(is_publish=True).count()
    count_pending = count_newsreport-count_published

    last24hours = {
        'countNews': News.objects.filter(updated_at__gte=now() - timedelta(hours=24)).count(),
        'countProcessed': News.objects.filter(in_process=True, updated_at__gte=now() - timedelta(hours=24)).count(),
        'countGenerated': News.objects.filter(processed=True, updated_at__gte=now() - timedelta(hours=24)).count(),
        'countPending': NewsReport.objects.filter(is_publish=False, date_publish__gte=now() - timedelta(hours=24)).count(),
        'countPublished': NewsReport.objects.filter(is_publish=True, date_publish__gte=now() - timedelta(hours=24)).count(),
    }
    published_dates = NewsReport.objects.filter(
        is_publish=True,
        date_publish__year=now().year,
        date_publish__month=now().month
    ).values('date_publish__date').annotate(count=Count('id')).order_by('date_publish__date')

    # Weekly data (current week, grouped by day of week: Sun=1..Sat=7 in Django)
    week_start = now() - timedelta(days=now().weekday())  # Monday
    week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)

    weekly_added_qs = News.objects.filter(
        updated_at__gte=week_start
    ).annotate(dow=ExtractWeekDay('updated_at')).values('dow').annotate(count=Count('url_hash')).order_by('dow')

    weekly_generated_qs = News.objects.filter(
        updated_at__gte=week_start, processed=True
    ).annotate(dow=ExtractWeekDay('updated_at')).values('dow').annotate(count=Count('url_hash')).order_by('dow')

    weekly_published_qs = NewsReport.objects.filter(
        date_publish__gte=week_start, is_publish=True
    ).annotate(dow=ExtractWeekDay('date_publish')).values('dow').annotate(count=Count('id')).order_by('dow')

    # Django ExtractWeekDay: Sunday=1, Monday=2, ..., Saturday=7
    # Remap to Mon=0, Tue=1, ..., Sun=6
    django_dow_to_idx = {2: 0, 3: 1, 4: 2, 5: 3, 6: 4, 7: 5, 1: 6}
    weekly_added = [0] * 7
    weekly_generated = [0] * 7
    weekly_published = [0] * 7
    for row in weekly_added_qs:
        idx = django_dow_to_idx.get(row['dow'])
        if idx is not None:
            weekly_added[idx] = row['count']
    for row in weekly_generated_qs:
        idx = django_dow_to_idx.get(row['dow'])
        if idx is not None:
            weekly_generated[idx] = row['count']
    for row in weekly_published_qs:
        idx = django_dow_to_idx.get(row['dow'])
        if idx is not None:
            weekly_published[idx] = row['count']

    # Monthly data (current year, grouped by month)
    current_year = now().year
    monthly_added_qs = News.objects.filter(
        updated_at__year=current_year
    ).annotate(month=ExtractMonth('updated_at')).values('month').annotate(count=Count('url_hash')).order_by('month')

    monthly_processed_qs = News.objects.filter(
        updated_at__year=current_year, in_process=True
    ).annotate(month=ExtractMonth('updated_at')).values('month').annotate(count=Count('url_hash')).order_by('month')

    monthly_generated_qs = News.objects.filter(
        updated_at__year=current_year, processed=True
    ).annotate(month=ExtractMonth('updated_at')).values('month').annotate(count=Count('url_hash')).order_by('month')

    monthly_published_qs = NewsReport.objects.filter(
        date_publish__year=current_year, is_publish=True
    ).annotate(month=ExtractMonth('date_publish')).values('month').annotate(count=Count('id')).order_by('month')

    monthly_added = [0] * 12
    monthly_processed = [0] * 12
    monthly_generated = [0] * 12
    monthly_published = [0] * 12
    for row in monthly_added_qs:
        monthly_added[row['month'] - 1] = row['count']
    for row in monthly_processed_qs:
        monthly_processed[row['month'] - 1] = row['count']
    for row in monthly_generated_qs:
        monthly_generated[row['month'] - 1] = row['count']
    for row in monthly_published_qs:
        monthly_published[row['month'] - 1] = row['count']

    # Calendar: published dates as JSON for JS
    published_dates_json = json.dumps([
        {'date': str(d['date_publish__date']), 'count': d['count']}
        for d in published_dates
    ])

    context = {'count_news': count_news,
               'count_sitemapchild': count_sitemapchild, 'count_newsreport': count_newsreport,
               'count_processed': count_processed, 'count_published': count_published,
               'count_pending': count_pending, 'last24hours': last24hours,
               'count_process': count_process,
               'published_dates': published_dates,
               'published_dates_json': published_dates_json,
               'weekly_added': json.dumps(weekly_added),
               'weekly_generated': json.dumps(weekly_generated),
               'weekly_published': json.dumps(weekly_published),
               'monthly_added': json.dumps(monthly_added),
               'monthly_processed': json.dumps(monthly_processed),
               'monthly_generated': json.dumps(monthly_generated),
               'monthly_published': json.dumps(monthly_published),
               }

    return render(request, "home/index.html", context)


@login_required(login_url="/login/")
def pages(request):
    context = {}
    try:
        load_template = request.path.split('/')[-1]
        html_template = loader.get_template('home/' + load_template)
        print("Loading template:", html_template)
        if load_template == 'admin':
            return HttpResponseRedirect(reverse('admin:index'))
        context['segment'] = load_template

        html_template = loader.get_template('home/' + load_template)
        return HttpResponse(html_template.render(context, request))

    except template.TemplateDoesNotExist:

        html_template = loader.get_template('home/page-404.html')
        return HttpResponse(html_template.render(context, request))
