"""CLI-приложение Task Tracker."""
from __future__ import annotations

import argparse
import json
import logging
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from tasktracker import __version__  # noqa: E402
from tasktracker.analyzers import TaskBoard  # noqa: E402
from tasktracker.decorators import log_calls  # noqa: E402
from tasktracker.factories import (  # noqa: E402
    create_deadline_filter, create_priority_filter, create_status_filter,
)
from tasktracker.pipeline import TaskPipeline  # noqa: E402

Task = dict[str, Any]
LOG_PATH = ROOT / "data" / "app.log"


def write_log(level: str, message: str) -> None:
    """Добавить запись в журнал с временной меткой."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with LOG_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(f"[{timestamp}] [{level}] {message}\\n")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разобрать аргументы командной строки."""
    parser = argparse.ArgumentParser(description="Фильтрация и анализ задач из JSON-файла.")
    parser.add_argument("-i", "--input", required=True, help="Путь к входному JSON-файлу")
    parser.add_argument("-o", "--output", default="data/output.json", help="Путь к выходному JSON-файлу")
    parser.add_argument("-m", "--mode", choices=("process", "analyze", "stats"), default="process", help="Режим: фильтрация, анализ или статистика")
    parser.add_argument("-v", "--verbose", action="store_true", help="Показывать подробности каждого шага")
    parser.add_argument("--min-priority", type=int, default=None, help="Минимальный приоритет задачи")
    parser.add_argument("--status", type=str, default=None, help="Оставить задачи с указанным статусом")
    parser.add_argument("--days-left", type=int, default=None, help="Максимум дней до дедлайна")
    return parser.parse_args(argv)


def build_filters(args: argparse.Namespace) -> list[Any]:
    filters: list[Any] = []
    if args.min_priority is not None:
        filters.append(create_priority_filter(args.min_priority))
    if args.status is not None:
        filters.append(create_status_filter(args.status))
    if args.days_left is not None:
        filters.append(create_deadline_filter(args.days_left))
    return filters


def load_data(path: Path) -> list[Task]:
    """Загрузить JSON-массив задач; пустой файл трактовать как пустой список."""
    if not path.exists():
        raise FileNotFoundError(f"Входной файл не найден: {path}")
    if not path.is_file():
        raise IsADirectoryError(f"Указанный путь не является файлом: {path}")
    content = path.read_text(encoding="utf-8")
    if not content.strip():
        print("[WARNING] Входной файл пуст — продолжаю с пустым списком задач.")
        write_log("WARNING", f"Пустой входной файл: {path}")
        return []
    try:
        data = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Некорректный JSON: {exc}") from exc
    if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
        raise ValueError("Ожидается JSON-массив объектов задач (list[dict]).")
    return data


def save_data(path: Path, data: list[Task]) -> None:
    """Создать родительские папки и сохранить список задач в JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")


def mode_process(data: list[Task], args: argparse.Namespace) -> list[Task]:
    """Применить фильтры через класс-конвейер."""
    filters = build_filters(args)
    if not filters:
        print("[WARNING] Фильтры не заданы — возвращаю исходные данные.")
        write_log("WARNING", "Фильтры не заданы; данные не изменены")
        return data
    for filter_func in filters:
        write_log("INFO", f"Применён фильтр: {filter_func.__name__}")
    return TaskPipeline(filters).process(data, verbose=args.verbose)


def mode_analyze(data: list[Task], args: argparse.Namespace) -> list[Task]:
    """Применить фильтры через TaskBoard и показать историю операций."""
    board = TaskBoard(data)
    filters = build_filters(args)
    if not filters:
        print("[WARNING] Фильтры не заданы — анализирую исходные данные.")
    for filter_func in filters:
        board(filter_func)
        write_log("INFO", f"Анализатор применил: {filter_func.__name__}; осталось {len(board)}")
        if args.verbose:
            print(f"[ANALYZE] {filter_func.__name__}: осталось {len(board)} задач")
    print(f"История операций: {board.history()}")
    print(f"Количество задач: {len(board)}")
    return board.tasks


def mode_stats(data: list[Task]) -> list[Task]:
    """Вывести предметную статистику по задачам."""
    statuses = Counter(str(task.get("status", "не указан")) for task in data)
    priorities = [task.get("priority") for task in data if isinstance(task.get("priority"), (int, float))]
    urgent = sum(1 for task in data if task.get("deadline_days", task.get("days_left", 0)) <= 7)
    print(f"Всего задач: {len(data)}")
    print(f"Распределение по статусам: {dict(statuses)}")
    print(f"Диапазон приоритетов: {(min(priorities), max(priorities)) if priorities else 'нет данных'}")
    print(f"Дедлайн в ближайшие 7 дней: {urgent}")
    return data


def main(argv: list[str] | None = None) -> int:
    """Точка входа; возвращает код завершения по требованиям задания."""
    args = parse_args(argv)
    write_log("INFO", f"Запуск task-tracker-cli версии {__version__}")
    write_log("INFO", f"Аргументы: {vars(args)}")
    input_path = Path(args.input)
    output_path = Path(args.output)
    try:
        data = load_data(input_path)
    except (FileNotFoundError, IsADirectoryError, PermissionError) as exc:
        print(f"Ошибка чтения: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 1
    except ValueError as exc:
        print(f"Ошибка формата данных: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 3
    except OSError as exc:
        print(f"Ошибка чтения файла: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 1

    write_log("INFO", f"Загружен файл: {input_path} ({len(data)} задач)")
    if args.verbose:
        print(f"Загружено задач: {len(data)}")
    try:
        if args.mode == "process":
            result = mode_process(data, args)
        elif args.mode == "analyze":
            result = mode_analyze(data, args)
        else:
            result = mode_stats(data)
        save_data(output_path, result)
    except PermissionError as exc:
        print(f"Ошибка записи: нет прав на запись: {exc}", file=sys.stderr)
        write_log("ERROR", f"Ошибка записи: {exc}")
        return 2
    except OSError as exc:
        print(f"Ошибка файловой системы: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 2
    except (TypeError, KeyError) as exc:
        print(f"Ошибка обработки данных: {exc}", file=sys.stderr)
        write_log("ERROR", str(exc))
        return 3
    write_log("INFO", f"Сохранён файл: {output_path} ({len(result)} задач)")
    write_log("INFO", "Работа завершена успешно")
    print(f"Готово: {len(result)} задач сохранено в {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
