import uuid

from django.db import models
from django.utils import timezone

from backend.game.session import GameSession
from projects.models import Project
from users.models import User


class Game(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    player = models.ForeignKey(User, null=True, on_delete=models.SET_NULL)
    guest_key = models.CharField(max_length=32, blank=True)
    guest_name = models.CharField(max_length=124, blank=True)
    project = models.ForeignKey(Project, null=True, on_delete=models.SET_NULL)
    board = models.JSONField()
    deck = models.JSONField()
    score = models.PositiveIntegerField(default=0)
    found_sets = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(default=timezone.now)
    last_move_at = models.DateTimeField(null=True)
    finished_at = models.DateTimeField(null=True)
    published_at = models.DateTimeField(null=True)

    def restore(self):
        return GameSession({
            "board": self.board,
            "deck": self.deck,
            "score": self.score,
            "found_sets": self.found_sets,
        })

    def save_state(self, session):
        self.board = session.board_json()
        self.deck = session.deck.to_list()
        self.score = session.score
        self.found_sets = session.found_sets
        if not self._state.adding:
            self.last_move_at = timezone.now()
        if session.game_over and not self.finished_at:
            self.finished_at = self.last_move_at or self.started_at
        self.save()

    def seconds(self):
        end = self.finished_at or timezone.now()
        return int((end - self.started_at).total_seconds())
