"""The language reference must name every operation, and each of its examples must run as written."""
import json
import re
import unittest
from pathlib import Path

EXAMPLE = re.compile(r"```surud\n(.*?)```\n+```text\nevents +(.*?)\noutputs +(.*?)\n```", re.S)


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.text = (Path(__file__).parent / "REFERENCE.md").read_text(encoding="utf-8")

    def test_names_every_operation(self):
        from surud.compiler import OPS

        for name in OPS:
            with self.subTest(operation=name):
                self.assertIn(f"`{name}(", self.text)

    def test_every_example_runs_as_written(self):
        from surud import execute, translate

        examples = EXAMPLE.findall(self.text)
        self.assertEqual(len(examples), self.text.count("```surud"))
        self.assertGreaterEqual(len(examples), 5)
        for source, events, outputs in examples:
            with self.subTest(source=source):
                self.assertEqual(execute(translate(source), json.loads(events))[0], json.loads(outputs))


if __name__ == "__main__":
    unittest.main()
