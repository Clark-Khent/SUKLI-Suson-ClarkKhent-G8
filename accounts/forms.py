 
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
 
 
class RegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = [
            'username',
            'full_name',
            'email',
            'contact_number',
            'password1',
            'password2',
        ]
 
    def clean_username(self):
        username = self.cleaned_data['username']
 
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                "This username is already taken."
            )
 
        return username
 
    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
 
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email is already registered."
            )
 
        return email
 

class ProfileForm(forms.ModelForm):

    class Meta:
        model = User
        fields = [
            'full_name',
            'email',
            'contact_number',
        ]

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(
            email__iexact=email
        ).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(
                "This email is already registered."
            )

        return email
