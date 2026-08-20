"""
Card and Deck representation for 21.
Preserves original C_INIT [1..11] mechanics and deck refilling.
"""
from dataclasses import dataclass
import random
from typing import List, Optional

C_INIT = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]

@dataclass
class Card:
    value: int
    is_hidden: bool = False
    is_base: bool = False

    def __repr__(self) -> str:
        if self.is_hidden:
            return f"Card(?)"
        return f"Card({self.value})"


class Deck:
    """Deck manager maintaining the 1-11 card pool with refilling capability."""
    def __init__(self) -> None:
        self.cards: List[int] = C_INIT.copy()

    def reset(self) -> None:
        self.cards = C_INIT.copy()

    def draw(self) -> int:
        """Draw a card from the deck. Refills automatically if empty."""
        if not self.cards:
            self.reset()
        card_val = random.choice(self.cards)
        self.cards.remove(card_val)
        return card_val

    def remove_specific(self, val: int) -> bool:
        if val in self.cards:
            self.cards.remove(val)
            return True
        return False
