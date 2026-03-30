from django.db import models
import ast


class NewsReport(models.Model):
    id = models.CharField(primary_key=True, unique=True, max_length=1000)

    url_old = models.CharField(max_length=1000)

    date_created= models.DateTimeField(blank=True, null=True)

    date_publish = models.DateTimeField(blank=True, null=True)
    title = models.CharField(max_length=1000)
    content = models.TextField()
    is_publish = models.BooleanField(default=False, blank=True, null=True)
    img = models.TextField(blank=True, null=True)
    prompt = models.TextField(blank=True, null=True)
    categories = models.CharField(max_length=1000, blank=True, null=True)
    tags = models.JSONField(max_length=1000)

    class Meta:
        managed = False
        db_table = 'news'

    def save(self, *args, **kwargs):
        if not self.categories or not ast.literal_eval(self.categories):
            self.categories = self.assign_categories()
        super().save(*args, **kwargs)

    def assign_categories(self):
        try:
            tags_list = self.tags if isinstance(self.tags, list) else ast.literal_eval('['+self.tags[1:-1]+']')
            if tags_list:
                tags = Tags.objects.filter(name__in=tags_list)
                related_categories = set()

                for tag in tags:
                    if tag.relation:
                        relation = ast.literal_eval(tag.relation)
                        related_categories.update(relation)

                category_names = Categories.objects.filter(id__in=related_categories).values_list('name', flat=True)
                return str(list(category_names)) if category_names else '[]'
            else:
                return '[]'
        except Exception as e:
            print(f"Error assigning categories for report {self.id}: {e}")
            return None

class Tags(models.Model):
    id = models.CharField(max_length=1000, unique=True, primary_key=True)
    color = models.CharField(max_length=200)
    relation = models.CharField(max_length=2000, blank=True, null=True)
    name = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'tags'

class Categories(models.Model):
    id = models.CharField(max_length=1000, unique=True, primary_key=True)
    color = models.CharField(max_length=500)
    name = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'categories'