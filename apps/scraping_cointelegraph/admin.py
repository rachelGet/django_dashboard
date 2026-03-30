from django.contrib import admin
from .model_form import NewsForm, SitemapchildForm
from .models import News, Sitemapchild


class NewsAdmin(admin.ModelAdmin):
    form = NewsForm

    list_display = ['url_hash', 'url', 'updated_at', 'priority',  'title', 'author', 'publish_date', 'in_process', 'processed']
    fieldsets = (
        (None, {
            'fields': ('url_hash', 'url', 'priority', 'updated_at')
        }),
        ('Post Details', {
            'fields': ('title', 'author', 'content', 'tagss', 'time_ago', 'publish_date')
        }),
    )

    def title(self, obj):
        return obj.post.get('title', '')

    def author(self, obj):
        return obj.post.get('author', '')

    def publish_date(self, obj):
        return obj.post.get('publish_date', '')


class SitemapchildAdmin(admin.ModelAdmin):
    form = SitemapchildForm
    list_display = ['url', 'updatedat', 'isprocessed', 'updatefreq', 'isvalid', 'url_hash',  'priority']

    fieldsets = (
        (None, {
            'fields': list_display
        }),
    )

admin.site.register(Sitemapchild, SitemapchildAdmin)
admin.site.register(News, NewsAdmin)
