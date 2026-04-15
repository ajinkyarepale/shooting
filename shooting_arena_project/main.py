"""
=============================================================================
  2D SHOOTING ARENA — Computer Graphics Interactive System
=============================================================================
  Developed by Team GraphiX (3-member academic project)
    • Developer 1 – Graphics Algorithms (Midpoint Circle, Bresenham Line, DDA)
    • Developer 2 – Game Logic, Transformations, Clipping
    • Developer 3 – UI/UX, Particles, Sound, Animations
=============================================================================
"""

import pygame
import sys
from game.game_manager import GameManager
from game.constants import SCREEN_W, SCREEN_H, FPS, TITLE


def main():
    pygame.init()
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption(TITLE)

    # Set a custom window icon using midpoint circle pixels
    icon_surf = pygame.Surface((32, 32), pygame.SRCALPHA)
    icon_surf.fill((0, 0, 0, 0))
    pygame.draw.circle(icon_surf, (255, 80, 80), (16, 16), 12)
    pygame.draw.circle(icon_surf, (20, 20, 30), (16, 16), 6)
    pygame.draw.circle(icon_surf, (255, 80, 80), (16, 16), 2)
    pygame.display.set_icon(icon_surf)

    clock = pygame.time.Clock()
    manager = GameManager(screen)

    while True:
        dt = clock.tick(FPS) / 1000.0  # delta-time in seconds
        events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        manager.handle_events(events)
        manager.update(dt)
        manager.draw()

        pygame.display.flip()


if __name__ == "__main__":
    main()
