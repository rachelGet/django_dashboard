from django import forms
from .models import News, Sitemap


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
        # Includes both the model fields and the decomposed JSON fields.
        fields = ['id', 'url', 'updated_at', 'title', 'author', 'content', 'tags', 'time_ago', 'publish_date']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.post:
            post_data = self.instance.post
            self.fields['title'].initial = post_data.get('title', '')
            self.fields['author'].initial = post_data.get('author', '')
            self.fields['content'].initial = post_data.get('content', '')
            self.fields['tags'].initial = ', '.join(post_data.get('tagss', []))  # Convert list to text string
            self.fields['time_ago'].initial = post_data.get('time_ago', '')
            self.fields['publish_date'].initial = post_data.get('publish_date', '')

    def save(self, commit=True):
        instance = super().save(commit=False)
        post_data = {
            'title': self.cleaned_data['title'],
            'author': self.cleaned_data['author'],
            'content': self.cleaned_data['content'],
            'tagss': self.cleaned_data['tags'].split(', '),  # Convert back to list
            'time_ago': self.cleaned_data['time_ago'],
            'publish_date': self.cleaned_data['publish_date'].strftime('%Y-%m-%d') if self.cleaned_data[
                'publish_date'] else ''
        }
        instance.post = post_data
        if commit:
            instance.save()
        return instance

class SitemapForm(forms.ModelForm):
    #  JSON decomposed fields
    url = forms.CharField(max_length=500, required=False, label="url")
    updatedat = forms.DateTimeField(required=False, label="updatedat")
    isregistered = forms.BooleanField(required=False, label="isregistered")
    isprocessed = forms.BooleanField(required=False, label="isprocessed")

    class Meta:
        model = Sitemap
        fields = ['url', 'updatedat', 'isregistered', 'isprocessed']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.sitemap:
            post_data = self.instance.post
            self.fields['url'].initial = post_data.get('url', '')
            self.fields['updatedat'].initial = post_data.get('updatedat', '')
            self.fields['isregistered'].initial = post_data.get('isregistered', '')
            self.fields['isprocessed'].initial = post_data.get('isprocessed', '')

    def save(self, commit=True):
        instance = super().save(commit=False)
        sitemap_data = {
            'url': self.cleaned_data['url'],
            'updatedat': self.cleaned_data['updatedat'],
            'isregistered': self.cleaned_data['isregistered'],
            'isprocessed': self.cleaned_data['isprocessed']
        }
        instance.sitemap = sitemap_data
        if commit:
            instance.save()
        return instance

class SitemapchildForm(forms.ModelForm):
    #  JSON decomposed fields
    sitemap_id = forms.CharField(max_length=500, required=False, label="sitemap_id")
    url = forms.CharField(max_length=500, required=False, label="url")
    updatedat = forms.DateTimeField(required=False, label="updatedat")
    isregistered = forms.BooleanField(required=False, label="isregistered")
    isprocessed = forms.BooleanField(required=False, label="isprocessed")

    class Meta:
        model = Sitemap
        fields = ['sitemap_id', 'url', 'updatedat', 'isregistered', 'isprocessed',]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.sitemap:
            post_data = self.instance.post
            self.fields['sitemap_id'].initial = post_data.get('sitemap_id', '')
            self.fields['url'].initial = post_data.get('url', '')
            self.fields['updatedat'].initial = post_data.get('updatedat', '')
            self.fields['isregistered'].initial = post_data.get('isregistered', '')
            self.fields['isprocessed'].initial = post_data.get('isprocessed', '')

    def save(self, commit=True):
        instance = super().save(commit=False)
        sitemap_data = {
            'sitemap_id': self.cleaned_data['sitemap_id'],
            'url': self.cleaned_data['url'],
            'updatedat': self.cleaned_data['updatedat'],
            'isregistered': self.cleaned_data['isregistered'],
            'isprocessed': self.cleaned_data['isprocessed'],
        }
        instance.sitemap = sitemap_data
        if commit:
            instance.save()
        return instance