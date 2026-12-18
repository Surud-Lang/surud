"""Checked event machine. Only the trusted runner sees test cases."""
import json
import operator
import signal
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = json.loads((ROOT / "protocol/limits.json").read_text())
BINARY = {"+": operator.add, "-": operator.sub, "*": operator.mul,
          "//": operator.floordiv, "min": min, "max": max,
          "eq": operator.eq, "lt": operator.lt, "and": operator.and_}
# First letter is the result sort. Remaining letters are operands.
SIG = {**dict.fromkeys(BINARY, "iii"), "eq": "bii", "lt": "bii", "and": "bbb",
       "get": "ii", "if": "ibii", "store": "sii", "emit": "si",
       "when": "sbs", "while": "sbs"}


class Fault(ValueError):
    steps = 0


@contextmanager
def deadline(seconds):
    def stop(*_):
        raise Fault("wall")

    previous = signal.signal(signal.SIGALRM, stop)
    try:
        signal.setitimer(signal.ITIMER_REAL, seconds)
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def checked(n):
    if type(n) is not int:
        raise Fault("type")
    if not -(1 << 63) <= n < 1 << 63:
        raise Fault("overflow")
    return n


def validate(program):
    count = 0

    def visit(node, want, depth):
        nonlocal count
        count += 1
        if count > LIMIT["nodes"]:
            raise Fault("nodes")
        if depth > LIMIT["depth"]:
            raise Fault("depth")
        if type(node) is list:
            if not node or type(node[0]) is not str:
                raise Fault("malformed")
            op = node[0]
            if op == "seq" and len(node) > 1:
                sig = "s" * len(node)
            elif op in SIG:
                sig = SIG[op]
            else:
                raise Fault("unsupported")
            if len(node) != len(sig):
                raise Fault("malformed")
            if sig[0] != want:
                raise Fault("type")
            for child, sort in zip(node[1:], sig[1:]):
                visit(child, sort, depth + 1)
        elif want != "i":
            raise Fault("type")
        elif node not in ("a", "b", "c", "d"):
            checked(node)

    visit(program, "s", 1)


def execute(program, events):
    validate(program)
    if type(events) is not list or len(events) > LIMIT["events"]:
        raise Fault("input")
    memory = [0] * LIMIT["cells"]
    output = []
    steps = 0

    def address(expr):
        i = run(expr)
        if not 0 <= i < len(memory):
            raise Fault("memory")
        return i

    def run(node):
        nonlocal steps
        if steps >= LIMIT["steps"]:
            raise Fault("steps")
        steps += 1
        if type(node) is int:
            return node
        if type(node) is str:
            i = "abcd".index(node)
            if i >= len(event):
                raise Fault("input")
            return event[i]
        op = node[0]
        if op in BINARY:
            x, y = run(node[1]), run(node[2])
            if op == "//" and not y:
                raise Fault("division")
            value = BINARY[op](x, y)
            return value if type(value) is bool else checked(value)
        if op == "if":
            return run(node[2] if run(node[1]) else node[3])
        if op == "get":
            return memory[address(node[1])]
        if op == "store":
            i = address(node[1])
            memory[i] = run(node[2])
        elif op == "emit":
            if len(output) > before or len(output) >= LIMIT["output"]:
                raise Fault("output")
            output.append(run(node[1]))
        elif op == "seq":
            for child in node[1:]:
                run(child)
        elif op == "when":
            if run(node[1]):
                run(node[2])
        elif op == "while":
            while run(node[1]):
                run(node[2])

    before = 0
    try:
        for event in events:
            before = len(output)
            if type(event) is not list or not 1 <= len(event) <= 4:
                raise Fault("input")
            for field in event:
                checked(field)
            run(program)
            if len(output) == before:
                raise Fault("missing_output")
    except Fault as fault:
        fault.steps = steps
        # Only the scorer may inspect completed events before the fault.
        fault.prefix = output[:before]
        raise
    return output, steps
