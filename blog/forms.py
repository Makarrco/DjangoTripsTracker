from django import forms
from .models import Application, Comment


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        exclude = ["status"]

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]

class StatusForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ["status"]