# -*- encoding: utf-8 -*-
"""
Copyright (c) 2019 - present AppSeed.us
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", include("apps.authentication.urls")),
    path("scraping/", include(("apps.scraping_cointelegraph.urls", "scraping_cointelegraph"), namespace="scraping")),
    path("report_error/", include(("apps.error_form.urls", "error_form"), namespace="report_error")),
    path("news_controler/", include(("apps.news_controler.urls", "news_controler"), namespace="news_controler")),
    path("", include("apps.home.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
