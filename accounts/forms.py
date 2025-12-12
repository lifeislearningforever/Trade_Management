from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=True, max_length=30)
    last_name = forms.CharField(required=True, max_length=30)
    employee_id = forms.CharField(required=False, max_length=50)
    phone_number = forms.CharField(required=False, max_length=15)
    department = forms.CharField(required=False, max_length=100)

    class Meta:
        model = User
        fields = (
            'username', 'email', 'first_name', 'last_name',
            'employee_id', 'phone_number', 'department',
            'password1', 'password2'
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in self.fields:
            self.fields[field_name].widget.attrs.update({'class': 'form-control'})
