"""Окно приложения и основной цикл Pygame."""

import pygame

from game.session import Session
from game.renderer import Renderer
from game.settings import FPS, HEIGHT, TITLE, WIDTH


class Game:
    """Запускать игровой цикл и обрабатывать клавиатуру."""

    def __init__(self, player_name="Rizze", difficulty="normal"):
        self.player_name = player_name
        self.session = Session(difficulty)
        self.running = False

    def handle_event(self, event):
        """Обработать запуск, паузу, перезапуск, выход и потерю фокуса."""
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.WINDOWFOCUSLOST:
            if self.session.state == "playing":
                self.session.toggle_pause()
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                if self.session.state in ("menu", "game_over"):
                    self.session.start()
                elif self.session.state == "paused":
                    self.session.toggle_pause()
            elif event.key == pygame.K_r and self.session.state == "game_over":
                self.session.start()
            elif event.key in (pygame.K_ESCAPE, pygame.K_p):
                if self.session.state in ("playing", "paused"):
                    self.session.toggle_pause()
                elif event.key == pygame.K_ESCAPE:
                    self.running = False

    def run(self):
        """Открыть окно, обновлять объекты и корректно завершить Pygame."""
        pygame.display.init()
        pygame.font.init()
        try:
            screen = pygame.display.set_mode((WIDTH, HEIGHT))
            pygame.display.set_caption(TITLE)
            renderer = Renderer(screen)
            clock = pygame.time.Clock()
            self.running = True
            while self.running:
                dt = min(clock.tick(FPS) / 1000, 0.05)
                for event in pygame.event.get():
                    self.handle_event(event)
                if not self.running:
                    break
                keys = pygame.key.get_pressed()
                direction = int(keys[pygame.K_DOWN] or keys[pygame.K_s]) - int(
                    keys[pygame.K_UP] or keys[pygame.K_w])
                self.session.update(dt, direction)
                renderer.draw(self.session, self.player_name)
                pygame.display.flip()
        finally:
            pygame.quit()
