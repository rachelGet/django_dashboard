from django.contrib import admin
from .models import NewsReport, Tags, Categories
from .forms import NewsReportForm, TagsForm, CategoriesForm


@admin.register(NewsReport)
class NewsReportAdmin(admin.ModelAdmin):
    form = NewsReportForm

    list_display = ['id', 'url_old', 'date_created', 'date_publish', 'title', 'content', 'categories', 'tags', 'is_publish', 'img', 'prompt']

    fieldsets = (
        (None, {
            'fields': list_display
        }),
    )

@admin.register(Tags)
class TagsAdmin(admin.ModelAdmin):
    form = TagsForm
    list_display = ['id', 'color', 'relation', 'name']
    fieldsets = (
        (None, {
            'fields': list_display
        }),
    )

@admin.register(Categories)
class CategoriesAdmin(admin.ModelAdmin):
    form = CategoriesForm
    list_display = ['id', 'color', 'name']

    fieldsets = (
        (None, {
            'fields': list_display
        }),
    )
