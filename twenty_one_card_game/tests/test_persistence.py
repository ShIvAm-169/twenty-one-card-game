"""
Unit tests for data persistence (settings and stats JSON).
"""
import os
import unittest
from data.persistence import load_settings, save_settings, load_stats, save_stats, DEFAULT_SETTINGS

class TestPersistence(unittest.TestCase):
    def test_load_and_save_settings(self):
        settings = load_settings()
        self.assertIn("sfx_volume", settings)
        self.assertIn("ai_difficulty", settings)

        settings["ai_difficulty"] = "HARD"
        save_settings(settings)

        reloaded = load_settings()
        self.assertEqual(reloaded["ai_difficulty"], "HARD")

    def test_load_and_save_stats(self):
        stats = load_stats()
        self.assertIn("games_played", stats)
        self.assertIn("wins", stats)

if __name__ == "__main__":
    unittest.main()
