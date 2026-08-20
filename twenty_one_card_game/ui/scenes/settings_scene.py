"""
Settings Scene for adjusting sound, difficulty, and screen options.
"""
from typing import List, Optional, Tuple
import pygame
from ui.scenes.base_scene import BaseScene
from ui.components import Button, Slider
from ui.renderer import TableRenderer
from data.persistence import load_settings, save_settings
from audio.sound_manager import AudioManager

class SettingsScene(BaseScene):
    def __init__(self, scene_manager) -> None:
        super().__init__(scene_manager)
        self.renderer = TableRenderer()
        self.audio_mgr = AudioManager()
        self.settings = load_settings()

        self.font_title = pygame.font.SysFont("georgia", 40, bold=True)
        self.font_lbl = pygame.font.SysFont("georgia", 22, bold=True)

        self.sfx_slider = Slider((500, 220, 300, 20), 0.0, 1.0, self.settings.get("sfx_volume", 0.8), self._on_sfx_change)
        self.music_slider = Slider((500, 290, 300, 20), 0.0, 1.0, self.settings.get("music_volume", 0.5), self._on_music_change)

        self.diff_btn: Optional[Button] = None
        self.back_btn: Optional[Button] = None

        self._init_buttons()

    def _init_buttons(self) -> None:
        curr_diff = self.settings.get("ai_difficulty", "NORMAL")
        self.diff_btn = Button((500, 350, 200, 44), f"AI: {curr_diff}", callback=self._toggle_difficulty, font_size=18)
        self.back_btn = Button((1280 // 2 - 100, 520, 200, 48), "BACK", callback=self._on_back, font_size=20)

    def _on_sfx_change(self, val: float) -> None:
        self.settings["sfx_volume"] = val
        self.audio_mgr.set_volumes(val, self.settings.get("music_volume", 0.5))

    def _on_music_change(self, val: float) -> None:
        self.settings["music_volume"] = val
        self.audio_mgr.set_volumes(self.settings.get("sfx_volume", 0.8), val)

    def _toggle_difficulty(self) -> None:
        diffs = ["EASY", "NORMAL", "HARD"]
        curr = self.settings.get("ai_difficulty", "NORMAL")
        next_diff = diffs[(diffs.index(curr) + 1) % len(diffs)]
        self.settings["ai_difficulty"] = next_diff
        if self.diff_btn:
            self.diff_btn.text = f"AI: {next_diff}"

    def _on_back(self) -> None:
        save_settings(self.settings)
        self.scene_manager.change_scene("MAIN_MENU")

    def handle_event(self, event: pygame.event.Event) -> None:
        self.sfx_slider.handle_event(event)
        self.music_slider.handle_event(event)
        if self.diff_btn:
            self.diff_btn.handle_event(event)
        if self.back_btn:
            self.back_btn.handle_event(event)

    def render(self, screen: pygame.Surface) -> None:
        self.renderer.draw_background(screen)
        self.renderer.draw_vignette(screen)

        # Title
        t_txt = self.font_title.render("SETTINGS", True, (235, 195, 90))
        screen.blit(t_txt, ((1280 - t_txt.get_width()) // 2, 80))

        # Labels
        sfx_lbl = self.font_lbl.render("SFX Volume:", True, (210, 190, 160))
        screen.blit(sfx_lbl, (300, 215))

        mus_lbl = self.font_lbl.render("Music Volume:", True, (210, 190, 160))
        screen.blit(mus_lbl, (300, 285))

        diff_lbl = self.font_lbl.render("AI Difficulty:", True, (210, 190, 160))
        screen.blit(diff_lbl, (300, 355))

        # Draw sliders and buttons
        self.sfx_slider.draw(screen)
        self.music_slider.draw(screen)
        if self.diff_btn:
            self.diff_btn.draw(screen)
        if self.back_btn:
            self.back_btn.draw(screen)
