from django.db import models

class ProblemReport(models.Model):

    id = models.BigAutoField(primary_key=True)
    STATUS_CHOICES = [('pending', 'Pending'),
                     ('solved', 'Solved')]

    PAGE_CHOICES = [
        ('coinnews', 'Coinnews'),
        ('coinnews_news_table', 'Coinnews - News Table'),
        ('coinnews_sitemap_table', 'Coinnews - Sitemap Table'),
        ('cointelegraph', 'CoinTelegraph'),
        ('cointelegraph_news_table', 'CoinTelegraph - News Table'),
        ('cointelegraph_sitemap_table', 'CoinTelegraph - Sitemap Table'),
        ('cointelegraph_sitemapchild_table', 'CoinTelegraph - Sitemap Child Table'),
        ('home', 'Home'),
        ('home_problems_reported', 'Home - Problems Reported'),
        ('home_profile', 'Home - Profile'),
    ]

    title = models.TextField(blank=True, null=True)
    description = models.TextField()
    reported_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    page_at = models.CharField(max_length=50, choices=PAGE_CHOICES, default='home')

    def __str__(self):
        return f'{self.title} - {self.description}'

    class Meta:
        db_table = 'reports'

