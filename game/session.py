"""Правила полёта, счёт и состояния партии без зависимости от окна."""

import random

from game.asteroid import Asteroid
from game.player import Player
from game.settings import DIFFICULTIES, FIELD_BOTTOM, FIELD_TOP, WIDTH


class Session:
    """Хранить одну партию: menu, playing, paused или game_over."""

    def __init__(self, difficulty="normal", rng=None):
        if difficulty not in DIFFICULTIES:
            raise ValueError("Неизвестная сложность")
        self.difficulty = difficulty
        self.rng = rng if rng is not None else random.Random()
        self.player = Player()
        self.asteroids = []
        self.elapsed = 0.0
        self.score = 0
        self.spawn_timer = 0.8
        self.state = "menu"

    def start(self):
        """Начать новую партию, сбросив все данные предыдущей."""
        self.player = Player()
        self.asteroids.clear()
        self.elapsed = 0.0
        self.score = 0
        self.spawn_timer = 0.8
        self.state = "playing"

    def toggle_pause(self):
        """Поставить активную партию на паузу или продолжить её."""
        if self.state == "playing":
            self.state = "paused"
        elif self.state == "paused":
            self.state = "playing"

    def spawn(self):
        """Создать астероид справа, оставив его внутри вертикальных границ."""
        base_speed, interval = DIFFICULTIES[self.difficulty]
        progress = min(self.elapsed / 90, 1)
        radius = self.rng.randint(17, 32)
        asteroid = Asteroid(
            WIDTH + radius,
            self.rng.uniform(FIELD_TOP + radius, FIELD_BOTTOM - radius),
            radius, base_speed * (1 + 0.45 * progress) * self.rng.uniform(0.9, 1.15))
        self.asteroids.append(asteroid)
        self.spawn_timer += interval * (1 - 0.22 * progress) * self.rng.uniform(0.85, 1.15)

    def update(self, dt, direction=0):
        """Обновить активную партию небольшими шагами.

        Шаг не больше 1/120 секунды предотвращает проскок астероида
        сквозь корабль. После зависания учитываем не больше 0.1 секунды,
        чтобы возвращение в окно не приводило к внезапному поражению.
        """
        remaining = max(0, min(dt, 0.1))
        while remaining > 1e-9 and self.state == "playing":
            step = min(remaining, 1 / 120)
            remaining -= step
            self.elapsed += step
            self.player.update(direction, step)
            for asteroid in self.asteroids:
                asteroid.update(step)
                if asteroid.collides(self.player.rect):
                    self.state = "game_over"
                    return
            survivors = []
            for asteroid in self.asteroids:
                if asteroid.offscreen:
                    self.score += 10
                else:
                    survivors.append(asteroid)
            self.asteroids = survivors
            self.spawn_timer -= step
            if self.spawn_timer <= 0:
                self.spawn()
