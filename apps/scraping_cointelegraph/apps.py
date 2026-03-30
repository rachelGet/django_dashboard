from django.apps import AppConfig

class ScrapingCointelegraphConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.scraping_cointelegraph'
    label = 'scraping_cointelegraph'

    def ready(self):
        import apps.signals