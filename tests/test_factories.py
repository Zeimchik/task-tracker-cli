"""Дымовые тесты фабрик фильтров."""
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tasktracker.factories import create_priority_filter, create_status_filter, create_deadline_filter, create_pipeline

TASKS = [
    {"title": "A", "priority": 5, "status": "open", "deadline_days": 2},
    {"title": "B", "priority": 1, "status": "done", "deadline_days": 8},
]

class TestFactories(unittest.TestCase):
    def test_priority(self):
        self.assertEqual(len(create_priority_filter(3)(TASKS)), 1)
    def test_status(self):
        self.assertEqual(create_status_filter("open")(TASKS), [TASKS[0]])
    def test_deadline(self):
        self.assertEqual(create_deadline_filter(3)(TASKS), [TASKS[0]])
    def test_empty(self):
        self.assertEqual(create_priority_filter(3)([]), [])
    def test_pipeline(self):
        self.assertEqual(create_pipeline([create_priority_filter(3), create_status_filter("open")])(TASKS), [TASKS[0]])
