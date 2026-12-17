"""Чтение и безопасное сохранение истории партий в JSON."""

import json
from pathlib import Path
import tempfile

DEFAULT_RESULTS = Path(__file__).resolve().parents[1] / "results" / "results.json"


class ResultStore:
    """Добавлять результаты, сохраняя прежний файл при ошибке записи."""

    def __init__(self, path=DEFAULT_RESULTS):
        self.path = Path(path)

    def load(self):
        """Прочитать список партий; повреждённую историю не перезаписывать."""
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeError) as error:
            raise ValueError(f"Повреждён файл результатов: {self.path}") from error
        if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
            raise ValueError("Файл результатов должен содержать список объектов JSON")
        return data

    def append(self, record):
        """Записать обновлённый список через временный файл и замену.

        Исключения OSError и ValueError обрабатывает приложение: игра
        остаётся доступной даже при повреждении истории или запрете записи.
        """
        records = self.load()
        records.append(record)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                    dir=self.path.parent, prefix=self.path.name + ".", suffix=".tmp",
                    delete=False) as stream:
                temporary = Path(stream.name)
                json.dump(records, stream, ensure_ascii=False, indent=2, allow_nan=False)
                stream.write("\n")
            temporary.replace(self.path)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()
