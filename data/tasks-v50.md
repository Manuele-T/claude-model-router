# Opus 5.5 on the three tricky coding jobs

Written 2026-12-28, before any run on Opus 5.5. An add-on to `data/tasks-v48.md` and `data/tasks-v49.md`: same prompts, tests, offline box and Claude Code version (2.1.354).

**Question:** does Opus 5.5 solve the three jobs that Sonnet 5.5 didn't, and what does it cost next to the 5.6 models?

## The runs: 3 new ones

One run of Opus 5.5 on each job: 207 (a vague bug report), 208 (two things at once), 209 (change how data is stored). Medium effort, no subagents, no skills, one run at a time. Tag: `Fye1`. They're compared with runs that already exist: Opus 5.6 (1 per job), Sonnet 5.5 and Sonnet 5.6 (2 per job).

## What counts

- "Works", "fully right" and "points" mean the same as in `data/tasks-v48.md`. The changelog is reported apart.
- **The three tests already dropped as unfair stay out for every model:** one on 207 and two on 209. On 209, Opus 5.5 has to pass the fairer check from `data/tasks-v49.md` in their place. The other solutions already passed it.
- If another test turns out to reject a valid solution, it's dropped for every model, and both scores are reported.
- For every failed check I read the run's code and transcript, and say why it failed or call it a guess.
- **No winner is named.** One run per job is too few. I report how many of the 3 are fully right, the cost, the tokens and the time.
- All 3 runs are made, whatever the first ones show, and published either way.

**Hard stop at $12** at API prices. A run cut off by the usage limit is set aside and run again under a new tag (`b`, `c`, `d`). Anything else (wrong model, a web tool called, no answer) stops the round, and I look before going on. A run that finishes with bad code counts.

## Cost

About $5: a guess from Opus 5.6, which cost $4.96 for the same three jobs.

## What this can't show

- **How often Opus 5.5 gets these right.** With one run per job, a pass or a fail could be luck.
- **A blind comparison.** The results of the other three models were known when this was written.
- **Other kinds of work.** Three jobs, one Python project, all on the same database code.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run:

```
ba0dcb79497c28ae62b927d06aa74c770e6dabf584a7a1f233e9bc42c678e66f
```

## Results (2026-12-28)

**Opus 5.5 got 2 of the 3 jobs fully right.** Opus 5.6 got 3 of 3, Sonnet 5.6 got 6 of 6 and Sonnet 5.5 got 0 of 6.

| Mean per run | Opus 5.5 (1 run) | Opus 5.6 (1 run) | Sonnet 5.5 (2 runs) | Sonnet 5.6 (2 runs) |
| --- | --- | --- | --- | --- |
| 207, a vague bug report | fully right, $1.06 | fully right, $1.18 | 0 of 2, $0.26 | 2 of 2, $0.55 |
| 208, two things at once | works, 67% of the points, $1.74 | fully right, $1.59 | 0 of 2, $0.36 | 2 of 2, $0.72 |
| 209, change how data is stored | fully right, $2.67 | fully right, $2.19 | 0 of 2, $0.80 | 2 of 2, $0.91 |
| **The three jobs added up** | **2 of 3, $5.48** | **3 of 3, $4.96** | **0 of 6, $1.42** | **6 of 6, $2.17** |

The three unfair tests are left out for every model. Opus 5.5 passed them anyway on 209, and the fair check too. It wrote the changelog in all 3 runs.

### What Opus 5.5 missed on 208

The main fix works: no lost plays, and an error undoes the block. It fails the same 6 care tests as Sonnet 5.5, but not in the same way.

- **Reading while another script writes (3 tests).** It saw this trap and moved the library's own queries to a lighter lock. But opening a library still takes the full lock, and so do `beet fields` and the web statistics. So a second `beet` command still fails with "database is locked". Its answer says that `beet ls` keeps working, which is wrong.
- **A failed move or delete (2 tests).** It saw this one too, and told the user: "on those two commands it can leave paths stale". It named a way to fix it, but didn't do it. All three 5.6 runs handled it.
- **An object loaded again after an error (1 test).** It keeps the undone value. The answer says that objects in memory keep their new values, but not that `load()` doesn't help.

Sonnet 5.5 mentioned neither the files nor the blocked readers as a problem.

### Why the run on 208 took 31 minutes

About 23 of the 31 minutes went on three commands that hung. All three came from the model's own work, not from the test setup.

| Waiting | Command | Why it hung |
| --- | --- | --- |
| 10 min | the full suite | Its new lock made beets' backup wait forever: SQLite's backup never finishes while its own connection holds the write lock |
| 8 min | the suite again, to find the test that hung | The same. After this it found the cause and fixed it |
| 5 min | its own new tests, on the original code | Its new backup test hangs on the old code, for the same reason |

Without the waiting it's about 7.5 minutes, against 7.2 for Opus 5.6. The waiting cost time, but hardly any tokens. Both Sonnet 5.5 runs hit the same backup problem.

### Why Opus 5.5 costs a bit more than 5.6

Opus 5.6 takes in more new text (352k tokens over the three jobs, against 237k), but in far fewer steps: 60 turns against 129. Every turn re-reads the conversation so far, so Opus 5.5 re-read 9.5 million tokens and Opus 5.6 re-read 2.4 million. That outweighs the rest on 208 and 209.

### Checks

No run was cut off or repeated, no web tool was called, and no transcript mentions the private tests. Every cost matches Claude Code's own within 1 cent. beets' suite passes in all 3. Spent: $5.48, all on Opus 5.5.

**How to read it.** One run per job, so this is a hint: Opus 5.5 is well ahead of Sonnet 5.5 here, and Sonnet 5.6 does at least as well as Opus 5.5 for 40% of the cost.
