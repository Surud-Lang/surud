"""Run against the source tree or a clean installation."""
from pathlib import Path
import unittest

EXAMPLES = Path(__file__).parent / "examples"


class SurudTests(unittest.TestCase):
    def test_keyed_totals(self):
        from surud import execute, translate

        program = translate((EXAMPLES / "totals.surud").read_text())
        output, steps = execute(program, [[1, 5], [2, 7], [1, 3], [2, 4]])
        self.assertEqual(output, [5, 7, 8, 11])
        self.assertEqual(steps, 104)

    def test_moving_average(self):
        from surud import execute, translate

        program = translate((EXAMPLES / "average.surud").read_text())
        output, steps = execute(program, [[-5], [50], [120], [0]])
        self.assertEqual(output, [0, 25, 50, 50])
        self.assertEqual(steps, 224)


if __name__ == "__main__":
    unittest.main()
