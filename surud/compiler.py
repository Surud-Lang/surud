"""Surud 0.1.0. Translate keyed equations to the closed event core."""
import re

from .lab.controls import WORDS, parse
from .lab.core import Fault, LIMIT, SIG, validate


OPS = {name: op for name, op in WORDS.items() if op in SIG and SIG[op][0] != "s" and op != "get"}
OPS.update(prev="prev", count="count")


def translate(text):
    if len(text.encode("utf-8")) > LIMIT["source_bytes"]:
        raise Fault("source")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) < 2:
        raise Fault("malformed")
    header, *fields = lines[0].split()
    if header != "on" or not 1 <= len(fields) <= 4 or not lines[-1].startswith("emit "):
        raise Fault("malformed")
    current = dict(zip(fields, "abcd"))
    key, width = 1, 1
    body = lines[1:-1]
    if body and body[0].startswith("by "):
        _, field, size = body.pop(0).split()
        if field not in current or not re.fullmatch("[1-9][0-9]?", size):
            raise Fault("malformed")
        key, width = current[field], int(size)
        if width > LIMIT["cells"]:
            raise Fault("memory")

    equations = {}
    names = {name: name for name in fields}
    for line in body:
        name, rhs = line.split("=", 1)
        name = name.strip()
        if name in names:
            raise Fault("malformed")
        names[name] = name
        equations[name] = rhs
    if len(current) != len(fields) or not all(re.fullmatch("[a-z][a-z_]*", n) for n in names):
        raise Fault("malformed")

    # Each equation has one current cell. Scans share a cursor. Only prev targets need a bank.
    cursor = len(equations)
    if cursor >= LIMIT["cells"]:
        raise Fault("memory")
    history = {}

    def expression(node, row):
        if type(node) is int:
            return node
        if type(node) is str:
            if node not in current:
                raise Fault("malformed")
            return current[node]
        op, *args = node
        if op == "prev":
            if len(args) != 1 or type(args[0]) is not str or args[0] not in equations:
                raise Fault("malformed")
            base = history.setdefault(args[0], cursor + len(history) * width)
            if base + width >= LIMIT["cells"]:
                raise Fault("memory")
            return ["get", ["+", base, row]]
        if op == "count":
            raise Fault("malformed")
        return [op, *(expression(arg, row) for arg in args)]

    def term(rhs):
        try:
            return parse(rhs, names, OPS)
        except IndexError:
            raise Fault("malformed") from None

    program = ["seq"]
    for slot, (name, rhs) in enumerate(equations.items()):
        node = term(rhs)
        if type(node) is list and node[0] == "count":
            if len(node) != 2:
                raise Fault("malformed")
            index = ["get", cursor]
            test = expression(node[1], index)
            program.extend([
                ["store", slot, 0],
                ["store", cursor, 1],
                ["while", ["lt", index, width + 1], ["seq",
                    ["when", test, ["store", slot, ["+", ["get", slot], 1]]],
                    ["store", cursor, ["+", index, 1]]]],
            ])
        else:
            program.append(["store", slot, expression(node, key)])
        current[name] = ["get", slot]

    program.append(["emit", expression(term(lines[-1][5:]), key)])
    for name, base in history.items():
        program.append(["store", ["+", base, key], current[name]])
    if key != 1:
        program = ["when", ["and", ["lt", 0, key], ["lt", key, width + 1]], program]
    validate(program)
    return program
