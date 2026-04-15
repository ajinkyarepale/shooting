"""
=============================================================================
  sound.py — Procedural Sound Effects
=============================================================================
  Developer 3 — UI/UX & Visual Effects Team

  Generates all sound effects procedurally using numpy arrays injected
  into pygame.sndarray — no external audio files required.
=============================================================================
"""

import math
import pygame
import array


def _make_sound(samples: list, volume: float = 0.6) -> pygame.mixer.Sound:
    """Convert a list of float samples [-1,1] into a pygame Sound object."""
    freq = 44100
    scaled = [max(-32767, min(32767, int(s * 32767 * volume)))
              for s in samples]
    # Stereo (2 channels): duplicate each sample
    stereo = []
    for s in scaled:
        stereo.append(s)
        stereo.append(s)
    buf = array.array('h', stereo)
    sound = pygame.sndarray.make_sound(
        __import__('numpy').array(stereo, dtype='int16').reshape(-1, 2))
    return sound


def _sine(freq, duration, sr=44100):
    n = int(sr * duration)
    return [math.sin(2 * math.pi * freq * i / sr) for i in range(n)]


def _noise(duration, sr=44100):
    import random
    n = int(sr * duration)
    return [random.uniform(-1, 1) for _ in range(n)]


def _envelope(samples, attack=0.01, decay=0.1, sustain=0.6, release=0.2):
    n = len(samples)
    a = int(n * attack)
    d = int(n * decay)
    r = int(n * release)
    s_len = n - a - d - r
    result = []
    for i, v in enumerate(samples):
        if i < a:
            env = i / max(a, 1)
        elif i < a + d:
            env = 1.0 - (1.0 - sustain) * (i - a) / max(d, 1)
        elif i < a + d + s_len:
            env = sustain
        else:
            env = sustain * (1.0 - (i - a - d - s_len) / max(r, 1))
        result.append(v * env)
    return result


def make_shoot_sound() -> pygame.mixer.Sound:
    """Sharp click / pop sound for shooting."""
    import numpy as np
    sr = 44100
    dur = 0.12
    n   = int(sr * dur)
    t   = np.linspace(0, dur, n, False)
    wave = (np.sin(2 * np.pi * 800 * t) * np.exp(-t * 40) +
            np.random.uniform(-0.3, 0.3, n) * np.exp(-t * 60))
    wave = wave / (np.max(np.abs(wave)) + 1e-6) * 0.5
    stereo = np.stack([wave, wave], axis=1)
    return pygame.sndarray.make_sound((stereo * 32767).astype(np.int16))


def make_hit_sound() -> pygame.mixer.Sound:
    """Satisfying 'ping' for a hit."""
    import numpy as np
    sr  = 44100
    dur = 0.25
    n   = int(sr * dur)
    t   = np.linspace(0, dur, n, False)
    wave = (np.sin(2 * np.pi * 1200 * t) * np.exp(-t * 18) +
            np.sin(2 * np.pi * 600 * t) * np.exp(-t * 12) * 0.5)
    wave = wave / (np.max(np.abs(wave)) + 1e-6) * 0.6
    stereo = np.stack([wave, wave], axis=1)
    return pygame.sndarray.make_sound((stereo * 32767).astype(np.int16))


def make_bullseye_sound() -> pygame.mixer.Sound:
    """Special chord for bullseye hit."""
    import numpy as np
    sr  = 44100
    dur = 0.35
    n   = int(sr * dur)
    t   = np.linspace(0, dur, n, False)
    wave = (np.sin(2 * np.pi * 880 * t) * np.exp(-t * 10) +
            np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 14) * 0.6 +
            np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 20) * 0.3)
    wave = wave / (np.max(np.abs(wave)) + 1e-6) * 0.55
    stereo = np.stack([wave, wave], axis=1)
    return pygame.sndarray.make_sound((stereo * 32767).astype(np.int16))


def make_miss_sound() -> pygame.mixer.Sound:
    """Dull thud for a miss."""
    import numpy as np
    sr  = 44100
    dur = 0.15
    n   = int(sr * dur)
    t   = np.linspace(0, dur, n, False)
    wave = (np.sin(2 * np.pi * 150 * t) * np.exp(-t * 25) +
            np.random.uniform(-0.2, 0.2, n) * np.exp(-t * 30))
    wave = wave / (np.max(np.abs(wave)) + 1e-6) * 0.4
    stereo = np.stack([wave, wave], axis=1)
    return pygame.sndarray.make_sound((stereo * 32767).astype(np.int16))


def make_expire_sound() -> pygame.mixer.Sound:
    """Soft descending tone when target expires."""
    import numpy as np
    sr  = 44100
    dur = 0.18
    n   = int(sr * dur)
    t   = np.linspace(0, dur, n, False)
    freq = 400 * np.exp(-t * 5)
    wave = np.sin(2 * np.pi * np.cumsum(freq) / sr) * np.exp(-t * 20)
    wave = wave / (np.max(np.abs(wave)) + 1e-6) * 0.25
    stereo = np.stack([wave, wave], axis=1)
    return pygame.sndarray.make_sound((stereo * 32767).astype(np.int16))


class SoundManager:
    """
    Manages all game sound effects.
    Falls back gracefully if numpy is unavailable.
    """
    def __init__(self):
        self.enabled = False
        self.sounds  = {}
        try:
            import numpy  # noqa
            self.sounds['shoot']    = make_shoot_sound()
            self.sounds['hit']      = make_hit_sound()
            self.sounds['bullseye'] = make_bullseye_sound()
            self.sounds['miss']     = make_miss_sound()
            self.sounds['expire']   = make_expire_sound()
            self.enabled = True
        except Exception:
            pass   # Run silently without sound if numpy unavailable

    def play(self, name: str) -> None:
        if self.enabled and name in self.sounds:
            self.sounds[name].play()
