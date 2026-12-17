# Кромка орбиты

Учебная игра на Python и Pygame по теме Asteroids.
Корабль будет уклоняться от астероидов, летящих справа налево.
Собственные название, палитра и векторная графика.

## Этап 1: окно и корабль

Готовы окно 960×640, фон, игровой цикл и плавное управление кораблём.
Корабль не выходит за границы игрового поля. W/S или стрелки — движение,
Esc — выход.

## Установка и запуск (CMD, Python 3.11)

```bat
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

## Проверки

```bat
.venv\Scripts\python.exe -m unittest discover -v
```

Материалы курса: лекции «Pygame», «ООП», «Git, циклы, импорт».
