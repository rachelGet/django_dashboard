"""
Copyright (c) 2019 - present AppSeed.us
"""

from django.urls import path
from .news_creator import *

urlpatterns = [
        path('reports/', report_list, name='report_list'),
        path('generetor/', make_img, name='make_img'),
        path('loader/', load_img, name='load_img'),
        path('detail/<str:report_id>', reports_detail, name='reports_detail'),
        path('generator_prompt/', make_img_prompt, name='make_img_prompt'),
        path('publish_report/', publish_report, name='publish_report'),
        path('upload_media/', upload_image, name='upload_image'),
        path('report/<str:report_id>/', load_report, name='load_report'),
        path('report/delete_data/<str:report_id>', delete_data, name='delete_data'),
        path('report/delete_media/<str:report_id>', delete_media, name='delete_media'),
        path('tags/', main_template, name='main_template'),
        path('tags/create_data/<str:type>/<str:name>&<str:relation>/', create_data, name='create_data'),
        path('tags/categories_related/<str:list_tags>/', get_categories, name='get_categories'),
]
