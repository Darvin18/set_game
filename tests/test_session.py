import unittest

from backend.game.card import Card
from backend.game.session import GameSession


class TestGameSession(unittest.TestCase):
    def test_valid_set_updates_score_and_refills_board(self):
        game = GameSession()
        selected_cards = [
            Card(0, 0, 0, 0),
            Card(1, 1, 1, 1),
            Card(2, 2, 2, 2),
        ]
        other_cards = [
            Card(color, shape, 0, 1)
            for color in range(3)
            for shape in range(3)
        ]
        game.board = selected_cards + other_cards
        deck_left_before = game.deck.cards_left

        valid = game.check_set(0, 1, 2)

        self.assertTrue(valid)
        self.assertEqual(game.score, 3)
        self.assertEqual(game.found_sets, 1)
        self.assertEqual(game.board[:9], other_cards)
        self.assertEqual(len(game.board), 12)
        self.assertEqual(game.deck.cards_left, deck_left_before - 3)
