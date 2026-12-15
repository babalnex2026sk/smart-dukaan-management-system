from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Shop

class SignupForm(UserCreationForm):
    shop_name = forms.CharField(max_length=100, label='Dukaan ka Naam')
    phone = forms.CharField(max_length=15, required=False, label='Phone Number')

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'shop_name', 'phone']