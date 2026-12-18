"""Integration tests for the JavaScript API and command line."""
import json
import subprocess
import unittest


class NpmTests(unittest.TestCase):
    def test_api(self):
        script = """
        const { run } = require('.');
        const src = require('node:fs').readFileSync('examples/totals.surud', 'utf8');
        console.log(JSON.stringify(run(src, [[1,5],[2,7],[1,3],[2,4]])));
        """
        result = subprocess.run(["node", "-e", script], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {"outputs": [5, 7, 8, 11], "steps": 104})

    def test_cli(self):
        result = subprocess.run(["node", "index.js", "examples/average.surud"],
                                input="[[-5],[50],[120],[0]]", capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [0, 25, 50, 50])

    def test_invalid_inputs(self):
        for source, events, reason in [
            ("on x\\nemit read(0)", "[[1]]", "unsupported"),
            ("on x\\nemit x", "[[9007199254740992]]", "safe integer"),
            ("on x\\nemit 9007199254740992", "[[1]]", "safe integer"),
        ]:
            with self.subTest(reason=reason, source=source):
                script = f"require('.').run({json.dumps(source)}, {events})"
                result = subprocess.run(["node", "-e", script], capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(reason, result.stderr)
