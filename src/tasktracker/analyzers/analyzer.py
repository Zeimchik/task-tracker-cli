"""Класс-анализатор TaskBoard из лабораторной работы №8."""
from collections.abc import Callable
from typing import Any

Task = dict[str, Any]


class TaskBoard:
    """Хранит задачи и историю применённых к ним фильтров."""
    def __init__(self, tasks: list[Task]) -> None:
        self._tasks = list(tasks)
        self._history: list[str] = []

    def __call__(self, filter_func: Callable[[list[Task]], list[Task]]) -> "TaskBoard":
        self._tasks = list(filter_func(self._tasks))
        self._history.append(getattr(filter_func, "__name__", "filter"))
        return self

    def __len__(self) -> int:
        return len(self._tasks)

    def __str__(self) -> str:
        preview = self._tasks[:3]
        return f"TaskBoard({len(self._tasks)} задач, первые 3: {preview})"

    def history(self) -> list[str]:
        """Вернуть копию истории операций."""
        return list(self._history)

    @property
    def tasks(self) -> list[Task]:
        """Вернуть текущие задачи."""
        return list(self._tasks)
