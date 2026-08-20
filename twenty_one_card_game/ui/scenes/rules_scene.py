"""
Rules and Trumps Scene.
Displays game mechanics, goal, scoring, and all 11 Trump card abilities.
"""
from typing import List, Tuple
import pygame
from ui.scenes.base_scene import BaseScene
from ui.components import Button
from ui.renderer import TableRenderer
from game.trumps import TRUMP_DESCRIPTIONS, TRUMP_ICONS

class RulesScene(BaseScene):
    def __init__(self, scene_manager) -> None:
        super().__init__(scene_manager)
        self.renderer = TableRenderer()
        self.font_title = pygame.font.SysFont("georgia", 36, bold=True)
        self.font_head = pygame.font.SysFont("georgia", 20, bold=True)
        self.font_text = pygame.font.SysFont("georgia", 15)

        self.back_btn = Button((1280 // 2 - 100, 640, 200, 48), "BACK", callback=self._on_back, font_size=20)

    def _on_back(self) -> None:
        self.scene_manager.change_scene("MAIN_MENU")

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.back_btn:
            self.back_btn.handle_event(event)

    def render(self, screen: pygame.Surface) -> None:
        self.renderer.draw_background(screen)
        self.renderer.draw_vignette(screen)

        # Title
        t_txt = self.font_title.render("HOW TO PLAY & TRUMP CARDS", True, (235, 195, 90))
        screen.blit(t_txt, ((1280 - t_txt.get_width()) // 2, 40))

        # Rules Left Box
        left_rect = pygame.Rect(80, 110, 520, 500)
        pygame.draw.rect(screen, (24, 20, 18), left_rect, border_radius=8)
        pygame.draw.rect(screen, (100, 80, 50), left_rect, width=2, border_radius=8)

        r_head = self.font_head.render("GAME RULES", True, (240, 200, 100))
        screen.blit(r_head, (left_rect.x + 20, left_rect.y + 15))

        rules_lines = [
            "• Each player starts with 7 Life Points (candles).",
            "• Cards range in value from 1 to 11.",
            "• Standard target score is 21 (can be altered).",
            "• Initial turn: Each player draws 1 random card.",
            "• Take turns choosing to DRAW, STAND, or play TRUMPS.",
            "• Winner gains points equal to the current BET stake.",
            "• Loser loses points equal to the current BET stake.",
            "• Bust (> target) loses immediately unless opp. busts worse.",
            "• Game ends when a player's points hit 0."
        ]

        curr_y = left_rect.y + 55
        for line in rules_lines:
            txt = self.font_text.render(line, True, (220, 210, 190))
            screen.blit(txt, (left_rect.x + 20, curr_y))
            curr_y += 35

        # Trumps Right Box
        right_rect = pygame.Rect(640, 110, 560, 500)
        pygame.draw.rect(screen, (24, 20, 18), right_rect, border_radius=8)
        pygame.draw.rect(screen, (100, 80, 50), right_rect, width=2, border_radius=8)

        t_head = self.font_head.render("TRUMP CARDS (SPECIAL ABILITIES)", True, (240, 200, 100))
        screen.blit(t_head, (right_rect.x + 20, right_rect.y + 15))

        curr_y = right_rect.y + 50
        for desc in TRUMP_DESCRIPTIONS:
            key = desc.split("-->")[-1].strip()
            text_part = desc.split("-->")[0].strip()
            icon = TRUMP_ICONS.get(key, "🂠")
            
            line_str = f"[{key}] {icon}  {text_part}"
            txt = self.font_text.render(line_str, True, (230, 220, 190))
            screen.blit(txt, (right_rect.x + 20, curr_y))
            curr_y += 38

        if self.back_btn:
            self.back_btn.draw(screen)
