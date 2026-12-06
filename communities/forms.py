from django import forms
from accounts.forms import Styled
from chat.models import DiscussionGroup
from .models import CommunityPost


class CommunityForm(Styled, forms.ModelForm):
    class Meta:
        model = DiscussionGroup
        fields = ['name', 'category', 'description']
        widgets = {'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'What is this community about?'})}


class PostForm(Styled, forms.ModelForm):
    class Meta:
        model = CommunityPost
        fields = ['title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Start a discussion...'}),
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Share your thoughts, ask a question...'}),
        }