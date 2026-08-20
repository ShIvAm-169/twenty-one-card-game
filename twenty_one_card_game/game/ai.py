"""
Modular AI system for 21.
Difficulty levels: EASY, NORMAL, HARD.
Pure Python decision maker decoupled from UI.
"""
import random
from typing import Optional, Tuple
from game.engine import TwentyOneGame, PlayerState

class OpponentAI:
    def __init__(self, difficulty: str = "NORMAL") -> None:
        self.difficulty = difficulty.upper() # "EASY", "NORMAL", "HARD"

    def set_difficulty(self, difficulty: str) -> None:
        self.difficulty = difficulty.upper()

    def make_decision(self, game: TwentyOneGame, player_key: str = "B") -> Tuple[str, Optional[str]]:
        """
        Returns a tuple: (action, trump_key_if_action_is_trump)
        action can be: "DRAW", "PASS", "TRUMP"
        """
        player = game.player_b if player_key == "B" else game.player_a
        opponent = game.player_a if player_key == "B" else game.player_b
        target = game.target
        curr_sum = player.sum

        if self.difficulty == "EASY":
            return self._decide_easy(game, player, opponent)
        elif self.difficulty == "HARD":
            return self._decide_hard(game, player, opponent)
        else:
            return self._decide_normal(game, player, opponent)

    def _decide_easy(self, game: TwentyOneGame, player: PlayerState, opponent: PlayerState) -> Tuple[str, Optional[str]]:
        target = game.target
        curr_sum = player.sum

        # Random trump use occasionally (30% chance)
        if player.trumps and random.random() < 0.3:
            t = random.choice(player.trumps)
            return ("TRUMP", t)

        # Easy threshold: stop at 18 or above (or if at 16+ and has drawn at least once)
        if curr_sum >= 18 or (curr_sum >= 16 and len(player.cards) >= 2):
            return ("PASS", None)
        return ("DRAW", None)

    def _decide_normal(self, game: TwentyOneGame, player: PlayerState, opponent: PlayerState) -> Tuple[str, Optional[str]]:
        target = game.target
        curr_sum = player.sum

        # Check for instant trump win (P - PERFECT)
        if "P" in player.trumps and curr_sum < target:
            return ("TRUMP", "P")

        # Check for Return (R) if busted
        if "R" in player.trumps and curr_sum > target and len(player.cards) > 1:
            return ("TRUMP", "R")

        # If opponent passed, draw if behind opponent
        if opponent.passed:
            if curr_sum < opponent.sum <= target:
                if "P" in player.trumps:
                    return ("TRUMP", "P")
                if curr_sum < target:
                    return ("DRAW", None)
            elif curr_sum >= opponent.sum and curr_sum <= target:
                return ("PASS", None)

        # Check bust probability: remaining deck cards that would bust
        cards_left = game.deck.cards
        if cards_left:
            busting_cards = [c for c in cards_left if curr_sum + c > target]
            bust_prob = len(busting_cards) / len(cards_left)
        else:
            bust_prob = 0.5

        # Tactical bets/shields
        if curr_sum >= target - 2 and "BB" in player.trumps and bust_prob < 0.4:
            return ("TRUMP", "BB")
        if curr_sum >= target - 2 and "B" in player.trumps and bust_prob < 0.4:
            return ("TRUMP", "B")

        # Pass only if bust probability is high (>= 0.72) or if score is 18+
        if curr_sum >= 18 or bust_prob >= 0.72:
            # Check target adjustment trumps before passing
            if "27" in player.trumps and target < 27 and curr_sum > target:
                return ("TRUMP", "27")
            if "24" in player.trumps and target < 24 and curr_sum > target:
                return ("TRUMP", "24")
            return ("PASS", None)

        return ("DRAW", None)

    def _decide_hard(self, game: TwentyOneGame, player: PlayerState, opponent: PlayerState) -> Tuple[str, Optional[str]]:
        target = game.target
        curr_sum = player.sum
        opp_sum = opponent.sum

        # 1. PERFECT Trump if needed
        if "P" in player.trumps and curr_sum != target:
            return ("TRUMP", "P")

        # 2. Return if busted
        if "R" in player.trumps and curr_sum > target and len(player.cards) > 1:
            return ("TRUMP", "R")

        # 3. Disservice if opponent is close to target and hasn't passed
        if "D" in player.trumps and not opponent.passed and opp_sum >= target - 4:
            return ("TRUMP", "D")

        # 4. Target shifts if busted or advantage
        if curr_sum > target:
            for t_target in ["27", "24", "17"]:
                if t_target in player.trumps and int(t_target) >= curr_sum:
                    return ("TRUMP", t_target)

        # Calculate exact bust probability from visible deck
        cards_left = game.deck.cards
        if not cards_left:
            cards_left = list(range(1, 12))

        busting_cards = [c for c in cards_left if curr_sum + c > target]
        bust_prob = len(busting_cards) / len(cards_left)

        # If opponent passed, calculate minimum score needed to beat them
        if opponent.passed:
            if opp_sum <= target:
                if curr_sum > opp_sum and curr_sum <= target:
                    # Already winning! Raise bet if possible
                    if "BB" in player.trumps:
                        return ("TRUMP", "BB")
                    if "B" in player.trumps:
                        return ("TRUMP", "B")
                    return ("PASS", None)
                elif curr_sum == opp_sum:
                    # Tie, draw if low risk
                    if bust_prob < 0.4:
                        return ("DRAW", None)
                    return ("PASS", None)
                else:
                    # Losing to passed opponent, must draw or use trump
                    if bust_prob < 0.75:
                        return ("DRAW", None)
                    # Try Shield to minimize loss if bust risk is extreme
                    if "SS" in player.trumps:
                        return ("TRUMP", "SS")
                    if "S" in player.trumps:
                        return ("TRUMP", "S")

        # Standard optimal draw threshold
        if bust_prob < 0.5:
            return ("DRAW", None)
        else:
            # Raise bet if on high target score
            if curr_sum >= target - 1:
                if "BB" in player.trumps:
                    return ("TRUMP", "BB")
                if "B" in player.trumps:
                    return ("TRUMP", "B")
            return ("PASS", None)
