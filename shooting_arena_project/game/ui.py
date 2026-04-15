"""
=============================================================================
  ui.py — User Interface Renderer
=============================================================================
  Developer 3 — UI/UX & Visual Effects Team

  Renders:
    • HUD panel (score, timer, accuracy, difficulty level)
    • Start screen with animated title
    • Game over screen with stats breakdown
    • Grid background
    • Algorithm toggle indicator
=============================================================================
"""

import math
import pygame
from .constants import *


def _font(size, bold=False):
    return pygame.font.SysFont("consolas,courier new,monospace", size, bold=bold)


class UIRenderer:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.W = SCREEN_W
        self.H = SCREEN_H

        # Font cache
        self._fonts = {}

        # Animation state
        self.title_anim  = 0.0
        self.btn_hover   = {}     # button name → hover amount 0..1
        self.flash_timer = 0.0
        self.flash_colour = C_ACCENT

    def font(self, size, bold=False):
        key = (size, bold)
        if key not in self._fonts:
            self._fonts[key] = pygame.font.SysFont(
                "consolas,courier new,monospace", size, bold=bold)
        return self._fonts[key]

    def update(self, dt):
        self.title_anim += dt
        if self.flash_timer > 0:
            self.flash_timer -= dt

    # ─── Background ──────────────────────────────────────────────────────────

    def draw_background(self):
        self.screen.fill(C_BG)
        self._draw_grid()

    def _draw_grid(self):
        """Draw subtle grid lines for depth / arena feel."""
        spacing = 60
        surf = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        for x in range(0, self.W, spacing):
            pygame.draw.line(surf, (*C_GRID, 180), (x, PANEL_H), (x, self.H))
        for y in range(PANEL_H, self.H, spacing):
            pygame.draw.line(surf, (*C_GRID, 180), (0, y), (self.W, y))
        # Highlight centre cross
        pygame.draw.line(surf, (*C_ACCENT, 25), (self.W//2, PANEL_H),
                         (self.W//2, self.H), 1)
        pygame.draw.line(surf, (*C_ACCENT, 25), (0, self.H//2),
                         (self.W, self.H//2), 1)
        self.screen.blit(surf, (0, 0))

    # ─── HUD Panel ───────────────────────────────────────────────────────────

    def draw_hud(self, score, time_left, hits, total_shots,
                 level, use_dda, combo=0):
        """Draw the top HUD panel with all game stats."""
        W, H = self.W, PANEL_H

        # Panel background
        panel = pygame.Surface((W, H + 2), pygame.SRCALPHA)
        panel.fill((*C_PANEL, 230))
        self.screen.blit(panel, (0, 0))

        # Top border line
        pygame.draw.line(self.screen, C_PANEL_BORDER, (0, H), (W, H), 2)

        # Animated accent bar below panel
        bar_w = int(W * (time_left / GAME_DURATION))
        colour = C_ACCENT3 if time_left > 15 else C_ACCENT2
        pygame.draw.rect(self.screen, colour, (0, H - 3, bar_w, 3))

        # ── Score ─────────────────────────────────────────────────────────
        self._hud_stat(40, H // 2, "SCORE", str(score),
                       C_YELLOW if score > 0 else C_ACCENT2,
                       large=True)

        # ── Timer ─────────────────────────────────────────────────────────
        tc = C_ACCENT3 if time_left > 15 else C_ACCENT2
        # Pulse when low
        if time_left <= 10:
            pulse = 0.5 + 0.5 * math.sin(self.title_anim * 8)
            r, g, b = tc
            tc = (int(r * pulse + 255 * (1 - pulse)),
                  int(g * pulse), int(b * pulse))
        mins = int(time_left) // 60
        secs = int(time_left) % 60
        self._hud_stat(W // 2, H // 2, "TIME",
                       f"{mins:02d}:{secs:02d}", tc, large=True)

        # ── Accuracy ─────────────────────────────────────────────────────
        acc = (hits / total_shots * 100) if total_shots > 0 else 0.0
        self._hud_stat(W - 280, H // 2, "ACCURACY",
                       f"{acc:.1f}%", C_ACCENT)

        # ── Shots ─────────────────────────────────────────────────────────
        self._hud_stat(W - 150, H // 2, "SHOTS",
                       f"{hits}/{total_shots}", C_WHITE)

        # ── Level ─────────────────────────────────────────────────────────
        self._hud_stat(W - 420, H // 2, "LEVEL",
                       str(level), C_ACCENT3)

        # ── Combo indicator ───────────────────────────────────────────────
        if combo >= 3:
            self._draw_combo(combo)

        # ── Algorithm label ───────────────────────────────────────────────
        algo = "DDA" if use_dda else "BRESENHAM"
        label = self.font(12)
        txt = label.render(f"CROSSHAIR: {algo}  [D] TOGGLE", True, C_DIM)
        self.screen.blit(txt, (self.W - txt.get_width() - 8, 5))

    def _hud_stat(self, x, y, label_txt, value_txt, colour, large=False):
        lf = self.font(FONT_SMALL)
        vf = self.font(FONT_SCORE if large else FONT_LABEL, bold=True)
        lbl = lf.render(label_txt, True, C_DIM)
        val = vf.render(value_txt, True, colour)
        self.screen.blit(lbl, (x - lbl.get_width() // 2,
                               y - lbl.get_height() - val.get_height() // 2 + 2))
        self.screen.blit(val, (x - val.get_width() // 2,
                               y - val.get_height() // 2 + 8))

    def _draw_combo(self, combo):
        """Show combo streak indicator with glow."""
        text = f"× {combo} COMBO!"
        colours = [C_ACCENT, C_ACCENT3, C_YELLOW, C_ACCENT2]
        cidx = min(combo - 3, len(colours) - 1)
        c = colours[cidx]
        pulse = 0.7 + 0.3 * math.sin(self.title_anim * 10)
        r, g, b = c
        c = (int(r * pulse), int(g * pulse), int(b * pulse))
        f = self.font(24, bold=True)
        surf = f.render(text, True, c)
        x = 220
        y = PANEL_H // 2 - surf.get_height() // 2
        self.screen.blit(surf, (x, y))

    # ─── Start Screen ─────────────────────────────────────────────────────────

    def draw_start_screen(self, mouse_pos, high_score=0):
        self.screen.fill(C_BG)
        self._draw_animated_bg()

        W, H = self.W, self.H
        t = self.title_anim

        # ── Title ─────────────────────────────────────────────────────────
        title_f = self.font(FONT_TITLE, bold=True)
        sub_f   = self.font(28)
        line1   = title_f.render("2D SHOOTING ARENA", True, C_WHITE)
        y_off   = math.sin(t * 1.2) * 6

        # Glowing cyan shadow
        shadow = title_f.render("2D SHOOTING ARENA", True, C_ACCENT)
        shadow.set_alpha(60)
        self.screen.blit(shadow,
                         (W//2 - line1.get_width()//2 + 3, H//4 + 3 + int(y_off)))
        self.screen.blit(line1, (W//2 - line1.get_width()//2, H//4 + int(y_off)))

        sub = sub_f.render("Computer Graphics Interactive System", True, C_DIM)
        self.screen.blit(sub, (W//2 - sub.get_width()//2, H//4 + 80 + int(y_off)))

        # ── Feature list ──────────────────────────────────────────────────
        features = [
            ("○", "Midpoint Circle Algorithm"),
            ("─", "Bresenham & DDA Line Algorithms"),
            ("↔", "2D Transformations (Translation · Scale)"),
            ("⬡", "Viewport Clipping · Particle System"),
        ]
        ff = self.font(18)
        fy = H // 2 - 30
        for icon, feat in features:
            alpha = int(200 + 55 * math.sin(t * 2 + fy * 0.02))
            surf = ff.render(f"  {icon}  {feat}", True, C_ACCENT)
            surf.set_alpha(alpha)
            self.screen.blit(surf, (W//2 - surf.get_width()//2, fy))
            fy += 32

        # ── High score ────────────────────────────────────────────────────
        if high_score > 0:
            hf = self.font(22, bold=True)
            hs = hf.render(f"HIGH SCORE: {high_score}", True, C_YELLOW)
            self.screen.blit(hs, (W//2 - hs.get_width()//2, H - 160))

        # ── Play button ───────────────────────────────────────────────────
        self._draw_button("PLAY", W//2, H - 100, mouse_pos, "play",
                          C_ACCENT, width=200, height=54)

        # ── Controls ─────────────────────────────────────────────────────
        cf = self.font(14)
        ctrl = cf.render("LMB: Shoot   |   D: Toggle Crosshair Algo   |   ESC: Quit",
                         True, C_DIM)
        self.screen.blit(ctrl, (W//2 - ctrl.get_width()//2, H - 40))

        # ── Team credit ───────────────────────────────────────────────────
        tf = self.font(13)
        credit = tf.render("Team GraphiX  ·  Computer Graphics Project  ·  2025",
                           True, C_PANEL_BORDER)
        self.screen.blit(credit, (W//2 - credit.get_width()//2, H - 18))

    def _draw_animated_bg(self):
        """Animated concentric rings on start screen."""
        t  = self.title_anim
        cx = self.W // 2
        cy = self.H // 2
        surf = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        for i in range(8):
            r_base = 60 + i * 80
            pulse  = math.sin(t * 0.8 + i * 0.7) * 20
            r      = int(r_base + pulse)
            alpha  = max(0, 30 - i * 3)
            pygame.draw.circle(surf, (*C_ACCENT, alpha), (cx, cy), r, 1)
        self.screen.blit(surf, (0, 0))

    # ─── Game Over Screen ─────────────────────────────────────────────────────

    def draw_game_over(self, stats: dict, mouse_pos):
        self.screen.fill(C_BG)
        self._draw_animated_bg()

        W, H = self.W, self.H
        t = self.title_anim

        # ── Title ─────────────────────────────────────────────────────────
        gof   = self.font(FONT_TITLE, bold=True)
        title = gof.render("GAME OVER", True, C_ACCENT2)
        self.screen.blit(title, (W//2 - title.get_width()//2, 60))

        # ── Stats panel ───────────────────────────────────────────────────
        panel_w, panel_h = 520, 320
        px = W//2 - panel_w//2
        py = 160
        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel.fill((*C_PANEL, 200))
        pygame.draw.rect(panel, C_PANEL_BORDER, (0, 0, panel_w, panel_h), 2)
        self.screen.blit(panel, (px, py))

        # Stats rows
        rows = [
            ("FINAL SCORE",   str(stats.get('score', 0)),     C_YELLOW),
            ("TARGETS HIT",   str(stats.get('hits', 0)),       C_ACCENT3),
            ("SHOTS FIRED",   str(stats.get('shots', 0)),      C_WHITE),
            ("ACCURACY",      f"{stats.get('accuracy', 0):.1f}%", C_ACCENT),
            ("BEST COMBO",    str(stats.get('best_combo', 0)), C_ACCENT2),
            ("MAX LEVEL",     str(stats.get('level', 1)),      C_DIM),
        ]
        sf  = self.font(22, bold=True)
        lf2 = self.font(18)
        row_h = panel_h // (len(rows) + 1)
        for i, (label, value, colour) in enumerate(rows):
            ry = py + row_h * (i + 1) - 12
            lt = lf2.render(label, True, C_DIM)
            vt = sf.render(value, True, colour)
            self.screen.blit(lt, (px + 30, ry))
            self.screen.blit(vt, (px + panel_w - vt.get_width() - 30, ry))
            # Separator
            if i < len(rows) - 1:
                pygame.draw.line(self.screen, C_PANEL_BORDER,
                                 (px + 20, ry + row_h - 4),
                                 (px + panel_w - 20, ry + row_h - 4), 1)

        # ── New high score badge ───────────────────────────────────────────
        if stats.get('new_high', False):
            hf    = self.font(30, bold=True)
            pulse = 0.6 + 0.4 * math.sin(t * 6)
            c     = (int(255), int(220 * pulse), 0)
            hs    = hf.render("★ NEW HIGH SCORE! ★", True, c)
            self.screen.blit(hs, (W//2 - hs.get_width()//2, py + panel_h + 20))

        # ── Buttons ───────────────────────────────────────────────────────
        self._draw_button("PLAY AGAIN", W//2 - 130, H - 90, mouse_pos,
                          "again", C_ACCENT3, width=200, height=52)
        self._draw_button("QUIT",       W//2 + 130, H - 90, mouse_pos,
                          "quit",  C_ACCENT2, width=200, height=52)

    # ─── Button ───────────────────────────────────────────────────────────────

    def _draw_button(self, text, cx, cy, mouse_pos,
                     name, colour, width=220, height=54):
        """Animated button with hover glow effect."""
        rect = pygame.Rect(cx - width//2, cy - height//2, width, height)
        mx, my = mouse_pos
        hovered = rect.collidepoint(mx, my)

        # Hover interpolation
        target = 1.0 if hovered else 0.0
        prev   = self.btn_hover.get(name, 0.0)
        self.btn_hover[name] = prev + (target - prev) * 0.18

        h = self.btn_hover[name]
        r, g, b = colour

        # Background
        bg_alpha = int(40 + h * 80)
        bg = pygame.Surface((width, height), pygame.SRCALPHA)
        bg.fill((r, g, b, bg_alpha))
        self.screen.blit(bg, rect.topleft)

        # Border
        border_colour = (int(r * (0.5 + h * 0.5)),
                         int(g * (0.5 + h * 0.5)),
                         int(b * (0.5 + h * 0.5)))
        pygame.draw.rect(self.screen, border_colour, rect, 2)

        # Glow
        if h > 0.1:
            glow = pygame.Surface((width + 20, height + 20), pygame.SRCALPHA)
            pygame.draw.rect(glow, (r, g, b, int(40 * h)),
                             (0, 0, width + 20, height + 20), 6)
            self.screen.blit(glow, (rect.x - 10, rect.y - 10))

        # Text
        scale = 1.0 + h * 0.05
        f     = self.font(int(22 * scale), bold=True)
        tc    = (int(200 + 55 * h),) * 3 if h < 0.5 else colour
        txt   = f.render(text, True, tc)
        self.screen.blit(txt, (cx - txt.get_width()//2,
                               cy - txt.get_height()//2))

        return hovered

    def check_button(self, name, mouse_pos, width=220, height=54, cx=None, cy=None):
        """Check if a known button is being hovered."""
        pass  # Handled externally by GameManager

    # ─── Flash overlay ────────────────────────────────────────────────────────

    def trigger_flash(self, colour, duration=0.08):
        self.flash_timer  = duration
        self.flash_colour = colour

    def draw_flash(self):
        if self.flash_timer > 0:
            alpha = int(80 * self.flash_timer / 0.08)
            surf  = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
            r, g, b = self.flash_colour[:3]
            surf.fill((r, g, b, min(alpha, 80)))
            self.screen.blit(surf, (0, 0))

    # ─── Vignette ─────────────────────────────────────────────────────────────

    def draw_vignette(self):
        """Subtle radial darkening at screen edges."""
        surf = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        for i in range(30):
            alpha = i * 3
            margin = i * 8
            pygame.draw.rect(surf, (0, 0, 0, alpha),
                             (margin, margin,
                              self.W - margin * 2, self.H - margin * 2),
                             4)
        self.screen.blit(surf, (0, 0))
