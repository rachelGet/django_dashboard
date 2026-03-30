from django.apps import AppConfig


class ConfigForm(AppConfig):
    name = 'apps.news_controler'
    label = 'news_controler'
    default_auto_field = 'django.db.models.BigAutoField'
    def ready(self):
        import apps.signals