import unittest

from backend.game.card import Card
from backend.game.rules import is_set


class TestSetRules(unittest.TestCase):
    def test_set_with_all_features_distinct(self):
        cards = [
            Card(0, 0, 0, 0),
            Card(1, 1, 1, 1),
            Card(2, 2, 2, 2),
        ]

        self.assertTrue(is_set(cards))

    def test_set_with_matching_shapes(self):
        cards = [
            Card(0, 1, 2, 0),
            Card(1, 1, 0, 1),
            Card(2, 1, 1, 2),
        ]

        self.assertTrue(is_set(cards))

    def test_rejects_two_matching_colors(self):
        cards = [
            Card(0, 1, 2, 0),
            Card(1, 1, 0, 1),
            Card(1, 1, 1, 2),
        ]

        self.assertFalse(is_set(cards))

    def test_rejects_two_matching_shapes(self):
        cards = [
            Card(0, 1, 2, 0),
            Card(1, 1, 0, 1),
            Card(2, 2, 1, 2),
        ]

        self.assertFalse(is_set(cards))

    def test_rejects_two_matching_fills(self):
        cards = [
            Card(0, 1, 2, 0),
            Card(1, 1, 0, 1),
            Card(2, 1, 1, 1),
        ]

        self.assertFalse(is_set(cards))
