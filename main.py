"""Точка входа в игру «Кромка орбиты»."""

from game.cli import parse_arguments


def main(argv=None):
    """Прочитать параметры и запустить игру; вернуть код завершения."""
    args = parse_arguments(argv)
    try:
        from game.app import Game
    except ModuleNotFoundError as error:
        if error.name != "pygame":
            raise
        print("Не установлен Pygame. Выполните: python -m pip install -r requirements.txt")
        return 1
    try:
        Game(args.player, args.difficulty).run()
    except KeyboardInterrupt:
        print("\nИгра завершена.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
