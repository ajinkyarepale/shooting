"""
=============================================================================
  graphics_algorithms.py — Core Computer Graphics Primitives
=============================================================================
  Developer 1 — Graphics Algorithms Team

  Implements:
    1. Midpoint Circle Algorithm  (Bresenham's circle variant)
    2. Bresenham's Line Algorithm
    3. DDA (Digital Differential Analyzer) Line Algorithm
    4. Manual pixel-plot helpers

  All drawing is done by manually setting pixels on a pygame.Surface using
  Surface.set_at(pixel, colour) — no pygame.draw.circle / draw.line used
  for the algorithm demonstrations.
=============================================================================
"""

import pygame
import math


# ─────────────────────────────────────────────────────────────────────────────
#  LOW-LEVEL PIXEL HELPER
# ─────────────────────────────────────────────────────────────────────────────

def plot_pixel(surface: pygame.Surface, x: int, y: int, colour: tuple) -> None:
    """
    Plot a single pixel at (x, y) on *surface*.
    Performs viewport clipping before writing to avoid out-of-bounds errors.
    """
    w, h = surface.get_size()
    if 0 <= x < w and 0 <= y < h:
        surface.set_at((x, y), colour)


def plot_thick_pixel(surface: pygame.Surface, x: int, y: int,
                     colour: tuple, thickness: int = 1) -> None:
    """
    Plot a square 'thick pixel' centred at (x, y).
    Used to give lines and circles a visible stroke width.
    """
    half = thickness // 2
    for dx in range(-half, half + 1):
        for dy in range(-half, half + 1):
            plot_pixel(surface, x + dx, y + dy, colour)


# ─────────────────────────────────────────────────────────────────────────────
#  1. MIDPOINT CIRCLE ALGORITHM
# ─────────────────────────────────────────────────────────────────────────────

def midpoint_circle(surface: pygame.Surface,
                    cx: int, cy: int, radius: int,
                    colour: tuple, thickness: int = 1) -> None:
    """
    Midpoint Circle Algorithm (Bresenham circle variant).

    Theory:
      Starting at (0, r) the algorithm decides whether to move to
      (x+1, y) or (x+1, y-1) by evaluating the decision variable:

          d = 1 - r          (initial)

      At each step:
        if d < 0:  d += 2*x + 3          (move E)
        else:      d += 2*(x-y) + 5      (move SE), y -= 1
        x += 1

      The 8-fold symmetry of a circle is exploited: for every computed
      point (x, y) we plot 8 symmetric reflections simultaneously.

    Args:
        surface   – target pygame.Surface
        cx, cy    – circle centre (pixel coords)
        radius    – circle radius in pixels
        colour    – RGB(A) tuple
        thickness – stroke width in pixels
    """
    x = 0
    y = radius
    d = 1 - radius          # initial decision parameter

    _plot_circle_points(surface, cx, cy, x, y, colour, thickness)

    while x < y:
        if d < 0:
            # Choose East pixel (stay on same y level)
            d += 2 * x + 3
        else:
            # Choose South-East pixel (step y down by 1)
            d += 2 * (x - y) + 5
            y -= 1
        x += 1
        _plot_circle_points(surface, cx, cy, x, y, colour, thickness)


def _plot_circle_points(surface, cx, cy, x, y, colour, thickness):
    """
    Plot all 8 symmetric points for one (x,y) octant offset.

    The 8 reflections are obtained by swapping x↔y and negating signs:
      ( x,  y), (-x,  y), ( x, -y), (-x, -y)
      ( y,  x), (-y,  x), ( y, -x), (-y, -x)
    """
    pts = [
        (cx + x, cy + y), (cx - x, cy + y),
        (cx + x, cy - y), (cx - x, cy - y),
        (cx + y, cy + x), (cx - y, cy + x),
        (cx + y, cy - x), (cx - y, cy - x),
    ]
    for px, py in pts:
        plot_thick_pixel(surface, px, py, colour, thickness)


def filled_midpoint_circle(surface: pygame.Surface,
                            cx: int, cy: int, radius: int,
                            colour: tuple) -> None:
    """
    Filled circle using horizontal scan-lines derived from Midpoint Circle.

    Instead of plotting 8 individual points we draw a horizontal line
    segment between symmetric left/right boundary points at each y offset.
    This achieves solid fill without calling pygame.draw.
    """
    x = 0
    y = radius
    d = 1 - radius

    _fill_horizontal(surface, cx, cy, x, y, colour)

    while x < y:
        if d < 0:
            d += 2 * x + 3
        else:
            d += 2 * (x - y) + 5
            y -= 1
        x += 1
        _fill_horizontal(surface, cx, cy, x, y, colour)


def _fill_horizontal(surface, cx, cy, x, y, colour):
    """Draw two horizontal spans covering the circle interior at ±y and ±x."""
    w, h = surface.get_size()
    # Span at  cy ± y
    for py in (cy + y, cy - y):
        if 0 <= py < h:
            x0 = max(0, cx - x)
            x1 = min(w - 1, cx + x)
            for px in range(x0, x1 + 1):
                surface.set_at((px, py), colour)
    # Span at  cy ± x
    for py in (cy + x, cy - x):
        if 0 <= py < h:
            x0 = max(0, cx - y)
            x1 = min(w - 1, cx + y)
            for px in range(x0, x1 + 1):
                surface.set_at((px, py), colour)


# ─────────────────────────────────────────────────────────────────────────────
#  2. BRESENHAM'S LINE ALGORITHM
# ─────────────────────────────────────────────────────────────────────────────

def bresenham_line(surface: pygame.Surface,
                   x0: int, y0: int, x1: int, y1: int,
                   colour: tuple, thickness: int = 1) -> None:
    """
    Bresenham's Line Algorithm — integer-only rasterisation.

    Theory:
      For a line from (x0,y0) to (x1,y1):
        dx = |x1-x0|,  dy = |y1-y0|
        error = dx - dy    (cumulative error term)

      At each step we advance along the major axis. The decision variable
      'error' determines whether to also step along the minor axis:
        if 2*error > -dy : error -= dy ; x += sx
        if 2*error <  dx : error += dx ; y += sy

      No floating-point arithmetic — only integer adds and bit-shifts.

    Args:
        surface         – target surface
        x0,y0 / x1,y1  – start / end pixel coords
        colour          – RGB tuple
        thickness       – stroke width
    """
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy

    while True:
        plot_thick_pixel(surface, x0, y0, colour, thickness)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0  += sx
        if e2 < dx:
            err += dx
            y0  += sy


# ─────────────────────────────────────────────────────────────────────────────
#  3. DDA LINE ALGORITHM  (toggle comparison with Bresenham)
# ─────────────────────────────────────────────────────────────────────────────

def dda_line(surface: pygame.Surface,
             x0: int, y0: int, x1: int, y1: int,
             colour: tuple, thickness: int = 1) -> None:
    """
    DDA (Digital Differential Analyzer) Line Algorithm.

    Theory:
      Divides the line into *steps* equal to max(|dx|, |dy|).
      The increments per step are:
          x_inc = dx / steps
          y_inc = dy / steps

      Each iteration adds these fractional increments and rounds to
      the nearest integer pixel. Unlike Bresenham, DDA uses floating-
      point arithmetic — included here for academic comparison.

    Args:
        surface         – target surface
        x0,y0 / x1,y1  – start / end pixel coords
        colour          – RGB tuple
        thickness       – stroke width
    """
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy))

    if steps == 0:
        plot_thick_pixel(surface, x0, y0, colour, thickness)
        return

    x_inc = dx / steps
    y_inc = dy / steps

    x = float(x0)
    y = float(y0)

    for _ in range(int(steps) + 1):
        plot_thick_pixel(surface, round(x), round(y), colour, thickness)
        x += x_inc
        y += y_inc


# ─────────────────────────────────────────────────────────────────────────────
#  CROSSHAIR RENDERER
# ─────────────────────────────────────────────────────────────────────────────

def draw_crosshair(surface: pygame.Surface,
                   cx: int, cy: int,
                   size: int, gap: int,
                   colour: tuple, thickness: int = 2,
                   use_dda: bool = False) -> None:
    """
    Draw a tactical crosshair using Bresenham (default) or DDA algorithm.

    The crosshair consists of 4 line segments around a central gap,
    plus a small circle (midpoint algorithm) at the centre.

    Crosshair anatomy:
        ──── gap ──── centre ──── gap ────
      Each arm starts at `gap` pixels from centre and ends at `gap+size`.

    Args:
        use_dda – if True, use DDA instead of Bresenham (press D to toggle)
    """
    line_fn = dda_line if use_dda else bresenham_line

    # Horizontal arms
    line_fn(surface, cx - size - gap, cy, cx - gap, cy, colour, thickness)
    line_fn(surface, cx + gap,        cy, cx + size + gap, cy, colour, thickness)

    # Vertical arms
    line_fn(surface, cx, cy - size - gap, cx, cy - gap, colour, thickness)
    line_fn(surface, cx, cy + gap,        cx, cy + size + gap, colour, thickness)

    # Centre dot — tiny midpoint circle
    midpoint_circle(surface, cx, cy, 2, colour, 1)

    # Corner tick marks (45-degree lines for style)
    diag = int(size * 0.45)
    d = gap + 4
    line_fn(surface, cx - d,      cy - d,      cx - d - diag, cy - d - diag, colour, 1)
    line_fn(surface, cx + d,      cy - d,      cx + d + diag, cy - d - diag, colour, 1)
    line_fn(surface, cx - d,      cy + d,      cx - d - diag, cy + d + diag, colour, 1)
    line_fn(surface, cx + d,      cy + d,      cx + d + diag, cy + d + diag, colour, 1)


# ─────────────────────────────────────────────────────────────────────────────
#  TARGET RENDERER
# ─────────────────────────────────────────────────────────────────────────────

def draw_target(surface: pygame.Surface,
                cx: int, cy: int, radius: int,
                colours: list, scale: float = 1.0) -> None:
    """
    Draw a multi-ring archery-style target using Midpoint Circle Algorithm.

    Transformation — Scaling:
      All radii are multiplied by `scale` before rendering.
      This implements a uniform scale transformation around the target centre.
      Used for spawn-in and hit-feedback animations.

    Rings (outer→inner):
      ring 0 – filled background (darkest)
      ring 1 – outer coloured ring
      ring 2 – mid ring
      ring 3 – inner bull
      ring 4 – white centre point

    Args:
        colours – list of 5 ring colours (outer to inner)
        scale   – uniform scale factor (1.0 = normal size)
    """
    r = max(1, int(radius * scale))

    # Filled rings using midpoint circle (inner filled circles overwrite outer)
    filled_midpoint_circle(surface, cx, cy, r,             colours[0])   # base fill
    filled_midpoint_circle(surface, cx, cy, int(r * 0.80), colours[1])
    filled_midpoint_circle(surface, cx, cy, int(r * 0.58), colours[2])
    filled_midpoint_circle(surface, cx, cy, int(r * 0.36), colours[3])
    filled_midpoint_circle(surface, cx, cy, int(r * 0.14), colours[4])

    # Outline rings drawn with midpoint algorithm strokes
    midpoint_circle(surface, cx, cy, r,             (0, 0, 0),       2)
    midpoint_circle(surface, cx, cy, int(r * 0.80), (0, 0, 0, 120),  1)
    midpoint_circle(surface, cx, cy, int(r * 0.58), (0, 0, 0, 120),  1)
    midpoint_circle(surface, cx, cy, int(r * 0.36), (0, 0, 0, 120),  1)


# ─────────────────────────────────────────────────────────────────────────────
#  GLOW / BLOOM EFFECT
# ─────────────────────────────────────────────────────────────────────────────

def draw_glow_circle(surface: pygame.Surface,
                     cx: int, cy: int, radius: int,
                     colour: tuple, layers: int = 5) -> None:
    """
    Approximate glow by drawing concentric circles with decreasing alpha.
    Uses midpoint circle algorithm for each layer.

    This simulates additive bloom — a common real-time graphics technique.
    """
    r, g, b = colour[:3]
    for i in range(layers, 0, -1):
        alpha = int(55 * (i / layers))
        r_offset = radius + i * 3
        glow_surf = pygame.Surface((r_offset * 2 + 2, r_offset * 2 + 2),
                                   pygame.SRCALPHA)
        midpoint_circle(glow_surf, r_offset + 1, r_offset + 1, r_offset,
                        (r, g, b, alpha), 2)
        surface.blit(glow_surf, (cx - r_offset - 1, cy - r_offset - 1))
