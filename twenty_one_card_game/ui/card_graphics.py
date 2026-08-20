"""
Procedural & image-backed graphical card rendering for 21.
Renders cards (1-11) and Trump cards with dark gothic horror aesthetic.
"""
from typing import Dict, Optional, Tuple
import pygame
from game.cards import Card
from game.trumps import TRUMP_MAP, TRUMP_ICONS

CARD_WIDTH = 100
CARD_HEIGHT = 145

# Colors for horror card palette
COLOR_CARD_BG = (245, 236, 215)
COLOR_CARD_BORDER = (180, 140, 60) # Aged gold
COLOR_CARD_BACK = (80, 25, 25)
COLOR_CARD_BACK_INNER = (45, 15, 15)
COLOR_TEXT_GOLD = (35, 30, 25) # Dark high-contrast ink
COLOR_TEXT_RED = (210, 35, 35) # Crimson red for base cards
COLOR_TEXT_SHADOW = (10, 10, 10)
COLOR_TRUMP_BG = (35, 55, 80)
COLOR_TRUMP_BORDER = (110, 175, 235)

class CardRenderer:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(CardRenderer, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._initialized = True
        self.font_title: Optional[pygame.font.Font] = None
        self.font_val: Optional[pygame.font.Font] = None
        self.font_small: Optional[pygame.font.Font] = None
        self.card_cache: Dict[str, pygame.Surface] = {}

    def _ensure_fonts(self) -> None:
        if self.font_val is None:
            pygame.font.init()
            try:
                self.font_val = pygame.font.SysFont("georgia", 28, bold=True)
                self.font_title = pygame.font.SysFont("georgia", 18, bold=True)
                self.font_small = pygame.font.SysFont("arial", 12, bold=True)
            except Exception:
                self.font_val = pygame.font.Font(None, 28)
                self.font_title = pygame.font.Font(None, 18)
                self.font_small = pygame.font.Font(None, 12)

    def render_card(self, card: Card, scale_x: float = 1.0, is_highlighted: bool = False) -> pygame.Surface:
        self._ensure_fonts()
        cache_key = f"val_{card.value}_{card.is_hidden}_{card.is_base}_{scale_x:.2f}_{is_highlighted}"
        if cache_key in self.card_cache:
            return self.card_cache[cache_key]

        w = int(CARD_WIDTH * abs(scale_x))
        if w <= 1:
            w = 1
        h = CARD_HEIGHT

        surf = pygame.Surface((w, h), pygame.SRCALPHA)

        if card.is_hidden:
            self._render_card_back(surf, w, h, is_highlighted)
        else:
            self._render_card_face(surf, card, w, h, is_highlighted)

        self.card_cache[cache_key] = surf
        return surf

    def render_trump(self, trump_key: str, is_highlighted: bool = False) -> pygame.Surface:
        self._ensure_fonts()
        cache_key = f"trump_{trump_key}_{is_highlighted}"
        if cache_key in self.card_cache:
            return self.card_cache[cache_key]

        w, h = CARD_WIDTH, CARD_HEIGHT
        surf = pygame.Surface((w, h), pygame.SRCALPHA)

        # Draw card background
        rect = pygame.Rect(0, 0, w, h)
        border_col = (255, 220, 100) if is_highlighted else COLOR_TRUMP_BORDER
        pygame.draw.rect(surf, COLOR_TRUMP_BG, rect, border_radius=8)
        pygame.draw.rect(surf, border_col, rect, width=3, border_radius=8)

        # Ornate inner frame
        inner_rect = pygame.Rect(5, 5, w - 10, h - 10)
        pygame.draw.rect(surf, (22, 38, 56), inner_rect, border_radius=6)
        pygame.draw.rect(surf, (70, 110, 155), inner_rect, width=1, border_radius=6)

        # Icon / Symbol
        icon_str = TRUMP_ICONS.get(trump_key, "🂠")
        icon_txt = self.font_val.render(icon_str, True, (255, 215, 110))
        surf.blit(icon_txt, (w // 2 - icon_txt.get_width() // 2, 20))

        # Key text
        key_txt = self.font_title.render(trump_key, True, (255, 215, 110))
        surf.blit(key_txt, (w // 2 - key_txt.get_width() // 2, 60))

        # Name text (wrapped if needed)
        name_str = TRUMP_MAP.get(trump_key, trump_key).split(" (")[0]
        name_txt = self.font_small.render(name_str, True, (220, 235, 255))
        surf.blit(name_txt, (w // 2 - name_txt.get_width() // 2, 95))

        self.card_cache[cache_key] = surf
        return surf

    def _render_card_face(self, surf: pygame.Surface, card: Card, w: int, h: int, is_highlighted: bool) -> None:
        rect = pygame.Rect(0, 0, w, h)
        border_col = (255, 215, 0) if is_highlighted else COLOR_CARD_BORDER

        # Base background
        pygame.draw.rect(surf, COLOR_CARD_BG, rect, border_radius=8)
        pygame.draw.rect(surf, border_col, rect, width=3 if is_highlighted else 2, border_radius=8)

        # Inner frame
        inner_rect = pygame.Rect(4, 4, max(1, w - 8), h - 8)
        pygame.draw.rect(surf, (238, 228, 208), inner_rect, border_radius=6)
        pygame.draw.rect(surf, (170, 140, 80), inner_rect, width=1, border_radius=6)

        if w > 20: # Only draw text if width is scaled reasonably
            val_str = str(card.value)
            txt_col = COLOR_TEXT_RED if card.is_base else COLOR_TEXT_GOLD

            # Center large value
            txt_val = self.font_val.render(val_str, True, txt_col)
            surf.blit(txt_val, (w // 2 - txt_val.get_width() // 2, h // 2 - txt_val.get_height() // 2))

            # Corner values
            corner_txt = self.font_small.render(val_str, True, txt_col)
            surf.blit(corner_txt, (8, 8))
            surf.blit(corner_txt, (w - corner_txt.get_width() - 8, h - corner_txt.get_height() - 8))

            if card.is_base:
                base_lbl = self.font_small.render("BASE", True, (190, 40, 40))
                surf.blit(base_lbl, (w // 2 - base_lbl.get_width() // 2, h - 22))

    def _render_card_back(self, surf: pygame.Surface, w: int, h: int, is_highlighted: bool) -> None:
        rect = pygame.Rect(0, 0, w, h)
        border_col = (220, 50, 50) if is_highlighted else (100, 40, 40)

        pygame.draw.rect(surf, COLOR_CARD_BACK, rect, border_radius=8)
        pygame.draw.rect(surf, border_col, rect, width=2, border_radius=8)

        if w > 16:
            inner_rect = pygame.Rect(5, 5, max(1, w - 10), h - 10)
            pygame.draw.rect(surf, COLOR_CARD_BACK_INNER, inner_rect, border_radius=6)
            
            # Crosshatch horror pattern
            for x in range(10, w - 10, 15):
                pygame.draw.line(surf, (60, 20, 20), (x, 10), (x + 10, h - 10), width=1)
