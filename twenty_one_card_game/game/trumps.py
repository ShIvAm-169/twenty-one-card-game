"""
Trump cards definition and mechanics.
Preserves original TRUMP_DESCRIPTIONS, TRUMP_KEYS, and TRUMP_MAP logic.
"""
from dataclasses import dataclass
from typing import Dict, List, Optional

TRUMP_DESCRIPTIONS: List[str] = [
    "hush: place a card on table without your opponent knowing --> H",
    "return: remove the last drawn card from your side --> R",
    "+1Bet: increase the bet by one --> B",
    "+2Bet: increase the bet by two --> BB",
    "+1Shield: decrease the bet by one --> S",
    "+2Shield: decrease the bet by two --> SS",
    "disservice: your opp. draws a card --> D",
    "17: sets the goal to 17 --> 17",
    "24: sets the goal to 24 --> 24",
    "27: sets the goal to 27 --> 27",
    "PERFECT: makes the score equal to total --> P"
]

TRUMP_KEYS: List[str] = ["H", "R", "B", "BB", "S", "SS", "D", "17", "24", "27", "P"]

TRUMP_MAP: Dict[str, str] = {
    "H": "Hush (Hidden Draw)",
    "R": "Return (Remove last card)",
    "B": "+1 Bet",
    "BB": "+2 Bet",
    "S": "+1 Shield (-1 Bet)",
    "SS": "+2 Shield (-2 Bet)",
    "D": "Disservice (Opponent draws)",
    "17": "Target: 17",
    "24": "Target: 24",
    "27": "Target: 27",
    "P": "PERFECT (Set score to Target)",
    "O": "Wild Card (Reset to random)"
}

TRUMP_ICONS: Dict[str, str] = {
    "H": "👁️",
    "R": "↩️",
    "B": "🪙",
    "BB": "💰",
    "S": "🛡️",
    "SS": "🏰",
    "D": "⚡",
    "17": "🎯17",
    "24": "🎯24",
    "27": "🎯27",
    "P": "🌟",
    "O": "🎲"
}

TRUMP_DETAILS_MAP: Dict[str, str] = {
    "H": "Hush: Draws a card and places it hidden on the table without your opponent knowing.",
    "R": "Return: Removes the last card drawn from your hand.",
    "B": "+1 Bet: Increases the round's point bet stake by 1.",
    "BB": "+2 Bet: Increases the round's point bet stake by 2.",
    "S": "+1 Shield: Decreases the round's point bet stake by 1 (min 1).",
    "SS": "+2 Shield: Decreases the round's point bet stake by 2 (min 1).",
    "D": "Disservice: Forces your opponent to draw a card from the deck.",
    "17": "Target 17: Changes the round's target score to 17.",
    "24": "Target 24: Changes the round's target score to 24.",
    "27": "Target 27: Changes the round's target score to 27.",
    "P": "PERFECT: Draws the most suitable card available from the deck (not held by opponent) to get as close to target as possible without busting.",
    "O": "Wild Card: Resets your hand to a single random card value (1-11)."
}

@dataclass
class TrumpInfo:
    key: str
    name: str
    icon: str
    description: str

def get_trump_info(key: str) -> TrumpInfo:
    return TrumpInfo(
        key=key,
        name=TRUMP_MAP.get(key, key),
        icon=TRUMP_ICONS.get(key, "🂠"),
        description=TRUMP_DETAILS_MAP.get(key, f"Trump card [{key}]")
    )
