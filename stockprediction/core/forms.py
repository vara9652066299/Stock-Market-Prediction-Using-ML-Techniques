from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from admin_panel.models import Stock

class PredictForm(forms.Form):
    ticker = forms.ModelChoiceField(
        queryset=Stock.objects.all(),
        empty_label="Select a Stock",
        to_field_name="ticker",
        label="Ticker Symbol",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    horizon = forms.IntegerField(
        label='Days Ahead',
        min_value=1, max_value=60, initial=7,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    period = forms.CharField(
        label='History Period',
        initial='5y',
        help_text='yfinance period, e.g., 1y, 2y, 5y, max',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text='Required. Enter a valid email address.')

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']