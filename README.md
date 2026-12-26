# Surud

![Surud, a programming language for LLMs. One melody passes from people to a model and on to native code.](https://raw.githubusercontent.com/Surud-Lang/surud/main/assets/surud-featured.png)

**Surud is an experimental programming language designed specifically for large language models (LLMs) to write and maintain software.**

What would a programming language look like if we designed it around how models learn, generate and revise code?

Surud means *song* in Tajik. A different musician can play the same song.
Can a new model change a program without losing the behavior people rely on?

[Website](https://surud.org) · [Node.js quickstart](#try-it-with-nodejs) · [Python quickstart](#try-it-with-python)

## The vision

People should be able to design and review software without writing its implementation by hand.
We want people and AI to specify what the system does, including what happens when something fails.

```text
People and AI   Define behavior through block diagrams, flows and tests
      ↓
LLMs            Write, test and maintain the implementation in Surud
      ↓
Compiler        Generate efficient native machine code
```

We also want Surud programs to work with existing libraries and applications.
For example, a Surud component could use Python libraries for statistics or supply application logic to a Flutter interface.

## What makes a language useful to an LLM?

Our first research question is how to represent programs. Even the order of operations and operands is open to study.
The best notation for a first draft might make a later edit harder.

The test that we designed gives one model a manual and a requirement. A fresh model then receives the program and a new requirement.
Both versions must pass independent checks. The search for a new language stopped on 26 December 2026, after plain Python passed 12 of 12 chains of edits in an exploratory test without an independent audit ([report](https://github.com/Surud-Lang/surud/blob/main/results/chains-1.md)), and the founder decides what happens with Surud.

## What runs today

Surud 0.1.0 is a small interpreter for event streams. It explores how much state a model should manage explicitly.
The prototype has no diagram editor, native compiler or Python and Flutter integrations yet.

### Four lines, two running totals

Imagine a model has written a running total for one sensor. You ask it to support two sensors with independent totals.
The model adds `sensor` to the input and declares `by sensor 2`. The equation stays the same.

```text
on sensor value
by sensor 2
total = add(prev(total),value)
emit total
```

`by sensor 2` gives sensors 1 and 2 separate histories. Each starts at zero.

| Event | Sensor | Reading | Previous total | Output |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1 | 5 | 0 | **5** |
| 2 | 2 | 7 | 0 | **7** |
| 3 | 1 | 3 | 5 | **8** |
| 4 | 2 | 4 | 7 | **11** |

At event 3, `prev(total)` returns 5. The intervening reading of 7 belongs to sensor 2.

## Try it with Node.js

Use Node.js 18+ and Python 3.11+ on Linux. The [npm package](https://www.npmjs.com/package/surud) includes the Surud interpreter source.
Each call starts a local `python3` process. You do not need a separate pip installation.

```sh
npm install surud
```

### JavaScript API

Save this example as `totals.cjs`.

```js
const { run } = require('surud');
const source = `on sensor value
by sensor 2
total = add(prev(total),value)
emit total`;
const { outputs, steps } = run(source, [[1, 5], [2, 7], [1, 3], [2, 4]]);
console.log(outputs, steps);
```

```sh
node totals.cjs
```

The example prints `[ 5, 7, 8, 11 ] 104`. The last number counts interpreter steps.

### Command line

Run the same example with the bundled Surud file. The CLI reads a JSON array of events from standard input.

```sh
echo '[[1,5],[2,7],[1,3],[2,4]]' | npx surud node_modules/surud/examples/totals.surud
```

The CLI prints `[5,7,8,11]`. Replace the bundled file path with your own `.surud` file to run a different program.

The Node.js API and CLI accept and return only JavaScript safe integers.
Use the Python API for the full signed 64-bit range.

## Try it with Python

Use Python 3.11 or later on Linux. In a virtual environment, install Surud with pip.

```sh
pip install surud
```

For a local checkout, run `python3 -m pip install .` from the repository root instead.
The interpreter uses only the standard library. You can run this example without a model or API key.

```sh
python3 - <<'PYTHON'
from surud import execute, translate

source = """on sensor value
by sensor 2
total = add(prev(total),value)
emit total"""
events = [[1, 5], [2, 7], [1, 3], [2, 4]]
outputs, steps = execute(translate(source), events)
print(outputs)
PYTHON
```

Expected output

```text
[5, 7, 8, 11]
```

Remove the `by sensor 2` line and repeat the command. Both sensors now share one total.
The output becomes `[5, 12, 15, 19]`.

## How an event changes state

```text
Read event → Select key → Evaluate equations → Emit one integer → Save this key's values
                              ↑
                     prev reads the saved values
```

- `on` names the input columns in order.
- `by` selects a history using an integer key. Without it, every event shares one history.
- Equations run in source order. `prev` reads the last saved value even after an equation changes.
- `count` checks a condition across keys. Each key adds work.
- `emit` produces one output. A new stream starts with empty history.

For a second example, read the [moving average](https://github.com/Surud-Lang/surud/blob/main/examples/average.surud).
It clamps each reading to 0–100 and averages up to three readings.
The input `[[-5], [50], [120], [0]]` produces `[0, 25, 50, 50]`.

## Language reference

The [language reference](https://github.com/Surud-Lang/surud/blob/main/REFERENCE.md) is the complete language on one page.
It gives the grammar, all 12 operations, the rules for history and keys, and the limits.
Give this page to a model that writes Surud. A test runs each of its examples.

## Scope

The prototype uses signed 64-bit integers. Each stream has at most 32 events, 64 memory cells and 100,000 execution steps.
See the [limits](https://github.com/Surud-Lang/surud/blob/main/surud/protocol/limits.json) and [translator](https://github.com/Surud-Lang/surud/blob/main/surud/compiler.py).

The examples demonstrate the language rules. Whether Surud reduces errors or total cost across model handoffs remains an open question.

The first published run, an exploratory one, compared plain Python with three other configurations on six small tasks with one model.
Plain Python came first only because a rule, set before the run, removed a code fence from 4 of its 12 answers. Without it, both restricted forms of Python rank before it.
Surud 0.1.0 did not take part, no new language or version follows, and the [report](https://github.com/Surud-Lang/surud/blob/main/results/selection-1.md) gives the numbers and the limits.

## Contributing

Small examples that expose confusing behavior are especially useful. Use synthetic data and omit credentials.

**Reporting a bug?** Open an issue with the Surud source, input events, expected output and actual output.

**Proposing a language change?** Show a program before and after the change.
Explain which mistake a model might make and how we could test your proposal.

**Submitting a patch?**

1. Fork the repository and create a branch for one change.
2. Run `npm test` from the repository root to check both the Python and Node.js interfaces.
3. Include a reproducible check for any behavior you change.
4. Open a pull request against `main` and describe what you tested.

A maintainer reviews each pull request before merging it.

## License

Copyright 2026 Surud contributors. Licensed under the [Apache License 2.0](https://github.com/Surud-Lang/surud/blob/main/LICENSE).
Contributions submitted for inclusion in Surud use the same license unless explicitly stated otherwise.
