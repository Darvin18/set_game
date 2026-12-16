from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Max

from users.models import User


class Project(models.Model):
    STATUS = [("open", "Открыта"), ("closed", "Закрыта")]

    name = models.CharField("Название", max_length=200)
    description = models.TextField("Описание", blank=True)
    sets_goal = models.PositiveSmallIntegerField(
        "Сколько сетов найти",
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(27)],
        help_text="Целое число от 1 до 27. Цель выполняется за одну партию.",
    )
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="owned_projects")
    participants = models.ManyToManyField(User, related_name="participated_projects", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField("Запись", max_length=6, choices=STATUS, default="open")

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["-created_at", "-id"])]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(sets_goal__range=(1, 27)),
                name="project_sets_goal_between_1_and_27",
            ),
        ]
        verbose_name = "встреча"
        verbose_name_plural = "встречи"

    def training_progress(self, player):
        best = self.game_set.filter(player=player).aggregate(best=Max("found_sets"))["best"] or 0
        return {"goal": self.sets_goal, "best": best, "completed": best >= self.sets_goal}

    def __str__(self):
        return self.name
