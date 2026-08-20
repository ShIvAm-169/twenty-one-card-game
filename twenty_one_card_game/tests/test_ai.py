"""
Unit tests for AI decision system across EASY, NORMAL, and HARD modes.
"""
import unittest
from game.engine import TwentyOneGame, Card
from game.ai import OpponentAI

class TestOpponentAI(unittest.TestCase):
    def setUp(self):
        self.game = TwentyOneGame()
        self.game.start_new_game()

    def test_ai_decision_return_valid_action(self):
        ai = OpponentAI("EASY")
        action, trump_key = ai.make_decision(self.game, "B")
        self.assertIn(action, ["DRAW", "PASS", "TRUMP"])

    def test_hard_ai_uses_perfect_trump(self):
        ai = OpponentAI("HARD")
        self.game.player_b.trumps = ["P"]
        self.game.player_b.cards = [Card(5)]
        action, trump_key = ai.make_decision(self.game, "B")
        self.assertEqual(action, "TRUMP")
        self.assertEqual(trump_key, "P")

    def test_normal_ai_passes_on_high_sum(self):
        ai = OpponentAI("NORMAL")
        self.game.player_b.trumps = []
        self.game.player_b.cards = [Card(10), Card(10)] # 20 sum
        action, trump_key = ai.make_decision(self.game, "B")
        self.assertEqual(action, "PASS")

if __name__ == "__main__":
    unittest.main()
