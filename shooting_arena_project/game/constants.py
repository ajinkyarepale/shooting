"""
constants.py — Global configuration for 2D Shooting Arena
Developer 3 — UI/UX team
"""

# ── Window ────────────────────────────────────────────────────────────────────
SCREEN_W       = 1280
SCREEN_H       = 720
FPS            = 60
TITLE          = "2D Shooting Arena  |  GraphiX v1.0"
GAME_DURATION  = 60          # seconds

# ── Colours (dark neon palette) ───────────────────────────────────────────────
C_BG           = (10,  12,  20)
C_BG2          = (14,  18,  30)
C_GRID         = (22,  28,  45)
C_PANEL        = (18,  22,  38)
C_PANEL_BORDER = (40,  50,  80)

C_ACCENT       = (0,   200, 255)   # cyan
C_ACCENT2      = (255,  70, 120)   # pink
C_ACCENT3      = (80,  255, 160)   # green
C_YELLOW       = (255, 220,  50)
C_WHITE        = (230, 235, 255)
C_DIM          = (100, 110, 140)

C_TARGET_OUTER = (255,  70, 100)   # red ring
C_TARGET_MID   = (255, 180,  60)   # orange ring
C_TARGET_INNER = (255, 255, 100)   # yellow bull
C_TARGET_BULL  = (255, 255, 255)   # white centre dot

C_HIT_FLASH    = (255, 255, 180)
C_MISS         = (255,  50,  50)

# ── Target settings ───────────────────────────────────────────────────────────
TARGET_RADIUS_MIN   = 18
TARGET_RADIUS_MAX   = 38
TARGET_SPEED_BASE   = 60     # px / s
TARGET_SPEED_MAX    = 260
TARGET_SPAWN_RATE   = 1.5    # s between spawns (starts here, decreases)
TARGET_SPAWN_MIN    = 0.4
TARGET_MAX_COUNT    = 14
TARGET_LIFETIME     = 4.0    # s before auto-despawn

# ── Scoring ───────────────────────────────────────────────────────────────────
SCORE_HIT_BULL   = 50
SCORE_HIT_INNER  = 30
SCORE_HIT_OUTER  = 10
SCORE_MISS       = -5
SCORE_EXPIRE     = -3

# ── Crosshair ─────────────────────────────────────────────────────────────────
CROSSHAIR_SIZE   = 22
CROSSHAIR_GAP    = 6
CROSSHAIR_THICK  = 2

# ── Particles ─────────────────────────────────────────────────────────────────
PARTICLE_COUNT_HIT  = 28
PARTICLE_COUNT_MISS = 8
PARTICLE_LIFE       = 0.55   # s
PARTICLE_SPEED_MAX  = 320

# ── Screen shake ─────────────────────────────────────────────────────────────
SHAKE_DURATION   = 0.12
SHAKE_MAGNITUDE  = 6

# ── UI ────────────────────────────────────────────────────────────────────────
PANEL_H          = 72
FONT_TITLE       = 64
FONT_SCORE       = 42
FONT_LABEL       = 22
FONT_SMALL       = 16

# ── Difficulty ramp ───────────────────────────────────────────────────────────
DIFF_INTERVAL    = 8    # s between difficulty increases
DIFF_SPEED_STEP  = 18   # px/s added per interval
DIFF_SPAWN_STEP  = 0.08 # s subtracted from spawn rate per interval

# ── DDA vs Bresenham toggle ───────────────────────────────────────────────────
USE_DDA_CROSSHAIR = False   # press D in-game to toggle
