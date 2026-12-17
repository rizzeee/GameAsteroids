"""Проверки аргументов запуска без открытия окна."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import unittest

from game.cli import parse_arguments


class CliTests(unittest.TestCase):
    def test_defaults(self):
        args = parse_arguments([])
        self.assertEqual(args.player, "Rizze")
        self.assertEqual(args.difficulty, "normal")

    def test_custom_values(self):
        args = parse_arguments(["--player", "  Андрей  ", "--difficulty", "hard"])
        self.assertEqual(args.player, "Андрей")
        self.assertEqual(args.difficulty, "hard")

    def test_bad_arguments(self):
        for args in [["--player", " "], ["--player", "a" * 25],
                     ["--difficulty", "bad"], ["--unknown"], ["--player"]]:
            with self.subTest(args=args), redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as error:
                    parse_arguments(args)
                self.assertEqual(error.exception.code, 2)

    def test_help(self):
        output = StringIO()
        with redirect_stdout(output), self.assertRaises(SystemExit) as error:
            parse_arguments(["--help"])
        self.assertEqual(error.exception.code, 0)
        self.assertIn("--difficulty", output.getvalue())
