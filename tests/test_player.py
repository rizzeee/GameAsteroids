"""Проверки движения, границ и независимости от частоты кадров."""

import unittest

from game.player import Player
from game.settings import FIELD_BOTTOM, FIELD_TOP


class PlayerTests(unittest.TestCase):
    def test_bounds(self):
        player = Player()
        player.update(-1, 100)
        self.assertEqual(player.rect.top, FIELD_TOP)
        player.update(1, 100)
        self.assertEqual(player.rect.bottom, FIELD_BOTTOM)

    def test_frame_rate_independence(self):
        first, second = Player(), Player()
        for _ in range(30):
            first.update(1, 0.2 / 30)
        for _ in range(120):
            second.update(1, 0.2 / 120)
        self.assertAlmostEqual(first.y, second.y)

    def test_no_movement(self):
        player = Player()
        before = player.y
        player.update(0, 1)
        self.assertEqual(player.y, before)
