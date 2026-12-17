"""Размеры окна, границы игровой области и палитра."""

TITLE = "Кромка орбиты"
WIDTH, HEIGHT = 960, 640
FPS = 60
FIELD_TOP, FIELD_BOTTOM = 92, 560
PLAYER_X = 156
PLAYER_SPEED = 330.0
BACKGROUND = (8, 15, 29)
PANEL = (15, 26, 43)
LINE = (36, 57, 78)
TEXT = (226, 237, 244)
MUTED = (140, 164, 183)
CYAN = (90, 225, 219)
AMBER = (255, 190, 101)
RED = (255, 117, 115)

# Скорость астероидов (пиксели/с), интервал появления (секунды).
DIFFICULTIES = {
    "easy": (190, 1.35),
    "normal": (250, 1.05),
    "hard": (320, 0.85),
}
DIFFICULTY_NAMES = {"easy": "Лёгкая", "normal": "Обычная", "hard": "Сложная"}
ACTION_RECT = (284, 335, 392, 54)
