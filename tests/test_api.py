import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.api.routes_game import sessions
from backend.main import app


class TestGameAPI(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.enterContext(
            patch.object(app.state, "leaderboard_path", Path(directory) / "leaderboard.db")
        )
        self.enterContext(patch.dict(sessions, clear=True))
        self.client = self.enterContext(TestClient(app))

    def create_game(self):
        response = self.client.post("/api/game/new")
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_new_game_returns_independent_sessions(self):
        first = self.create_game()
        second = self.create_game()

        self.assertNotEqual(first["game_id"], second["game_id"])
        for game in (first, second):
            self.assertEqual(len(game["board"]), 12)
            self.assertEqual(game["deck_left"], 69)
            self.assertEqual(game["score"], 0)
            for card in game["board"]:
                self.assertEqual(set(card), {"color", "shape", "count", "fill"})
                self.assertTrue(all(type(value) is int and 0 <= value <= 2 for value in card.values()))

    def test_check_accepts_a_set_and_updates_state(self):
        game = self.create_game()
        path = f"/api/game/{game['game_id']}"

        # Any board of 21 different cards contains a set.
        for _ in range(3):
            self.assertEqual(self.client.post(f"{path}/add3").status_code, 200)
        self.assertEqual(self.client.post(f"{path}/add3").status_code, 400)

        hint = self.client.post(f"{path}/hint")
        self.assertEqual(hint.status_code, 200)
        indices = hint.json()["indices"]
        self.assertIsNotNone(indices)

        response = self.client.post(f"{path}/check", json={"indices": indices})
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertTrue(result["valid"])
        self.assertEqual(result["score"], 3)
        self.assertEqual(len(result["board"]), 18)

        state = self.client.get(path)
        self.assertEqual(state.status_code, 200)
        for key in ("board", "deck_left", "score", "game_over"):
            self.assertEqual(state.json()[key], result[key])

    def test_check_rejects_repeated_indices(self):
        game = self.create_game()
        path = f"/api/game/{game['game_id']}/check"

        response = self.client.post(path, json={"indices": [0, 0, 0]})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"valid": False, "score": 0})

    def test_unknown_game_returns_404(self):
        response = self.client.get("/api/game/unknown")
        self.assertEqual(response.status_code, 404)

    def test_leaderboard_stores_and_returns_a_record(self):
        path = "/api/leaderboard"
        record = {"name": "Иван", "score": 12, "time": 95}
        self.assertEqual(self.client.get(path).json(), {"entries": []})

        write = self.client.post(path, json=record)
        read = self.client.get(path)

        self.assertEqual(write.status_code, 201)
        self.assertEqual(write.json(), {"ok": True})
        self.assertEqual(read.status_code, 200)
        self.assertEqual(read.json(), {"entries": [record]})
