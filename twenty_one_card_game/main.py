"""
21 - Psychological Horror Card Game
Main entry point. Launches the graphical Pygame interface by default.
Supports legacy CLI terminal mode with `python main.py --cli`.
"""
import sys
import random as rand
from game.engine import TwentyOneGame
from game.trumps import TRUMP_DESCRIPTIONS, TRUMP_KEYS, TRUMP_MAP, get_trump_info
from game.cards import C_INIT

def clear_screen():
    print("\n" * 100)

def get_valid_input(prompt, valid_options=None, cast_type=None):
    while True:
        try:
            val = input(prompt)
            if cast_type:
                val = cast_type(val)
            if valid_options and val not in valid_options:
                print("Invalid choice, try again.")
                continue
            return val
        except ValueError:
            print("Invalid input, try again.")

def run_legacy_cli():
    print("       !! WELCOME PLAYERS IN TWENTY ONE (CLI MODE) !!  \n")
    game = TwentyOneGame(player_a_name="Player A", player_b_name="Player B")
    game.start_new_game()
    
    while not game.game_over:
        print(f"\n--- New Round --- Points => Player A: {game.player_a.points}, Player B: {game.player_b.points}")
        print(f"Target: {game.target}, Bet: {game.bet}")
        print(f"Player A cards: {[c.value for c in game.player_a.cards]} (Sum: {game.player_a.sum})")
        print(f"Player B cards: {[c.value if not (c.is_base or c.is_hidden) else '?' for c in game.player_b.cards]}")
        
        while game.round_active:
            curr_name = game.get_current_player().name
            curr_key = game.current_turn
            player = game.get_current_player()
            
            if player.passed:
                game.pass_turn()
                continue
                
            print(f"\n=== {curr_name} Turn ===")
            if curr_key == "A":
                print(f"Cards: {[c.value for c in player.cards]} | Sum: {player.sum} | Bet: {game.bet} | Target: {game.target}")
            else:
                print(f"Cards: {[c.value if not (c.is_base or c.is_hidden) else '?' for c in player.cards]} | Bet: {game.bet} | Target: {game.target}")
            print("Options:\n1: Draw\n2: Pass\n3: Use Trump\n4: View Trump Details")
            
            ch = get_valid_input("Enter choice: ", [1, 2, 3, 4], int)
            if ch == 1:
                card = game.draw_card(curr_key)
                if card:
                    print(f"You drew: {card.value}")
            elif ch == 2:
                game.pass_turn(curr_key)
            elif ch == 3:
                if not player.trumps:
                    print("No trumps available!")
                else:
                    print("Your Trumps:")
                    for t_key in player.trumps:
                        info = get_trump_info(t_key)
                        print(f" - [{t_key}] {info.icon} {info.name}")
                    t = input("Enter trump card key (or '?' for details): ").upper()
                    if t == "?":
                        print("\n=== TRUMP DETAILS ===")
                        for t_key in player.trumps:
                            info = get_trump_info(t_key)
                            print(f" [{info.key}] {info.icon} {info.name}: {info.description}")
                    elif t in player.trumps:
                        success = game.use_trump(t, curr_key)
                        if not success:
                            print("Trump action failed or invalid.")
                    else:
                        print("Invalid trump card key.")
            elif ch == 4:
                if not player.trumps:
                    print("\n--- You have no trumps remaining ---")
                else:
                    print(f"\n=== YOUR TRUMPS (FULL DETAILS) ===")
                    for t_key in player.trumps:
                        info = get_trump_info(t_key)
                        print(f" [{info.key}] {info.icon}  {info.name}")
                        print(f"      Effect: {info.description}")

        print(f"\n--- Round Over --- {game.last_action_msg}")
        if not game.game_over:
            game.start_new_round()

    print(f"\n GAME OVER! Winner: {game.winner}")

def main():
    if "--server" in sys.argv:
        from net.network import TwentyOneServer, DEFAULT_PORT
        port = DEFAULT_PORT
        server = TwentyOneServer(host="0.0.0.0", port=port)
        server.start()
        print("[SERVER] Dedicated server running. Press Ctrl+C to stop.")
        try:
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            server.stop()
            print("\n[SERVER] Server stopped.")
        return

    if "--cli" in sys.argv:
        run_legacy_cli()
    else:
        try:
            from ui.scene_manager import SceneManager
            app = SceneManager(width=1280, height=720)
            app.run()
        except ImportError as e:
            print(f"Pygame dependencies not found ({e}). Falling back to CLI mode...")
            run_legacy_cli()

if __name__ == "__main__":
    main()
