"""
Scene Manager for Pygame state machine.
Handles scene transitions, delta-time game loop (60 FPS), window configuration, and clean shutdown.
"""
import sys
from typing import Dict, Optional, Any
import pygame
from ui.scenes.base_scene import BaseScene
from ui.scenes.main_menu_scene import MainMenuScene
from ui.scenes.gameplay_scene import GameplayScene
from ui.scenes.settings_scene import SettingsScene
from ui.scenes.rules_scene import RulesScene
from ui.scenes.game_over_scene import GameOverScene
from ui.scenes.lobby_scene import LobbyScene
from data.persistence import load_settings, save_settings
from audio.sound_manager import AudioManager

class SceneManager:
    def __init__(self, width: int = 1280, height: int = 720) -> None:
        pygame.init()
        pygame.display.set_caption("21 - Psychological Horror Card Game")

        self.width = width
        self.height = height
        self.settings = load_settings()

        flags = pygame.DOUBLEBUF
        if self.settings.get("fullscreen", False):
            flags |= pygame.FULLSCREEN

        self.screen = pygame.display.set_mode((width, height), flags)
        self.clock = pygame.time.Clock()
        self.running: bool = True

        self.audio_mgr = AudioManager()
        self.audio_mgr.set_volumes(self.settings.get("sfx_volume", 0.8), self.settings.get("music_volume", 0.5))

        self.current_scene: Optional[BaseScene] = None
        self.change_scene("MAIN_MENU")

    def change_scene(self, scene_name: str, **kwargs: Any) -> None:
        if self.current_scene:
            self.current_scene.on_exit()

        name = scene_name.upper()
        if name == "MAIN_MENU":
            self.current_scene = MainMenuScene(self)
        elif name == "LOBBY":
            self.current_scene = LobbyScene(self)
        elif name == "GAMEPLAY":
            mode = kwargs.get("mode", "VS_AI")
            diff = self.settings.get("ai_difficulty", "NORMAL")
            net_client = kwargs.get("net_client", None)
            self.current_scene = GameplayScene(self, mode=mode, ai_difficulty=diff, net_client=net_client)
        elif name == "SETTINGS":
            self.current_scene = SettingsScene(self)
        elif name == "RULES":
            self.current_scene = RulesScene(self)
        elif name == "GAME_OVER":
            winner = kwargs.get("winner", None)
            self.current_scene = GameOverScene(self, winner=winner)

        if self.current_scene:
            self.current_scene.on_enter()

    def run(self) -> None:
        """Main Pygame Loop with Delta Time at target 60 FPS."""
        while self.running:
            dt = self.clock.tick(60) / 1000.0 # Delta time in seconds
            dt = min(0.1, dt) # Clamp dt to prevent massive jumps

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    if self.current_scene:
                        self.current_scene.handle_event(event)

            if self.current_scene:
                self.current_scene.update(dt)
                self.current_scene.render(self.screen)

            pygame.display.flip()

        pygame.quit()

    def quit(self) -> None:
        self.running = False
