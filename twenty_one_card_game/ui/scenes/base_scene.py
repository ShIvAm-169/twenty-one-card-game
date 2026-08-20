"""Base Scene interface for Pygame state machine."""
from typing import Optional
import pygame

class BaseScene:
    def __init__(self, scene_manager) -> None:
        self.scene_manager = scene_manager

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, dt: float) -> None:
        pass

    def render(self, screen: pygame.Surface) -> None:
        pass

    def on_enter(self) -> None:
        pass

    def on_exit(self) -> None:
        pass
