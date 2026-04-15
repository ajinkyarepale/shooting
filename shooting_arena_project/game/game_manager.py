"""
=============================================================================
  game_manager.py — Central Game Manager
=============================================================================
  Developer 2 — Game Logic Team

  Orchestrates all subsystems:
    • Game state machine (START → PLAYING → GAME_OVER)
    • Target spawning with difficulty ramp
    • Input handling (mouse clicks, keyboard)
    • Score / combo / stats tracking
    • Screen shake effect
    • Particle system coordination
=============================================================================
"""

import math
import random
import pygame
from .constants import *
from .target     import Target
from .particles  import (spawn_hit_particles, spawn_miss_particles,
                          ScorePopup)
from .ui         import UIRenderer
from .sound      import SoundManager
from .graphics_algorithms import draw_crosshair


class GameState:
    START    = "start"
    PLAYING  = "playing"
    GAMEOVER = "gameover"


class GameManager:
    def __init__(self, screen: pygame.Surface):
        self.screen  = screen
        self.ui      = UIRenderer(screen)
        self.sounds  = SoundManager()
        self.state   = GameState.START

        # ── Game data ─────────────────────────────────────────────────────
        self.score       = 0
        self.time_left   = float(GAME_DURATION)
        self.hits        = 0
        self.misses      = 0
        self.total_shots = 0
        self.combo       = 0
        self.best_combo  = 0
        self.level       = 1
        self.high_score  = 0

        # ── Targets & particles ───────────────────────────────────────────
        self.targets     = []
        self.particles   = []
        self.popups      = []

        # ── Spawn timer ───────────────────────────────────────────────────
        self.spawn_timer  = 0.0
        self.spawn_rate   = TARGET_SPAWN_RATE
        self.target_speed = TARGET_SPEED_BASE

        # ── Difficulty ────────────────────────────────────────────────────
        self.diff_timer   = 0.0

        # ── Screen shake ─────────────────────────────────────────────────
        self.shake_timer  = 0.0
        self.shake_offset = (0, 0)

        # ── Crosshair algorithm toggle ────────────────────────────────────
        self.use_dda = USE_DDA_CROSSHAIR

        # ── Mouse ─────────────────────────────────────────────────────────
        pygame.mouse.set_visible(False)
        self._last_mouse  = (0, 0)

    # ─── State transitions ────────────────────────────────────────────────────

    def _start_game(self):
        self.score        = 0
        self.time_left    = float(GAME_DURATION)
        self.hits         = 0
        self.misses       = 0
        self.total_shots  = 0
        self.combo        = 0
        self.best_combo   = 0
        self.level        = 1
        self.targets      = []
        self.particles    = []
        self.popups       = []
        self.spawn_timer  = 0.0
        self.spawn_rate   = TARGET_SPAWN_RATE
        self.target_speed = TARGET_SPEED_BASE
        self.diff_timer   = 0.0
        self.state        = GameState.PLAYING

    def _end_game(self):
        new_high = self.score > self.high_score
        if new_high:
            self.high_score = self.score
        self.final_stats = {
            'score':      self.score,
            'hits':       self.hits,
            'shots':      self.total_shots,
            'accuracy':   (self.hits / self.total_shots * 100)
                          if self.total_shots > 0 else 0.0,
            'best_combo': self.best_combo,
            'level':      self.level,
            'new_high':   new_high,
        }
        self.state = GameState.GAMEOVER

    # ─── Event handling ───────────────────────────────────────────────────────

    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        self._last_mouse = mouse_pos

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    import sys; pygame.quit(); sys.exit()
                if event.key == pygame.K_d:
                    self.use_dda = not self.use_dda

            if self.state == GameState.START:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self._start_btn_hit(mouse_pos):
                        self._start_game()

            elif self.state == GameState.PLAYING:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self._handle_shot(mouse_pos)

            elif self.state == GameState.GAMEOVER:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self._again_btn_hit(mouse_pos):
                        self._start_game()
                    elif self._quit_btn_hit(mouse_pos):
                        import sys; pygame.quit(); sys.exit()

    def _start_btn_hit(self, pos):
        cx, cy, w, h = SCREEN_W//2, SCREEN_H - 100, 200, 54
        return (abs(pos[0] - cx) < w//2 and abs(pos[1] - cy) < h//2)

    def _again_btn_hit(self, pos):
        cx, cy, w, h = SCREEN_W//2 - 130, SCREEN_H - 90, 200, 52
        return (abs(pos[0] - cx) < w//2 and abs(pos[1] - cy) < h//2)

    def _quit_btn_hit(self, pos):
        cx, cy, w, h = SCREEN_W//2 + 130, SCREEN_H - 90, 200, 52
        return (abs(pos[0] - cx) < w//2 and abs(pos[1] - cy) < h//2)

    # ─── Shot logic ───────────────────────────────────────────────────────────

    def _handle_shot(self, pos):
        mx, my = pos

        # Don't allow clicking on the HUD panel
        if my < PANEL_H:
            return

        self.sounds.play('shoot')
        self.total_shots += 1

        hit_any = False
        for target in sorted(self.targets,
                             key=lambda t: math.hypot(t.x - mx, t.y - my)):
            if not target.alive or target.hit:
                continue
            pts = target.check_hit(mx, my)
            if pts > 0:
                self._register_hit(target, pts, mx, my)
                hit_any = True
                break   # one target per shot

        if not hit_any:
            self._register_miss(mx, my)

    def _register_hit(self, target, pts, mx, my):
        # Combo
        self.combo += 1
        self.best_combo = max(self.best_combo, self.combo)
        bonus = (self.combo // 5) * 10    # +10 every 5-combo
        total = pts + bonus

        self.score += total
        self.hits  += 1
        target.hit  = True

        # Sound
        if pts == 50:
            self.sounds.play('bullseye')
        else:
            self.sounds.play('hit')

        # Particles
        self.particles.extend(spawn_hit_particles(mx, my, PARTICLE_COUNT_HIT))

        # Score popup
        colour = (255, 220, 50) if pts == 50 else (80, 255, 160)
        self.popups.append(ScorePopup(mx, my - 20, total, colour))

        # Flash
        self.ui.trigger_flash((255, 255, 100), 0.06)

        # Screen shake
        self.shake_timer = SHAKE_DURATION

    def _register_miss(self, mx, my):
        self.combo   = 0
        self.misses += 1
        self.score  += SCORE_MISS
        self.sounds.play('miss')

        self.particles.extend(spawn_miss_particles(mx, my, PARTICLE_COUNT_MISS))
        self.popups.append(ScorePopup(mx, my - 20, SCORE_MISS, (255, 60, 60)))
        self.ui.trigger_flash((255, 0, 0), 0.04)

    # ─── Update ───────────────────────────────────────────────────────────────

    def update(self, dt):
        self.ui.update(dt)

        if self.state == GameState.PLAYING:
            self._update_game(dt)

    def _update_game(self, dt):
        # ── Timer ─────────────────────────────────────────────────────────
        self.time_left -= dt
        if self.time_left <= 0:
            self.time_left = 0
            self._end_game()
            return

        # ── Difficulty ramp ───────────────────────────────────────────────
        self.diff_timer += dt
        if self.diff_timer >= DIFF_INTERVAL:
            self.diff_timer  -= DIFF_INTERVAL
            self.level       += 1
            self.target_speed = min(TARGET_SPEED_MAX,
                                    self.target_speed + DIFF_SPEED_STEP)
            self.spawn_rate   = max(TARGET_SPAWN_MIN,
                                    self.spawn_rate - DIFF_SPAWN_STEP)

        # ── Spawn targets ─────────────────────────────────────────────────
        self.spawn_timer += dt

        if self.spawn_timer >= self.spawn_rate:
            self.spawn_timer -= self.spawn_rate

            # Maintain max target limit (remove oldest if needed)
            if len(self.targets) >= TARGET_MAX_COUNT:
                self.targets.pop(0)

            # Create new target with slight speed variation
            spd = self.target_speed * random.uniform(0.8, 1.2)
            new_target = Target(spd)

            self.targets.append(new_target)

        # ── Update targets ────────────────────────────────────────────────
        expired = []
        for t in self.targets:
            t.update(dt)
            if not t.alive and not t.hit:
                expired.append(t)

        for t in expired:
            self.score   += SCORE_EXPIRE
            self.combo    = 0
            self.targets.remove(t)
            self.sounds.play('expire')
            self.popups.append(ScorePopup(
                int(t.x), int(t.y) - 20, SCORE_EXPIRE, (180, 80, 80)))

        # Remove dead hit-animated targets
        self.targets = [t for t in self.targets if t.alive or t.hit]

        # ── Update particles ──────────────────────────────────────────────
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.alive]

        for p in self.popups:
            p.update(dt)
        self.popups = [p for p in self.popups if p.alive]

        # ── Screen shake ─────────────────────────────────────────────────
        if self.shake_timer > 0:
            self.shake_timer -= dt

            # Prevent negative or zero division issues
            progress = max(0.0, self.shake_timer / SHAKE_DURATION)
            mag = SHAKE_MAGNITUDE * progress

            # Safe integer range (fixes crash)
            m = max(1, int(mag))

            self.shake_offset = (
                random.randint(-m, m),
                random.randint(-m, m)
            )
        else:
            self.shake_offset = (0, 0)
    # ─── Draw ─────────────────────────────────────────────────────────────────

    def draw(self):
        if self.state == GameState.START:
            self.ui.draw_start_screen(self._last_mouse, self.high_score)
            # Show crosshair on start screen
            mx, my = self._last_mouse
            draw_crosshair(self.screen, mx, my,
                           CROSSHAIR_SIZE, CROSSHAIR_GAP,
                           (*C_ACCENT, 200), CROSSHAIR_THICK,
                           use_dda=self.use_dda)
            return

        if self.state == GameState.GAMEOVER:
            self.ui.draw_game_over(self.final_stats, self._last_mouse)
            mx, my = self._last_mouse
            draw_crosshair(self.screen, mx, my,
                           CROSSHAIR_SIZE, CROSSHAIR_GAP,
                           (*C_ACCENT2, 200), CROSSHAIR_THICK,
                           use_dda=self.use_dda)
            return

        # ── PLAYING state ─────────────────────────────────────────────────

        # Apply shake offset to a sub-surface
        ox, oy = self.shake_offset
        game_surf = pygame.Surface((SCREEN_W, SCREEN_H))

        # Background
        self.ui.screen = game_surf
        self.ui.draw_background()

        # Targets
        for t in self.targets:
            t.draw(game_surf)

        # Particles
        for p in self.particles:
            p.draw(game_surf)

        # Popups
        for p in self.popups:
            p.draw(game_surf)

        # Vignette
        self.ui.draw_vignette()

        # HUD (drawn last so it's on top, no shake)
        self.ui.draw_hud(
            score=self.score,
            time_left=self.time_left,
            hits=self.hits,
            total_shots=self.total_shots,
            level=self.level,
            use_dda=self.use_dda,
            combo=self.combo,
        )

        # Flash
        self.ui.draw_flash()

        # Blit game surface with shake offset
        self.ui.screen = self.screen
        self.screen.blit(game_surf, (ox, oy))

        # Crosshair (drawn directly on screen, no shake)
        mx, my = self._last_mouse
        # Colour changes based on combo
        if self.combo >= 5:
            ch_colour = C_ACCENT3
        elif self.combo >= 3:
            ch_colour = C_YELLOW
        else:
            ch_colour = C_ACCENT
        draw_crosshair(self.screen, mx, my,
                       CROSSHAIR_SIZE, CROSSHAIR_GAP,
                       ch_colour, CROSSHAIR_THICK,
                       use_dda=self.use_dda)
