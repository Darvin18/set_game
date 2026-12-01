from .card import Card
from itertools import product
import random

class Deck:
    def __init__(self):
        self._cards = []
        for card in product(range(3), repeat=4):
            self._cards.append(Card(*card))
        random.shuffle(self._cards)

    def draw(self, n):
        drew_deck = self._cards[:n]
        self._cards = self._cards[n:]
        return drew_deck

    @property
    def cards_left(self):
        return len(self._cards)
