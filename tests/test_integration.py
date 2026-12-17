"""Проверки настоящего цикла и отрисовки с виртуальным видеодрайвером SDL."""

import os

# Тесты не открывают окно и не требуют аудиоустройства.
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch

import pygame

from game.app import Game
from game.asteroid import Asteroid
from game.renderer import Renderer
from game.session import Session
from game.settings import ACTION_RECT, HEIGHT, WIDTH
from tests.test_app import key


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "results.json"
        self.game = Game(results_path=self.path)

    def test_render_all_screens_and_messages(self):
        pygame.display.init()
        pygame.font.init()
        self.addCleanup(pygame.quit)
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        renderer = Renderer(screen)
        self.game.session.spawn()
        for state in ("menu", "playing", "paused", "game_over"):
            self.game.session.state = state
            for message in ("", "Результат сохранён", "Ошибка сохранения: подробности в консоли"):
                with self.subTest(state=state, message=message):
                    renderer.draw(self.game.session, "Ш" * 24, message)
                    self.assertNotEqual(screen.get_at((20, 20)), screen.get_at((20, 300)))
        for difficulty in ("easy", "normal", "hard"):
            self.game.session.state = "menu"
            renderer.draw(self.game.session, "Rizze", selected_difficulty=difficulty)

    def test_mouse_actions_and_unrelated_clicks(self):
        inside = pygame.Rect(ACTION_RECT).center
        def click(pos=inside, button=1):
            return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=button, pos=pos)
        self.game.handle_event(click((0, 0)))
        self.game.handle_event(click(button=3))
        self.assertEqual(self.game.session.state, "menu")
        self.game.handle_event(click())
        self.assertEqual(self.game.session.state, "playing")
        self.game.handle_event(click())
        self.assertEqual(self.game.attempt, 1)
        self.game.session.toggle_pause()
        self.game.handle_event(click())
        self.assertEqual(self.game.session.state, "playing")
        self.game.session.state = "game_over"
        self.game.handle_event(click())
        self.assertEqual(self.game.attempt, 2)

    def test_full_loop_collision_replay_and_exit(self):
        """Пройти все этапы в настоящем цикле: подменены только входные события."""
        frame = 0
        def events():
            nonlocal frame
            frame += 1
            if frame == 1:
                return [key(pygame.K_RETURN)]
            if frame == 2:
                return [key(pygame.K_p)]
            if frame == 3:
                return [key(pygame.K_SPACE)]
            if frame == 4:
                player = self.game.session.player
                self.game.session.asteroids = [Asteroid(player.rect.centerx, player.y, 20, 100)]
                return []
            if frame == 5:
                return [key(pygame.K_RETURN)]
            return [pygame.event.Event(pygame.QUIT)]
        with patch("pygame.event.get", side_effect=events):
            self.game.run()
        records = self.game.store.load()
        self.assertEqual([r["outcome"] for r in records], ["collision", "quit"])
        self.assertEqual([r["attempt"] for r in records], [1, 2])
        self.assertFalse(pygame.display.get_init())

    def test_close_window_without_starting(self):
        with patch("pygame.event.get", return_value=[pygame.event.Event(pygame.QUIT)]):
            self.game.run()
        self.assertFalse(self.path.exists())
        self.assertFalse(pygame.display.get_init())

    def test_initialization_failure_still_cleans_up(self):
        with patch("pygame.display.set_mode", side_effect=pygame.error("no display")):
            with self.assertRaises(pygame.error):
                self.game.run()
        self.assertFalse(pygame.display.get_init())

    def test_long_sessions_on_all_difficulties(self):
        """Прогнать разные траектории и генерацию препятствий без реального ожидания."""
        for difficulty in ("easy", "normal", "hard"):
            for seed in range(5):
                session = Session(difficulty, random.Random(seed))
                session.start()
                for frame in range(3600):
                    session.update(1 / 60, 1 if frame % 120 < 60 else -1)
                    self.assertGreaterEqual(session.player.rect.top, 92)
                    self.assertLessEqual(session.player.rect.bottom, 560)
                    if session.state == "game_over":
                        session.start()
                self.assertLess(len(session.asteroids), 20)
