"""Окно приложения и основной цикл Pygame."""

from datetime import datetime
import sys

import pygame

from game.session import Session
from game.renderer import Renderer
from game.results import DEFAULT_RESULTS, ResultStore
from game.settings import (ACCENT_LIGHT, ACTION_RECT, DIFFICULTIES, DIFFICULTY_RECTS,
                           FPS, HEIGHT, TITLE, WIDTH)


class Game:
    """Запускать игровой цикл и обрабатывать клавиатуру."""

    def __init__(self, player_name="Rizze", difficulty="normal", results_path=DEFAULT_RESULTS):
        self.player_name = player_name
        self.session = Session(difficulty)
        self.selected_difficulty = difficulty
        self.running = False
        self.store = ResultStore(results_path)
        self.attempt = 0
        self.save_attempted = False
        self.save_message = ""

    def start_session(self):
        """Начать следующую попытку и разрешить запись нового результата."""
        self.session.difficulty = self.selected_difficulty
        self.session.start()
        self.attempt += 1
        self.save_attempted = False
        self.save_message = ""

    def select_difficulty(self, difficulty):
        """Выбрать режим следующей партии в меню или после поражения.

        Сложность завершённой партии не меняется: JSON и статистика
        продолжают относиться к тому режиму, в котором игрок летел.
        """
        if difficulty not in DIFFICULTIES:
            raise ValueError("Неизвестная сложность")
        if self.session.state in ("menu", "game_over"):
            self.selected_difficulty = difficulty

    def save_result(self, outcome):
        """Один раз сохранить результат сыгранной партии или сообщить об ошибке."""
        if self.attempt == 0 or self.save_attempted:
            return
        self.save_attempted = True
        record = {
            "player": self.player_name,
            "finished_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "difficulty": self.session.difficulty,
            "score": self.session.score,
            "duration_seconds": round(self.session.elapsed, 3),
            "attempt": self.attempt,
            "outcome": outcome,
        }
        try:
            self.store.append(record)
            self.save_message = "Результат сохранён"
        except (OSError, ValueError) as error:
            self.save_message = "Ошибка сохранения: подробности в консоли"
            print(f"Не удалось сохранить результат: {error}", file=sys.stderr)

    def primary_action(self):
        """Выполнить действие центральной кнопки или клавиши Enter."""
        if self.session.state in ("menu", "game_over"):
            self.start_session()
        elif self.session.state == "paused":
            self.session.toggle_pause()

    def handle_event(self, event):
        """Обработать запуск, паузу, перезапуск, выход и потерю фокуса."""
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type in (pygame.WINDOWFOCUSLOST, pygame.WINDOWMINIMIZED):
            if self.session.state == "playing":
                self.session.toggle_pause()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                for difficulty, rect in DIFFICULTY_RECTS.items():
                    if pygame.Rect(rect).collidepoint(event.pos):
                        self.select_difficulty(difficulty)
                if pygame.Rect(ACTION_RECT).collidepoint(event.pos):
                    self.primary_action()
        elif event.type == pygame.KEYDOWN:
            difficulty_keys = {pygame.K_1: "easy", pygame.K_2: "normal", pygame.K_3: "hard",
                               pygame.K_KP1: "easy", pygame.K_KP2: "normal", pygame.K_KP3: "hard"}
            if event.key in difficulty_keys:
                self.select_difficulty(difficulty_keys[event.key])
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.primary_action()
            elif event.key == pygame.K_r and self.session.state == "game_over":
                self.start_session()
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
            icon = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.polygon(icon, ACCENT_LIGHT, [(30, 16), (2, 4), (8, 16), (2, 28)])
            pygame.display.set_icon(icon)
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
                if self.session.state == "game_over":
                    self.save_result("collision")
                renderer.draw(self.session, self.player_name, self.save_message,
                              self.selected_difficulty)
                pygame.display.flip()
        finally:
            self.save_result("collision" if self.session.state == "game_over" else "quit")
            pygame.quit()
