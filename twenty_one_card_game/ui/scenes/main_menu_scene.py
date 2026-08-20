"""
Main Menu Scene.
Atmospheric dark horror title screen with mode selection.
"""
import random
from typing import List, Tuple
import pygame
from ui.scenes.base_scene import BaseScene
from ui.components import Button
from ui.renderer import TableRenderer

class MainMenuScene(BaseScene):
    def __init__(self, scene_manager) -> None:
        super().__init__(scene_manager)
        self.renderer = TableRenderer()
        self.font_title = pygame.font.SysFont("georgia", 54, bold=True)
        self.font_sub = pygame.font.SysFont("georgia", 20, italic=True)
        
        self.buttons: List[Button] = []
        self._init_buttons()

        # Ambient dust particles
        self.particles: List[List[float]] = [[random.randint(0, 1280), random.randint(0, 720), random.random() * 0.8 + 0.2] for _ in range(40)]

    def _init_buttons(self) -> None:
        center_x = 1280 // 2 - 120
        start_y = 260
        btn_w, btn_h = 240, 44
        spacing = 54

        opts = [
            ("PLAY VS AI", lambda: self.scene_manager.change_scene("GAMEPLAY", mode="VS_AI")),
            ("LOCAL 2-PLAYER", lambda: self.scene_manager.change_scene("GAMEPLAY", mode="LOCAL_2P")),
            ("ONLINE MULTIPLAYER", lambda: self.scene_manager.change_scene("LOBBY")),
            ("RULES & TRUMPS", lambda: self.scene_manager.change_scene("RULES")),
            ("SETTINGS", lambda: self.scene_manager.change_scene("SETTINGS")),
            ("QUIT GAME", lambda: self.scene_manager.quit())
        ]

        for i, (label, cb) in enumerate(opts):
            by = start_y + i * spacing
            self.buttons.append(Button((center_x, by, btn_w, btn_h), label, callback=cb, font_size=18))

    def handle_event(self, event: pygame.event.Event) -> None:
        for btn in self.buttons:
            btn.handle_event(event)

    def update(self, dt: float) -> None:
        # Update ambient particles
        for p in self.particles:
            p[1] -= p[2] * 20 * dt
            if p[1] < 0:
                p[1] = 720
                p[0] = random.randint(0, 1280)

    def render(self, screen: pygame.Surface) -> None:
        self.renderer.draw_background(screen)

        # Draw ambient dust particles
        for p in self.particles:
            alpha = int(p[2] * 120)
            p_surf = pygame.Surface((3, 3), pygame.SRCALPHA)
            pygame.draw.circle(p_surf, (200, 170, 100, alpha), (1, 1), 1)
            screen.blit(p_surf, (int(p[0]), int(p[1])))

        self.renderer.draw_vignette(screen)

        # Title Text
        title_txt = self.font_title.render("TWENTY ONE", True, (235, 195, 90))
        shadow_txt = self.font_title.render("TWENTY ONE", True, (10, 8, 6))
        
        tx = (1280 - title_txt.get_width()) // 2
        screen.blit(shadow_txt, (tx + 3, 113))
        screen.blit(title_txt, (tx, 110))

        sub_txt = self.font_sub.render("Survive the cards. Master the trumps.", True, (170, 150, 130))
        sx = (1280 - sub_txt.get_width()) // 2
        screen.blit(sub_txt, (sx, 185))

        # Render Buttons
        for btn in self.buttons:
            btn.draw(screen)
