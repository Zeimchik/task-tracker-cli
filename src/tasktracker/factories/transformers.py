"""Фабрики замыканий для фильтрации списка задач."""
from collections.abc import Callable
from typing import Any

Task = dict[str, Any]
TaskFilter = Callable[[list[Task]], list[Task]]


def create_priority_filter(min_priority: int) -> TaskFilter:
    """Создать фильтр задач с приоритетом не ниже min_priority."""
    def priority_filter(tasks: list[Task]) -> list[Task]:
        return [task for task in tasks if task.get("priority", 0) >= min_priority]
    return priority_filter


def create_status_filter(status: str) -> TaskFilter:
    """Создать фильтр задач с заданным статусом."""
    def status_filter(tasks: list[Task]) -> list[Task]:
        return [task for task in tasks if task.get("status") == status]
    return status_filter


def create_deadline_filter(days_left: int) -> TaskFilter:
    """Создать фильтр задач с дедлайном не позднее days_left дней."""
    def deadline_filter(tasks: list[Task]) -> list[Task]:
        return [task for task in tasks if task.get("deadline_days", task.get("days_left", 0)) <= days_left]
    return deadline_filter


def create_pipeline(filters: list[TaskFilter]) -> Callable[[list[Task]], list[Task]]:
    """Создать функцию-конвейер из последовательности фильтров."""
    selected_filters = list(filters)
    def pipeline(tasks: list[Task]) -> list[Task]:
        current = list(tasks)
        for filter_func in selected_filters:
            current = filter_func(current)
        return current
    return pipeline
