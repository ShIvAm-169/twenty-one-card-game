"""
Online Multiplayer Lobby Scene for 21.
Allows players to Host (generate 4-letter room code) or Join an online room.
"""
from typing import Optional, List
import pygame
from ui.scenes.base_scene import BaseScene
from ui.components import Button
from ui.renderer import TableRenderer
from net.network import TwentyOneClient, TwentyOneServer, DEFAULT_PORT

class LobbyScene(BaseScene):
    def __init__(self, scene_manager) -> None:
        super().__init__(scene_manager)
        self.renderer = TableRenderer()
        self.client: Optional[TwentyOneClient] = None
        self.auto_server: Optional[TwentyOneServer] = None

        self.font_title = pygame.font.SysFont("georgia", 40, bold=True)
        self.font_head = pygame.font.SysFont("georgia", 24, bold=True)
        self.font_text = pygame.font.SysFont("georgia", 18)

        self.status_msg: str = "Select HOST or enter Room Code to JOIN."
        self.room_code_input: str = ""
        self.input_active: bool = False
        self.is_hosting: bool = False

        self.btn_host: Optional[Button] = None
        self.btn_join: Optional[Button] = None
        self.btn_back: Optional[Button] = None

        self._init_buttons()

    def _init_buttons(self) -> None:
        cx = 1280 // 2
        self.btn_host = Button((cx - 210, 260, 180, 48), "HOST GAME", callback=self._on_host, font_size=18)
        self.btn_join = Button((cx + 30, 260, 180, 48), "JOIN GAME", callback=self._on_join, font_size=18)
        self.btn_back = Button((cx - 100, 520, 200, 48), "BACK", callback=self._on_back, font_size=20)

    def _ensure_client_connected(self) -> bool:
        if self.client and self.client.connected:
            return True

        # First try connecting to existing server on 127.0.0.1:8888
        self.client = TwentyOneClient()
        if self.client.connect(host="127.0.0.1", port=DEFAULT_PORT):
            return True

        # If no server running, launch local auto-server in background
        if not self.auto_server:
            try:
                self.auto_server = TwentyOneServer(host="127.0.0.1", port=DEFAULT_PORT)
                self.auto_server.start()
            except Exception:
                pass

        # Try connecting again
        if self.client.connect(host="127.0.0.1", port=DEFAULT_PORT):
            return True

        self.status_msg = "Could not connect to multiplayer server."
        return False

    def _on_host(self) -> None:
        if not self._ensure_client_connected():
            return

        self.is_hosting = True
        self.status_msg = "Creating room..."
        self.client.create_room()

    def _on_join(self) -> None:
        if not self.room_code_input.strip():
            self.status_msg = "Please type a 4-letter Room Code first!"
            return

        if not self._ensure_client_connected():
            return

        code = self.room_code_input.strip().upper()
        self.status_msg = f"Joining room {code}..."
        self.client.join_room(code)

    def _on_back(self) -> None:
        if self.client:
            self.client.disconnect()
        self.scene_manager.change_scene("MAIN_MENU")

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.btn_host:
            self.btn_host.handle_event(event)
        if self.btn_join:
            self.btn_join.handle_event(event)
        if self.btn_back:
            self.btn_back.handle_event(event)

        # Text input box collision & typing
        input_rect = pygame.Rect(1280 // 2 - 120, 360, 240, 46)
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.input_active = input_rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.input_active:
            if event.key == pygame.K_BACKSPACE:
                self.room_code_input = self.room_code_input[:-1]
            elif event.key == pygame.K_RETURN:
                self._on_join()
            else:
                if len(self.room_code_input) < 4 and event.unicode.isalnum():
                    self.room_code_input += event.unicode.upper()

    def update(self, dt: float) -> None:
        if self.client:
            msgs = self.client.poll_messages()
            for msg in msgs:
                m_type = msg.get("type")
                if m_type == "ROOM_CREATED":
                    code = msg.get("code")
                    self.status_msg = f"ROOM CREATED: [{code}]\nWaiting for Player 2 to join..."
                elif m_type == "ROOM_JOINED":
                    code = msg.get("code")
                    self.status_msg = f"JOINED ROOM: [{code}]!\nStarting game..."
                    self.scene_manager.change_scene("GAMEPLAY", mode="ONLINE_MULTIPLAYER", net_client=self.client)
                elif m_type == "OPPONENT_JOINED":
                    self.status_msg = "PLAYER 2 JOINED!\nStarting game..."
                    self.scene_manager.change_scene("GAMEPLAY", mode="ONLINE_MULTIPLAYER", net_client=self.client)
                elif m_type == "ERROR":
                    self.status_msg = f"Error: {msg.get('msg')}"

    def render(self, screen: pygame.Surface) -> None:
        self.renderer.draw_background(screen)
        self.renderer.draw_vignette(screen)

        # Title
        t_txt = self.font_title.render("ONLINE MULTIPLAYER", True, (235, 195, 90))
        screen.blit(t_txt, ((1280 - t_txt.get_width()) // 2, 80))

        # Status text
        lines = self.status_msg.split("\n")
        sy = 160
        for line in lines:
            s_txt = self.font_head.render(line, True, (240, 220, 180))
            screen.blit(s_txt, ((1280 - s_txt.get_width()) // 2, sy))
            sy += 32

        # Draw Host & Join buttons
        if self.btn_host:
            self.btn_host.draw(screen)
        if self.btn_join:
            self.btn_join.draw(screen)
        if self.btn_back:
            self.btn_back.draw(screen)

        # Join Room Code text input box
        input_rect = pygame.Rect(1280 // 2 - 120, 360, 240, 46)
        box_col = (230, 180, 80) if self.input_active else (100, 80, 50)
        pygame.draw.rect(screen, (24, 20, 18), input_rect, border_radius=8)
        pygame.draw.rect(screen, box_col, input_rect, width=2, border_radius=8)

        code_display = self.room_code_input if self.room_code_input else "ENTER CODE"
        code_col = (255, 235, 170) if self.room_code_input else (120, 110, 100)
        c_txt = self.font_head.render(code_display, True, code_col)
        screen.blit(c_txt, (input_rect.x + (input_rect.width - c_txt.get_width()) // 2, input_rect.y + 10))
