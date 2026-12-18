"""Expression parser for Surud."""
import json
import re

from .core import Fault, LIMIT, ROOT


def operations(name):
    return json.loads((ROOT / "controls" / name / "grammar.json").read_text())["operations"]


WORDS = operations("readable")
TOKEN = re.compile(r"[a-z][a-z_]*|%[0-3]|-?[0-9]+|\S")


def parse(text, fields, ops):
    tokens = TOKEN.findall(text)
    pos = 0

    def term(depth):
        nonlocal pos
        if depth > LIMIT["depth"]:
            raise Fault("depth")
        token = tokens[pos]
        pos += 1
        if pos < len(tokens) and tokens[pos] == "(":
            if token not in ops:
                raise Fault("unsupported")
            pos += 1
            children = [term(depth + 1)]
            while tokens[pos] == ",":
                pos += 1
                children.append(term(depth + 1))
            if tokens[pos] != ")":
                raise Fault("malformed")
            pos += 1
            return [ops[token], *children]
        if token in fields:
            return fields[token]
        if not re.fullmatch(r"-?[0-9]+", token):
            raise Fault("malformed")
        return int(token)

    program = term(1)
    if pos != len(tokens):
        raise Fault("malformed")
    return program
