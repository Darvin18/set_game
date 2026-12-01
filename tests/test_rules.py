import unittest

from backend.game.card import Card
from backend.game.rules import find_sets, is_set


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


class TestFindSets(unittest.TestCase):
    def test_finds_both_sets_by_board_index(self):
        board = [
            Card(0, 0, 0, 0),
            Card(0, 1, 0, 0),
            Card(1, 0, 0, 0),
            Card(1, 1, 0, 0),
            Card(2, 0, 0, 0),
            Card(2, 1, 0, 0),
        ]

        self.assertEqual(find_sets(board), [(0, 2, 4), (1, 3, 5)])

    def test_returns_empty_list_for_two_cards(self):
        board = [Card(0, 0, 0, 0), Card(1, 1, 1, 1)]

        self.assertEqual(find_sets(board), [])
