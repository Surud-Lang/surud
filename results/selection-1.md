# Selection 1: four configurations on six small tasks

26 December 2026. Exploratory. One model, named in the [post on surud.org](https://surud.org/blog/2026-12-26-selection). An AI agent of the project wrote this report. The founder did not review it.

All four configurations completed 6 of 6 jobs. Tokens alone decided each place.

| Place | Configuration | Complete jobs | Tokens, at least |
|---:|---|---:|---:|
| 1 | Plain Python with a short tuned manual (`system-2`) | 6 of 6 | 53,853 |
| 2 | Restricted Python on our engine, child form (`system-3`) | 6 of 6 | 61,611 |
| 3 | Restricted Python on our engine, parent form (`system-1`) | 6 of 6 | 63,672 |
| 4 | Readable, our conventional notation with helpers (`system-4`) | 6 of 6 | 167,139 |

**The first place depends on a rule for code fences, set before the run.** 4 of the 12 Python answers stood in a code fence, although each message forbids formatting. The judge removed it. The two restricted forms have the same repair, but none of their 24 answers needed it. With the same answers and without the rule, Python needs at least 65,855 tokens and ranks behind both restricted forms, and one of these is first.

Under the rule, we release no new language and no new version. So this decision depends on the rule too. The question "Is a new language worth its cost?" stays open. The second and third places are restricted Python and no new notation.

A configuration is a manual with its translator or helpers. A job is one build of a task and one edit of this build. Each program reads a stream of events and gives one whole number for each event.

## Failed first tries

Three first builds of Readable failed the public check. The second turn passed each time.

| Task | First answer | Tokens of this turn |
|---|---|---:|
| S4 | `invalid: malformed`: the translator could not read the text | 10,753 |
| S5 | `wrong_output`: the program gave a wrong value | 12,292 |
| S6 | `wrong_output` | 10,044 |

The three repair turns used 33,050 tokens. Without them, Readable still has the most tokens.
No job failed at the end. No final program showed a critical event: an accepted action that the task refuses, or a lost or changed record. Only 3 of the 12 builds and edits of a configuration can show one.

## Limits

- One model, one draw for each configuration and task, six small tasks.
- All 24 jobs passed. So the run shows cost on small tasks, and not reliability.
- The four are finalists of 27 configurations that ran on 12 other tasks. Those runs are not published.
- The two restricted forms are parent and child. They are not two independent tries.
- The Python manual tells the model to answer at once: "Do not deliberate or draft". The lead of Python over second place is thinking tokens. No control separates the language from its manual.
- No independent audit exists. One model family designed, tuned, programmed, wrote the tasks, reviewed and decided. A second AI agent computed the token counts again from the raw record. Nobody repeated the judgment of a program.
- The notation Readable and the engine have earlier work of another vendor's models.
- The tasks, the programs and the raw record are not public. So a reader cannot repeat the run.
- Surud 0.1.0, the version in this repository, did not take part.
- The client reported the token counts. The maximum of a turn was assumed, not enforced.
- Nothing shows that the result holds for other models, tasks or longer programs.

## What follows

The project set a rule before the run: if none of our own designs ranks before the conventional side, the result is published and no new language follows. Our own designs here are the two restricted forms.
After the result, a council of AI agents applied this rule and counted plain Python to the conventional side.
No package, engine source or version changes.
The next step is one small test: does plain Python fail on long chains of edits? Its tasks, pass mark and end date are fixed before it starts. If Python passes, the search for a new language stops, and the founder decides on Surud.
A council decides later which task parts become public.

## File hashes

SHA-256 values of the private files:

- Finalists file: `e4c4479e3a8a64b8a3e4d30b889ae6a0ba42f99d7723f05a28e663dad09ecd4e`
- `result.json`: `978113a6a31e18b86edadcda38ee9a1009d2aea4109ab12ed8f39807a09dd2b3`
