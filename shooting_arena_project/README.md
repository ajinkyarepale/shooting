# 🎯 2D Shooting Arena
### Computer Graphics Interactive System

> A polished, academic-grade 2D shooting game demonstrating core **Computer Graphics algorithms** in Python + Pygame.
> Built as a team project to showcase graphics primitives, transformations, clipping, and real-time rendering.

---

## 📸 Screenshots

| Start Screen | Gameplay | Game Over |
|---|---|---|
| *(screenshot placeholder)* | *(screenshot placeholder)* | *(screenshot placeholder)* |

---

## 👥 Team — GraphiX

| Role | Developer | Responsibility |
|---|---|---|
| Developer 1 | Graphics Algorithms | Midpoint Circle, Bresenham Line, DDA Line |
| Developer 2 | Game Logic | Transformations, Clipping, Target AI |
| Developer 3 | UI/UX & Effects | Particles, Sound, Animations, HUD |

---

## 📐 Graphics Algorithms Implemented

### 1. Midpoint Circle Algorithm (`graphics_algorithms.py`)
- Used for **all target rendering** (no `pygame.draw.circle`)
- Exploits 8-fold symmetry for efficiency
- Decision variable: `d = 1 - r`, updated with integer arithmetic only
- Also implemented as **filled variant** using horizontal scan-lines

### 2. Bresenham's Line Algorithm
- Used for **crosshair rendering** (default)
- Integer-only incremental error computation
- Zero floating-point operations
- Handles all octants via sign variables `sx`, `sy`

### 3. DDA Line Algorithm (toggle comparison)
- Alternate crosshair algorithm (press **D** in-game)
- Floating-point incremental: `x += dx/steps`, `y += dy/steps`
- Included for direct academic comparison with Bresenham

### 4. Manual Pixel Plotting
- `plot_pixel()` / `plot_thick_pixel()` via `Surface.set_at()`
- All algorithm demonstrations bypass high-level pygame draw functions
- Particle effects use direct pixel blending (additive compositing)

---

## 🔄 Transformations

| Transformation | Where Applied |
|---|---|
| **Translation** | Target movement: `P' = P + V·dt` each frame |
| **Scaling (Uniform)** | Target spawn-in animation (0→1), hit feedback (1→1.6) |
| **Pulse / Wobble** | Subtle sine-based scale oscillation during idle |
| **Fade (Alpha)** | Targets fade out in last 20% of lifetime |

---

## ✂️ Clipping

- Playfield is bounded by `(0, PANEL_H)` → `(SCREEN_W, SCREEN_H)`
- Targets cannot exit the viewport — velocity is **reflected** at boundaries
- Particle positions are bounds-checked before pixel writes
- HUD panel acts as a hard clip zone (no shooting/spawning above it)

---

## ✨ Features

- 🎯 **Multi-ring targets** — Bullseye (50pts), Inner (30pts), Outer (10pts)
- 📈 **Difficulty ramp** — Speed and spawn rate increase every 8 seconds
- 💥 **Particle system** — Hit bursts, miss sparks, score popups
- 🔊 **Procedural sound** — All SFX generated with numpy waveforms (no audio files)
- 📳 **Screen shake** — Trauma-based shake on hit
- 🔀 **Algorithm toggle** — Press D to switch between Bresenham and DDA crosshair
- 🌟 **Combo system** — Bonus points for consecutive hits
- 🏆 **High score** — Tracked per session
- 🎨 **Dark neon UI** — 60 FPS, animated HUD, glow effects, vignette

---

## 🖥️ Setup & Installation

### Requirements
```
Python  >= 3.8
pygame  >= 2.0
numpy   >= 1.20   (optional — for sound effects)
```

### Install
```bash
pip install pygame numpy
```

### Run
```bash
cd shooting_arena
python main.py
```

---

## 🎮 Controls

| Input | Action |
|---|---|
| **Left Click** | Shoot at cursor position |
| **D** | Toggle crosshair algorithm (Bresenham ↔ DDA) |
| **ESC** | Quit game |
| **Mouse** | Aim (custom crosshair replaces system cursor) |

---

## 📁 Project Structure

```
shooting_arena/
├── main.py                    # Entry point, game loop
├── README.md                  # This file
└── game/
    ├── __init__.py
    ├── constants.py           # All configuration values
    ├── graphics_algorithms.py # Midpoint Circle, Bresenham, DDA, pixel plot
    ├── target.py              # Target entity, transformations, clipping
    ├── particles.py           # Particle system, score popups
    ├── sound.py               # Procedural SFX (numpy waveforms)
    ├── ui.py                  # HUD, start/end screens, buttons
    └── game_manager.py        # Game state machine, orchestration
```

---

## 🎓 Academic Context

This project was developed as a **Computer Graphics** course assignment demonstrating:
- Rasterisation algorithms (circle and line primitives)
- 2D affine transformations
- Viewport clipping
- Real-time rendering at 60 FPS
- Interactive game systems

All core graphics primitives are implemented **from scratch** using manual pixel operations, fulfilling the requirement to not rely solely on high-level drawing APIs.

---

## 📜 License

Academic use only. Team GraphiX © 2025.
