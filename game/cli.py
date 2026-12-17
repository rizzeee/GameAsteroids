"""Параметры запуска через argparse."""

import argparse

from game.settings import DIFFICULTIES


def player_name(value):
    """Проверить непустое имя длиной не больше 24 символов."""
    value = " ".join(value.split())
    if not value or len(value) > 24:
        raise argparse.ArgumentTypeError("имя должно содержать от 1 до 24 символов")
    return value


def parse_arguments(argv=None):
    """Разобрать имя игрока и сложность; argv позволяет тестировать CLI."""
    parser = argparse.ArgumentParser(description="Кромка орбиты: уклоняйся от астероидов.")
    parser.add_argument("--player", type=player_name, default="Rizze", help="имя игрока (1–24 символа)")
    parser.add_argument("--difficulty", choices=DIFFICULTIES, default="normal",
                        help="сложность: easy, normal или hard (по умолчанию normal)")
    return parser.parse_args(argv)
