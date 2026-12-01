# Task Tracker CLI

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Консольная утилита для фильтрации и анализа задач (Task Tracker) из JSON-файла.

- **Вариант:** 8 (ЛР №8: `Closure_2`)
- **Предметная область:** задачи (`list[dict]`).
- **Формат:** JSON выбран потому, что каждая задача содержит несколько именованных полей: `title`, `priority`, `status`, `deadline_days`.

## Структура

```text
task-tracker-cli/
├── main.py
├── data/
│   └── input.json
├── src/tasktracker/
│   ├── __init__.py
│   ├── factories/
│   ├── decorators/
│   ├── analyzers/
│   └── pipeline/
├── tests/
├── examples/
├── README.md
├── LICENSE
├── requirements.txt
└── .gitignore
```

## Требования и установка

Python 3.10 или новее. Внешние зависимости не требуются.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

## Запуск

Команды выполняются из корня проекта. При запуске из корня `main.py` сам добавляет `src` в путь импорта.

```bash
python main.py -i data/input.json -o data/output.json --mode process --min-priority 3 --status open --days-left 5
python main.py -i data/input.json --mode process --min-priority 4
python main.py -i data/input.json --mode analyze --status open -v
python main.py -i data/input.json --mode stats
python main.py --help
```

## Аргументы CLI

| Аргумент | Тип | Назначение |
|---|---|---|
| `-i`, `--input` | путь | обязательный входной JSON |
| `-o`, `--output` | путь | выходной файл (по умолчанию `data/output.json`) |
| `-m`, `--mode` | `process`, `analyze`, `stats` | режим работы |
| `-v`, `--verbose` | флаг | подробный вывод шагов обработки |
| `--min-priority` | integer | оставить задачи с приоритетом не ниже указанного |
| `--status` | string | оставить задачи с указанным статусом |
| `--days-left` | integer | оставить задачи с дедлайном не позднее указанного числа дней |

Если фильтры не указаны, данные возвращаются без изменений с предупреждением. В `analyze` выводится история применённых фильтров и число оставшихся задач. `stats` показывает общее число задач, распределение по статусам, диапазон приоритетов и число задач с дедлайном в ближайшие 7 дней.

## Формат входных данных

`data/input.json` — JSON-массив объектов. Пример:

```json
[
  {"title": "Исправить баг", "priority": 5, "status": "open", "deadline_days": 2},
  {"title": "Написать тесты", "priority": 3, "status": "open", "deadline_days": 7},
  {"title": "Сделать релиз", "priority": 4, "status": "done", "deadline_days": 1}
]
```

У каждого элемента ожидается объект JSON; используемые фильтрами поля `priority`, `status`, `deadline_days` необязательны так же, как в исходной ЛР8.

## Тесты

```bash
python -m unittest discover tests -v
```

## Автор

Укажите здесь ФИО и учебную группу перед сдачей.
