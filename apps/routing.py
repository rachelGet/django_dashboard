from django.urls import re_path
from .consumers import PostProgressConsumer, DataLoading

websocket_urlpatterns = [
    re_path(r'ws/news_controler/reports/(?P<post_id>[0-9a-f-]+)/$', PostProgressConsumer.as_asgi()),
    re_path(r'ws/dataLoading/$', DataLoading.as_asgi()),
]