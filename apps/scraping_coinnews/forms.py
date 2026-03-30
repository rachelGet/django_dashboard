from django import forms

class ColumnSelectionForm(forms.Form):
    show_url = forms.BooleanField(required=False, initial=True, label='Show URL')
    show_updatedat = forms.DateTimeField(required=False, initial=True, label='Show Updated At')
    show_isregistered = forms.BooleanField(required=False, initial=True, label='Show Is Registered')
    show_isprocessed = forms.BooleanField(required=False, initial=True, label='Show Is Processed')
