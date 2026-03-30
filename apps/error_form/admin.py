from django.contrib import admin
from .models import ProblemReport


@admin.register(ProblemReport)
class ProblemReportAdmin(admin.ModelAdmin):
    list_display = ('description', 'reported_at', 'status')
    list_filter = ('status',)
    search_fields = ('description',)