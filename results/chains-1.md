# Chains 1: plain Python on long chains of edits

26 December 2026. Exploratory. One model, named in the [post on surud.org](https://surud.org/blog/2026-12-26-chain-test). An AI agent of the project wrote this report. The founder did not review it.

Plain Python passed 12 of 12 chains: small programs with two functions, a build and five edits, each step by a fresh model.
**The rule was fixed before the run: with at least 11 of 12, the search for a new language stops.** So it stops. The founder decides what happens with Surud. Nothing is decided.

| Tries that a step needed | Steps |
|---|---:|
| one | 65 |
| two | 3 |
| three, the last one allowed | 4 |
| failed after three | 0 |

65 of 72 steps were correct at the first try. 7 of 12 programs needed a repair after a failed test. Four of them passed only at the third and last try. Tests showed every mistake, one only at the second try. Two code checkers showed none.

In all seven steps with a repair, the first submission broke a function that was correct before. The test did not plan this analysis, and six of the seven steps follow the same kind of change, so this is no general rate.
By one agent’s reading, the first try in those six lost an earlier rule that the message did not repeat. The record does not show if this caused the mistakes.

After each failed try, the model saw the first wrong result of one set of tests. A second check, which it never saw, ran last. Two of the 83 answers stood in a code fence, and the test removed it.

## Limits

- The run is exploratory. It does not show that plain Python is reliable: 12 of 12 still fits a true rate of 77.9 %, even if the chains were independent. They are not.
- It does not show that no language can help. It compared none.
- The largest program had 2,095 bytes. It says nothing about a larger project, speed, fresh tasks, another model or work without tests.
- One model ran each chain once, at a default effort that nobody verified.
- The tasks are not fresh: the manual was chosen on them. The author of the test knew the result of the selection.
- One model family wrote and solved the tasks. No independent audit exists.
- The tasks and programs are not public, so a reader cannot repeat the run.
- A second AI agent of the same model family wrote its own programs. All 72 accepted programs agreed with them on 42,624 fresh streams. Its counts of turns and tokens match. That is no independent review.

SHA-256 of the private result file, `result.json`: `d4688f7d821635e4025b7235f9e1e4a451446d882c31468c488aa5f55899e971`
