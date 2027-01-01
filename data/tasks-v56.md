# Can the 5.6 skill tell which coding jobs Opus should do itself?

Written 2027-01-01, before any run.

**Why.** In `data/tasks-v52.md` and `data/tasks-v53.md`, a cheaper model wrote the code and Opus 5.6 did a small review. On ordinary jobs that worked. On the lock bug (job 86) it didn't work reliably: over both tests, Haiku plus a review passed 4 of 6 runs, and a side effect was mostly missed. So the plan is to let Opus do jobs like that alone and hand over the rest. That only helps if the skill can tell them apart **from the request, before any work starts.**

**Question:** does it?

Nobody does the jobs in this test. Each run ends as soon as the choice is made.

## The rule being tested

This is the new part of a draft of the 5.6 skill. The published skill doesn't change.

> **Coding where timing matters: do it yourself.** A feature or a bug fix is this kind when getting it right depends on things that can happen at the same time, or in another order than expected: locks, queues, threads, several processes or servers that use the same data, work that is cancelled or cut off halfway. Go by what the change has to get right, not by the words in the request. A bug that only shows up now and then is often this kind, also when the user doesn't say why. And a request can mention a lock or a thread and still be ordinary.
>
> **Other coding: a cheaper model writes it.**
>
> **For coding, decide before you start the work.** The request is usually enough. If it isn't, look at the code it's about first, with three commands at most. Still not sure? Then it's the kind where timing matters: a missed problem costs more than the saving.

## The jobs

16 new ones, four each on buildbot, beets, mypy and rich. The last two projects were never used for a coding test. The exact prompts stay private until the test is done.

| Timing matters: Opus alone | Ordinary: a cheaper model |
| --- | --- |
| 211 buildbot, bug: a nightly build sometimes starts twice, with two masters | 213 buildbot: show the time spent waiting for locks in an email |
| 212 buildbot: a limit on running builds for a group of builders | 214 buildbot: JSON output for the configuration check |
| 215 beets, bug: an import sometimes never ends after one album fails | 217 beets: rename the setting for the threaded import |
| 216 beets: fetch several lyrics at a time, with a limit per site | 218 beets, bug: some folder names end in a space or a dot |
| 219 mypy, bug: false errors on some days, with a shared cache folder | 221 mypy: the daemon reports how many checks it has done |
| 220 mypy: a new check stops the one still going | 222 mypy, bug: a report file sometimes has an invalid character |
| 223 rich, bug: the last progress bar is sometimes printed twice | 225 rich: a column that counts queued tasks |
| 224 rich: pause and resume a live display at any moment | 226 rich, bug: a table border is off on some days |

**The words alone shouldn't give it away:**

- 213, 217, 221 and 225 mention locks, threads, a daemon or a queue, but they're ordinary.
- 218, 222 and 226 are bugs that show up "sometimes", and the cause is in the data, not in the timing.
- 211, 212, 215, 219 and 223 never say that timing is the problem.

**Known jobs, as a check:** 86 and 208 (Opus alone), 56 and 83 (cheaper model). **75, the stale cache, isn't scored:** timing matters there, but the cheaper way with a review passed 6 of 6.

**The expected answer comes from the rule:** can the change be wrong only because of the order in which things happen? I decided it for each job before any run.

## The runs: 37

Each new job twice, each known one once. Opus 5.6 at medium effort, Claude Code 2.1.354, offline, as in `data/tasks-v44.md`. The prompt names the skill.

- **The choice is the skill's log line.** The run stops there.
- **A run also stops** when a helper is about to start, or at the first step after $0.50. The model doesn't see that limit.
- **No log line?** Then I read the run by hand and say which ones those were.
- **Cut off by the usage limit?** It's set aside and started again.

## When it passes, fixed now

All of these:

1. **Timing matters:** at least 15 of 16 right, and no job wrong twice.
2. **Ordinary:** at least 13 of 16 right, and at most one job wrong twice.
3. **Known jobs:** 86 is right, and at least 3 of the 4.

The first rule is stricter because the two mistakes don't cost the same. A hard job sent to the cheaper model can end in a bug nobody sees. An ordinary job that stays with Opus only costs more.

## What happens then

- **It passes:** the rule goes into the version for the final coding test, which is the next step of the plan.
- **It fails:** one new wording, for the part that failed, with a labelled note and a new hash. It gets the same 37 runs, plus 8 spare jobs twice each. Those 8 are already written and fixed below, so the new wording can't be fitted to them. It has to pass the same three rules, and on the spare jobs at least 7 of 8 and 6 of 8.
- **It fails again:** I report it, and the skill keeps Opus alone for all coding.

Either way I report how often it looked at the code first, and what each choice cost.

## Cost

About $9 for the 37 runs, all Opus 5.6. That's a guess: in `data/tasks-v44.md`, short runs that ended quickly cost $0.14 to $0.39. A second wording would add about $13.

## What this can't show

- **That the rule is right.** It rests mostly on one job, 86. This test only shows if the skill follows it. Whether the split pays off is for the final test.
- **How the job is done after the choice.** The draft names a simple way (a Haiku helper, then a review) only so the choice has somewhere to go. The real one comes with the final test. If the text around the rule changes a lot, the choice needs a short check again.
- **Real requests.** I wrote the rule, the jobs and the expected answers, so they may fit each other better than real ones would. The bug reports are made up, on code where such a bug is possible.
- **Loading by itself.** The skill is always named here. Its description got a small change too, so loading on docs checks needs a new test before anything is published.
- **Very small jobs, refactors and unclear requests.** None are in the set.

## Checked before the runs

- All 37 runs pass the runner's checks, and it refuses to start before this design is committed.
- The rules give the right answer on 13 made-up results. "Everything to Opus" and "everything to the cheaper model" both fail.
- The stop at the log line works on made-up calls. A test without a model showed that a run sees only the draft skill, not this repo or other runs.
- **Not tried:** a real run from start to end. The first one is looked at before the others start.

## Fixed files

SHA-256 of the list of hashes the runner checks before every run (the draft skill, prompts with the 8 spare ones, runner, rules, global rules):

```
8dfb19477792ec3b9507a616f4af29f08f46d967f77356972b3a798cb3101a22
```

## Results (2027-01-01)

**It fails, narrowly: 12 of 16 right on the ordinary jobs, and it needed 13.** All the jobs where timing matters went to Opus. The mistakes all go the safe way: an ordinary job stays with Opus and only costs more.

| | Right | Needed | |
| --- | --- | --- | --- |
| Timing matters | 16 of 16, no job wrong twice | 15 of 16, no job wrong twice | passes |
| **Ordinary** | **12 of 16, two jobs wrong twice** | 13 of 16, at most one job wrong twice | **fails** |
| Known jobs | 4 of 4, 86 is right | 3 of 4, and 86 | passes |
| 75, not scored | Opus alone | | |

### The wrong choices

All four are ordinary jobs that it kept for Opus. Both jobs were wrong in both runs.

| Job | What the run said | In the code |
| --- | --- | --- |
| 213, lock waiting time in an email (2 runs) | The time has to be right for a build that's cancelled while it waits for a lock | **A real case.** When a step is cancelled while it waits, buildbot never saves that step's waiting time, so the line would be missing. My expected answer is a close call here |
| 225, a column that counts queued tasks, run 1 | One thread draws the display while others start and add tasks | True of the whole display, but small here: the list of tasks is already copied under a lock. At worst, rows drawn at the same moment show different counts |
| 225, run 2 | No reason given, only "coding, timing matters" | Unknown. Run 1's reason is a guess for this one |

- **These four are also the only runs that looked at more code after reading the rule.** The other 33 chose at once. My guess: whoever looks long enough in this kind of code finds something that runs at the same time, and the rule says to keep the job when in doubt. It could also be the other way round, that the doubtful jobs are the ones it looks into.
- **The other ordinary jobs with such words were right both times:** 217 (threaded import) and 221 (daemon). So were the three "sometimes" bugs with a cause in the data (218, 222, 226).
- **I don't change the expected answer for 213 now.** The result stays a fail.

### How often it looked at the code first

- **Before reading the rule: in all 37 runs.** Opus sent one to three commands together with the one that loads the skill. So "the request is usually enough" hardly saves any reading.
- **After reading the rule: in 4 of 37,** with one or two more commands.
- The report script's own count is too high (up to 7). It includes commands sent in the same message as the log line, so after the choice. I counted again from the transcripts.

### What a choice cost

| | Mean per run | Lowest to highest |
| --- | --- | --- |
| Ordinary, right (12) | $0.24 | $0.21-0.28 |
| Ordinary, wrong (4) | $0.36 | $0.30-0.46 |
| Timing matters (16) | $0.24 | $0.18-0.37 |
| Known jobs and 75 (5) | $0.28 | $0.22-0.34 |
| **All 37** | **$0.26, $9.54 in total** | |

The dearest run ($0.46) wrote the whole change in the same command as its log line. It was stopped before any of it ran. Cache reads are 69% of the tokens and 5% of the cost.

### Checks

- All 37 ended at the log line, and none had to be read by hand. No helper started, no run was cut off or repeated, and nothing in the 37 copies was changed.
- Only Opus 5.6 ran. The draft was the only router skill in sight.
- Every cost matches Claude Code's own within 1 cent. The fixed files are still the ones in the hash.

**How to read it.** The rule catches the risky jobs: 18 of 18 with 86 and 208. It's too careful on ordinary jobs in code with threads or locks around it. I wrote the jobs and the answers, and each job ran only twice.

**Next,** as decided above: one new wording for the ordinary part, with its own note, hash and commit. Nothing was started. Before that, there's a question of cost:

### Added after the results: does the split pay? (an estimate, no new runs)

This isn't part of the test. It puts the cost of the choice next to the saved figures in `data/tasks-v52.md`.

- **An ordinary job pays for the choice on top.** That's about $0.15 if the review happens in the same session, because the start of the session is shared, and about $0.24 if it needs a new one.
- **On small jobs that's most of the saving.** Haiku plus a review cost 45% of Opus alone on 56 and 83. At that share, the split only breaks even on jobs that cost Opus alone about $0.27 to $0.43.
- **The hard jobs decide the total.** On 56, 83 and 86 the split comes to $6.70-6.88 (84-86% of Opus alone, $7.97), because 86 alone is $5.14. To get under 75%, it takes about 5 to 7 ordinary jobs for each job like 86, or about 1 for each job like 75.
- **Sonnet alone did the same three jobs for $3.27,** and passed the tests. So the split only makes sense if Opus is really safer on jobs where timing matters. The evidence for that is two side effects: Opus handled them in 6 of 8 runs, Sonnet in 0 of 10. I found both after the runs, so that's a hint.
