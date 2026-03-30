# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class News(models.Model):
    id = models.CharField(primary_key=True, max_length=64)
    url = models.CharField(max_length=500)
    updated_at = models.DateTimeField(blank=True, null=True)
    post = models.JSONField()

    def __str__(self):
        title = self.post.get('title', 'Untitled')
        tags = ', '.join(self.post.get('tagss', []))
        author = self.post.get('author', 'Unknown')
        content = self.post.get('content', 'No Content')
        publish_date = self.post.get('publish_date', 'Not Specified')

        return f"Title: {title}, Tags: {tags}, Author: {author}, Publish Date: {publish_date}, Content:{content}"

    class Meta:
        managed = False
        db_table = 'news'


class Sitemap(models.Model):
    url = models.CharField(primary_key=True, max_length=500)
    updatedat = models.DateTimeField()
    isregistered = models.BooleanField()
    isprocessed = models.BooleanField()

    class Meta:
        managed = False
        db_table = 'sitemap'


class Sitemapchild(models.Model):
    sitemap_id = models.CharField(primary_key=True, max_length=500)  # The composite primary key (sitemap_id, url) found, that is not supported. The first column is selected.
    url = models.CharField(max_length=500)
    updatedat = models.DateTimeField(blank=True, null=True)
    isregistered = models.BooleanField()
    isprocessed = models.BooleanField()

    class Meta:
        managed = False
        db_table = 'sitemapchild'
        unique_together = (('sitemap_id', 'url'),)
