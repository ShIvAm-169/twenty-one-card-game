"""
Audio Manager supporting Pygame audio playback with procedural synthetic fallbacks.
Missing audio files will never crash the game.
"""
import os
import math
import array
from typing import Dict, Optional
import pygame

class AudioManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AudioManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return
        self._initialized = True
        self.enabled: bool = False
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.sfx_volume: float = 0.8
        self.music_volume: float = 0.5

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.enabled = True
        except Exception:
            self.enabled = False

        if self.enabled:
            self._load_or_generate_sounds()

    def set_volumes(self, sfx_vol: float, music_vol: float) -> None:
        self.sfx_volume = max(0.0, min(1.0, sfx_vol))
        self.music_volume = max(0.0, min(1.0, music_vol))
        for sound in self.sounds.values():
            sound.set_volume(self.sfx_volume)

    def _generate_synthetic_tone(self, freq: float, duration: float, volume: float = 0.5, wave_type: str = "sine") -> Optional[pygame.mixer.Sound]:
        if not self.enabled:
            return None
        try:
            sample_rate = 44100
            n_samples = int(sample_rate * duration)
            buf = array.array('h')
            for i in range(n_samples):
                t = i / sample_rate
                # Envelope (fade in/out)
                env = min(i / (sample_rate * 0.01), (n_samples - i) / (sample_rate * 0.01), 1.0)
                if wave_type == "square":
                    val = 1.0 if math.sin(2 * math.pi * freq * t) > 0 else -1.0
                elif wave_type == "noise":
                    val = (math.sin(i * 12345.67) * 2.0) - 1.0
                else: # sine
                    val = math.sin(2 * math.pi * freq * t)

                sample = int(val * env * volume * 32767)
                buf.append(sample) # Left channel
                buf.append(sample) # Right channel

            return pygame.mixer.Sound(buffer=buf)
        except Exception:
            return None

    def _load_or_generate_sounds(self) -> None:
        sound_keys = ["click", "draw", "flip", "win", "lose", "bust", "trump"]
        assets_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "audio")

        for key in sound_keys:
            file_path = os.path.join(assets_dir, f"{key}.wav")
            sound = None
            if os.path.exists(file_path):
                try:
                    sound = pygame.mixer.Sound(file_path)
                except Exception:
                    sound = None

            if sound is None:
                # Generate synthetic sound fallback
                if key == "click":
                    sound = self._generate_synthetic_tone(800, 0.05, 0.3, "square")
                elif key == "draw":
                    sound = self._generate_synthetic_tone(400, 0.1, 0.4, "sine")
                elif key == "flip":
                    sound = self._generate_synthetic_tone(600, 0.08, 0.4, "sine")
                elif key == "win":
                    sound = self._generate_synthetic_tone(523.25, 0.3, 0.5, "sine") # C5
                elif key == "lose":
                    sound = self._generate_synthetic_tone(220.0, 0.4, 0.5, "square") # A3
                elif key == "bust":
                    sound = self._generate_synthetic_tone(150.0, 0.4, 0.6, "square")
                elif key == "trump":
                    sound = self._generate_synthetic_tone(900, 0.15, 0.5, "sine")

            if sound:
                sound.set_volume(self.sfx_volume)
                self.sounds[key] = sound

    def play(self, sound_name: str) -> None:
        if not self.enabled:
            return
        sound = self.sounds.get(sound_name)
        if sound:
            try:
                sound.set_volume(self.sfx_volume)
                sound.play()
            except Exception:
                pass
