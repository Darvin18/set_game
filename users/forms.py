import re

from django import forms
from django.contrib.auth.password_validation import validate_password

from .models import User


class RegisterForm(forms.ModelForm):
    password = forms.CharField(label="Пароль", strip=False, widget=forms.PasswordInput,
                               help_text="Минимум 8 символов, не только цифры.")

    class Meta:
        model = User
        fields = ["name", "surname", "email", "password"]

    def clean_email(self):
        return self.cleaned_data["email"].lower()

    def clean_password(self):
        password = self.cleaned_data["password"]
        user = User(email=self.cleaned_data.get("email", ""))
        validate_password(password, user)
        return password


class LoginForm(forms.Form):
    email = forms.EmailField(label="Электронная почта")
    password = forms.CharField(label="Пароль", strip=False, widget=forms.PasswordInput)


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["name", "surname", "avatar", "about", "phone", "github_url"]

    def clean_phone(self):
        phone = self.cleaned_data["phone"] or ""
        if not re.fullmatch(r"(8|\+7)[0-9]{10}", phone):
            raise forms.ValidationError("Введите телефон в формате 8XXXXXXXXXX или +7XXXXXXXXXX.")
        number = "+7" + phone[-10:]
        if User.objects.filter(phone=number).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Этот номер уже занят.")
        return number
