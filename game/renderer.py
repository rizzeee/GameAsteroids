"""Отрисовка космического поля, корабля и интерфейса средствами Pygame."""

import math
import random

import pygame

from game import settings as s


class Renderer:
    """Рисовать собственную векторную графику без внешних изображений."""

    def __init__(self, screen):
        self.screen = screen
        # Ищем установленный шрифт с кириллицей; при отсутствии — шрифт Pygame.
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
            pygame.draw.circle(self.screen, (95, 49, 100), (px, y), radius)
        pygame.draw.circle(self.screen, (28, 11, 34), (825, 338), 158)
        pygame.draw.circle(self.screen, (71, 31, 76), (825, 338), 158, 1)
        pygame.draw.circle(self.screen, (45, 20, 53), (825, 338), 186, 1)
        pygame.draw.line(self.screen, s.LINE, (0, s.FIELD_TOP), (s.WIDTH, s.FIELD_TOP))
        pygame.draw.line(self.screen, s.LINE, (0, s.FIELD_BOTTOM), (s.WIDTH, s.FIELD_BOTTOM))

    def ship(self, player, elapsed=0):
        """Нарисовать корабль, кабину и пламя двигателя."""
        x, y = player.rect.center
        flame = 13 + int(elapsed * 24) % 9
        pygame.draw.polygon(self.screen, s.AMBER,
                            [(x - 23, y - 6), (x - 23 - flame, y), (x - 23, y + 6)])
        pygame.draw.polygon(self.screen, s.ACCENT,
                            [(x + 24, y), (x - 24, y - 14), (x - 14, y), (x - 24, y + 14)])
        pygame.draw.polygon(self.screen, s.ACCENT_LIGHT,
                            [(x + 24, y), (x - 24, y - 14), (x - 14, y), (x - 24, y + 14)], 1)
        pygame.draw.polygon(self.screen, s.TEXT,
                            [(x + 17, y), (x - 12, y - 7), (x - 5, y), (x - 12, y + 7)])
        pygame.draw.circle(self.screen, s.BACKGROUND, (x + 2, y), 4)

    def asteroid(self, asteroid, elapsed):
        """Нарисовать камень с неровным контуром внутри круга столкновений."""
        x, y, radius = asteroid.x, asteroid.y, asteroid.radius
        points = []
        for i in range(10):
            angle = i * math.tau / 10 + elapsed * 0.3
            r = radius * (0.9 if i % 3 == 0 else 1)
            points.append((round(x + math.cos(angle) * r), round(y + math.sin(angle) * r)))
        pygame.draw.polygon(self.screen, (85, 73, 93), points)
        pygame.draw.polygon(self.screen, (158, 137, 166), points, 2)
        pygame.draw.circle(self.screen, (52, 39, 61),
                           (round(x - radius * 0.23), round(y - radius * 0.2)), max(3, radius // 4))

    def difficulty_selector(self, selected):
        """Показать три режима и выделить выбор для следующего полёта."""
        for number, (difficulty, rect) in enumerate(s.DIFFICULTY_RECTS.items(), 1):
            button = pygame.Rect(rect)
            active = difficulty == selected
            pygame.draw.rect(self.screen, s.ACCENT if active else (50, 21, 53),
                             button, border_radius=8)
            pygame.draw.rect(self.screen, s.ACCENT_LIGHT if active else s.LINE,
                             button, 1, border_radius=8)
            self.text(f"{number} / {s.DIFFICULTY_NAMES[difficulty]}", button.center,
                      17, s.TEXT, center=True)
        self.text(s.DIFFICULTY_DESCRIPTIONS[selected], (480, 355), 17,
                  s.MUTED, center=True)

    def overlay(self, label, title, subtitle, action, detail, selected=None):
        """Показать карточку меню, паузы или результата поверх поля."""
        shade = pygame.Surface((s.WIDTH, s.FIELD_BOTTOM - s.FIELD_TOP), pygame.SRCALPHA)
        shade.fill((12, 3, 17, 205))
        self.screen.blit(shade, (0, s.FIELD_TOP))
        card = pygame.Rect(156, 126, 648, 412)
        pygame.draw.rect(self.screen, s.PANEL, card, border_radius=18)
        pygame.draw.rect(self.screen, s.LINE, card, 1, border_radius=18)
        pygame.draw.line(self.screen, s.ACCENT_LIGHT, (190, 158), (235, 158), 3)
        self.text(label, (252, 148), 14, s.ACCENT_LIGHT)
        self.text(title, (480, 207), 32, center=True)
        self.text(subtitle, (480, 251), 17, s.MUTED, center=True)
        if selected is not None:
            self.difficulty_selector(selected)
        button = pygame.Rect(s.ACTION_RECT)
        pygame.draw.rect(self.screen, s.ACCENT, button, border_radius=9)
        pygame.draw.rect(self.screen, s.ACCENT_LIGHT, button, 1, border_radius=9)
        self.text(action, button.center, 17, s.TEXT, center=True)
        self.text(detail, (480, 475), 14, s.MUTED, center=True)

    def draw(self, session, player_name, save_message="", selected_difficulty=None):
        """Нарисовать кадр с учётом текущего состояния партии."""
        self.background(session.elapsed)
        selected = selected_difficulty or session.difficulty
        for asteroid in session.asteroids:
            self.asteroid(asteroid, session.elapsed)
        self.ship(session.player, session.elapsed)
        pygame.draw.rect(self.screen, s.PANEL, (0, 0, s.WIDTH, s.FIELD_TOP))
        self.text("КРОМКА ОРБИТЫ", (28, 18), 22)
        self.text(f"Пилот: {player_name}", (28, 51), 14, s.MUTED)
        self.text("СЧЁТ", (460, 17), 14, s.MUTED)
        self.text(f"{session.score:04d}", (460, 39), 22, s.ACCENT_LIGHT)
        self.text("ПОЛЁТ", (610, 17), 14, s.MUTED)
        self.text(f"{session.elapsed:05.1f} с", (610, 39), 22)
        self.text("СЛОЖНОСТЬ", (780, 17), 14, s.MUTED)
        hud_difficulty = selected if session.state == "menu" else session.difficulty
        self.text(s.DIFFICULTY_NAMES[hud_difficulty], (780, 43), 17, s.AMBER)
        self.text("W / S / стрелки — движение", (28, 586), 17)
        self.text("P / Esc — пауза", (690, 586), 17, s.MUTED)
        self.text("ASTEROIDS  /  +10 за каждый пройденный астероид", (28, 615), 14, s.MUTED)
        if session.state == "menu":
            self.overlay("01 / НАЧАЛО МАРШРУТА", "Кромка орбиты",
                         "Выбери сложность перед полётом",
                         "ENTER  /  НАЧАТЬ ПОЛЁТ", "1 / 2 / 3 или мышь — выбор     •     Esc — выход", selected)
        elif session.state == "paused":
            self.overlay("ПОЛЁТ ПРИОСТАНОВЛЕН", "Пауза", "Корабль и астероиды ждут тебя.",
                         "ENTER  /  ПРОДОЛЖИТЬ", "P или Esc — продолжить     •     Закрыть окно — выход")
        elif session.state == "game_over":
            self.overlay("СИГНАЛ ПОТЕРЯН", "Полёт завершён",
                         f"Счёт: {session.score}   •   Время: {session.elapsed:.1f} с",
                         "ENTER  /  НОВЫЙ ПОЛЁТ", "1 / 2 / 3 — сложность     •     R — повторить     •     Esc — выход",
                         selected)
            if save_message:
                self.text(save_message, (480, 514), 14,
                          s.RED if "Ошибка" in save_message else s.ACCENT_LIGHT, center=True)
