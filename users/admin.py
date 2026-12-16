from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm

from .models import User


class AddPlayerForm(AdminUserCreationForm):
    class Meta:
        model = User
        fields = ["email", "name", "surname"]


@admin.register(User)
class PlayerAdmin(UserAdmin):
    add_form = AddPlayerForm
    ordering = ["email"]
    list_display = ["email", "name", "surname", "is_active", "is_staff"]
    search_fields = ["email", "name", "surname"]
    fieldsets = [
        ("Аккаунт", {"fields": ["email", "password", "name", "surname"]}),
        ("Доступ", {"fields": ["is_active", "is_staff", "is_superuser", "groups", "user_permissions"]}),
    ]
    add_fieldsets = [
        ("Новый игрок", {"fields": ["email", "name", "surname", "password1", "password2"]}),
    ]
