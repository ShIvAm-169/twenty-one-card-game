"""
Persistence layer for settings and stats.
Stores settings and stats in data/settings.json and data/stats.json with safe defaults.
"""
import json
import os
from typing import Dict, Any

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
STATS_FILE = os.path.join(DATA_DIR, "stats.json")

DEFAULT_SETTINGS: Dict[str, Any] = {
    "sfx_volume": 0.8,
    "music_volume": 0.5,
    "fullscreen": False,
    "resolution": [1280, 720],
    "ai_difficulty": "NORMAL",
    "table_theme": "DARK_MAHOGANY"
}

DEFAULT_STATS: Dict[str, Any] = {
    "games_played": 0,
    "wins": 0,
    "losses": 0,
    "ties": 0,
    "highest_score": 0,
    "trumps_used": 0
}

def ensure_data_dir() -> None:
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR, exist_ok=True)

def load_settings() -> Dict[str, Any]:
    ensure_data_dir()
    if not os.path.exists(SETTINGS_FILE):
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()
    try:
        with open(SETTINGS_FILE, "r") as f:
            data = json.load(f)
            # Fill missing defaults
            settings = DEFAULT_SETTINGS.copy()
            settings.update(data)
            return settings
    except Exception:
        return DEFAULT_SETTINGS.copy()

def save_settings(settings: Dict[str, Any]) -> bool:
    ensure_data_dir()
    try:
        with open(SETTINGS_FILE, "w") as f:
            json.dump(settings, f, indent=4)
        return True
    except Exception:
        return False

def load_stats() -> Dict[str, Any]:
    ensure_data_dir()
    if not os.path.exists(STATS_FILE):
        save_stats(DEFAULT_STATS)
        return DEFAULT_STATS.copy()
    try:
        with open(STATS_FILE, "r") as f:
            data = json.load(f)
            stats = DEFAULT_STATS.copy()
            stats.update(data)
            return stats
    except Exception:
        return DEFAULT_STATS.copy()

def save_stats(stats: Dict[str, Any]) -> bool:
    ensure_data_dir()
    try:
        with open(STATS_FILE, "w") as f:
            json.dump(stats, f, indent=4)
        return True
    except Exception:
        return False
