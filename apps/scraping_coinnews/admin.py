from django.contrib import admin
from django.template.response import TemplateResponse
from .forms import ColumnSelectionForm
from .model_form import NewsForm, SitemapForm, SitemapchildForm
from .models import News, Sitemap, Sitemapchild

class NewsAdmin(admin.ModelAdmin):
    form = NewsForm

    # Incluye los campos en la vista de lista
    list_display = ['id', 'url', 'updated_at', 'title', 'author', 'publish_date']
    # Incluye los campos en la vista de detalle (formulario de edición)
    fieldsets = (
        (None, {
            'fields': ('id', 'url', 'updated_at')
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


class SitemapAdmin(admin.ModelAdmin):
    list_display = ['url', 'updatedat', 'isregistered', 'isprocessed']

    def changelist_view(self, request, extra_context=None):
        columns = ['url', 'updatedat', 'isregistered', 'isprocessed']
        if request.method == 'POST':
            form = ColumnSelectionForm(request.POST)
            if form.is_valid():
                columns = [field for field, show in form.cleaned_data.items() if show]
        else:
            form = ColumnSelectionForm()

        self.list_display = columns

        extra_context = extra_context or {}
        extra_context['form'] = form

        return super(SitemapAdmin, self).changelist_view(request, extra_context=extra_context)

class SitemapchildAdmin(admin.ModelAdmin):
    form = SitemapchildForm
    list_display = ['sitemap_id', 'url', 'updatedat', 'isregistered', 'isprocessed']
    fieldsets = (
        (None, {
            'fields': list_display
        }),
    )

admin.site.register(Sitemap, SitemapAdmin)
admin.site.register(Sitemapchild, SitemapchildAdmin)
admin.site.register(News, NewsAdmin)
