
class ScrapingCointelegraphRouter:
    """
    A router to control all database operations on models in the
    scraping_cointelegraph application.
    """
    def db_for_read(self, model, **hints):
        """
        Attempts to read scraping_cointelegraph models go to scraping-cointelegraph-db.
        """
        if model._meta.app_label == 'scraping_cointelegraph':
            return 'scraping-cointelegraph-db'
        return None

    def db_for_write(self, model, **hints):
        """
        Attempts to write scraping_cointelegraph models go to scraping-cointelegraph-db.
        """
        if model._meta.app_label == 'scraping_cointelegraph':
            return 'scraping-cointelegraph-db'
        return None

    def allow_relation(self, obj1, obj2, **hints):
        """
        Allow relations if a model in scraping_cointelegraph is involved.
        """
        if obj1._meta.app_label == 'scraping_cointelegraph' or \
                obj2._meta.app_label == 'scraping_cointelegraph':
            return True
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Make sure the scraping_cointelegraph app only appears in the 'scraping-cointelegraph-db'
        database.
        """
        if app_label == 'scraping_cointelegraph':
            return db == 'scraping-cointelegraph-db'
        return None
