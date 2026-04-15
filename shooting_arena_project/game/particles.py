"""
=============================================================================
  particles.py — Particle System
=============================================================================
  Developer 3 — UI/UX & Visual Effects Team

  Implements a simple burst particle system:
    • HitParticle  – colourful shards on successful hit
    • MissParticle – red sparks on miss click
    • ScorePopup   – floating score text that drifts upward and fades

  Each particle uses Translation transformation for movement.
=============================================================================
"""

import math
import random
import pygame
from .constants import (
    PARTICLE_LIFE, PARTICLE_SPEED_MAX,
    C_TARGET_OUTER, C_TARGET_MID, C_TARGET_INNER, C_TARGET_BULL,
    C_ACCENT, C_ACCENT2, C_ACCENT3, C_YELLOW, C_MISS,
)


class Particle:
    """Base particle — translated along a velocity vector each frame."""

    def __init__(self, x, y, vx, vy, life, colour, size=3):
        self.x      = float(x)
        self.y      = float(y)
        self.vx     = vx
        self.vy     = vy
        self.life   = life          # remaining lifetime (seconds)
        self.max_life = life
        self.colour = colour
        self.size   = size
        self.alive  = True

    def update(self, dt):
        if not self.alive:
            return
        # Translation: P' = P + V * dt
        self.x  += self.vx * dt
        self.y  += self.vy * dt
        # Gravity drag
        self.vy += 280 * dt
        self.vx *= (1 - 2.5 * dt)
        self.life -= dt
        if self.life <= 0:
            self.alive = False

    @property
    def alpha(self):
        return int(255 * max(0, self.life / self.max_life))

    def draw(self, surface):
        if not self.alive:
            return
        r, g, b = self.colour[:3]
        a = self.alpha
        size = max(1, int(self.size * (self.life / self.max_life)))
        # Draw using manual pixel plotting for small sizes
        for dx in range(-size, size + 1):
            for dy in range(-size, size + 1):
                if dx*dx + dy*dy <= size*size:
                    px, py = int(self.x) + dx, int(self.y) + dy
                    w, h = surface.get_size()
                    if 0 <= px < w and 0 <= py < h:
                        existing = surface.get_at((px, py))[:3]
                        blended = (
                            min(255, existing[0] + r * a // 255),
                            min(255, existing[1] + g * a // 255),
                            min(255, existing[2] + b * a // 255),
                        )
                        surface.set_at((px, py), blended)


class TrailParticle(Particle):
    """Thin elongated trail particle — uses rectangle for speed."""

    def draw(self, surface):
        if not self.alive:
            return
        a = self.alpha
        r, g, b = self.colour[:3]
        colour = (r, g, b)
        size = max(1, int(self.size * (self.life / self.max_life)))
        rect = pygame.Rect(int(self.x) - size, int(self.y) - size,
                           size * 2, size * 2)
        temp = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        temp.fill((r, g, b, a))
        surface.blit(temp, rect.topleft)


class ScorePopup:
    """Floating score text — translates upward and fades out."""

    FONT_CACHE = {}

    def __init__(self, x, y, score, colour):
        self.x      = float(x)
        self.y      = float(y)
        self.score  = score
        self.colour = colour
        self.life   = 1.0
        self.max_life = 1.0
        self.alive  = True
        self.vy     = -90.0   # drift upward

    def update(self, dt):
        if not self.alive:
            return
        self.y    += self.vy * dt
        self.vy   *= (1 - 2 * dt)   # decelerate
        self.life -= dt
        if self.life <= 0:
            self.alive = False

    def draw(self, surface):
        if not self.alive:
            return
        size = 28 if abs(self.score) >= 30 else 20
        key  = size
        if key not in ScorePopup.FONT_CACHE:
            ScorePopup.FONT_CACHE[key] = pygame.font.SysFont(
                "consolas,monospace", size, bold=True)
        font = ScorePopup.FONT_CACHE[key]

        alpha = int(255 * max(0, self.life / self.max_life))
        prefix = "+" if self.score > 0 else ""
        text   = f"{prefix}{self.score}"
        r, g, b = self.colour[:3]
        surf   = font.render(text, True, (r, g, b))
        surf.set_alpha(alpha)
        surface.blit(surf, (int(self.x) - surf.get_width()//2,
                            int(self.y) - surf.get_height()//2))


# ─────────────────────────────────────────────────────────────────────────────
#  FACTORY FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

HIT_COLOURS = [
    C_TARGET_OUTER, C_TARGET_MID, C_TARGET_INNER,
    C_ACCENT, C_ACCENT2, C_ACCENT3, C_YELLOW,
    (255, 255, 255),
]


def spawn_hit_particles(x, y, count=28):
    """Burst of coloured shard particles on a successful hit."""
    particles = []
    for _ in range(count):
        angle  = random.uniform(0, math.tau)
        speed  = random.uniform(40, PARTICLE_SPEED_MAX)
        life   = random.uniform(0.25, PARTICLE_LIFE)
        colour = random.choice(HIT_COLOURS)
        size   = random.randint(2, 5)
        p = TrailParticle(x, y,
                          math.cos(angle) * speed,
                          math.sin(angle) * speed - random.uniform(0, 80),
                          life, colour, size)
        particles.append(p)
    return particles


def spawn_miss_particles(x, y, count=8):
    """Small red spark burst on a missed shot."""
    particles = []
    for _ in range(count):
        angle  = random.uniform(0, math.tau)
        speed  = random.uniform(30, 120)
        life   = random.uniform(0.15, 0.35)
        size   = random.randint(1, 3)
        p = TrailParticle(x, y,
                          math.cos(angle) * speed,
                          math.sin(angle) * speed,
                          life, C_MISS, size)
        particles.append(p)
    return particles
