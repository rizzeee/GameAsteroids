"""Проверки точки входа, --help и отсутствующей зависимости."""

import builtins
from contextlib import redirect_stdout
from io import StringIO
import runpy
import sys
import unittest
from unittest.mock import patch

import main


class MainTests(unittest.TestCase):
    def test_arguments_reach_game(self):
        with patch("game.app.Game") as game:
            self.assertEqual(main.main(["--player", "Андрей", "--difficulty", "easy"]), 0)
        game.assert_called_once_with("Андрей", "easy")
        game.return_value.run.assert_called_once_with()

    def test_keyboard_interrupt(self):
        with patch("game.app.Game") as game, redirect_stdout(StringIO()):
            game.return_value.run.side_effect = KeyboardInterrupt
            self.assertEqual(main.main([]), 0)

    def test_missing_pygame(self):
        original = builtins.__import__
        def importing(name, *args, **kwargs):
            if name == "game.app":
                raise ModuleNotFoundError("pygame missing", name="pygame")
            return original(name, *args, **kwargs)
        with patch("builtins.__import__", side_effect=importing), redirect_stdout(StringIO()) as output:
            self.assertEqual(main.main([]), 1)
        self.assertIn("pip install", output.getvalue())

    def test_unrelated_import_error_is_not_hidden(self):
        original = builtins.__import__
        def importing(name, *args, **kwargs):
            if name == "game.app":
                raise ModuleNotFoundError("other missing", name="other")
            return original(name, *args, **kwargs)
        with patch("builtins.__import__", side_effect=importing), self.assertRaises(ModuleNotFoundError):
            main.main([])

    def test_script_guard(self):
        with patch.object(sys, "argv", ["main.py", "--help"]), redirect_stdout(StringIO()):
            with self.assertRaises(SystemExit) as error:
                runpy.run_module("main", run_name="__main__")
        self.assertEqual(error.exception.code, 0)
