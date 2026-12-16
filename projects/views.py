from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Project


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["name", "description", "github_url", "status"]


def meetings(request, only_favorites=False):
    projects = Project.objects.select_related("owner")
    if only_favorites:
        projects = projects.filter(interested_users=request.user)
    page = Paginator(projects, 12).get_page(request.GET.get("page"))
    saved = []
    if request.user.is_authenticated:
        saved = request.user.favorites.filter(pk__in=page.object_list).values_list("pk", flat=True)
    return render(request, "meetings.html", {"page": page, "saved": saved, "only_favorites": only_favorites})


@login_required
def favorites(request):
    return meetings(request, only_favorites=True)


def detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    joined = project.participants.filter(pk=request.user.pk).exists()
    saved = project.interested_users.filter(pk=request.user.pk).exists()
    return render(request, "detail.html", {"project": project, "joined": joined, "saved": saved})


@login_required
@transaction.atomic
def project_form(request, pk=None):
    project = None
    if pk is not None:
        project = get_object_or_404(Project.objects.select_for_update(), pk=pk)
        if project.owner_id != request.user.pk:
            raise PermissionDenied
    form = ProjectForm(request.POST if request.method == "POST" else None, instance=project)
    if form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        project.participants.add(request.user)
        return redirect("detail", pk=project.pk)
    return render(request, "form.html", {
        "form": form, "is_edit": pk is not None,
        "title": "Изменить встречу" if pk else "Новая встреча",
        "button": "Сохранить" if pk else "Опубликовать",
    })


@require_POST
@transaction.atomic
def favorite(request, pk):
    if not request.user.is_authenticated:
        return JsonResponse({"detail": "Войдите в аккаунт"}, status=401)
    project = Project.objects.select_for_update().filter(pk=pk).first()
    if not project:
        return JsonResponse({"detail": "Встреча не найдена"}, status=404)
    saved = request.user.favorites.filter(pk=pk).exists()
    if saved:
        request.user.favorites.remove(project)
    else:
        request.user.favorites.add(project)
    return JsonResponse({"status": "ok", "favorited": not saved})


@require_POST
@transaction.atomic
def participate(request, pk):
    if not request.user.is_authenticated:
        return JsonResponse({"detail": "Войдите в аккаунт"}, status=401)
    project = Project.objects.select_for_update().filter(pk=pk).first()
    if not project:
        return JsonResponse({"detail": "Встреча не найдена"}, status=404)
    if project.owner_id == request.user.pk:
        return JsonResponse({"detail": "Организатор всегда участвует"}, status=403)
    if project.status == "closed":
        return JsonResponse({"detail": "Запись закрыта"}, status=409)
    joined = project.participants.filter(pk=request.user.pk).exists()
    if joined:
        project.participants.remove(request.user)
    else:
        project.participants.add(request.user)
    return JsonResponse({"status": "ok", "participating": not joined})


@require_POST
@transaction.atomic
def complete(request, pk):
    if not request.user.is_authenticated:
        return JsonResponse({"detail": "Войдите в аккаунт"}, status=401)
    project = Project.objects.select_for_update().filter(pk=pk).first()
    if not project:
        return JsonResponse({"detail": "Встреча не найдена"}, status=404)
    if project.owner_id != request.user.pk:
        return JsonResponse({"detail": "Только для организатора"}, status=403)
    if project.status == "closed":
        return JsonResponse({"detail": "Запись уже закрыта"}, status=409)
    project.status = "closed"
    project.save(update_fields=["status"])
    return JsonResponse({"status": "ok", "project_status": project.status})
