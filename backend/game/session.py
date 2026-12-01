from .deck import Deck

class GameSession:
    def __init__(self):
        self.deck = Deck()
        self.board = self.deck.draw(12)
        self.score = 0
        self.found_sets = 0

    def board_json(self):
        return [card.to_dict() for card in self.board]
