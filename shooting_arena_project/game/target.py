"""
=============================================================================
  target.py — Target Entity
=============================================================================
  Developer 2 — Game Logic Team

  Handles:
    • Target state (position, velocity, radius, lifetime)
    • Translation transformation for movement
    • Scaling transformation for spawn / hit animations
    • Viewport clipping (boundary reflection)
    • Hit-zone detection (bull / inner / outer)
=============================================================================
"""

import math
import random
import pygame
from .constants import (
    SCREEN_W, SCREEN_H, PANEL_H,
    TARGET_RADIUS_MIN, TARGET_RADIUS_MAX,
    TARGET_LIFETIME,
    C_TARGET_OUTER, C_TARGET_MID, C_TARGET_INNER, C_TARGET_BULL, C_WHITE,
)
from .graphics_algorithms import draw_target, draw_glow_circle


# ── Playfield boundaries (clipping region) ───────────────────────────────────
CLIP_X0 = 0
CLIP_Y0 = PANEL_H
CLIP_X1 = SCREEN_W
CLIP_Y1 = SCREEN_H


class Target:
    """
    A single moving circular target.

    Transformations applied:
      Translation – position updated each frame: P' = P + V * dt
      Scaling     – render radius animated on spawn/hit: r' = r * scale_factor
    """

    RING_COLOURS = [
        C_TARGET_OUTER,
        C_TARGET_MID,
        C_TARGET_INNER,
        C_TARGET_BULL,
        C_WHITE,
    ]

    def __init__(self, speed: float):
        self.radius  = random.randint(TARGET_RADIUS_MIN, TARGET_RADIUS_MAX)
        self.x, self.y = self._random_spawn_position()
        angle        = random.uniform(0, math.tau)
        self.vx      = math.cos(angle) * speed
        self.vy      = math.sin(angle) * speed
        self.alive   = True
        self.hit     = False
        self.age     = 0.0
        self.lifetime = TARGET_LIFETIME * random.uniform(0.7, 1.4)

        # ── Scaling animation ─────────────────────────────────────────────
        # Spawn-in: scale grows from 0 → 1 over SPAWN_ANIM seconds
        # Hit-out:  scale grows from 1 → 1.6 then fades
        self.scale       = 0.0           # current render scale
        self.spawn_anim  = 0.0           # 0..1 progress of spawn animation
        self.hit_anim    = 0.0           # 0..1 progress of hit animation
        self.SPAWN_DUR   = 0.25          # seconds for spawn scale-in
        self.HIT_DUR     = 0.20          # seconds for hit scale-out
        self.alpha       = 255           # fade-out near end of lifetime

        # ── Wobble / pulsing ──────────────────────────────────────────────
        self.wobble_phase = random.uniform(0, math.tau)
        self.wobble_speed = random.uniform(2.5, 5.0)   # radians/s

    def _random_spawn_position(self) -> tuple:
        """
        Spawn target fully inside the playfield (not overlapping HUD panel).
        Clipping: ensures the target is at least radius pixels away from edges.
        """
        margin = TARGET_RADIUS_MAX + 10
        x = random.randint(CLIP_X0 + margin, CLIP_X1 - margin)
        y = random.randint(CLIP_Y0 + margin, CLIP_Y1 - margin)
        return float(x), float(y)

    def update(self, dt: float) -> None:
        """
        Update target state for this frame.

        Translation transformation:
            x' = x + vx * dt      (uniform motion along x-axis)
            y' = y + vy * dt      (uniform motion along y-axis)

        Boundary clipping:
            Instead of destroying the target, we reflect its velocity when
            it would exit the playfield — simulating a hard clip boundary.
        """
        if not self.alive:
            return

        self.age += dt

        # ── Spawn animation: scale 0 → 1 ──────────────────────────────────
        if self.spawn_anim < 1.0:
            self.spawn_anim = min(1.0, self.spawn_anim + dt / self.SPAWN_DUR)
            # Ease-out cubic: gives snappy spawn feel
            t = self.spawn_anim
            self.scale = 1 - (1 - t) ** 3

        elif self.hit:
            # ── Hit animation: scale 1 → 1.6, then mark dead ─────────────
            self.hit_anim += dt / self.HIT_DUR
            self.scale = 1.0 + self.hit_anim * 0.6
            self.alpha  = max(0, int(255 * (1.0 - self.hit_anim)))
            if self.hit_anim >= 1.0:
                self.alive = False
            return  # no movement during hit anim

        else:
            # ── Pulse wobble on scale (subtle, ±3%) ───────────────────────
            self.wobble_phase += self.wobble_speed * dt
            self.scale = 1.0 + 0.03 * math.sin(self.wobble_phase)

        # ── Fade out in last 20% of lifetime ──────────────────────────────
        life_fraction = self.age / self.lifetime
        if life_fraction > 0.80:
            self.alpha = max(0, int(255 * (1.0 - (life_fraction - 0.80) / 0.20)))
        else:
            self.alpha = 255

        # ── Translation: move target ──────────────────────────────────────
        self.x += self.vx * dt
        self.y += self.vy * dt

        # ── Clipping / boundary reflection ────────────────────────────────
        # Effective radius used for collision with walls
        er = self.radius * self.scale

        if self.x - er < CLIP_X0:
            self.x = CLIP_X0 + er
            self.vx = abs(self.vx)
        elif self.x + er > CLIP_X1:
            self.x = CLIP_X1 - er
            self.vx = -abs(self.vx)

        if self.y - er < CLIP_Y0:
            self.y = CLIP_Y0 + er
            self.vy = abs(self.vy)
        elif self.y + er > CLIP_Y1:
            self.y = CLIP_Y1 - er
            self.vy = -abs(self.vy)

        # ── Expire after lifetime ─────────────────────────────────────────
        if self.age >= self.lifetime and not self.hit:
            self.alive = False

    def draw(self, surface: pygame.Surface) -> None:
        """
        Render the target with scaling transformation applied.

        The target surface is rendered with alpha for fade effects.
        """
        if not self.alive:
            return

        cx = int(self.x)
        cy = int(self.y)
        r  = self.radius

        # Create a temporary surface for alpha compositing
        diam = int(r * 2.2 + 10) * 2
        surf = pygame.Surface((diam, diam), pygame.SRCALPHA)
        sc   = diam // 2

        # Glow effect (bloom)
        if self.alpha > 100:
            draw_glow_circle(surf, sc, sc, r, C_TARGET_OUTER, layers=4)

        # Main target drawn with midpoint circle via draw_target
        draw_target(surf, sc, sc, r, self.RING_COLOURS, scale=self.scale)

        # Apply alpha (fade-out effect)
        surf.set_alpha(self.alpha)
        surface.blit(surf, (cx - sc, cy - sc))

    def check_hit(self, mx: int, my: int) -> int:
        """
        Determine if a click at (mx, my) hits this target.

        Returns a score delta:
          BULL  (centre 14% radius)  → 50 pts
          INNER (36%)                → 30 pts
          OUTER (full radius)        → 10 pts
          MISS                       →  0

        Uses Euclidean distance — no pygame collision functions.
        """
        dx   = mx - self.x
        dy   = my - self.y
        dist = math.sqrt(dx * dx + dy * dy)
        er   = self.radius * self.scale   # effective render radius

        if dist <= er * 0.14:
            return 50   # Bullseye
        elif dist <= er * 0.36:
            return 30   # Inner
        elif dist <= er:
            return 10   # Outer ring
        return 0        # Miss
