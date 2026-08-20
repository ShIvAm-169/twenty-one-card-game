"""
Gameplay Scene connecting TwentyOneGame engine with Pygame UI.
Implements non-blocking animations, AI turns, action buttons, and modal dialogs.
"""
from typing import Dict, List, Optional, Tuple, Any
import random
import pygame
from ui.scenes.base_scene import BaseScene
from ui.renderer import TableRenderer
from ui.card_graphics import CardRenderer, CARD_WIDTH, CARD_HEIGHT
from ui.components import Button, ModalDialog
from ui.animation import AnimationManager, CardSlideAnimation, CardFlipAnimation, ScreenShake
from game.engine import TwentyOneGame, PlayerState
from game.cards import Card
from game.trumps import get_trump_info
from game.ai import OpponentAI
from audio.sound_manager import AudioManager

class GameplayScene(BaseScene):
    def __init__(self, scene_manager, mode: str = "VS_AI", ai_difficulty: str = "NORMAL", net_client: Optional[Any] = None) -> None:
        super().__init__(scene_manager)
        self.mode = mode
        self.net_client = net_client
        self.my_role: str = "A" # "A" for host, "B" for client joiner

        if mode == "LOCAL_2P":
            p_a, p_b = "PLAYER 1", "PLAYER 2"
        elif mode == "ONLINE_MULTIPLAYER" and self.net_client:
            if self.net_client.role == "CLIENT":
                self.my_role = "B"
                p_a, p_b = "HOST (P1)", "YOU (P2)"
            else:
                self.my_role = "A"
                p_a, p_b = "YOU (P1)", "JOINER (P2)"
            if self.net_client.seed:
                random.seed(self.net_client.seed)
        else:
            p_a, p_b = "YOU", "DEALER"

        self.game = TwentyOneGame(player_a_name=p_a, player_b_name=p_b)
        self.ai = OpponentAI(difficulty=ai_difficulty)
        self.renderer = TableRenderer()
        self.card_renderer = CardRenderer()
        self.anim_mgr = AnimationManager()
        self.audio_mgr = AudioManager()

        self.screen_shake_offset = (0.0, 0.0)
        self.active_modal: Optional[ModalDialog] = None
        self.selected_trump: Optional[str] = None

        # Turn Timer & AFK Tracking
        self.turn_timer: float = 15.0
        self.last_turn_player: str = "A"
        self.consecutive_afk_turns: Dict[str, int] = {"A": 0, "B": 0}

        # AI thinking timer
        self.ai_think_timer: float = 0.0
        self.ai_thinking: bool = False

        # Fonts
        self.font_score = pygame.font.SysFont("georgia", 24, bold=True)
        self.font_label = pygame.font.SysFont("georgia", 16)
        self.font_small = pygame.font.SysFont("georgia", 13)

        # Buttons
        self.btn_draw: Optional[Button] = None
        self.btn_stand: Optional[Button] = None
        self.btn_pause: Optional[Button] = None
        self.btn_trump_info: Optional[Button] = None
        self.trump_buttons: List[Tuple[str, Button]] = []

        self._init_buttons()
        self.game.start_new_game()

    def _init_buttons(self) -> None:
        # Draw & Stand Buttons at bottom right, Pause button top right below life points box
        self.btn_draw = Button((900, 580, 140, 48), "DRAW", callback=self._on_draw, font_size=20)
        self.btn_stand = Button((1060, 580, 140, 48), "STAND", callback=self._on_stand, font_size=20)
        self.btn_pause = Button((1170, 78, 90, 34), "PAUSE", callback=self._on_pause, font_size=14)
        self.btn_trump_info = Button((80, 580, 115, 34), "[?] DETAILS", callback=self._on_show_trump_info, font_size=13)

    def _update_trump_buttons(self) -> None:
        self.trump_buttons.clear()
        player = self.game.player_a if self.mode == "ONLINE_MULTIPLAYER" and self.my_role == "A" else (self.game.player_b if self.mode == "ONLINE_MULTIPLAYER" else self.game.get_current_player())
        start_x = 220
        y = 610
        btn_w, btn_h = 75, 45
        spacing = 10

        for i, t_key in enumerate(player.trumps):
            bx = start_x + i * (btn_w + spacing)
            btn = Button((bx, y, btn_w, btn_h), t_key, callback=lambda k=t_key: self._on_use_trump(k), font_size=16)
            self.trump_buttons.append((t_key, btn))

    def on_enter(self) -> None:
        self.game.start_new_game()
        self.turn_timer = 15.0
        self.last_turn_player = "A"
        self._update_trump_buttons()

    def _on_draw(self, is_auto: bool = False) -> None:
        if not self.game.round_active or self.anim_mgr.animations:
            return
        if self.mode == "VS_AI" and self.game.current_turn != "A":
            return
        if self.mode == "ONLINE_MULTIPLAYER" and self.game.current_turn != self.my_role:
            return
        
        curr_key = self.game.current_turn
        if not is_auto:
            self.consecutive_afk_turns[curr_key] = 0
        self.audio_mgr.play("draw")
        self.game.draw_card(curr_key)
        if self.mode == "ONLINE_MULTIPLAYER" and self.net_client:
            self.net_client.send_action("DRAW")
        self._update_trump_buttons()
        self._check_round_status(prev_turn=curr_key)

    def _on_stand(self, is_auto: bool = False) -> None:
        if not self.game.round_active or self.anim_mgr.animations:
            return
        if self.mode == "VS_AI" and self.game.current_turn != "A":
            return
        if self.mode == "ONLINE_MULTIPLAYER" and self.game.current_turn != self.my_role:
            return
        
        curr_key = self.game.current_turn
        if not is_auto:
            self.consecutive_afk_turns[curr_key] = 0
        self.audio_mgr.play("click")
        self.game.pass_turn(curr_key)
        if self.mode == "ONLINE_MULTIPLAYER" and self.net_client:
            self.net_client.send_action("STAND")
        self._check_round_status(prev_turn=curr_key)

    def _on_use_trump(self, trump_key: str) -> None:
        if not self.game.round_active or self.anim_mgr.animations:
            return
        if self.mode == "VS_AI" and self.game.current_turn != "A":
            return
        if self.mode == "ONLINE_MULTIPLAYER" and self.game.current_turn != self.my_role:
            return

        curr_key = self.game.current_turn
        self.consecutive_afk_turns[curr_key] = 0
        self.audio_mgr.play("trump")
        success = self.game.use_trump(trump_key, curr_key)
        if success:
            if self.mode == "ONLINE_MULTIPLAYER" and self.net_client:
                self.net_client.send_action("TRUMP", {"key": trump_key})
            self._update_trump_buttons()
            self._check_round_status(prev_turn=curr_key)

    def _on_pause(self) -> None:
        self.active_modal = ModalDialog(
            title="PAUSED",
            message="Game is paused.",
            buttons=[
                ("RESUME", lambda: self._close_modal()),
                ("RESTART", lambda: self._restart_game()),
                ("MAIN MENU", lambda: self.scene_manager.change_scene("MAIN_MENU"))
            ]
        )

    def _on_show_trump_info(self) -> None:
        player = self.game.get_current_player()
        if not player.trumps:
            msg = f"{player.name.upper()} has no Trump cards remaining."
        else:
            lines = []
            for t_key in player.trumps:
                info = get_trump_info(t_key)
                lines.append(f"[{info.key}] {info.icon} {info.name}\n   -> {info.description}")
            msg = "\n\n".join(lines)

        self.active_modal = ModalDialog(
            title=f"{player.name.upper()}'S TRUMP CARDS",
            message=msg,
            buttons=[("CLOSE", lambda: self._close_modal())],
            width=680,
            height=460
        )

    def _close_modal(self) -> None:
        self.active_modal = None

    def _show_pass_controls_modal(self) -> None:
        next_player = self.game.get_current_player()
        self.active_modal = ModalDialog(
            title="PASS THE CONTROLS",
            message=f"Pass controls / device to {next_player.name.upper()}.\n\nClick READY when {next_player.name.upper()} is seated!",
            buttons=[("READY - START TURN", lambda: self._on_ready_next_turn())],
            width=650,
            height=340,
            opaque=True
        )

    def _on_ready_next_turn(self) -> None:
        self.active_modal = None
        self._update_trump_buttons()

    def _restart_game(self) -> None:
        self.active_modal = None
        self.game.start_new_game()
        self.turn_timer = 15.0
        self.last_turn_player = "A"
        self._update_trump_buttons()

    def _check_round_status(self, prev_turn: Optional[str] = None) -> None:
        if not self.game.round_active:
            # Play win/lose sound and shake screen on bust
            if self.game.round_winner == "A":
                self.audio_mgr.play("win")
            elif self.game.round_winner == "B":
                self.audio_mgr.play("lose")
                self.anim_mgr.add(ScreenShake(intensity=12.0, duration=0.4))
            else:
                self.audio_mgr.play("click")

            if self.game.game_over:
                self.scene_manager.change_scene("GAME_OVER", winner=self.game.winner)
            else:
                self.active_modal = ModalDialog(
                    title="ROUND OVER",
                    message=f"{self.game.last_action_msg}\n\nPoints => {self.game.player_a.name}: {self.game.player_a.points} | {self.game.player_b.name}: {self.game.player_b.points}",
                    buttons=[("NEXT ROUND", lambda: self._start_next_round())]
                )
        else:
            if self.mode == "VS_AI":
                if self.game.current_turn == "B":
                    self.ai_thinking = True
                    self.ai_think_timer = 0.7
            elif self.mode == "LOCAL_2P":
                if prev_turn and self.game.current_turn != prev_turn:
                    self._show_pass_controls_modal()

    def _start_next_round(self) -> None:
        self.active_modal = None
        self.game.start_new_round()
        self.turn_timer = 15.0
        self.last_turn_player = "A"
        self._update_trump_buttons()
        if self.mode == "LOCAL_2P" and self.game.current_turn == "B":
            self._show_pass_controls_modal()

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.active_modal:
            self.active_modal.handle_event(event)
            return

        if self.btn_pause and self.btn_pause.handle_event(event):
            return

        if self.btn_trump_info and self.btn_trump_info.handle_event(event):
            return

        # Keyboard shortcuts: D = Draw, S = Stand, Space = Pass
        is_my_turn = self.game.round_active and (
            self.mode == "LOCAL_2P" or 
            (self.mode == "VS_AI" and self.game.current_turn == "A") or
            (self.mode == "ONLINE_MULTIPLAYER" and self.game.current_turn == self.my_role)
        )
        if event.type == pygame.KEYDOWN and is_my_turn:
            if event.key == pygame.K_d:
                self._on_draw()
            elif event.key == pygame.K_s or event.key == pygame.K_SPACE:
                self._on_stand()

        if is_my_turn and not self.anim_mgr.animations:
            if self.btn_draw:
                self.btn_draw.handle_event(event)
            if self.btn_stand:
                self.btn_stand.handle_event(event)
            for key, btn in self.trump_buttons:
                btn.handle_event(event)

    def update(self, dt: float) -> None:
        self.anim_mgr.update(dt)

        # Poll online network messages
        if self.mode == "ONLINE_MULTIPLAYER" and self.net_client:
            msgs = self.net_client.poll_messages()
            for msg in msgs:
                m_type = msg.get("type")
                if m_type == "ACTION":
                    action = msg.get("action")
                    data = msg.get("data", {})
                    sender_role = "A" if msg.get("sender") == "HOST" else "B"
                    if action == "DRAW":
                        self.audio_mgr.play("draw")
                        self.game.draw_card(sender_role)
                    elif action == "STAND":
                        self.audio_mgr.play("click")
                        self.game.pass_turn(sender_role)
                    elif action == "TRUMP" and data.get("key"):
                        self.audio_mgr.play("trump")
                        self.game.use_trump(data.get("key"), sender_role)

                    self._update_trump_buttons()
                    self._check_round_status(prev_turn=sender_role)
                elif m_type in ("ROOM_EMPTY", "OPPONENT_DISCONNECTED"):
                    self.active_modal = ModalDialog(
                        title="ROOM EMPTY",
                        message="Opponent left the match.\n\nRoom is now empty!",
                        buttons=[("RETURN TO LOBBY", lambda: self.scene_manager.change_scene("LOBBY"))],
                        width=600,
                        height=320
                    )

        # Turn Timer countdown & turn switch detection
        if self.game.round_active and not self.active_modal and not self.anim_mgr.animations:
            if self.game.current_turn != self.last_turn_player:
                self.last_turn_player = self.game.current_turn
                self.turn_timer = 15.0

            self.turn_timer -= dt
            if self.turn_timer <= 0:
                self.turn_timer = 0
                curr = self.game.current_turn
                self.consecutive_afk_turns[curr] += 1

                if self.consecutive_afk_turns[curr] >= 3:
                    p_name = self.game.player_a.name if curr == "A" else self.game.player_b.name
                    self.active_modal = ModalDialog(
                        title="ROOM EMPTY",
                        message=f"{p_name.upper()} did not respond for 3 consecutive turns.\n\nRoom is now empty!",
                        buttons=[("RETURN TO LOBBY", lambda: self.scene_manager.change_scene("LOBBY"))],
                        width=650,
                        height=340
                    )
                else:
                    if self.mode == "VS_AI" and self.game.current_turn == "A":
                        self._on_stand(is_auto=True)
                    elif self.mode == "LOCAL_2P":
                        self._on_stand(is_auto=True)
                    elif self.mode == "ONLINE_MULTIPLAYER" and self.game.current_turn == self.my_role:
                        self._on_stand(is_auto=True)
                    elif self.mode == "VS_AI" and self.game.current_turn == "B":
                        self.game.pass_turn("B")
                        self._check_round_status(prev_turn="B")

        # AI Turn Execution
        if self.mode == "VS_AI" and self.ai_thinking and not self.active_modal and not self.anim_mgr.animations:
            self.ai_think_timer -= dt
            if self.ai_think_timer <= 0:
                self.ai_thinking = False
                action, trump_key = self.ai.make_decision(self.game, "B")
                if action == "DRAW":
                    self.audio_mgr.play("draw")
                    self.game.draw_card("B")
                elif action == "PASS":
                    self.audio_mgr.play("click")
                    self.game.pass_turn("B")
                elif action == "TRUMP" and trump_key:
                    self.audio_mgr.play("trump")
                    success = self.game.use_trump(trump_key, "B")
                    if not success:
                        # Fallback if trump failed to avoid infinite loop
                        if not self.game.player_b.passed:
                            self.game.draw_card("B")
                        else:
                            self.game.pass_turn("B")

                self._check_round_status(prev_turn="B")

    def render(self, screen: pygame.Surface) -> None:
        # Screen shake offset
        offset_x, offset_y = (0.0, 0.0)
        for anim in self.anim_mgr.animations:
            if isinstance(anim, ScreenShake):
                offset_x, offset_y = anim.get_offset()

        shake_surf = pygame.Surface((1280, 720))
        self.renderer.draw_background(shake_surf)

        # Draw Deck Stack on Left
        deck_x, deck_y = 60, 280
        deck_card_back = Card(value=0, is_hidden=True)
        for i in range(min(5, len(self.game.deck.cards))):
            d_surf = self.card_renderer.render_card(deck_card_back, scale_x=1.0) # card back
            shake_surf.blit(d_surf, (deck_x + i * 2, deck_y - i * 2))

        lbl_deck = self.font_label.render(f"DECK ({len(self.game.deck.cards)})", True, (160, 140, 110))
        shake_surf.blit(lbl_deck, (deck_x, deck_y + CARD_HEIGHT + 10))

        # Active player (bottom) and Opponent player (top)
        active_player = self.game.get_current_player()
        opp_player = self.game.get_opponent_player()

        # Render Opponent Hand (Top)
        opp_cards = opp_player.cards
        opp_start_x = (1280 - (len(opp_cards) * (CARD_WIDTH + 15))) // 2
        opp_y = 100
        for i, card in enumerate(opp_cards):
            # Mask base card and hidden cards if round is still active
            if self.game.round_active and (card.is_base or card.is_hidden):
                hidden_card = Card(value=0, is_hidden=True, is_base=card.is_base)
                c_surf = self.card_renderer.render_card(hidden_card)
            else:
                c_surf = self.card_renderer.render_card(card)
            shake_surf.blit(c_surf, (opp_start_x + i * (CARD_WIDTH + 15), opp_y))

        # Opponent Name & Score (Top)
        opp_sum_str = f"SCORE: {opp_player.sum}" if not self.game.round_active else f"CARDS: {len(opp_cards)}"
        opp_score_txt = self.font_score.render(f"{opp_player.name.upper()} | {opp_sum_str}", True, (220, 200, 170))
        shake_surf.blit(opp_score_txt, (opp_start_x + len(opp_cards) * (CARD_WIDTH + 15) + 20, opp_y + 50))

        if opp_player.passed:
            passed_txt = self.font_label.render("[PASSED]", True, (220, 80, 80))
            shake_surf.blit(passed_txt, (opp_start_x - 90, opp_y + 50))

        # Render Player Hand (Bottom)
        plr_cards = active_player.cards
        plr_start_x = (1280 - (len(plr_cards) * (CARD_WIDTH + 15))) // 2
        plr_y = 420
        for i, card in enumerate(plr_cards):
            c_surf = self.card_renderer.render_card(card)
            shake_surf.blit(c_surf, (plr_start_x + i * (CARD_WIDTH + 15), plr_y))

        # Active Player Score (Bottom)
        plr_score_txt = self.font_score.render(f"SCORE: {active_player.sum}", True, (255, 215, 0))
        shake_surf.blit(plr_score_txt, (plr_start_x + len(plr_cards) * (CARD_WIDTH + 15) + 20, plr_y + 50))

        if active_player.passed:
            passed_txt = self.font_label.render("[PASSED]", True, (220, 80, 80))
            shake_surf.blit(passed_txt, (plr_start_x - 90, plr_y + 50))

        # Render Trumps Tray Label
        t_lbl = self.font_label.render(f"{active_player.name.upper()}'S TRUMPS:", True, (200, 170, 110))
        shake_surf.blit(t_lbl, (80, 622))

        # Draw HUD & Vignette FIRST
        self.renderer.draw_hud(
            shake_surf,
            target_score=self.game.target,
            bet_stake=self.game.bet,
            player_points=self.game.player_a.points,
            opp_points=self.game.player_b.points,
            current_turn_msg=f"{active_player.name.upper()}'S TURN",
            last_action_msg=self.game.last_action_msg,
            turn_timer_val=self.turn_timer
        )
        self.renderer.draw_vignette(shake_surf)

        # Draw Buttons ON TOP of HUD & Vignette so pause and action buttons are never hidden
        is_my_turn = self.game.round_active and (self.mode == "LOCAL_2P" or self.game.current_turn == "A") and not self.anim_mgr.animations
        if self.btn_draw:
            self.btn_draw.enabled = is_my_turn
            self.btn_draw.draw(shake_surf)
        if self.btn_stand:
            self.btn_stand.enabled = is_my_turn
            self.btn_stand.draw(shake_surf)
        if self.btn_pause:
            self.btn_pause.draw(shake_surf)
        if self.btn_trump_info:
            self.btn_trump_info.draw(shake_surf)
        for _, btn in self.trump_buttons:
            btn.enabled = is_my_turn
            btn.draw(shake_surf)

        # Check for hovered trump button to render live detail tooltip
        hovered_info = None
        for key, btn in self.trump_buttons:
            if btn.is_hovered:
                hovered_info = get_trump_info(key)
                break

        if hovered_info:
            tip_rect = pygame.Rect(220, 545, 480, 55)
            pygame.draw.rect(shake_surf, (28, 22, 20), tip_rect, border_radius=8)
            pygame.draw.rect(shake_surf, (220, 175, 90), tip_rect, width=2, border_radius=8)

            t_head = self.font_label.render(f"[{hovered_info.key}] {hovered_info.icon} {hovered_info.name}", True, (255, 215, 100))
            t_desc = self.font_small.render(hovered_info.description, True, (230, 220, 200))
            shake_surf.blit(t_head, (tip_rect.x + 12, tip_rect.y + 6))
            shake_surf.blit(t_desc, (tip_rect.x + 12, tip_rect.y + 30))

        # Blit with shake offset
        screen.blit(shake_surf, (int(offset_x), int(offset_y)))

        # Active Modal Overlay
        if self.active_modal:
            self.active_modal.draw(screen)
