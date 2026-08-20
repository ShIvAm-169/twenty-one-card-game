"""
Core Game Engine for 21.
Fully decouples game mechanics from UI/Pygame.
"""
from dataclasses import dataclass, field
import random
from typing import List, Tuple, Optional, Dict
from game.cards import Deck, Card, C_INIT
from game.trumps import TRUMP_KEYS, TRUMP_MAP

@dataclass
class PlayerState:
    name: str
    points: int = 7
    cards: List[Card] = field(default_factory=list)
    trumps: List[str] = field(default_factory=list)
    passed: bool = False
    draw_count: int = 0

    @property
    def sum(self) -> int:
        return sum(c.value for c in self.cards)


class TwentyOneGame:
    def __init__(self, player_a_name: str = "Player A", player_b_name: str = "Player B", initial_points: int = 7) -> None:
        self.initial_points = initial_points
        self.player_a = PlayerState(name=player_a_name, points=initial_points)
        self.player_b = PlayerState(name=player_b_name, points=initial_points)
        self.deck = Deck()
        
        self.target: int = 21
        self.bet: int = 1
        self.current_turn: str = "A" # "A" or "B"
        self.round_active: bool = False
        self.game_over: bool = False
        self.winner: Optional[str] = None
        self.round_winner: Optional[str] = None
        self.round_log: List[str] = []
        self.last_action_msg: str = "Game initialized."

    def start_new_game(self) -> None:
        self.player_a.points = self.initial_points
        self.player_b.points = self.initial_points
        self.game_over = False
        self.winner = None
        self.start_new_round()

    def start_new_round(self) -> None:
        if self.player_a.points <= 0 or self.player_b.points <= 0:
            self.game_over = True
            self.winner = self.player_a.name if self.player_a.points > 0 else self.player_b.name
            return

        self.deck.reset()
        self.target = 21
        self.bet = 1
        self.round_active = True
        self.round_winner = None
        self.current_turn = "A"

        # Initial deal
        pre_a = random.randint(1, 11)
        pre_b = random.randint(1, 11)
        while pre_b == pre_a:
            pre_b = random.randint(1, 11)

        self.deck.remove_specific(pre_a)
        self.deck.remove_specific(pre_b)

        self.player_a.cards = [Card(value=pre_a, is_base=True)]
        self.player_b.cards = [Card(value=pre_b, is_base=True)]

        self.player_a.passed = False
        self.player_b.passed = False
        self.player_a.draw_count = 0
        self.player_b.draw_count = 0

        # Deal 2 Trumps each
        self.player_a.trumps = [random.choice(TRUMP_KEYS) for _ in range(2)]
        self.player_b.trumps = [random.choice(TRUMP_KEYS) for _ in range(2)]

        self.round_log = [f"New round started. Target: {self.target}, Bet: {self.bet}"]
        self.last_action_msg = "New round started."

    def get_current_player(self) -> PlayerState:
        return self.player_a if self.current_turn == "A" else self.player_b

    def get_opponent_player(self) -> PlayerState:
        return self.player_b if self.current_turn == "A" else self.player_a

    def draw_card(self, player_key: Optional[str] = None) -> Optional[Card]:
        if not self.round_active:
            return None

        pkey = player_key or self.current_turn
        player = self.player_a if pkey == "A" else self.player_b

        # Action taken, reset passed flag for this player
        player.passed = False

        val = self.deck.draw()
        card = Card(value=val)
        player.cards.append(card)
        player.draw_count += 1

        msg = f"{player.name} drew {val} (Total: {player.sum})"
        self.last_action_msg = msg
        self.round_log.append(msg)

        # Check immediate target hit
        if self._check_round_end_conditions():
            return card

        self._advance_turn()
        return card

    def pass_turn(self, player_key: Optional[str] = None) -> bool:
        if not self.round_active:
            return False

        pkey = player_key or self.current_turn
        player = self.player_a if pkey == "A" else self.player_b

        player.passed = True
        msg = f"{player.name} passed."
        self.last_action_msg = msg
        self.round_log.append(msg)

        if self._check_round_end_conditions():
            return True

        self._advance_turn()
        return True

    def use_trump(self, trump_key: str, player_key: Optional[str] = None) -> bool:
        if not self.round_active:
            return False

        pkey = player_key or self.current_turn
        player = self.player_a if pkey == "A" else self.player_b
        opp = self.player_b if pkey == "A" else self.player_a

        if trump_key not in player.trumps:
            return False

        # Action taken, reset passed flag for this player
        player.passed = False

        # Apply trump
        t = trump_key.upper()
        
        if t == "H": # Hush (Hidden Draw)
            val = self.deck.draw()
            card = Card(value=val, is_hidden=True)
            player.cards.append(card)
            player.trumps.remove(t)
            msg = f"{player.name} used Hush! Drew a hidden card."
        elif t == "R": # Return last drawn card
            if len(player.cards) > 1:
                removed = player.cards.pop()
                player.trumps.remove(t)
                msg = f"{player.name} used Return! Removed card {removed.value}."
            else:
                msg = "Cannot return base card!"
                return False
        elif t == "B":
            self.bet += 1
            player.trumps.remove(t)
            msg = f"{player.name} used +1Bet! (Bet: {self.bet})"
        elif t == "BB":
            self.bet += 2
            player.trumps.remove(t)
            msg = f"{player.name} used +2Bet! (Bet: {self.bet})"
        elif t == "S":
            self.bet = max(1, self.bet - 1)
            player.trumps.remove(t)
            msg = f"{player.name} used +1Shield! (Bet: {self.bet})"
        elif t == "SS":
            self.bet = max(1, self.bet - 2)
            player.trumps.remove(t)
            msg = f"{player.name} used +2Shield! (Bet: {self.bet})"
        elif t == "D": # Disservice
            val = self.deck.draw()
            opp.cards.append(Card(value=val))
            player.trumps.remove(t)
            msg = f"{player.name} used Disservice! {opp.name} forced to draw {val}."
        elif t == "17":
            self.target = 17
            player.trumps.remove(t)
            msg = f"{player.name} changed Target to 17!"
        elif t == "24":
            self.target = 24
            player.trumps.remove(t)
            msg = f"{player.name} changed Target to 24!"
        elif t == "27":
            self.target = 27
            player.trumps.remove(t)
            msg = f"{player.name} changed Target to 27!"
        elif t == "P": # PERFECT (Draws most suitable available card from deck not held by opponent)
            if not self.deck.cards:
                self.deck.reset()

            current = player.sum
            needed = self.target - current

            # Opponent card values to exclude
            opp_vals = [c.value for c in opp.cards]

            # Available deck candidates not held by opponent
            candidates = [c for c in self.deck.cards if c not in opp_vals]
            if not candidates:
                candidates = self.deck.cards.copy()

            # Find most suitable card (closest to target without busting)
            safe_candidates = [c for c in candidates if current + c <= self.target]

            if safe_candidates:
                # Pick highest safe card that gets closest to target
                chosen_val = max(safe_candidates)
            else:
                # If all would bust, pick smallest card to minimize bust
                chosen_val = min(candidates)

            self.deck.remove_specific(chosen_val)
            player.cards.append(Card(value=chosen_val))
            player.trumps.remove(t)
            msg = f"{player.name} used PERFECT! Drew {chosen_val} (Total: {player.sum})."
        elif t == "O": # Wild card
            k = random.randint(1, 11)
            player.cards = [Card(value=k, is_base=True)]
            player.trumps.remove(t)
            msg = f"{player.name} used Wild Card! Reset sum to {k}."
        else:
            return False

        self.last_action_msg = msg
        self.round_log.append(msg)

        if self._check_round_end_conditions():
            return True

        # Playing a Trump card does not advance the turn
        return True

    def _advance_turn(self) -> None:
        if not self.round_active:
            return

        self.current_turn = "B" if self.current_turn == "A" else "A"

    def _check_round_end_conditions(self, force_end: bool = False) -> bool:
        sum_a = self.player_a.sum
        sum_b = self.player_b.sum
        target = self.target

        # Immediate round end only when exact target is hit by either player, or both have passed
        if sum_a == target or sum_b == target or (self.player_a.passed and self.player_b.passed) or force_end:
            self.resolve_round_end()
            return True
        return False

    def resolve_round_end(self) -> None:
        if not self.round_active:
            return

        self.round_active = False
        sum_a = self.player_a.sum
        sum_b = self.player_b.sum
        target = self.target

        # Reveal hidden cards at round end
        for card in self.player_a.cards + self.player_b.cards:
            card.is_hidden = False

        if sum_a == target and sum_b != target:
            self.round_winner = "A"
            msg = f"{self.player_a.name} hit target {target} exactly!"
        elif sum_b == target and sum_a != target:
            self.round_winner = "B"
            msg = f"{self.player_b.name} hit target {target} exactly!"
        elif sum_a == target and sum_b == target:
            self.round_winner = "TIE"
            msg = "Both hit target exactly! Tie round."
        else:
            diff_a = abs(target - sum_a)
            diff_b = abs(target - sum_b)

            # Check for bust (> target)
            bust_a = sum_a > target
            bust_b = sum_b > target

            if bust_a and not bust_b:
                self.round_winner = "B"
                msg = f"{self.player_a.name} busted ({sum_a} > {target})! {self.player_b.name} wins."
            elif bust_b and not bust_a:
                self.round_winner = "A"
                msg = f"{self.player_b.name} busted ({sum_b} > {target})! {self.player_a.name} wins."
            elif diff_a < diff_b:
                self.round_winner = "A"
                msg = f"{self.player_a.name} closer ({sum_a} vs {sum_b})."
            elif diff_b < diff_a:
                self.round_winner = "B"
                msg = f"{self.player_b.name} closer ({sum_b} vs {sum_a})."
            else:
                self.round_winner = "TIE"
                msg = f"Tie score ({sum_a} vs {sum_b})!"

        self.last_action_msg = msg
        self.round_log.append(msg)

        # Update life points based on bet
        if self.round_winner == "A":
            self.player_b.points -= self.bet
            self.player_a.points += self.bet
        elif self.round_winner == "B":
            self.player_a.points -= self.bet
            self.player_b.points += self.bet

        if self.player_a.points <= 0 or self.player_b.points <= 0:
            self.game_over = True
            self.winner = self.player_a.name if self.player_a.points > 0 else self.player_b.name
