"""Unit and smoke tests for the number guessing game."""

import subprocess
import sys
import unittest
from pathlib import Path

from number_guessing import feedback

GAME = Path(__file__).resolve().parent / "number_guessing.py"


class FeedbackTests(unittest.TestCase):
    def test_too_low(self):
        self.assertEqual(feedback(50, 10), "Too low")

    def test_too_high(self):
        self.assertEqual(feedback(50, 90), "Too high")

    def test_correct(self):
        self.assertEqual(feedback(50, 50), "Correct")

    def test_lower_boundary(self):
        self.assertEqual(feedback(1, 1), "Correct")
        self.assertEqual(feedback(1, 0), "Too low")

    def test_upper_boundary(self):
        self.assertEqual(feedback(100, 100), "Correct")
        self.assertEqual(feedback(100, 101), "Too high")


def run_game(stdin: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(GAME), "--target", "42"],
        input=stdin,
        capture_output=True,
        text=True,
        timeout=5,
    )


class SubprocessSmokeTests(unittest.TestCase):
    def test_winning_sequence_with_low_and_high_feedback(self):
        result = run_game("10\n80\n42\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Too low", result.stdout)
        self.assertIn("Too high", result.stdout)
        self.assertIn("Congratulations", result.stdout)
        self.assertIn("3 attempt", result.stdout)

    def test_recover_from_non_numeric_then_win(self):
        result = run_game("abc\n45\n42\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("whole number", result.stdout)
        self.assertIn("Congratulations", result.stdout)
        self.assertIn("2 attempt", result.stdout)

    def test_out_of_range_not_counted(self):
        result = run_game("0\n150\n42\n")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.count("Out of range"), 2)
        self.assertIn("Congratulations", result.stdout)
        self.assertIn("1 attempt", result.stdout)

    def test_quit(self):
        result = run_game("q\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Goodbye", result.stdout)
        self.assertIn("42", result.stdout)

    def test_eof_prints_goodbye(self):
        result = run_game("")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Goodbye", result.stdout)
        self.assertIn("42", result.stdout)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
