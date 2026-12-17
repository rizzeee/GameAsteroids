"""Корабль игрока и движение в пределах игрового поля."""

import pygame

from game.settings import FIELD_BOTTOM, FIELD_TOP, PLAYER_SPEED, PLAYER_X


class Player:
    """Корабль с вещественной координатой для плавного движения."""

    def __init__(self):
        self.y = (FIELD_TOP + FIELD_BOTTOM) / 2
        self.width = 48
        self.height = 28

    @property
    def rect(self):
        """Вернуть прямоугольник столкновений в координатах окна."""
        return pygame.Rect(PLAYER_X - self.width // 2,
                           round(self.y) - self.height // 2,
                           self.width, self.height)

    def update(self, direction, dt):
        """Переместить корабль вверх (-1) или вниз (+1) за dt секунд."""
        self.y += max(-1, min(1, direction)) * PLAYER_SPEED * dt
        self.y = max(FIELD_TOP + self.height / 2,
                     min(FIELD_BOTTOM - self.height / 2, self.y))
