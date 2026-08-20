"""
Reusable UI Components for 21.
Includes dark horror styled Buttons, Sliders, Trump Selection Overlay, and Modals.
"""
from typing import Callable, List, Optional, Tuple
import pygame
from audio.sound_manager import AudioManager

COLOR_BTN_IDLE = (58, 44, 38)
COLOR_BTN_HOVER = (95, 68, 55)
COLOR_BTN_CLICK = (140, 45, 45)
COLOR_BTN_DISABLED = (30, 30, 30)
COLOR_BTN_BORDER = (200, 160, 95)
COLOR_BTN_TEXT = (255, 235, 195)
COLOR_BTN_TEXT_DISABLED = (110, 110, 110)

class Button:
    def __init__(self, rect: Tuple[int, int, int, int], text: str, callback: Optional[Callable] = None, font_size: int = 22, enabled: bool = True) -> None:
        self.rect = pygame.Rect(rect)
        self.text = text
        self.callback = callback
        self.enabled = enabled
        self.is_hovered = False
        self.is_pressed = False
        self.font = pygame.font.SysFont("georgia", font_size, bold=True)
        self.audio_mgr = AudioManager()

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled:
            return False

        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.is_pressed = True
                self.audio_mgr.play("click")
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.is_pressed:
                self.is_pressed = False
                if self.rect.collidepoint(event.pos) and self.callback:
                    self.callback()
                    return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        if not self.enabled:
            bg_col = COLOR_BTN_DISABLED
            border_col = (50, 50, 50)
            text_col = COLOR_BTN_TEXT_DISABLED
        elif self.is_pressed:
            bg_col = COLOR_BTN_CLICK
            border_col = (220, 60, 60)
            text_col = (255, 255, 255)
        elif self.is_hovered:
            bg_col = COLOR_BTN_HOVER
            border_col = (220, 180, 100)
            text_col = (255, 240, 200)
        else:
            bg_col = COLOR_BTN_IDLE
            border_col = COLOR_BTN_BORDER
            text_col = COLOR_BTN_TEXT

        pygame.draw.rect(surface, bg_col, self.rect, border_radius=6)
        pygame.draw.rect(surface, border_col, self.rect, width=2, border_radius=6)

        # Glow on hover
        if self.is_hovered and self.enabled:
            glow_rect = self.rect.inflate(4, 4)
            pygame.draw.rect(surface, (200, 150, 60, 100), glow_rect, width=1, border_radius=8)

        txt_surf = self.font.render(self.text, True, text_col)
        tx = self.rect.x + (self.rect.width - txt_surf.get_width()) // 2
        ty = self.rect.y + (self.rect.height - txt_surf.get_height()) // 2
        surface.blit(txt_surf, (tx, ty))


class Slider:
    def __init__(self, rect: Tuple[int, int, int, int], min_val: float, max_val: float, initial_val: float, on_change: Optional[Callable[[float], None]] = None) -> None:
        self.rect = pygame.Rect(rect)
        self.min_val = min_val
        self.max_val = max_val
        self.val = initial_val
        self.on_change = on_change
        self.dragging = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.inflate(10, 10).collidepoint(event.pos):
                self.dragging = True
                self._update_val(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._update_val(event.pos[0])

    def _update_val(self, mouse_x: int) -> None:
        rel_x = max(0, min(self.rect.width, mouse_x - self.rect.x))
        frac = rel_x / self.rect.width
        self.val = self.min_val + frac * (self.max_val - self.min_val)
        if self.on_change:
            self.on_change(self.val)

    def draw(self, surface: pygame.Surface) -> None:
        # Track line
        track_y = self.rect.centery
        pygame.draw.line(surface, (60, 50, 45), (self.rect.x, track_y), (self.rect.right, track_y), width=6)
        
        # Filled track
        frac = (self.val - self.min_val) / (self.max_val - self.min_val)
        fill_w = int(self.rect.width * frac)
        pygame.draw.line(surface, COLOR_BTN_BORDER, (self.rect.x, track_y), (self.rect.x + fill_w, track_y), width=6)

        # Handle knob
        knob_x = self.rect.x + fill_w
        pygame.draw.circle(surface, (200, 160, 90), (knob_x, track_y), 10)
        pygame.draw.circle(surface, (255, 230, 170), (knob_x, track_y), 10, width=2)


class ModalDialog:
    def __init__(self, title: str, message: str, buttons: List[Tuple[str, Callable]], width: int = 500, height: int = 300, opaque: bool = False) -> None:
        self.title = title
        self.message = message
        self.width = width
        self.height = height
        self.opaque = opaque
        self.btn_objs: List[Button] = []

        # Center on 1280x720 window
        self.rect = pygame.Rect((1280 - width) // 2, (720 - height) // 2, width, height)

        self.font_title = pygame.font.SysFont("georgia", 26, bold=True)
        self.font_msg = pygame.font.SysFont("georgia", 18)

        # Layout buttons
        n = len(buttons)
        btn_w = 180 if n == 1 else 140
        spacing = 20
        total_w = n * btn_w + (n - 1) * spacing
        start_x = self.rect.x + (width - total_w) // 2
        btn_y = self.rect.bottom - 60

        for i, (label, cb) in enumerate(buttons):
            bx = start_x + i * (btn_w + spacing)
            self.btn_objs.append(Button((bx, btn_y, btn_w, 40), label, callback=cb))

    def handle_event(self, event: pygame.event.Event) -> bool:
        for btn in self.btn_objs:
            if btn.handle_event(event):
                return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        # Dark dim or solid privacy background overlay
        overlay = pygame.Surface((1280, 720), pygame.SRCALPHA)
        if self.opaque:
            overlay.fill((12, 10, 8, 255))
        else:
            overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        # Modal dialog box
        pygame.draw.rect(surface, (24, 20, 18), self.rect, border_radius=10)
        pygame.draw.rect(surface, COLOR_BTN_BORDER, self.rect, width=3, border_radius=10)

        # Title
        title_txt = self.font_title.render(self.title, True, (240, 200, 110))
        surface.blit(title_txt, (self.rect.x + (self.width - title_txt.get_width()) // 2, self.rect.y + 25))

        # Message
        lines = self.message.split("\n")
        curr_y = self.rect.y + 75
        for line in lines:
            msg_txt = self.font_msg.render(line, True, (220, 210, 200))
            surface.blit(msg_txt, (self.rect.x + (self.width - msg_txt.get_width()) // 2, curr_y))
            curr_y += 26

        # Draw buttons
        for btn in self.btn_objs:
            btn.draw(surface)
