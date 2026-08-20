# 🎴 21 - Dark Psychological Horror Card Game

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Pygame-CE](https://img.shields.io/badge/pygame--ce-2.5+-green.svg)](https://pyga.me/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests: Pytest](https://img.shields.io/badge/tests-pytest-purple.svg)](twenty_one_card_game/tests/)

An atmospheric graphical card game inspired by high-stakes psychological horror card sequences (such as *Resident Evil 7*'s 21 mode), engineered in Python with **Pygame-CE** while strictly preserving all classic 21-card mechanics, hidden cards, life stakes, and tactical Trump card manipulations.

---

## 🌟 Development Story & AI Collaboration

This project was conceived, designed, and structured by **myself**, using **AI pairing** to systematically translate complex game logic and psychological horror aesthetics into a modular, production-grade Pygame codebase.

- **Human Design & Rules Concept**: Defined the entire game design, round flow, life points (candle mechanics), risk-reward betting system, target adjustments, and the tactical 11 Trump card ecosystem.
- **Systematic AI Engineering**: Utilized AI as a coding assistant to systematically construct:
  - **Modular Software Architecture**: Decoupled game engine (`game/`), graphical scene pipeline (`ui/`), client-server networking (`net/`), and test suite (`tests/`).
  - **Procedural Graphics & Audio Engine**: Built 100% crash-free procedural fallback rendering for cards, tables, candle flames, and synthetic sound effects.
  - **Heuristic AI Opponents**: Multi-tier AI logic (Easy, Normal, Hard) that evaluates bust probabilities, hidden card bounds, and strategic Trump usage.
  - **Smooth 60 FPS Delta-Time Renderer**: Non-blocking state machine handling 3D card flipping, draw animations, ambient spotlighting, and camera shake.

---

## 📜 Game Rules & Core Mechanics

### 1. The Deck & Drawing
- Cards are numbered **1 through 11**.
- Cards drawn from the deck pool refill dynamically.
- Each player is dealt **1 face-down Base Card** at the start of every round. The owner can inspect their base card value, but it remains hidden from the opponent until the round showdown.
- Subsequent cards drawn are placed face-up in the player's open hand.

### 2. Objective & Target Score
- Default Target Score is **21**.
- Players take turns deciding to **DRAW** additional cards or **STAND** (pass).
- If your total card sum exceeds the Target Score, you **BUST** and immediately lose the round.
- At showdown (when both players stand), the player whose total card sum is closest to the Target Score without exceeding it wins the round.

### 3. Life Points & Bet Stakes
- Both players start with **7 Candle Life Points**.
- Every round begins with a base stake of **1 Candle**.
- Using Bet Trumps (`B`, `BB`) increases the candle penalty for the loser.
- Using Shield Trumps (`S`, `SS`) mitigates loss penalties.
- A player is eliminated when all 7 candles are extinguished.

---

## 🃏 Complete Trump Card Guide

Trump cards allow players to manipulate card draws, alter goal targets, force opponent moves, or protect their life points. 

| Key | Trump Name | Icon | Type | Effect Description | Tactical Strategy |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **`H`** | **Hush / Hidden Draw** | 🤫 | Draw | Draws the top deck card face-down into your hand. Opponent cannot see its value. | Bluff opponents into over-drawing or underestimating your sum. |
| **`R`** | **Return** | 🔄 | Utility | Removes your last drawn open card and returns it back to the deck pool. | Rescue yourself from a bust when you draw an unexpectedly high card. |
| **`B`** | **+1 Bet** | 📈 | Stake | Increases current round bet stake by **+1 Candle**. | Pressure the opponent when you hold a winning hand or near-target sum. |
| **`BB`** | **+2 Bet** | 🚀 | Stake | Increases current round bet stake by **+2 Candles**. | High-risk move to inflict massive candle damage on an opponent about to bust. |
| **`S`** | **+1 Shield** | 🛡️ | Defense | Reduces your potential candle loss in the current round by **1 Candle**. | Defensive hedge when unsure of opponent's hidden card. |
| **`SS`** | **+2 Shield** | 🔰 | Defense | Reduces your potential candle loss in the current round by **2 Candles**. | Max defense against heavy bet stacks when facing a strong opponent hand. |
| **`D`** | **Disservice** | 💥 | Attack | Forces the opponent to immediately draw the top card from the deck pool. | Force an opponent standing near the target (e.g., at 18 or 19) to bust. |
| **`17`** | **Goal 17** | 🎯 | Goal | Sets the round Target Score to **17**. | Turn high card hands into instant busts for an unsuspecting opponent. |
| **`24`** | **Goal 24** | 🎯 | Goal | Sets the round Target Score to **24**. | Gives you breathing room to draw higher cards safely when stuck at low sums. |
| **`27`** | **Goal 27** | 🎯 | Goal | Sets the round Target Score to **27**. | Extend the game target dramatically when holding heavy card stacks. |
| **`P`** | **PERFECT** | ✨ | Ultimate | Instantly adjusts your current score sum to match the **exact Target Score**! | The ultimate game-changer. Converts any sum into a perfect winning total. |

---

## 📁 Repository Structure

```
twenty-one-card-game/
├── README.md                 # Main repository documentation & guide
├── .gitignore                # Git exclusions (bytecode, cache, settings)
└── twenty_one_card_game/     # Main game application package
    ├── main.py               # Application entry point (GUI / CLI / Server modes)
    ├── requirements.txt      # Project dependencies (pygame-ce, pytest)
    ├── run.bat               # Windows batch launcher script
    ├── run.ps1               # Windows PowerShell launcher script
    ├── game/                 # Core game logic & AI engine
    │   ├── engine.py         # TwentyOneGame round logic, state, and rules
    │   ├── ai.py             # Heuristic AI opponent (Easy, Normal, Hard)
    │   ├── cards.py          # Card model & deck management
    │   └── trumps.py         # Trump card definitions & execution handlers
    ├── ui/                   # Graphical user interface & renderer
    │   ├── scene_manager.py  # Scene router (Menu, Game, Settings, Lobby)
    │   ├── renderer.py       # Table, lighting, candle flicker & UI rendering
    │   ├── card_graphics.py  # Procedural card graphics & 3D tilt effects
    │   ├── animation.py      # Non-blocking delta-time animation engine
    │   └── scenes/           # UI Scene implementations
    ├── net/                  # Multiplayer networking
    │   └── network.py        # Dedicated TCP socket server & client state sync
    └── tests/                # Automated pytest testing suite
        ├── test_game_engine.py
        ├── test_ai.py
        ├── test_network.py
        └── test_persistence.py
```

---

## 🎮 How to Run the Game

### Prerequisites
- **Python 3.8+** installed on your system.
- Git (optional, for cloning).

### 1. Install Dependencies
Open your terminal in the `twenty_one_card_game` directory and run:
```bash
pip install -r requirements.txt
```

### 2. Launch Graphical Pygame GUI Mode (Default)
Run the main script directly:
```bash
python main.py
```
*Or on Windows, simply double-click `run.bat` or execute `./run.ps1` in PowerShell.*

### 3. Launch Legacy Terminal (CLI) Mode
If running on a headless machine or without Pygame graphics:
```bash
python main.py --cli
```

### 4. Launch Dedicated LAN Multiplayer Server
To host a multiplayer server on port `5555`:
```bash
python main.py --server
```

---

## 🕹️ Controls Reference

| Action | Mouse | Keyboard Shortcut |
| :--- | :--- | :--- |
| **Draw Card** | Click `DRAW` button | `D` |
| **Stand / Pass** | Click `STAND` button | `S` / `SPACE` |
| **Use Trump Card** | Click Trump card icon in bottom tray | Click card |
| **Pause Menu** | Click Pause button | `ESC` |

---

## 🚀 Step-by-Step GitHub Upload Guide

Follow these steps to upload this project into a new repository on GitHub:

### Step 1: Open Terminal in the Repository Root
Navigate to your main project folder containing `twenty_one_card_game/`, `README.md`, and `.gitignore`.

### Step 2: Initialize Git Repository
```bash
git init
```

### Step 3: Stage All Files
```bash
git add .
```

### Step 4: Make Initial Commit
```bash
git commit -m "Initial commit: Twenty One Dark Psychological Horror Card Game with Pygame Engine"
```

### Step 5: Create a New Repository on GitHub
1. Go to [GitHub - Create a New Repository](https://github.com/new).
2. Set **Repository name** to `twenty-one-card-game` (or your preferred name).
3. Choose **Public** (or **Private**).
4. **Do NOT check** "Add a README file" or "Add .gitignore" (we already created custom ones!).
5. Click **Create repository**.

### Step 6: Link Remote and Push Code
Copy the remote commands shown on GitHub and run:
```bash
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/twenty-one-card-game.git
git push -u origin main
```
*(Replace `YOUR_USERNAME` with your actual GitHub username).*

---

## 🧪 Running Automated Tests

To run the complete Pytest suite for game logic, AI heuristics, networking, and settings persistence:
```bash
cd twenty_one_card_game
python -m pytest
```

---

## 📄 License

Distributed under the **MIT License**. See `LICENSE` for more information.
