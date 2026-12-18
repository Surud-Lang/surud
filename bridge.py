"""Run the bundled interpreter in an isolated Python process."""
import json
from pathlib import Path
import sys

if sys.version_info < (3, 11):
    sys.exit("Surud requires Python 3.11 or later")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surud import Fault, execute, translate

try:
    source, events = json.load(sys.stdin)
    outputs, steps = execute(translate(source), events)
except Fault as error:
    sys.exit(str(error))
except (ValueError, IndexError, RecursionError):
    sys.exit("malformed")
print(json.dumps({"outputs": outputs, "steps": steps}))
