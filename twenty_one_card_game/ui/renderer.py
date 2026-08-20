"""
Atmospheric renderer for the 21 Card Table.
Implements procedural dark mahogany table, vignette lighting effect, and gothic UI elements.
"""
from typing import Dict, List, Tuple
import math
import random
import pygame

COLOR_TABLE_BG = (40, 28, 22)
COLOR_SPOTLIGHT = (70, 50, 35)
COLOR_TEXT_GOLD = (245, 210, 110)
COLOR_TEXT_SHADOW = (15, 12, 10)
COLOR_HUD_BG = (34, 26, 22)
COLOR_HUD_BORDER = (160, 125, 75)

class TableRenderer:
    def __init__(self, width: int = 1280, height: int = 720) -> None:
        self.width = width
        self.height = height
        self.surface = pygame.Surface((width, height))
        self.vignette_surf = pygame.Surface((width, height), pygame.SRCALPHA)
        
        self.font_big = pygame.font.SysFont("georgia", 36, bold=True)
        self.font_hud = pygame.font.SysFont("georgia", 22, bold=True)
        self.font_small = pygame.font.SysFont("georgia", 15)

        self._generate_table_texture()
        self._generate_vignette()

    def _generate_table_texture(self) -> None:
        """Generates rich mahogany dark wood texture with warm central lighting."""
        self.surface.fill(COLOR_TABLE_BG)
        
        # Wood grain subtle lines
        for y in range(0, self.height, 4):
            val = int(32 + math.sin(y * 0.05) * 6)
            col = (val + 10, val + 2, val - 2)
            pygame.draw.line(self.surface, col, (0, y), (self.width, y))

        # Central felt play mat
        mat_rect = pygame.Rect(180, 100, self.width - 360, self.height - 200)
        pygame.draw.rect(self.surface, (30, 22, 18), mat_rect, border_radius=20)
        pygame.draw.rect(self.surface, (140, 105, 55), mat_rect, width=3, border_radius=20)

        # Subtle gold inner trim on felt
        inner_mat = mat_rect.inflate(-12, -12)
        pygame.draw.rect(self.surface, (70, 50, 32), inner_mat, width=1, border_radius=16)

    def _generate_vignette(self) -> None:
        """Generates subtle corner vignette leaving the play area completely clear and bright."""
        self.vignette_surf.fill((0, 0, 0, 0))
        center_x, center_y = self.width // 2, self.height // 2
        max_dist = math.sqrt(center_x ** 2 + center_y ** 2)

        # Draw concentric rings from radius 300 to max_dist to only darken extreme edges
        start_r = 300
        step = 15
        for r in range(start_r, int(max_dist) + step, step):
            t = (r - start_r) / max(1.0, max_dist - start_r)
            alpha = int(95 * (t ** 1.8))
            alpha = min(110, max(0, alpha))
            pygame.draw.circle(self.vignette_surf, (0, 0, 0, alpha), (center_x, center_y), r, width=20)

    def draw_background(self, target_surf: pygame.Surface) -> None:
        target_surf.blit(self.surface, (0, 0))

    def draw_vignette(self, target_surf: pygame.Surface) -> None:
        target_surf.blit(self.vignette_surf, (0, 0))

    def draw_hud(self, target_surf: pygame.Surface, target_score: int, bet_stake: int, player_points: int, opp_points: int, current_turn_msg: str, last_action_msg: str, turn_timer_val: float = 15.0) -> None:
        # Top Bar: Opponent Info
        opp_hud = pygame.Rect(40, 20, 320, 50)
        pygame.draw.rect(target_surf, COLOR_HUD_BG, opp_hud, border_radius=8)
        pygame.draw.rect(target_surf, COLOR_HUD_BORDER, opp_hud, width=2, border_radius=8)
        
        opp_txt = self.font_hud.render(f"OPPONENT", True, COLOR_TEXT_GOLD)
        target_surf.blit(opp_txt, (opp_hud.x + 15, opp_hud.y + 12))
        self.draw_candles(target_surf, opp_hud.x + 170, opp_hud.y + 16, opp_points)

        # Center Stake Banner (Target & Bet)
        center_hud = pygame.Rect(self.width // 2 - 160, 15, 320, 60)
        pygame.draw.rect(target_surf, (30, 22, 18), center_hud, border_radius=10)
        pygame.draw.rect(target_surf, (200, 150, 60), center_hud, width=2, border_radius=10)

        target_txt = self.font_hud.render(f"TARGET: {target_score}", True, (255, 215, 0))
        bet_txt = self.font_hud.render(f"BET: {bet_stake}", True, (220, 70, 70))
        target_surf.blit(target_txt, (center_hud.x + 20, center_hud.y + 16))
        target_surf.blit(bet_txt, (center_hud.x + 190, center_hud.y + 16))

        # Turn Banner & Timer Box
        turn_rect = pygame.Rect(self.width // 2 - 130, 82, 260, 34)
        pygame.draw.rect(target_surf, (28, 22, 20), turn_rect, border_radius=8)
        
        timer_sec = max(0, int(math.ceil(turn_timer_val)))
        is_low = timer_sec <= 5
        border_col = (230, 60, 60) if is_low else (160, 125, 75)
        text_col = (255, 90, 90) if is_low else COLOR_TEXT_GOLD
        
        pygame.draw.rect(target_surf, border_col, turn_rect, width=2, border_radius=8)

        turn_txt_str = f"{current_turn_msg} ({timer_sec}s)"
        t_surf = self.font_small.render(turn_txt_str, True, text_col)
        target_surf.blit(t_surf, (turn_rect.x + (260 - t_surf.get_width()) // 2, turn_rect.y + 8))

        # Timer progress bar
        frac = max(0.0, min(1.0, turn_timer_val / 15.0))
        fill_w = int((260 - 8) * frac)
        if fill_w > 0:
            bar_col = (220, 50, 50) if is_low else (200, 160, 60)
            pygame.draw.rect(target_surf, bar_col, (turn_rect.x + 4, turn_rect.bottom - 4, fill_w, 2))

        # Top Right: Player Info
        player_hud = pygame.Rect(self.width - 360, 20, 320, 50)
        pygame.draw.rect(target_surf, COLOR_HUD_BG, player_hud, border_radius=8)
        pygame.draw.rect(target_surf, COLOR_HUD_BORDER, player_hud, width=2, border_radius=8)

        plr_txt = self.font_hud.render(f"YOU", True, COLOR_TEXT_GOLD)
        target_surf.blit(plr_txt, (player_hud.x + 15, player_hud.y + 12))
        self.draw_candles(target_surf, player_hud.x + 120, player_hud.y + 16, player_points)

        # Bottom Action Bar Message
        if last_action_msg:
            msg_rect = pygame.Rect(self.width // 2 - 300, self.height - 45, 600, 32)
            pygame.draw.rect(target_surf, (15, 12, 10, 200), msg_rect, border_radius=6)
            pygame.draw.rect(target_surf, (90, 70, 40), msg_rect, width=1, border_radius=6)

            msg_txt = self.font_small.render(last_action_msg, True, (230, 220, 200))
            target_surf.blit(msg_txt, (msg_rect.x + (600 - msg_txt.get_width()) // 2, msg_rect.y + 7))

    def draw_candles(self, target_surf: pygame.Surface, x: int, y: int, points: int) -> None:
        """Draw candle flames representing remaining life points (up to 7 max)."""
        for i in range(7):
            cx = x + i * 18
            cy = y
            if i < points:
                # Active flame (gold/red)
                pygame.draw.ellipse(target_surf, (255, 160, 20), (cx, cy, 10, 16))
                pygame.draw.ellipse(target_surf, (255, 240, 100), (cx + 2, cy + 3, 6, 10))
            else:
                # Extinguished candle wick (grey dot)
                pygame.draw.ellipse(target_surf, (50, 45, 40), (cx + 3, cy + 10, 4, 4))
