from datetime import timedelta

from django.test import Client, TestCase
from django.utils import timezone

from backend.game.card import Card
from projects.models import Project
from users.models import User
from .models import Game


class GameTests(TestCase):
    def setUp(self):
        self.first = self.client.post("/api/game/new").json()
        self.game = Game.objects.get(pk=self.first["game_id"])
        self.url = "/api/game/" + self.first["game_id"]

    def test_restore_and_private_board(self):
        self.assertEqual(len(self.first["board"]), 12)
        self.assertEqual(self.first["deck_left"], 69)
        self.assertNotIn("deck", self.first)
        self.assertEqual(Client().get(self.url).status_code, 404)
        self.assertEqual(Client().post(self.url + "/add3").status_code, 404)
        self.client.post(self.url + "/add3")
        saved = self.client.get(self.url).json()
        self.assertEqual(saved["board"], self.game.board + self.game.deck[:3])
        self.assertEqual(saved["deck_left"], 66)
        for i in range(2):
            self.client.post(self.url + "/add3")
        self.assertEqual(self.client.post(self.url + "/add3").status_code, 400)
        self.assertEqual(len(self.client.get(self.url).json()["board"]), 21)

    def test_finish_and_publish_once(self):
        self.game.board = [Card(0, 0, i, 0).to_dict() for i in range(3)]
        self.game.deck = []
        self.game.save()
        entry = {"game_id": self.first["game_id"], "name": "Вера", "score": 999}
        url = "/api/leaderboard"
        self.assertEqual(self.client.post(url, entry, content_type="application/json").status_code, 409)
        hint = self.client.post(self.url + "/hint").json()
        self.assertEqual(hint["indices"], [0, 1, 2])
        result = self.client.post(self.url + "/check", hint, content_type="application/json").json()
        self.assertTrue(result["game_over"])
        self.assertEqual(result["score"], 3)
        self.assertEqual(self.client.post(self.url + "/add3").status_code, 409)
        for status in [201, 200]:
            self.assertEqual(self.client.post(url, entry, content_type="application/json").status_code, status)
        entries = self.client.get(url).json()["entries"]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["score"], 3)

    def test_last_draw(self):
        self.game.board = []
        self.game.deck = [Card(0, 0, 0, 0).to_dict(), Card(0, 0, 1, 0).to_dict(),
                          Card(0, 1, 2, 0).to_dict()]
        self.game.save()
        self.assertTrue(self.client.post(self.url + "/add3").json()["game_over"])

    def test_meeting_access(self):
        anna = User.objects.create_user("a@example.com", name="Анна", surname="Ли", avatar="a.png")
        boris = User.objects.create_user("b@example.com", name="Борис", surname="Ли", avatar="b.png")
        project = Project.objects.create(name="Вечер", owner=anna)
        project.participants.add(anna)
        url = "/api/game/new"
        data = {"project_id": project.pk}
        self.client.force_login(boris)
        self.assertEqual(self.client.post(url, data, content_type="application/json").status_code, 403)
        project.participants.add(boris)
        game = self.client.post(url, data, content_type="application/json").json()
        board = "/api/game/" + game["game_id"]
        self.client.force_login(anna)
        self.assertEqual(self.client.get(board).status_code, 404)
        self.client.post(f"/projects/{project.pk}/complete/")
        self.client.force_login(boris)
        self.assertEqual(self.client.post(url, data, content_type="application/json").status_code, 409)
        self.assertEqual(self.client.post(board + "/add3").status_code, 200)

    def test_training_uses_best_attempt_for_this_player_and_meeting(self):
        anna = User.objects.create_user("a@example.com", name="Анна", surname="Ли", avatar="a.png")
        boris = User.objects.create_user("b@example.com", name="Борис", surname="Ли", avatar="b.png")
        project = Project.objects.create(name="Тренировка", owner=anna, sets_goal=1)
        project.participants.add(anna, boris)
        self.game.player = anna
        self.game.found_sets = 12
        self.game.save()

        self.client.force_login(anna)
        new_url = "/api/game/new"
        data = {"project_id": project.pk}
        attempt = self.client.post(new_url, data, content_type="application/json").json()
        self.assertEqual(attempt["training"], {"goal": 1, "best": 0, "completed": False})
        game = Game.objects.get(pk=attempt["game_id"])
        game.board = [Card(0, shape, count, 0).to_dict() for shape in range(2) for count in range(3)]
        game.deck = []
        game.save()

        url = "/api/game/" + attempt["game_id"]
        checked = self.client.post(url + "/check", {"indices": [0, 1, 2]}, content_type="application/json").json()
        self.assertFalse(checked["game_over"])
        self.assertEqual(checked["training"], {"goal": 1, "best": 1, "completed": True})
        self.assertEqual(self.client.get(url).json()["training"], checked["training"])
        self.assertContains(self.client.get(f"/projects/{project.pk}/"), "Цель выполнена")

        restarted = self.client.post(new_url, data, content_type="application/json").json()
        self.assertEqual(restarted["found_sets"], 0)
        self.assertEqual(restarted["training"], checked["training"])
        self.client.force_login(boris)
        room = self.client.get(f"/projects/{project.pk}/")
        self.assertEqual(room.context["training"], {"goal": 1, "best": 0, "completed": False})
        self.assertNotContains(room, "Цель выполнена")
        self.assertContains(room, "Выполнена")

    def test_training_statistics_visible_to_guests(self):
        anna = User.objects.create_user("a@example.com", name="Анна", surname="Ли", avatar="a.png")
        boris = User.objects.create_user("b@example.com", name="Борис", surname="Ли", avatar="b.png")
        outsider = User.objects.create_user("c@example.com", name="Чужой", surname="Ли", avatar="c.png")
        project = Project.objects.create(name="Тренировка", owner=anna, sets_goal=3)
        project.participants.add(anna, boris)
        start = timezone.now() - timedelta(hours=1)
        Game.objects.create(project=project, player=anna, found_sets=3, board=[], deck=[],
                            started_at=start, finished_at=start + timedelta(seconds=55))
        Game.objects.create(project=project, player=anna, found_sets=2, board=[], deck=[],
                            started_at=start, last_move_at=start + timedelta(seconds=12))
        Game.objects.create(project=project, player=anna, board=[], deck=[], started_at=start)
        Game.objects.create(project=project, player=outsider, found_sets=10, board=[], deck=[])
        Game.objects.create(player=anna, found_sets=10, board=[], deck=[])

        response = self.client.get(f"/projects/{project.pk}/")
        self.assertContains(response, "Статистика участников")
        self.assertNotContains(response, outsider.name)
        first, second = response.context["statistics"]
        self.assertEqual(first, {
            "player": anna, "best": 3, "completed": True,
            "sets": 5, "attempts": 3, "finished": 1, "time": "1:07",
        })
        self.assertEqual(second, {
            "player": boris, "best": 0, "completed": False,
            "sets": 0, "attempts": 0, "finished": 0, "time": "0:00",
        })
