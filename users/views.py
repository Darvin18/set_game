from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render

from .forms import LoginForm, ProfileForm, RegisterForm
from .models import User


def register(request):
    form = RegisterForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        try:
            with transaction.atomic():
                User.objects.create_user(**form.cleaned_data)
        except IntegrityError:
            form.add_error("email", "Адрес уже используется.")
        else:
            return redirect("login")
    return render(request, "form.html", {"form": form, "title": "Регистрация", "button": "Создать аккаунт"})


def sign_in(request):
    form = LoginForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        user = authenticate(request, email=form.cleaned_data["email"].lower(),
                            password=form.cleaned_data["password"])
        if user:
            login(request, user)
            return redirect("meetings")
        form.add_error(None, "Неверный имейл или пароль")
    return render(request, "form.html", {"form": form, "title": "Вход", "button": "Войти"})


def sign_out(request):
    logout(request)
    return redirect("meetings")


@login_required
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST if request.method == "POST" else None)
    if form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        return redirect("profile", pk=user.pk)
    return render(request, "form.html", {"form": form, "title": "Смена пароля"})


@login_required
def edit_profile(request):
    form = ProfileForm(instance=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()
            except IntegrityError:
                form.add_error("phone", "Этот номер уже занят.")
            else:
                return redirect("profile", pk=request.user.pk)
    return render(request, "form.html", {"form": form, "title": "Редактирование профиля"})


def profile(request, pk):
    player = get_object_or_404(User, pk=pk)
    return render(request, "profile.html", {"player": player})


def players(request):
    users = User.objects.order_by("-date_joined", "-id")
    active = ""
    if request.user.is_authenticated:
        active = request.GET.get("filter", "")
        if active == "favorite_authors":
            users = users.filter(owned_projects__interested_users=request.user)
        elif active == "joined_authors":
            users = users.filter(owned_projects__participants=request.user)
        elif active == "interested_users":
            users = users.filter(favorites__owner=request.user)
        elif active == "my_participants":
            users = users.filter(participated_projects__owner=request.user)
        users = users.distinct()
    page = Paginator(users, 12).get_page(request.GET.get("page"))
    return render(request, "players.html", {"page": page, "active": active})
