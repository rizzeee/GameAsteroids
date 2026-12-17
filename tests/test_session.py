"""Проверки правил, счёта, столкновений, сложности и перезапуска."""

import random
import unittest
from unittest.mock import patch

from game.asteroid import Asteroid
from game.session import Session
from game.settings import FIELD_BOTTOM, FIELD_TOP, WIDTH


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.session = Session(rng=random.Random(42))
        self.session.start()

    def test_spawn_and_direction(self):
        self.session.spawn()
        rock = self.session.asteroids[0]
        self.assertGreater(rock.x, WIDTH)
        self.assertGreaterEqual(rock.y - rock.radius, FIELD_TOP)
        self.assertLessEqual(rock.y + rock.radius, FIELD_BOTTOM)
        x = rock.x
        self.session.update(0.05)
        self.assertLess(rock.x, x)

    def test_collision_ends_game(self):
        player = self.session.player
        self.session.asteroids = [Asteroid(player.rect.centerx, player.y, 20, 200)]
        self.session.update(0.01)
        self.assertEqual(self.session.state, "game_over")

    def test_empty_corner_does_not_collide(self):
        rect = self.session.player.rect
        rock = Asteroid(rect.right + 9, rect.bottom + 9, 10, 0)
        self.assertFalse(rock.collides(rect))
        rock.x = rect.right + 10
        rock.y = rect.centery
        self.assertTrue(rock.collides(rect))

    def test_fast_rock_cannot_skip_player(self):
        self.session.asteroids = [Asteroid(260, self.session.player.y, 20, 2000)]
        self.session.update(0.1)
        self.assertEqual(self.session.state, "game_over")

    def test_score_only_once(self):
        self.session.asteroids = [Asteroid(-30, 200, 20, 200)]
        self.session.update(0.05)
        self.session.update(0.05)
        self.assertEqual(self.session.score, 10)
        self.assertFalse(self.session.asteroids)

    def test_pause_freezes_everything(self):
        self.session.spawn()
        rock = self.session.asteroids[0]
        before = (self.session.elapsed, self.session.player.y, rock.x, self.session.spawn_timer)
        self.session.toggle_pause()
        self.session.update(10, -1)
        self.assertEqual(before, (self.session.elapsed, self.session.player.y,
                                 rock.x, self.session.spawn_timer))
        self.session.toggle_pause()
        self.session.update(0.05, -1)
        self.assertGreater(self.session.elapsed, 0)

    def test_restart_resets_game(self):
        self.session.score = 50
        self.session.elapsed = 20
        self.session.spawn()
        self.session.state = "game_over"
        self.session.start()
        self.assertEqual(self.session.state, "playing")
        self.assertEqual(self.session.score, 0)
        self.assertEqual(self.session.elapsed, 0)
        self.assertFalse(self.session.asteroids)

    def test_menu_and_game_over_are_frozen(self):
        for state in ("menu", "game_over"):
            self.session.state = state
            self.session.toggle_pause()
            self.session.update(0.1, 1)
            self.assertEqual(self.session.state, state)
            self.assertEqual(self.session.elapsed, 0)

    def test_difficulty_and_speed_cap(self):
        speeds = []
        for difficulty in ("easy", "normal", "hard"):
            session = Session(difficulty, random.Random(1))
            session.elapsed = 90
            session.spawn()
            speeds.append(session.asteroids[-1].speed)
            session.rng = random.Random(1)
            session.elapsed = 10000
            session.spawn()
            self.assertEqual(session.asteroids[-1].speed, speeds[-1])
        self.assertLess(speeds[0], speeds[1])
        self.assertLess(speeds[1], speeds[2])
        with self.assertRaises(ValueError):
            Session("unknown")

    def test_difficulties_have_obvious_speed_and_spawn_difference(self):
        speeds, counts = [], []
        # Одинаковое время и последовательность случайных чисел для всех режимов.
        for difficulty in ("easy", "normal", "hard"):
            session = Session(difficulty, random.Random(7))
            session.start()
            session.spawn()
            speeds.append(session.asteroids[0].speed)
            session.start()
            with patch("game.asteroid.Asteroid.collides", return_value=False):
                with patch.object(session, "spawn", wraps=session.spawn) as spawn:
                    for _ in range(150):
                        session.update(0.1)
                    counts.append(spawn.call_count)
        self.assertGreater(speeds[1], speeds[0] * 1.8)
        self.assertGreater(speeds[2], speeds[1] * 1.5)
        self.assertGreater(counts[1], counts[0] * 1.5)
        self.assertGreater(counts[2], counts[1] * 1.8)
