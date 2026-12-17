"""Точка входа в игру «Кромка орбиты»."""

from game.app import Game


def main():
    """Создать приложение и запустить игровой цикл."""
    Game().run()


if __name__ == "__main__":
    main()
