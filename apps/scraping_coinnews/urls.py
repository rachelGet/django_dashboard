from django.urls import path
from .tablescn import *
app_name = 'scrapingcn'
urlpatterns = [
    path('CN/', GraphsMain.as_view(), name='graphs_CT'),
    path('CN/tagss/', tags_detail, name='tags_detail'), # tagss
    path('news/', news_table, name='news_table'),  # <- News Connection
    path('news/search_related_records/<str:news_id>/', search_relatedNT, name='search_relatedNT'),   # <- Details
    path('news/search/<str:field>/<str:value>/', search_records_newsTable, name='search_records_newsTable'),  # <- Search Bar
    path('sitemap/', sitemap_table, name='sitemap_table'), # <- Sitemap Connection
    path('sitemap/search_related_records/<str:url>/', search_relatedST, name='search_relatedST'),   # <- Details
    path('sitemap/search/<str:field>/<str:value>/', search_records_siteTable, name='search_records_siteTable'),  # <- Search Bar
    path('sitemapchild/', sitemapchild_table, name='sitemapchild_table'),  # <- SitemapChild Connection
    path('sitemapchild/search_related_records/<str:url>/', search_relatedSCT, name='search_relatedSCT'),  # <- Details
    path('sitemapchild/search/<str:field>/<str:value>/', search_records_stcTable, name='search_records_stcTable'),  # <- Search Bar
]
