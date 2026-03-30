from django import forms
from .models import News, Sitemapchild


class NewsForm(forms.ModelForm):
    #  JSON decomposed fields
    title = forms.CharField(max_length=255, required=False, label="Title")
    author = forms.CharField(max_length=255, required=False, label="Author")
    content = forms.CharField(widget=forms.Textarea, required=False, label="Content")
    tags = forms.CharField(widget=forms.Textarea, required=False, label="Tags")
    time_ago = forms.CharField(max_length=100, required=False, label="Time Ago")
    publish_date = forms.DateField(required=False, label="Publish Date")

    class Meta:
        model = News
        fields = ['url_hash', 'url', 'updated_at', 'priority', 'title', 'author', 'content', 'tags', 'time_ago',
                  'publish_date', 'in_process', 'processed']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.post:
            post_data = self.instance.post
            self.fields['title'].initial = post_data.get('title', '')
            self.fields['author'].initial = post_data.get('author', '')
            self.fields['content'].initial = post_data.get('content', '')
            self.fields['tags'].initial = ', '.join(post_data.get('tags', []))
            self.fields['time_ago'].initial = post_data.get('time_ago', '')
            self.fields['publish_date'].initial = post_data.get('publish_date', '')

    def save(self, commit=True):
        instance = super().save(commit=False)
        post_data = {
            'title': self.cleaned_data['title'],
            'author': self.cleaned_data['author'],
            'content': self.cleaned_data['content'],
            'tags': self.cleaned_data['tags'].split(', '),
            'time_ago': self.cleaned_data['time_ago'],
            'publish_date': self.cleaned_data['publish_date'].strftime('%Y-%m-%d') if self.cleaned_data[
                'publish_date'] else ''
        }
        instance.post = post_data
        if commit:
            instance.save()
        return instance

class SitemapchildForm(forms.ModelForm):
    url = forms.CharField(max_length=500, required=False, label="url")
    updatedat = forms.DateTimeField(required=False, label="updatedat")
    isprocessed = forms.BooleanField(required=False, label="isprocessed")
    updatefreq = forms.CharField(required=False, label="updatefreq")
    isvalid = forms.BooleanField(required=False, label="isvalid")
    url_hash = forms.CharField(required=False, label="url_hash")
    priority = forms.CharField(required=False, label="priority")

    class Meta:
        model = Sitemapchild
        fields = ['url', 'updatedat', 'isprocessed', 'updatefreq', 'isvalid', 'url_hash',  'priority']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.sitemap:
            post_data = self.instance.post
            self.fields['url'].initial = post_data.get('url', '')
            self.fields['updatedat'].initial = post_data.get('updatedat', '')
            self.fields['isprocessed'].initial = post_data.get('isprocessed', '')
            self.fields['updatefreq'].initial = post_data.get('updatefreq', '')
            self.fields['isvalid'].initial = post_data.get('isvalid', '')
            self.fields['url_hash'].initial = post_data.get('url_hash', '')
            self.fields['priority'].initial = post_data.get('priority', '')

    def save(self, commit=True):
        instance = super().save(commit=False)
        sitemap_data = {
            'url': self.cleaned_data['url'],
            'updatedat': self.cleaned_data['updatedat'],
            'isprocessed': self.cleaned_data['isprocessed'],
            'updatefreq': self.cleaned_data['updatefreq'],
            'isvalid': self.cleaned_data['isvalid'],
            'url_hash': self.cleaned_data['url_hash'],
            'priority': self.cleaned_data['priority']
        }
        instance.sitemap = sitemap_data
        if commit:
            instance.save()
        return instance

