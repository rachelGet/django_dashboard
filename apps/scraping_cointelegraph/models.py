# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class News(models.Model):
    url_hash = models.CharField(max_length=1000, unique=True, primary_key=True)
    url = models.CharField(max_length=500)
    updated_at = models.DateTimeField(blank=True, null=True)
    priority = models.CharField(max_length=100)
    post = models.JSONField()
    in_process = models.BooleanField(default=False)
    processed =models.BooleanField(default=False)

    def __str__(self):
        title = self.post.get('title', 'Untitled')
        tags = ', '.join(self.post.get('tags', []))
        author = self.post.get('author', 'Unknown')
        content = self.post.get('content', 'No Content')
        time_ago = self.post.get('time_ago', 'Not Specified')
        publish_date = self.post.get('publish_date', 'Not Specified')

        return f"Title: {title}, Tags: {tags}, Author: {author}, Publish Date: {publish_date}, Time Ago: {time_ago}, Content:{content}"

    class Meta:
        managed = False
        db_table = 'news'

class Sitemapchild(models.Model):
    url = models.CharField(max_length=500, unique=True, primary_key=True)
    updatedat = models.DateTimeField(max_length=150)
    isprocessed = models.BooleanField(max_length=110)
    updatefreq = models.CharField(max_length=50)
    isvalid = models.BooleanField(max_length=110)
    url_hash = models.CharField(max_length=1000)
    priority = models.CharField(max_length=50)

    class Meta:
        managed = False
        db_table = 'sitemap'
        unique_together = (('url_hash', 'url'),)
