"""Проверки событий и сохранения результатов приложения."""

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pygame

from game.app import Game
from game.settings import DIFFICULTY_RECTS


def key(code):
    """Создать событие нажатия клавиши для проверки обработчика."""
    return pygame.event.Event(pygame.KEYDOWN, key=code)


class AppTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "results.json"
        self.game = Game("Андрей", "normal", self.path)

    def test_menu_does_not_save_result(self):
        self.game.save_result("quit")
        self.assertFalse(self.path.exists())

    def test_keyboard_and_focus(self):
        self.game.running = True
        self.game.handle_event(key(pygame.K_RETURN))
        self.assertEqual(self.game.session.state, "playing")
        self.game.handle_event(key(pygame.K_ESCAPE))
        self.assertEqual(self.game.session.state, "paused")
        self.game.handle_event(key(pygame.K_SPACE))
        self.game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
        self.assertEqual(self.game.session.state, "paused")
        self.game.handle_event(key(pygame.K_p))
        self.assertEqual(self.game.session.state, "playing")
        self.game.handle_event(key(pygame.K_a))
        self.assertEqual(self.game.session.state, "playing")
        self.game.handle_event(pygame.event.Event(pygame.QUIT))
        self.assertFalse(self.game.running)

    def test_result_saved_once_and_replay_saved_separately(self):
        self.game.start_session()
        self.game.session.score = 30
        self.game.session.elapsed = 12.34
        self.game.session.state = "game_over"
        self.game.save_result("collision")
        self.game.save_result("quit")
        first = self.game.store.load()
        self.assertEqual(len(first), 1)
        self.assertEqual(first[0]["score"], 30)
        self.assertEqual(first[0]["player"], "Андрей")
        self.assertEqual(first[0]["duration_seconds"], 12.34)
        self.game.handle_event(key(pygame.K_r))
        self.game.save_result("quit")
        self.assertEqual(len(self.game.store.load()), 2)
        self.assertEqual(self.game.store.load()[1]["attempt"], 2)

    def test_save_error_keeps_application_available(self):
        self.game.start_session()
        with patch.object(self.game.store, "append", side_effect=PermissionError("read-only")):
            with redirect_stderr(StringIO()) as output:
                self.game.save_result("collision")
        self.assertIn("Не удалось сохранить", output.getvalue())
        self.assertIn("Ошибка", self.game.save_message)
        self.assertEqual(self.game.session.state, "playing")

    def test_escape_from_menu_and_game_over(self):
        for state in ("menu", "game_over"):
            self.game.running = True
            self.game.session.state = state
            self.game.handle_event(key(pygame.K_ESCAPE))
            self.assertFalse(self.game.running)

    def test_keypad_enter_and_minimize(self):
        self.game.handle_event(key(pygame.K_KP_ENTER))
        self.assertEqual(self.game.session.state, "playing")
        self.game.handle_event(pygame.event.Event(pygame.WINDOWMINIMIZED))
        self.assertEqual(self.game.session.state, "paused")
        self.game.handle_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
        self.assertEqual(self.game.session.state, "paused")
        self.game.handle_event(key(pygame.K_KP_ENTER))
        self.assertEqual(self.game.session.state, "playing")

    def test_select_difficulty_with_numbers_and_mouse(self):
        for code, expected in ((pygame.K_1, "easy"), (pygame.K_KP2, "normal"),
                               (pygame.K_3, "hard")):
            self.game.handle_event(key(code))
            self.assertEqual(self.game.selected_difficulty, expected)
            self.assertEqual(self.game.session.state, "menu")
        for difficulty, rect in DIFFICULTY_RECTS.items():
            self.game.handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=pygame.Rect(rect).center))
            self.assertEqual(self.game.selected_difficulty, difficulty)
        self.game.handle_event(key(pygame.K_RETURN))
        self.assertEqual(self.game.session.difficulty, "hard")

    def test_difficulty_is_locked_during_flight_and_pause(self):
        self.game.start_session()
        for state in ("playing", "paused"):
            self.game.session.state = state
            self.game.handle_event(key(pygame.K_3))
            self.game.handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1,
                pos=pygame.Rect(DIFFICULTY_RECTS["easy"]).center))
            self.assertEqual(self.game.selected_difficulty, "normal")
            self.assertEqual(self.game.session.difficulty, "normal")

    def test_next_difficulty_does_not_change_previous_result(self):
        self.game.select_difficulty("easy")
        self.game.start_session()
        self.game.session.state = "game_over"
        self.game.select_difficulty("hard")
        self.game.save_result("collision")
        self.assertEqual(self.game.store.load()[0]["difficulty"], "easy")
        self.assertEqual(self.game.session.difficulty, "easy")
        self.game.handle_event(key(pygame.K_r))
        self.assertEqual(self.game.session.difficulty, "hard")
        self.game.save_result("quit")
        self.assertEqual(self.game.store.load()[1]["difficulty"], "hard")

    def test_cli_preselection_and_bad_difficulty(self):
        game = Game(difficulty="easy", results_path=self.path)
        self.assertEqual(game.selected_difficulty, "easy")
        game.start_session()
        self.assertEqual(game.session.difficulty, "easy")
        with self.assertRaises(ValueError):
            game.select_difficulty("unknown")
