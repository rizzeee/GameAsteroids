"""Движение астероида и проверка контакта с кораблём."""


class Asteroid:
    """Круглый астероид, летящий справа налево с постоянной скоростью."""

    def __init__(self, x, y, radius, speed):
        self.x, self.y = x, y
        self.radius = radius
        self.speed = speed

    def update(self, dt):
        """Продвинуть астероид за dt секунд."""
        self.x -= self.speed * dt

    @property
    def offscreen(self):
        """Полностью ли астероид покинул левую границу окна."""
        return self.x + self.radius < 0

    def collides(self, rect):
        """Проверить контакт круга с прямоугольником корабля.

        Находим ближайшую к центру круга точку прямоугольника. В отличие
        от сравнения двух прямоугольников, пустые углы не дают столкновения.
        """
        nearest_x = max(rect.left, min(self.x, rect.right))
        nearest_y = max(rect.top, min(self.y, rect.bottom))
        return ((self.x - nearest_x) ** 2 + (self.y - nearest_y) ** 2
                <= self.radius ** 2)
