"""Проверки JSON, кириллицы и сохранности истории при ошибках."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from game.results import ResultStore


class ResultTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "results" / "results.json"
        self.store = ResultStore(self.path)

    def test_new_file_and_multiple_records(self):
        self.assertEqual(self.store.load(), [])
        self.store.append({"player": "Андрей", "score": 10})
        self.store.append({"player": "Rizze", "score": 20})
        self.assertEqual(len(self.store.load()), 2)
        self.assertEqual(self.store.load()[0]["player"], "Андрей")
        self.assertIn("Андрей", self.path.read_text(encoding="utf-8"))
        self.assertEqual(list(self.path.parent.glob("*.tmp")), [])

    def test_corrupt_file_is_preserved(self):
        self.path.parent.mkdir()
        for content in [b'{bad json', b'\xff\xfe', b'{}', b'[1]']:
            with self.subTest(content=content):
                self.path.write_bytes(content)
                with self.assertRaises(ValueError):
                    self.store.append({"score": 10})
                self.assertEqual(self.path.read_bytes(), content)

    def test_failed_replace_preserves_previous_records(self):
        self.store.append({"score": 10})
        before = self.path.read_bytes()
        with patch.object(Path, "replace", side_effect=PermissionError("Запись запрещена")):
            with self.assertRaises(PermissionError):
                self.store.append({"score": 20})
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(list(self.path.parent.glob("*.tmp")), [])

    def test_failed_serialization_preserves_previous_records(self):
        self.store.append({"score": 10})
        with self.assertRaises(ValueError):
            self.store.append({"duration_seconds": float("nan")})
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8")), [{"score": 10}])
        self.assertEqual(list(self.path.parent.glob("*.tmp")), [])
