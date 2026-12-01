"""Дымовые тесты анализатора."""
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tasktracker.analyzers import TaskBoard
from tasktracker.factories import create_status_filter

class TestAnalyzer(unittest.TestCase):
    def test_history_and_length(self):
        board = TaskBoard([{"status": "open"}, {"status": "done"}])
        board(create_status_filter("open"))
        self.assertEqual(len(board), 1)
        self.assertEqual(board.history(), ["status_filter"])
    def test_history_is_copy(self):
        board = TaskBoard([])
        history = board.history()
        history.append("fake")
        self.assertEqual(board.history(), [])
