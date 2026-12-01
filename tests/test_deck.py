import unittest
from backend.game.deck import Deck

class TestDeck(unittest.TestCase):
    def test_deck_size(self):
        deck = Deck()
        self.assertEqual(deck.cards_left, 81)
        self.assertEqual(len(set(deck.draw(81))), 81)

    def test_draw12cards(self):
        deck = Deck()
        self.assertEqual(len(deck.draw(12)), 12)
        self.assertEqual(deck.cards_left, 69)

    def test_draw81cards(self):
        deck = Deck()
        deck.draw(81)
        self.assertEqual(deck.draw(1), [])
