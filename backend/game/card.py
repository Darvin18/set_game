from dataclasses import dataclass

@dataclass(frozen=True)
class Card:
    color: int
    shape: int
    count: int
    fill: int

    def to_dict(self):
        return {"color": self.color, "shape": self.shape, "count": self.count, "fill": self.fill}
