# Surud 0.1.0 language reference

This page is the complete language. It is written for a model that writes Surud.
A test runs each example on this page as written.

## Program

A program handles one stream of events. Each event is a row of 1 to 4 signed 64-bit integers.
The program runs once for each event, in order. It emits exactly one integer for each event.

```text
program    = "on" field{1..4} LF [ "by" field width LF ] equation* "emit" expression
equation   = name "=" ( expression | "count(" predicate ")" ) LF
expression = integer | field | earlier_equation | "prev(" equation_name ")"
           | arithmetic "(" expression "," expression ")"
           | "choose(" predicate "," expression "," expression ")"
predicate  = "equal(" expression "," expression ")" | "less(" expression "," expression ")"
           | "both(" predicate "," predicate ")"
arithmetic = "add" | "subtract" | "multiply" | "divide" | "minimum" | "maximum"
name       = [a-z][a-z_]*
integer    = -?[0-9]+
```

- `on` names the fields in column order. Separate the words of the `on` and `by` lines with spaces.
- Write one equation on each line. Blank lines and spaces inside an expression have no effect.
- Each field name and each equation name is different from all the others.
- An equation holds one integer. A predicate is not an integer. Write `choose(p,1,0)` to store one.
- An expression can read an integer, a field, or an equation from an earlier line.

## Operations

No other operation exists.

| Operation | Result |
|---|---|
| `add(a,b)` `subtract(a,b)` `multiply(a,b)` | Integer. |
| `divide(a,b)` | Integer, rounded toward negative infinity. `divide(-7,2)` gives −4. |
| `minimum(a,b)` `maximum(a,b)` | Integer. |
| `equal(a,b)` `less(a,b)` | Predicate. For "a is greater than b", write `less(b,a)`. |
| `both(p,q)` | Predicate. It holds when `p` and `q` hold. It evaluates both. |
| `choose(p,a,b)` | Integer: `a` when `p` holds, otherwise `b`. It evaluates only the chosen one. |
| `prev(name)` | Integer: the value of equation `name` at the previous event of the same key. |
| `count(p)` | Integer: the number of keys for which `p` holds. |

For "not p", exchange the last two arguments of `choose`. For "p or q", write `choose(p,1,choose(q,1,0))`.

## History

- `prev(name)` reads the value that equation `name` had at the end of the previous event. The first value is 0.
- `name` is an equation, never a field. It can be the current equation or a later equation.
- The program saves history after it emits. All history resets at the start of each stream.

## Keys

- `by field width` gives each key from 1 to `width` its own history. Without `by`, all events share one history.
- The key of an event is the value of that field. `prev` reads the history of that key.
- After the program emits, it saves history for the key of the event only.
- A key outside 1 to `width` is an error. The event emits nothing and the stream fails.
- `count(p)` is the complete right side of an equation. It tests `p` once for each key from 1 to `width`.
- Inside `count`, `prev` reads the history of the tested key. Fields and earlier equations keep the values of the event.
- The scan includes the key of the event itself. It includes each key that has no event yet, with history 0.

## Faults and limits

- An overflow of a signed 64-bit integer is a fault. A division by zero is a fault. A fault fails the complete stream.
- A source has at most 8192 bytes. A stream has at most 32 events.
- A stream has at most 100000 steps. `count` uses steps for each key on each event.
- Memory: the number of equations plus `width` times the number of different names inside `prev` is at most 63.
- The translated program has at most 1024 nodes and depth 32. Keep each expression shallow.

## Examples

Half of each value, rounded down. A program needs no equation.

```surud
on value
emit divide(value,2)
```

```text
events  [[7],[-7],[0]]
outputs [3,-4,0]
```

Running maximum. An equation reads its own previous value.

```surud
on value
best = choose(less(prev(best),value),value,prev(best))
emit best
```

```text
events  [[3],[1],[7],[7],[-2]]
outputs [3,3,7,7,7]
```

Emit 1 when a positive value repeats. `prev` reads an equation from a later line.

```surud
on value
same = choose(both(equal(value,prev(last)),less(0,value)),1,0)
last = value
emit same
```

```text
events  [[5],[5],[0],[0],[4],[4]]
outputs [0,1,0,0,0,1]
```

Emit 1 when one of two values is negative. This is the "or" form.

```surud
on a b
emit choose(less(a,0),1,choose(less(b,0),1,0))
```

```text
events  [[-1,5],[2,-3],[2,3]]
outputs [1,1,0]
```

Four tanks report a level. Emit the number of tanks whose last level is above the new level.

```surud
on tank level
by tank 4
fuller = count(less(level,prev(last)))
last = level
emit fuller
```

```text
events  [[1,50],[2,70],[3,60],[1,80],[2,10]]
outputs [0,0,1,0,3]
```

In the last event, the scan reads 80, 70, 60 and 0. The value 70 is the previous level of tank 2 itself.
