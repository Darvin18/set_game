from .card import Card
from .deck import Deck
from .rules import is_set, find_sets

class GameSession:
    def __init__(self, state=None):
        if state is not None:
            self.deck = Deck(state["deck"])
            self.board = [Card(**card) for card in state["board"]]
            self.score = state["score"]
            self.found_sets = state["found_sets"]
            return
        self.deck = Deck()
        self.board = self.deck.draw(12)
        self.score = 0
        self.found_sets = 0

    def board_json(self):
        return [card.to_dict() for card in self.board]

    def check_set(self, i, j, k):
        if len({i, j, k}) != 3:
            return False
        if not(0 <= i < len(self.board) and 0 <= j < len(self.board) and 0 <= k < len(self.board)):
            return False
        if is_set([self.board[i], self.board[j], self.board[k]]) == False:
            return False

        i, j, k = sorted((i, j, k), reverse=True)
        self.board.pop(i)
        self.board.pop(j)
        self.board.pop(k)

        self.score += 3
        self.found_sets += 1

        if len(self.board) < 12:
            self.board.extend(self.deck.draw(12 - len(self.board)))

        return True

    def hint(self):
        found_sets = find_sets(self.board)
        if len(found_sets) == 0:
            return None

        return found_sets[0]

    def add_three(self):
        card_amount = min(3, self.deck.cards_left)
        if card_amount == 0 or card_amount + len(self.board) > 21:
            raise ValueError

        self.board.extend(self.deck.draw(card_amount))

    @property
    def game_over(self):
        if len(find_sets(self.board)) == 0 and self.deck.cards_left == 0:
            return True

        return False
