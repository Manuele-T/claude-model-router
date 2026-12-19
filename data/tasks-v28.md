# v6 Part 1b: does naming the second place help Haiku?

Written 2026-12-18, before any run. It follows the Part 1 pilot in `data/tasks-v27.md`.

**Why.** On task 86, four of five Haiku runs and one of four Opus runs fixed the obvious place and left out a second one. My guess is that a model stops once the reported problem is gone. That guess comes from one task, seen after the fact. This test was designed to check it.

## The task

On buildbot at `c5cdcf3`, the same source and setup as tasks 85 to 87. Both faults are in the original code, nothing is planted, and both were confirmed by running it.

An urgent build request should keep its priority. It loses it in two places, in two different files:

- **Merging:** an urgent request waits, a normal one comes in, and the one that's left has normal priority.
- **Rebuilding:** the build of an urgent request is rebuilt, and the new request has normal priority.

There are two prompts, with the same code and the same tests:

| # | Prompt |
| --- | --- |
| 89 | Describes the merging problem, then gives the rules |
| 90 | The same, plus one sentence: "It goes wrong in two places: when requests are merged, and when a build is rebuilt." |

The rules in both prompts cover a request that "replaces or repeats another one", so prompt 89 asks for the rebuild fix without naming it. Prompts are paraphrased here, apart from the quotes. The full text is published with the results.

## Runs

Haiku alone, no subagents and no skill, 10 runs per prompt, 20 in all. Tags `c1` to `c10`, one run at a time. Odd rounds run 89 first, even rounds 90 first. Everything else is as in Part 1: headless, `--permission-mode auto`, medium effort, a fresh clone each time. A run that hits the usage limit is set aside unscored and run again.

About $9 and 4 hours, if a run costs and takes about what it did on task 85.

## Scoring, fixed now

12 hidden tests in three groups: merging (4), rebuilding (3), and requests that must not change (5). They go through a running master and the data API. Which of the merged requests survives is up to the solution. Docs and the release note are care checks, reported apart.

**The result is how many runs of 10 pass all 3 rebuild tests, per prompt.**

- **Naming the place helps** if prompt 90 gets at least 6 more runs than prompt 89. With 10 runs each, a gap that big would come up by chance less than 3 times in 100 (two-sided Fisher test).
- **Not shown** if the gap is smaller. Five more would be reported as a hint, not a result.
- **The task is too easy to tell** if prompt 89 already gets 5 or more.

The merging tests, full passes and cost are reported for both prompts. No test is edited after the first run. If a test rejects a valid solution, it's dropped for every run, and both scores are reported. The result is published whatever it is.

**If it helps,** the next step would be a line for the skill, something like "find every place this happens and name them in the brief". That line would need its own test, on another task, before it goes in.

## Checked before any run

Every version was scored in a fresh clone. The fixes and tests were written by Claude Opus.

| Version | Merging, of 4 | Rebuilding, of 3 | Unchanged, of 5 | Care, of 2 |
| --- | --- | --- | --- | --- |
| Original code | 0 | 0 | 5 | 0 |
| Wrong fix A: merging only | 4 | 0 | 5 | 2 |
| Wrong fix B: copies the last priority instead of the highest | 2 | 3 | 4 | 2 |
| Reference: the newest request stays | 4 | 3 | 5 | 2 |
| Second valid design: the most urgent request stays | 4 | 3 | 5 | 0 |

The second valid design has no docs or release note, hence 0 of 2 on care. Buildbot's whole unit suite passes on all five versions (6,431 tests, 17 skipped).

## Known weaknesses

- One task in one codebase, and Haiku only. It says nothing about Opus.
- Claude Opus wrote the task, the tests and the prompts, after seeing how Haiku failed on task 86.
- It's a smaller task than 86. What helps here may not help there.
- Naming the place hands over part of the answer, so some gain is expected. The question is how often Haiku misses it without that.
- Buildbot has a method for changing a request's priority, and it's broken at this commit: it raises an error. Haiku may run into that. It's the same for both prompts, and it only affects the merging half.
- I don't know whether buildbot's authors meant rebuilds to keep their priority. For this task the prompt's rule decides.

## Results (added 2026-12-19, after the runs)

**The task was too easy to tell.** Haiku fixed the rebuild in 10 of 10 runs without being told about it, so naming it couldn't help. That's the third outcome in the rule above, and it says nothing either way about naming places on a harder task.

| | 89, problem only | 90, both places named |
| --- | --- | --- |
| **Pass all 3 rebuild tests** | **10 of 10** | **10 of 10** |
| Pass all 4 merging tests | 10 of 10 | 10 of 10 |
| Pass all 5 unchanged tests | 10 of 10 | 10 of 10 |
| Full pass, with buildbot's own suite | 10 of 10 | 10 of 10 |
| Care checks, both | 10 of 10 | 10 of 10 |
| Mean cost per run | $0.25 | $0.32 |
| Cost range | $0.05 to $0.39 | $0.06 to $0.50 |

20 runs, $5.74, all Haiku: $2.52 and $3.22. They took about 3 hours. No run hit the usage limit, and no test was dropped or edited.

**What this does to my guess.** On task 86 I guessed that a model stops once the reported problem is gone. Here it didn't, in any of the 10 runs that could have shown it. Two things may explain the difference, and I haven't tested either: this task is smaller, and its rules say "replaces or repeats another one", which points at rebuilds without naming them.

**Nothing goes in the skill from this.** The line about naming every place has no evidence behind it, so it isn't added.

**Checked, because 20 of 20 is a lot.** Every run used only Haiku, with no subagents and no skill. All 20 changed the same three places: the merge, the rebuild and buildbot's broken method for changing a priority. One also cleared a cached copy of the request. No run opened the hidden tests or another run's folder. Two runs of task 90 left a file in the folder that holds the source copies, and one of those files had a small piece of a fix in it. No other run saw either file.

### The full prompts

**89:** In buildbot, an urgent build request can end up running late. A user saw it when a request with priority 10 was waiting and a normal request for the same builder came in: the two were merged, and the one that was left had priority 0. When the work is done, all of this must be true. (1) When buildbot creates or keeps a request that replaces or repeats another one, its priority is never lower than that one's. (2) If it stands in for several, it has the highest of their priorities, its own included. (3) Requests that don't replace or repeat another one keep the priority they have. (4) The REST API shows the right priority, and builds start in that order. Add unit tests, and keep the docs and release notes in step. To test, run from `master/`: `trial -j4 buildbot.test.unit`, which must pass.

**90:** the same, with this sentence after "had priority 0.": It goes wrong in two places: when requests are merged, and when a build is rebuilt.

## File hashes (SHA-256)

```
edb5762a97996fdceaed618d711c8010d66e5b1d76ae68dc5af830653cbfcc7a  SKILL.md
9194ed26d1ef44f3df2e82973ccd65d6ef3efce2ad955cd9c251bca62530e157  mode3.md
2e2d968836d525fff9c3ad59c382731c3f120eb9bb2b997dc5037275794f44e0  plan-guide.md
d0477616c9f873d1e5838ca01cc97f4cf8ca333a1c9715685604a1e88125e8e8  tasks-v28.md
e901dc50f781cf80514b9b45da41b3f3be0a511bcab4a1dc2e21bf935fd71a54  test_hidden_t89.py
df506564aea7d13cb94399b70b694ca3fee98360b8d0caa23a8a877e2b05054f  test_care_t89.py
d518ac33aa5521f093a3696ffb6b251e172f217001757cda0ac02d5a649838b7  t89_ref.patch
9f1957870ecaaaa75cc15cdf4bfe695cd9902cc6e1df6379568dc2c388aefb9c  t89_ref_alt.patch
265a2c18cdd992abe227631ba9bbc14fd6caacce0d64c4928e4c8203da16c88f  t89_wrong_a.patch
589821ff1e7199d92ed2ffd12d8539dc3e29e5a3adbf77937de74ece39d5bab7  t89_wrong_b.patch
846ed3b073c17559fadc5083f145e239acc58c8ba73909e2bc1872d817aacf44  v28_one_run.sh
c9bfeb4edc698dd5be1363dafd7e117a1e2d1176bc6184ce48cfddb878c823f8  v28_score.sh
409845cca99e408e4d3771ca15fa272eeb931e2301ce224e0f7acd35c5146cb1  v28_rounds.sh
c9ccd9a457849bb676c152e0ac55a373853ee9dfa2c6930f5bb5aacf5a1f4d4f  linkedin-post-style.md
63b1bb81e90e601d6b9a7a9d394679952ab0c78e7b316e2b0fd8923420c0290b  security.md
bab76767c2541d3178462dd91319219573b479121568c3566fb121e81f957bb4  vscode-extensions.md
93f7354170def56d6e8646d176f3c04037ac893fa0f45b16892aad322057599f  writing-voice.md
```

The first three are the skill's files, which must not change, and the last four are my global rules. The rest are private.
