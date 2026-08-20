"""
Non-blocking delta-time animation system for Pygame.
Handles card sliding, 3D card flipping, screen shake, and screen fade effects.
"""
from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple

class Animation:
    def __init__(self, duration: float, on_complete: Optional[Callable] = None) -> None:
        self.duration: float = max(0.001, duration)
        self.elapsed: float = 0.0
        self.finished: bool = False
        self.on_complete: Optional[Callable] = on_complete

    def update(self, dt: float) -> None:
        if self.finished:
            return
        self.elapsed += dt
        if self.elapsed >= self.duration:
            self.elapsed = self.duration
            self.finished = True
            if self.on_complete:
                self.on_complete()

    @property
    def progress(self) -> float:
        return min(1.0, self.elapsed / self.duration)


class CardSlideAnimation(Animation):
    def __init__(self, start_pos: Tuple[float, float], end_pos: Tuple[float, float], duration: float = 0.3, on_complete: Optional[Callable] = None) -> None:
        super().__init__(duration, on_complete)
        self.start_x, self.start_y = start_pos
        self.end_x, self.end_y = end_pos

    @property
    def current_pos(self) -> Tuple[float, float]:
        # Ease-out cubic formula
        t = self.progress
        ease_t = 1.0 - (1.0 - t) ** 3
        curr_x = self.start_x + (self.end_x - self.start_x) * ease_t
        curr_y = self.start_y + (self.end_y - self.start_y) * ease_t
        return (curr_x, curr_y)


class CardFlipAnimation(Animation):
    def __init__(self, duration: float = 0.25, on_flip_halfway: Optional[Callable] = None, on_complete: Optional[Callable] = None) -> None:
        super().__init__(duration, on_complete)
        self.on_flip_halfway = on_flip_halfway
        self.halfway_triggered = False

    def update(self, dt: float) -> None:
        super().update(dt)
        if self.progress >= 0.5 and not self.halfway_triggered:
            self.halfway_triggered = True
            if self.on_flip_halfway:
                self.on_flip_halfway()

    @property
    def scale_x(self) -> float:
        # Scale goes 1 -> 0 -> 1
        p = self.progress
        if p <= 0.5:
            return 1.0 - (p * 2.0)
        else:
            return (p - 0.5) * 2.0


class ScreenShake(Animation):
    def __init__(self, intensity: float = 10.0, duration: float = 0.3) -> None:
        super().__init__(duration)
        self.intensity = intensity

    def get_offset(self) -> Tuple[float, float]:
        import random
        if self.finished:
            return (0.0, 0.0)
        decay = 1.0 - self.progress
        off_x = (random.random() * 2 - 1) * self.intensity * decay
        off_y = (random.random() * 2 - 1) * self.intensity * decay
        return (off_x, off_y)


class AnimationManager:
    def __init__(self) -> None:
        self.animations: List[Animation] = []

    def add(self, anim: Animation) -> Animation:
        self.animations.append(anim)
        return anim

    def update(self, dt: float) -> None:
        for anim in self.animations:
            anim.update(dt)
        self.animations = [a for a in self.animations if not a.finished]

    def clear(self) -> None:
        self.animations.clear()
