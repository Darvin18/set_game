from django.db import models

from users.models import User, check_github


class Project(models.Model):
    STATUS = [("open", "Открыта"), ("closed", "Закрыта")]

    name = models.CharField("Название", max_length=200)
    description = models.TextField("Описание", blank=True)
    github_url = models.URLField("GitHub", blank=True, validators=[check_github])
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="owned_projects")
    participants = models.ManyToManyField(User, related_name="participated_projects", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField("Запись", max_length=6, choices=STATUS, default="open")

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["-created_at", "-id"])]
        verbose_name = "встреча"
        verbose_name_plural = "встречи"

    def __str__(self):
        return self.name
