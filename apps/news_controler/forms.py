from django import forms
from .models import NewsReport, Tags, Categories
from django.contrib.postgres.fields import ArrayField

class NewsReportForm(forms.ModelForm):
    id = forms.CharField(max_length=1000, label="id", required=False)
    url_old = forms.CharField(max_length=1000, label="url_old", required=False)
    date_created = forms.DateTimeField(label="date_created", required=False)
    date_publish = forms.DateTimeField(label="date_publish", required=False)
    title = forms.CharField(max_length=1000, label="title", required=True)
    content = forms.CharField(label="content", required=True)
    categories = forms.JSONField()
    tags = forms.JSONField()
    is_publish = forms.BooleanField(label="is_publish", required=False)
    img = forms.CharField(label="img", required=False)
    prompt = forms.CharField(label="prompt", required=False)

    class Meta:
        model = NewsReport
        fields = ['id', 'url_old', 'date_created', 'date_publish', 'title', 'content', 'categories', 'tags', 'is_publish', 'img', 'prompt']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and hasattr(self.instance, 'sitemap'):
            post_data = self.instance.post
            self.fields['id'].initial = post_data.get('id', '')
            self.fields['url_old'].initial = post_data.get('url_old', '')
            self.fields['date_created'].initial = post_data.get('date_created', '')
            self.fields['date_publish'].initial = post_data.get('date_publish', '')
            self.fields['title'].initial = post_data.get('title', '')
            self.fields['content'].initial = post_data.get('content', '')
            self.fields['categories'].initial = post_data.get('categories', [])
            self.fields['tags'].initial = post_data.get('tagss', [])
            self.fields['is_publish'].initial = post_data.get('is_publish', False)
            self.fields['img'].initial = post_data.get('img', '')
            self.fields['prompt'].initial = post_data.get('prompt', '')

    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
        return instance

class TagsForm(forms.ModelForm):
    id = forms.CharField(max_length=1000, required=True, label='id')
    color = forms.CharField(max_length=200, required=False, label='color')
    relation = forms.CharField(max_length=2000, required=True, label='relation')
    name = forms.CharField(max_length=2000, required=True, label='name')
    class Meta:
        model = Tags
        fields = ['id', 'color', 'relation', 'name', ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.sitemap:
            post_data = self.instance.post
            self.fields['id'].initial = post_data.get('id', '')
            self.fields['color'].initial = post_data.get('color', '')
            self.fields['relation'].initial = post_data.get('relation', '')
            self.fields['name'].initial = post_data.get('name', '')

    def save(self, commit=True):
        instance = super().save(commit=False)
        sitemap_data = {
            'id': self.cleaned_data['id'],
            'color': self.cleaned_data['color'],
            'relation': self.cleaned_data['relation'],
            'name': self.cleaned_data['name'],
        }
        instance.sitemap = sitemap_data

        if commit:
            instance.save()
        return instance

class CategoriesForm(forms.ModelForm):
    id = forms.CharField(required=True, label='id')
    color = forms.CharField(required=False, label='color')
    name = forms.CharField(required=True, label='name')

    class Meta:
        model = Categories
        fields = ['id', 'color', 'name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.sitemap:
            post_data = self.instance.post
            self.fields['id'].initial = post_data.get('id', '')
            self.fields['color'].initial = post_data.get('color', '')
            self.fields['name'].initial = post_data.get('name', '')

    def save(self, commit=True):
        instance = super().save(commit=False)
        sitemap_data = {
            'id': self.cleaned_data['id'],
            'color': self.cleaned_data['color'],
            'name': self.cleaned_data['name'],
        }
        instance.sitemap = sitemap_data

        if commit:
            instance.save()
        return instance

