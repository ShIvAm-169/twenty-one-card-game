"""
Game Over Scene displaying victory or defeat screen.
"""
from typing import Optional
import pygame
from ui.scenes.base_scene import BaseScene
from ui.components import Button
from ui.renderer import TableRenderer

class GameOverScene(BaseScene):
    def __init__(self, scene_manager, winner: Optional[str] = None) -> None:
        super().__init__(scene_manager)
        self.winner = winner or "UNKNOWN"
        self.renderer = TableRenderer()
        self.font_title = pygame.font.SysFont("georgia", 50, bold=True)
        self.font_sub = pygame.font.SysFont("georgia", 24)

        center_x = 1280 // 2 - 110
        self.btn_again = Button((center_x, 420, 220, 48), "PLAY AGAIN", callback=self._on_again, font_size=20)
        self.btn_menu = Button((center_x, 490, 220, 48), "MAIN MENU", callback=self._on_menu, font_size=20)

    def _on_again(self) -> None:
        self.scene_manager.change_scene("GAMEPLAY")

    def _on_menu(self) -> None:
        self.scene_manager.change_scene("MAIN_MENU")

    def handle_event(self, event: pygame.event.Event) -> None:
        self.btn_again.handle_event(event)
        self.btn_menu.handle_event(event)

    def render(self, screen: pygame.Surface) -> None:
        self.renderer.draw_background(screen)
        self.renderer.draw_vignette(screen)

        is_win = self.winner.upper() == "YOU" or "PLAYER A" in self.winner.upper()

        if is_win:
            t_col = (235, 215, 90)
            t_str = "VICTORY AT THE TABLE"
            s_str = "You survived the dark game and claimed all point stakes."
        else:
            t_col = (220, 50, 50)
            t_str = "DEFEAT — ALL CANDLES EXTINGUISHED"
            s_str = "The dealer took all your life points."

        title_txt = self.font_title.render(t_str, True, t_col)
        screen.blit(title_txt, ((1280 - title_txt.get_width()) // 2, 200))

        sub_txt = self.font_sub.render(s_str, True, (210, 190, 170))
        screen.blit(sub_txt, ((1280 - sub_txt.get_width()) // 2, 280))

        self.btn_again.draw(screen)
        self.btn_menu.draw(screen)
