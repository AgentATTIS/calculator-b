"""Проверка ввода с клавиатуры и запуска без терминала."""
import subprocess
import sys
import unittest
from pathlib import Path


class InputTests(unittest.TestCase):
    def calculate(self, text):
        return subprocess.run(
            [sys.executable, '-X', 'utf8', str(Path(__file__).with_name('calculator.py'))],
            input=text, capture_output=True, encoding='utf-8', timeout=10)

    def test_closed_input(self):
        result = self.calculate('')
        self.assertEqual(result.returncode, 1)
        self.assertNotIn('Traceback', result.stderr)
        self.assertIn('Выражение не введено', result.stderr)

    def test_keyboard(self):
        result = self.calculate('2+3*4\n')
        self.assertEqual(result.returncode, 0)
        self.assertTrue(result.stdout.strip().endswith('14.0'))
