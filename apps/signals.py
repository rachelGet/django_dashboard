from django.db.models.signals import post_save
from django.dispatch import receiver
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from .scraping_cointelegraph.models import News, Sitemapchild
from .news_controler.models import NewsReport, Tags, Categories

@receiver(post_save, sender=News)
def news_new(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            "news_new",
            {
                "type": "send_notification",
                "message": 1
            }
        )
@receiver(post_save, sender=Sitemapchild)
def sitemap_new(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            "sitemap_new",
            {
                "type": "send_notification",
                "message": 1
            }
        )
@receiver(post_save, sender=NewsReport)
def report_new(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            "report_new",
            {
                "type": "send_notification",
                "message": 1
            }
        )

@receiver(post_save, sender=Tags)
def tag_new(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            "tag_new",
            {
                "type": "send_notification",
                "message": 1
            }
        )
@receiver(post_save, sender=Categories)
def category_new(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            "category_new",
            {
                "type": "send_notification",
                "message": 1
            }
        )
