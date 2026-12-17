"""Окно приложения и основной цикл Pygame."""

import pygame

from game.player import Player
from game.renderer import Renderer
from game.settings import FPS, HEIGHT, TITLE, WIDTH


class Game:
    """Запускать игровой цикл и обрабатывать клавиатуру."""

    def run(self):
        """Открыть окно, обновлять объекты и корректно завершить Pygame."""
        pygame.display.init()
        pygame.font.init()
        try:
            screen = pygame.display.set_mode((WIDTH, HEIGHT))
            pygame.display.set_caption(TITLE)
            renderer = Renderer(screen)
            player = Player()
            clock = pygame.time.Clock()
            elapsed = 0.0
            running = True
            while running:
                dt = min(clock.tick(FPS) / 1000, 0.05)
                for event in pygame.event.get():
                    if event.type == pygame.QUIT or (
                        event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
                    ):
                        running = False
                keys = pygame.key.get_pressed()
                direction = int(keys[pygame.K_DOWN] or keys[pygame.K_s]) - int(
                    keys[pygame.K_UP] or keys[pygame.K_w])
                player.update(direction, dt)
                elapsed += dt
                renderer.draw(player, elapsed)
                pygame.display.flip()
        finally:
            pygame.quit()
