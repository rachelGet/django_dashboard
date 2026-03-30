from django.urls import path
from .table import *
app_name = 'scraping'
urlpatterns = [
    path('CT/tags/', tags_detail, name='tags_detail'),
    path('news/', news_table, name='news_table'),
    path('news/search_related_records/<str:news_id>/', search_relatedNT, name='search_relatedNT'),
    path('news/change_state/<str:news_id>/', change_state, name='change_state'),
    path('news/search/<str:field>/<str:value>/', search_records_newsTable, name='search_records_newsTable'),
    path('sitemapchild/', sitemapchild_table, name='sitemapchild_table'),
    path('sitemapchild/search_related_records/<str:url>/', search_relatedSCT, name='search_relatedSCT'),
    path('sitemapchild/search/<str:field>/<str:value>/', search_records_stcTable, name='search_records_stcTable'),
    path('sitemapchild/change_state_delete/<str:news_id>/', change_state_delete, name='change_state_delete'),
]
