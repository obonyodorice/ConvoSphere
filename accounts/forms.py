from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User


class Styled:
    """Gives every field the Bootstrap look, so templates stay short."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')


class SignUpForm(Styled, UserCreationForm):
    email = forms.EmailField()

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('This email is already registered.')
        return email


class LoginForm(Styled, AuthenticationForm):
    pass


class ProfileForm(Styled, forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'avatar', 'bio', 'location', 'website', 'interests')
        widgets = {'bio': forms.Textarea(attrs={'rows': 4})}
