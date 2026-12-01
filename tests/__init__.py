"""Тестовый пакет; добавляет src для импорта пакета проекта."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
