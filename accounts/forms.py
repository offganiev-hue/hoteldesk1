from django import forms
from django.contrib.auth.password_validation import validate_password

from .models import User


class PasswordMixin:
    def clean(self):
        cleaned = super().clean()
        password = cleaned.get('password1')
        if password != cleaned.get('password2'):
            self.add_error('password2', 'Passwords are different.')
        elif password:
            validate_password(password)
        return cleaned


class RegisterForm(PasswordMixin, forms.ModelForm):
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Password again', widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email']


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField()


class ResetPasswordForm(PasswordMixin, forms.Form):
    code = forms.CharField(max_length=6)
    password1 = forms.CharField(label='New password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='New password again', widget=forms.PasswordInput)


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'avatar']

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if phone and (not phone.startswith('+998') or len(phone) != 13):
            raise forms.ValidationError('The phone must start with +998 and have 13 characters.')
        return phone
