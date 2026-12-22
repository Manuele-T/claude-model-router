# The 5.6 re-run: is Opus 5.6 better, or does it just read more?

Written 2026-12-22, before any of its runs. At that point only round 1 of `data/tasks-v31.md` had been scored.

**Why.** Alone on the 85-page docs check (task 43), Opus 5.6 found 144 real errors in round 1. Opus 5.5 had found 37 and 40. But 5.6 also read about 3.6 times as much text. In the tests where 5.6 was told to read less and had the same helper reports as 5.5, it found about as many as 5.5 did (100 against 97, and 42 against 39, one run each).

**Question:** if Opus 5.5 reads as much as 5.6, does it find as much?

## Runs

Task 43, Opus alone, subagents and skills blocked, medium effort: the same prompt and offline box as in `data/tasks-v31.md`, on the same Claude Code 2.1.354.

| Tag | Model | Instruction | Runs |
| --- | --- | --- | --- |
| `p1`-`p3` | Opus 5.5 | none | 3 |
| `m1`-`m3` | Opus 5.5 | "read more": `scripts/offline-more/more.txt`, added to the system prompt | 3 |

They're compared with 5.6's three runs, `z1` to `z3`. The two versions alternate, one run at a time. **About $40** if "read more" costs what 5.6 costs.

- **Why plain 5.5 is run again:** the old runs used an older Claude Code. Without `p`, a better `m` could come from the new version and not from the reading. It also shows for the first time how much Claude Code itself changed the results.
- **The instruction is only about how to read:** whole files, the code behind each page, few steps. It doesn't say to look harder, find more or double-check.
- **Compaction:** both versions use `--autocompact auto`, because my own settings give Opus 5.5 a larger limit than 5.6. I report how often each run was compacted, and at what size.

## Scoring

Blind, by Opus 5.5, with the same criteria and known-error list as before. Two batches of 4: `p1`, `m1`, `p2` and one 5.6 run, then `m2`, `p3`, `m3` and one old 5.5 run. If a mixed-in answer moves by more than 10% from its earlier score, I say so next to the results.

The judge is the same model as the worker here. It doesn't know that, and it checks each claim against the code.

## How it's read, fixed now

**First, did the instruction work?** The `m` runs must read on average at least 70% as much text as 5.6's three runs. If they don't, the test can't answer the question, and I say that and stop.

Then, on mean real errors: **share of the gap closed = (m - p) / (5.6 - p)**

| Share | What I say |
| --- | --- |
| 75% or more | The reading explains most of the difference. The instructions matter more than the model |
| 25% to 75% | Both matter |
| Less than 25% | 5.6 gets more out of the same text. The model matters more |

- If `p` itself comes within 25% of 5.6, there's no gap to explain: the newer Claude Code did it. Then round 1's comparison with the old 5.5 runs has to be corrected.
- False claims and real errors per dollar are reported next to it. If `m` makes at least 5 more false claims per run than 5.6, that counts as a real difference between the models, whatever the share is.
- 3 runs each, one task, one codebase. It says nothing about coding.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run:

```
1ea03f1ce0d6062f7aeace0effb3e7629a5f35b27799d184b64703694c12f82c
```

## Changes after this was written

None.
