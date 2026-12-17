"""Отрисовка космического поля, корабля и интерфейса средствами Pygame."""

import random

import pygame

from game import settings as s


class Renderer:
    """Рисовать собственную векторную графику без внешних изображений."""

    def __init__(self, screen):
        self.screen = screen
        # DejaVu Sans поставляется вместе с Pygame и содержит кириллицу.
        self.fonts = {size: pygame.font.Font(pygame.font.match_font(
            "dejavusans,arial,segoeui"), size) for size in (14, 17, 22, 32, 48)}
        rng = random.Random(12)
        self.stars = [(rng.randrange(s.WIDTH), rng.randrange(s.FIELD_TOP + 8,
                       s.FIELD_BOTTOM - 8), rng.choice((1, 1, 2)))
                      for _ in range(90)]

    def text(self, value, position, size=17, color=s.TEXT, center=False):
        """Вывести текст с необязательным выравниванием по центру."""
        image = self.fonts[size].render(str(value), True, color)
        rect = image.get_rect(center=position) if center else image.get_rect(topleft=position)
        self.screen.blit(image, rect)

    def background(self, elapsed):
        """Нарисовать звёзды и контур далёкой планеты."""
        self.screen.fill(s.BACKGROUND)
        for x, y, radius in self.stars:
            px = round((x - elapsed * (12 + radius * 9)) % s.WIDTH)
            pygame.draw.circle(self.screen, (48, 73, 96), (px, y), radius)
        pygame.draw.circle(self.screen, (12, 24, 39), (825, 338), 158)
        pygame.draw.circle(self.screen, (24, 44, 60), (825, 338), 158, 1)
        pygame.draw.circle(self.screen, (18, 35, 51), (825, 338), 186, 1)
        pygame.draw.line(self.screen, s.LINE, (0, s.FIELD_TOP), (s.WIDTH, s.FIELD_TOP))
        pygame.draw.line(self.screen, s.LINE, (0, s.FIELD_BOTTOM), (s.WIDTH, s.FIELD_BOTTOM))

    def ship(self, player, elapsed=0):
        """Нарисовать корабль, кабину и пламя двигателя."""
        x, y = player.rect.center
        flame = 13 + int(elapsed * 24) % 9
        pygame.draw.polygon(self.screen, s.AMBER,
                            [(x - 23, y - 6), (x - 23 - flame, y), (x - 23, y + 6)])
        pygame.draw.polygon(self.screen, s.CYAN,
                            [(x + 24, y), (x - 24, y - 14), (x - 14, y), (x - 24, y + 14)])
        pygame.draw.polygon(self.screen, s.TEXT,
                            [(x + 17, y), (x - 12, y - 7), (x - 5, y), (x - 12, y + 7)])
        pygame.draw.circle(self.screen, s.BACKGROUND, (x + 2, y), 4)

    def draw(self, player, elapsed):
        """Показать прототип с управляемым кораблём."""
        self.background(elapsed)
        self.ship(player, elapsed)
        self.text("КРОМКА ОРБИТЫ", (28, 27), 22)
        self.text("ASTEROIDS / ПОЛЁТ", (710, 33), 14, s.CYAN)
        self.text("W / S или стрелки — движение вверх и вниз", (28, 588))
        self.text("Esc — выход", (770, 588), color=s.MUTED)
