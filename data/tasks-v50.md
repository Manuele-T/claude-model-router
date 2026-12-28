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
