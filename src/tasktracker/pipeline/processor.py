"""Класс-конвейер TaskPipeline из лабораторной работы №8."""
from collections.abc import Callable, Iterator
from typing import Any

Task = dict[str, Any]
TaskFilter = Callable[[list[Task]], list[Task]]


class TaskPipeline:
    """Последовательно применяет фильтры к списку задач."""
    def __init__(self, filters: list[TaskFilter]) -> None:
        self._filters = list(filters)

    def process(self, tasks: list[Task], verbose: bool = False) -> list[Task]:
        current = list(tasks)
        for filter_func in self._filters:
            name = getattr(filter_func, "__name__", "filter")
            current = list(filter_func(current))
            if verbose:
                print(f"[PIPELINE] После '{name}': {current}")
        return current

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self) -> Iterator[TaskFilter]:
        return iter(self._filters)
