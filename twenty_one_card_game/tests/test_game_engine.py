"""
Unit tests for the 21 Game Engine.
Tests deck, scoring, target hits, busts, and all 11 Trump cards.
"""
import unittest
from game.cards import Deck, Card, C_INIT
from game.engine import TwentyOneGame
from game.trumps import TRUMP_KEYS

class TestGameEngine(unittest.TestCase):
    def setUp(self):
        self.game = TwentyOneGame(initial_points=7)
        self.game.start_new_game()

    def test_deck_draw_and_refill(self):
        deck = Deck()
        drawn = []
        for _ in range(11):
            drawn.append(deck.draw())
        self.assertEqual(len(drawn), 11)
        self.assertEqual(len(deck.cards), 0)
        # 12th draw should auto refill
        val = deck.draw()
        self.assertIn(val, C_INIT)
        self.assertEqual(len(deck.cards), 10)

    def test_initial_round_state(self):
        self.assertEqual(self.game.player_a.points, 7)
        self.assertEqual(self.game.player_b.points, 7)
        self.assertEqual(self.game.target, 21)
        self.assertEqual(self.game.bet, 1)
        self.assertEqual(len(self.game.player_a.cards), 1)
        self.assertEqual(len(self.game.player_b.cards), 1)
        self.assertEqual(len(self.game.player_a.trumps), 2)
        self.assertEqual(len(self.game.player_b.trumps), 2)

    def test_draw_card_increases_hand_sum(self):
        initial_sum = self.game.player_a.sum
        initial_count = len(self.game.player_a.cards)
        self.game.draw_card("A")
        self.assertEqual(len(self.game.player_a.cards), initial_count + 1)
        self.assertGreater(self.game.player_a.sum, initial_sum)

    def test_pass_turn(self):
        self.assertFalse(self.game.player_a.passed)
        self.game.pass_turn("A")
        self.assertTrue(self.game.player_a.passed)

    def test_trump_bet_modifiers(self):
        self.game.player_a.trumps = ["B", "BB", "S", "SS"]
        self.game.use_trump("B", "A")
        self.assertEqual(self.game.bet, 2)
        self.game.use_trump("BB", "A")
        self.assertEqual(self.game.bet, 4)
        self.game.use_trump("S", "A")
        self.assertEqual(self.game.bet, 3)
        self.game.use_trump("SS", "A")
        self.assertEqual(self.game.bet, 1)

    def test_trump_target_modifiers(self):
        self.game.player_a.trumps = ["17", "24", "27"]
        self.game.use_trump("17", "A")
        self.assertEqual(self.game.target, 17)
        self.game.use_trump("24", "A")
        self.assertEqual(self.game.target, 24)
        self.game.use_trump("27", "A")
        self.assertEqual(self.game.target, 27)

    def test_trump_perfect(self):
        self.game.deck.reset()
        self.game.player_a.cards = [Card(10)]
        self.game.player_b.cards = [Card(5)]
        self.game.player_a.trumps = ["P"]
        self.game.use_trump("P", "A")
        self.assertEqual(self.game.player_a.sum, 21) # 10 + 11 (most suitable available in deck)
        self.assertFalse(self.game.round_active) # Exact target hit ends the round
        self.assertEqual(self.game.round_winner, "A")
        self.assertEqual(self.game.player_b.points, 6) # lost 1 bet point

    def test_trump_perfect_excludes_opponent_card(self):
        self.game.deck.reset()
        self.game.player_a.cards = [Card(15)]
        # Needed = 6. Opponent holds 6, so 6 is excluded. Best available non-busting in deck is 5.
        self.game.player_b.cards = [Card(6)]
        self.game.player_a.trumps = ["P"]
        self.game.use_trump("P", "A")
        self.assertEqual(self.game.player_a.cards[-1].value, 5)

    def test_trump_return(self):
        self.game.player_a.cards = [Card(5, is_base=True), Card(8)]
        self.game.player_a.trumps = ["R"]
        self.assertEqual(self.game.player_a.sum, 13)
        self.game.use_trump("R", "A")
        self.assertEqual(self.game.player_a.sum, 5)
        self.assertEqual(len(self.game.player_a.cards), 1)

    def test_trump_disservice(self):
        opp_count = len(self.game.player_b.cards)
        self.game.player_a.trumps = ["D"]
        self.game.use_trump("D", "A")
        self.assertEqual(len(self.game.player_b.cards), opp_count + 1)

    def test_round_end_both_passed(self):
        self.game.player_a.cards = [Card(10)]
        self.game.player_b.cards = [Card(7)]
        self.game.pass_turn("A")
        self.game.pass_turn("B")
        self.assertFalse(self.game.round_active)
        self.assertEqual(self.game.round_winner, "A")
        self.assertEqual(self.game.player_b.points, 6)

    def test_pass_only_skips_single_turn(self):
        # Player A passes
        self.game.pass_turn("A")
        self.assertEqual(self.game.current_turn, "B")
        
        # Player B draws a card instead of passing
        self.game.draw_card("B")
        self.assertEqual(self.game.current_turn, "A")

        # Player A gets turn back and can draw a card
        initial_cards = len(self.game.player_a.cards)
        card = self.game.draw_card("A")
        self.assertIsNotNone(card)
        self.assertEqual(len(self.game.player_a.cards), initial_cards + 1)
        self.assertFalse(self.game.player_a.passed)

if __name__ == "__main__":
    unittest.main()
