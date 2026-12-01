"""Дымовые тесты конвейера."""
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tasktracker.pipeline import TaskPipeline
from tasktracker.factories import create_status_filter

class TestPipeline(unittest.TestCase):
    def test_process_and_len(self):
        pipeline = TaskPipeline([create_status_filter("open")])
        result = pipeline.process([{"status": "open"}, {"status": "done"}])
        self.assertEqual(result, [{"status": "open"}])
        self.assertEqual(len(pipeline), 1)
    def test_iter(self):
        pipeline = TaskPipeline([create_status_filter("open")])
        self.assertEqual(len(list(iter(pipeline))), 1)
