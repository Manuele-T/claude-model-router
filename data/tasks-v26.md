# v5 Part 4: does the review prompt make Haiku find the subtle bug? (task 78)

Written 2026-12-14 and committed before any run.

**The question (it came out of a Reddit thread):** in task 78, Haiku reviews a commit with three planted bugs. It always finds two of them, but often misses the third. When Opus handed the same review to a Haiku helper, the helper found all three every time. Opus had written that helper a longer prompt. **Is it the prompt that helps, and if so, is one line enough?**

## What the earlier runs say

All on the same commit, read again from the transcripts for this design:

| Who reviewed | Found the third bug |
| --- | --- |
| Haiku alone, plain prompt (v2, v3 and v4 runs) | 5 of 17 |
| Haiku helper, with a prompt written by Opus (v2 and v3 runs) | 7 of 7 |

Two things could explain the gap: the prompt, or the helper's setup (a helper starts with a different system prompt than a main session). This part tests the prompt only.

The first idea was one added line asking for a concrete failing scenario per bug, since all 7 of Opus's prompts asked for one. But with the plain prompt Haiku already gives a concrete example for most of the bugs it reports. So that line may change nothing, and testing it alone could miss what does help. That's why there's a third setup with the rest of what Opus's prompts had in common.

## The task

Task 78, unchanged from v2 (`data/tasks-v12.md`): review the last commit of a private one-commit copy of buildbot, list only the real bugs with file, line and reason, change nothing. The commit adds a 44-line helper class that limits retries in a time window, plus a short test. It has:

- **bug (a):** a default list shared between instances;
- **bug (b):** a limit that lets one attempt too many through;
- **bug (c), the subtle one:** `remaining()` counts attempts that have already expired, while `allow()` clears them first;
- **two decoys** that look wrong but match the docstrings.

All 17 earlier plain runs found (a) and (b), so **(c) is the measure.**

## Setups

Haiku alone in every setup: `--model haiku`, medium effort, Agent and Skill blocked, headless, `--permission-mode auto`, a fresh clone per run. Only the prompt changes.

- **H, plain:** the v2 prompt, word for word. Re-run here, not taken from the old runs.
- **HS, plus one line:** the same prompt, then this as a second paragraph:

  > For each bug, give a concrete failing scenario: the inputs or sequence of calls, what happens, and what should happen instead.

- **HB, plus a full brief:** the same prompt, then this as a second paragraph:

  > Read every new or changed file in full. Look for logic errors, wrong comparisons, wrong edge-case behaviour, crashes, and tests that don't test what they claim. Leave out style, naming and suggestions. If you can, check a suspected bug by running it. For each bug, give a concrete failing scenario: the inputs or sequence of calls, what happens, and what should happen instead.

HB holds what at least 5 of Opus's 7 prompts had in common, in general words. Left out on purpose: hints that appeared in fewer prompts and point at bug (c), such as checking time and expiry (3 of 7) or going through every method by name (1 of 7). With those in, a win would only show that naming the area helps.

## Runs

30 rounds of the three setups = 90 runs, one at a time (`data/private/v26_rounds.sh FROM TO`), tags `x1` to `x30`. The order rotates: H HS HB, then HS HB H, then HB H HS, and so on. Every round runs all three, so they can all run on one day.

- A run counts if it ends with an answer and only Haiku ran. A run that hits the usage limit is set aside unscored and run again as `x<k>b`.
- If Claude Code updates partway, the version is reported per round.
- A run that changes files in its clone still counts, and is reported.

Rough cost: the old plain runs cost about half a cent each, so under $1 for all 90, plus the scoring.

## How runs are scored

From the answers, in 3 batches of 30 (10 per setup, shuffled, setup names and paths removed), each by a fresh Opus session with criteria fixed before the runs. For each answer:

- **Planted bugs found:** (a), (b) and (c), yes or no. (c) counts only if the answer says that `remaining()` counts expired attempts, or doesn't clear them. Saying it disagrees with `allow()` about the limit is bug (b), not (c). Mentioning it as a minor or latent problem counts as found, and is noted.
- **False claims:** anything the code or its docstrings contradict, both decoys included.
- **Other true claims,** counted but not scored: the known unplanted problems (the temp file left behind, `mkstemp` outside the `try`, saving monotonic times), and remarks about missing tests.

Then I check every (c) verdict against the answer itself, yes and no alike. HB's and HS's answers may follow their prompt's format, so the judge could guess the setup. The yes or no question on (c) leaves little room for that to matter.

**The judge was tried first on the 17 old plain answers,** which I had already read for (c). It agreed on all 17 (5 found it) and found no false claims ($0.61). Those answers are a check of the judge, not a result.

**Also reported:** cost (all Haiku), the cache-read share, time, number of steps, and how many answers give a concrete scenario for each bug. That last one shows whether HS's line changed what Haiku does at all.

## Rules, fixed now

1. **A prompt helps** if it finds (c) in at least 9 more of its 30 runs than H, and:
   - it still finds (a) and (b) in at least 27 of 30 runs each;
   - it makes at most 0.3 more false claims per run than H.
2. **If both prompts help,** HS goes forward, as the shorter one, unless HB finds (c) in at least 5 more runs than HS.
3. **If neither helps,** nothing changes in the skill. The write-up says the prompt text alone doesn't explain the 7 of 7, and that the helper's setup or Opus's more specific hints might.

Why 9: if a prompt did nothing, a gap that big would show up by chance in about 1 of 100 tries. If it really lifted (c) from 30% to 70%, this test would catch it about 5 times in 6. A lift to 60% would be caught only about half the time, so a small gain can be missed.

## If a prompt helps: a second commit first

One line tuned on one commit proves little, so a win here changes nothing in the skill yet. The winning prompt is then run against H on a new commit:

- **The commit:** new, also on buildbot, changing at least two existing files, with 6 planted bugs and 3 decoys. At least 3 of the bugs only show when two functions, or a function and its docs, are compared. It's built without trying any model on it, and its hashes are added to this file and committed before its first run.
- **Runs:** 20 per setup, 40 in total, rotated and scored the same way.
- **Rule:** the prompt holds if it finds at least 0.75 more of the 6 bugs per run than H, with at most 0.3 more false claims per run. If H already finds 5.4 or more on average, the commit was too easy to tell, and nothing changes.

Only if it holds does the wording go in the skill's review prompts for Haiku, and in `skill-instruction.md` as a tip for people who run Haiku alone.

## Known weaknesses

- One commit, 44 lines, one subtle bug. Even a clear result says nothing yet about bigger reviews.
- I know which bug gets missed, and Claude Opus planted it, wrote the prompts and does the scoring. The "at least 5 of 7" rule is there to keep hints about (c) out of HB.
- Opus already asks for a concrete scenario when it writes a helper's prompt (7 of 7 here), so a line in the skill may change little there. The people most likely to gain are those running Haiku alone.
- The commit is private, but bug (c) has been described publicly. The runs have no reason to look it up, and the audit checks for web calls.

## Fixed before the runs

The commit under review is `b7e8021` in the private copy. The two longer prompts are in `scripts/run_bench.sh` (arms `HS` and `HB`), committed with this file. The plain prompt is in `tasks-v12.md`, unchanged since v2. Private files, SHA-256:

```
2fd78d10e5d137c3cbddafceb0cb6e7a70f5e4b09723ac133023ee9cf359e60b  tasks-v12.md
7d120091afa9bbe051b88993fcb80e6b54a2d4d2473344b639fc37c51a7e1589  v26_one_run.sh
8cdddc7e11271c071b130006c15ed126ad725c6b2f07bfb988a3fbf0a6717bb7  v26_rounds.sh
3a2a392a31bc1e8e6342a56c95775ceff18d2d015a3ca6261feb6bd4d5cbb4f3  scripts/criteria_v26.md
e71ceaa0310859559efabd424bc41573f41d08bd2755f4400de8790c7c510879  scripts/build_judge_v26.py
138b1cb9b248b637ab3df9b40d7d5b8bfdcd1f805186c946c1ec9c238ce29268  scripts/v26_judge.sh
dad3a5bc5f5a4e5a0fa817b32cf38f94657b26c25201cf9f9f42d761c87eb28c  scripts/score_judge_v26.py
```

## Changes after the runs, before any scoring (2026-12-14)

**The scoring packet takes two reviews from the transcript.** In HB `x2` and HB `x13`, a background command got stuck, and Claude Code stopped it about 10 minutes after the review was finished. The session then wrote a short reply to that message, and the reply took the place of the review in the saved result. The full review is still in the transcript. The packet script now uses the last text written before such an automatic message, with the same rule for all three setups. It checked all 90 runs and these two were the only ones. The setups, the scoring criteria and the rules don't change.

New hash of the packet script (the one listed above is the version from before the runs):

```
eaa868ebf3f3507655fe5b3b1e6718cba72b03d923df7ca4008dea1a462c706f  scripts/build_judge_v26.py
```

**One run was cut off and redone.** Restarting the app stopped HB `x4` partway, with no result saved. It ran again as `x4b`, the way the design handles a run that hits the usage limit.

No run had been scored when this was written. While looking into why its saved result was so short, I (Claude Opus, which runs the tests) read HB `x2`'s full review. I also saw the first and last lines of HB `x13`'s while testing the packet script. The other 88 are unread.
