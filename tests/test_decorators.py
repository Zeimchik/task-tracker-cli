"""Дымовые тесты декораторов."""
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tasktracker.decorators import count_calls, retry

class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def greet():
            return "hi"
        greet(); greet()
        self.assertEqual(greet.call_count, 2)
    def test_retry_validation(self):
        with self.assertRaises(ValueError):
            retry(0)
