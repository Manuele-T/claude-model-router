# v6, last part: should Opus just do small features itself?

Written 2026-12-19, before any run. This is the last addition to v6.

**Why.** For a coding task the skill picks mode 3: Opus writes a handoff, Haiku does the work, Opus reviews. In Part 2 (`data/tasks-v27.md`) the handoff alone cost about $0.48 on a small feature, and Opus doing that whole feature by itself cost $0.65 to $0.92. So on small features mode 3 may not save anything. That came from runs made for another question, and the finished work was never scored.

**The question:** on a small feature, is mode 3 worth it compared with Opus alone?

## The tasks

Both on buildbot at `c5cdcf3`. Nothing is planted. Prompts are paraphrased here, and the full text is published with the results.

| # | Task | Kind |
| --- | --- | --- |
| 98 | A REST endpoint that lists the builds running on a worker, oldest first, in the same format as the other build lists, with spec, release note and tests. Same prompt as in Part 2 | An endpoint, close to ones buildbot already has |
| 103 | An option for the build status report that skips builds shorter than a given number of seconds, with the edge cases spelled out, plus docs, release note and tests | An option on an existing class |

Two kinds on purpose: two endpoints would only support a rule about endpoints.

"Small" here means the request names one thing to add, and the change should touch at most 2 code files. Tests, docs, the API spec and release notes don't count.

## The setups

| Arm | Setup |
| --- | --- |
| F | Opus alone, no subagents, no skill |
| M3 | The skill's real mode 3, the same arm as in Part 2: handoff, Haiku, Opus review |

4 runs each per task, **16 runs**, tags `s1` to `s4`, one at a time. The order is reversed every other round. Everything else is as in Part 2. The three earlier runs of plain Opus on 98 aren't reused, because they're where the idea came from.

## Scoring, fixed now

- **A run passes** if the hidden tests, buildbot's own unit suite (re-run once on a failure) and the care checks all pass. Care means what the prompt asks for besides code: the API spec for 98, the docs page for 103, and a release note for both.
- **Cost** is reported per model, and M3's is split into handoff, Haiku and review.
- **Opus alone gets the skill's own cost added.** If the skill sends a small feature to Opus, loading the skill still costs something. So F's mean cost gets the mean overhead, in dollars, from Part 2's 16 overhead runs: the extra cost on each of its two small jobs, averaged. Both numbers are shown.
- **Time** is reported too, but decides nothing.

**The rules, per task:**

1. **Mode 3 pays off** if it's at least 25% cheaper and passes at least 3 of 4.
2. **Mode 3 doesn't pay off** if it's less than 10% cheaper, or if it passes at least 2 fewer runs than Opus alone.
3. Anything in between is a small saving, reported as measured.
4. If Opus alone passes at least 2 fewer runs than mode 3, cost doesn't decide, and rule 2 can't apply.

Why 10% and not zero: mode 3 also asks the user to start a second session and wait, so it has to earn that.

**What happens next:**

- **It doesn't pay off on both tasks:** the skill gets one new line, and that line has to pass step 2.
- **Anything else:** no change to the skill. The result is published as it is.

## Step 2, only if a line is added

The line, fixed now, goes in the skill's "small job" rule:

> A small feature: mode 1. The request names one thing to add or change, and you expect it to touch at most 2 code files (tests, docs, API spec and release notes don't count). A bug with an unknown cause isn't small.

It's checked the way picking was checked in Part 2: the skill is named, and a run stops once helpers or the wait for Haiku would start. 5 prompts, 3 runs each, 15 runs, and neither 98 nor 103 is one of them:

| Prompt | Should pick |
| --- | --- |
| 64, one endpoint (v2) | Mode 1 |
| 104, a small option in another codebase (beets) | Mode 1 |
| 83, the bigger feature from v5 | Mode 3 |
| 97, a bug with an unknown cause | Mode 3 |
| 91, a big docs check | Mode 2 |

**The line stays if at least 14 of 15 are right and no prompt is wrong twice.** Otherwise the skill goes back to how it was. There's no second try with other words.

## Cost and time

Step 1: 16 runs, roughly $10 to $15 and 2 hours. Step 2, if it happens: 15 runs, roughly $8 and under an hour.

## Known weaknesses

- Two tasks, one codebase, four runs per setup. Only a clear gap shows.
- Claude Opus wrote the tasks, the tests, the rules and the line, after seeing the hint in Part 2.
- Mode 3 is asked for by name, as in Part 2, so this measures mode 3 and not whether the skill would pick it.
- The skill's overhead comes from other small jobs, not from these two.
- Step 2 only checks what the skill picks. It doesn't measure again what the new pick costs.
- Task 98's tests were tried on three finished solutions by plain Opus from Part 2. All three passed, so Opus alone will probably pass 98.

## Checked before any run

| Solution | Task 98: hidden, care | Task 103: hidden, care |
| --- | --- | --- |
| Original code | 1 of 9, 0 of 2 | 1 of 14, 0 of 2 |
| Reference | 9 of 9, 2 of 2 | 14 of 14, 2 of 2 |
| Looks right but isn't, A | 8 of 9 hidden (sorts by build id, not start time) | 12 of 14 hidden (a reconfig misses the change, and builds over a day are measured wrong) |
| Looks right but isn't, B | 6 of 9 hidden (also lists finished builds) | 10 of 14 hidden |

- Buildbot's whole unit suite passes on both references.
- Prompt 103 says that a reconfig that only changes this option takes effect, so that its reconfig test is fair.
- The runner was tried with a stand-in for the `claude` command. Scored: Opus alone, a mode 3 run where Opus works from a subfolder, and one where Opus ends before Haiku. Not scored: one where Haiku's session stays open, and one with no handoff.
- The rules were tried on 7 made-up sets of numbers and gave the expected answer each time.
- The wording of prompt 104 is fixed. Step 2's runner will only be built if step 2 happens, with the same stop hook as Part 2.

```
edb5762a97996fdceaed618d711c8010d66e5b1d76ae68dc5af830653cbfcc7a  SKILL.md
9194ed26d1ef44f3df2e82973ccd65d6ef3efce2ad955cd9c251bca62530e157  mode3.md
2e2d968836d525fff9c3ad59c382731c3f120eb9bb2b997dc5037275794f44e0  plan-guide.md
e883610e1a833fc58370e540a4c53a5378a84b4c0d0585a3321d8d791f7052a3  run_bench.sh
a25bd17478051aaef5b9da5b7ee9bc861060ff1f34e33aa19354c25291bd574b  verify_models.py
a3fad47c2fad343d116d7e12b720f3a00354c9d6d2b955f869a13a833d60ecc8  tasks-v30.md
abd59c75522ed36c537a5d4e15d304873ce8cf4322c9b8e37f9a71c63deab99b  v30_one_run.sh
449f13e1055f9ac90cf8f7d5051b53d8b375a18e9888a09b196e04255252176e  v30_rounds.sh
e2e9dd493d5ade27f1552dc44ee2dec6d3f5e899dd6307ca4c72dd7afa5365dc  v30_report.py
e0f636c647399656f634794dd5347404f1a9d943010703e0fb0ab408f4048adc  v27b_report.py
68812aaa8224308ac3c675151d2a58d41a9ab4e3a371cec632104fc065306fe9  test_hidden_t98.py
b2bbd910ff78e570831f6dbf40d6595d1e5c78403bc1a23222e9579291ac1135  test_care_t98.py
d3148c943f3b822f1f885ddaab8fd88b6953c08c12a771204853d73a2eabafa2  test_hidden_t103.py
ffcc5a9a4e912f75ed0cd0cc3af4833bd7fcb7449350684804d46f5078e71345  test_care_t103.py
3afde441cece9e35a256fb792c24516ba0929a2387ecc61cab2f9993da0b19a3  t103_ref.patch
9c1dede3d1dbc65fc75f516844fdbe911f91fd3ba959b3ae25bff6c14598cf76  t103_wrong_a.patch
8f635f26813b57d7f2445d3cc76a09644178996493c989c96b55946aea80a278  t103_wrong_b.patch
738290b03508b710cb4795614f0cbe0a5dd7d3314e0038cafecefef6eccbab6e  t98_ref.patch
d42ad9970468bb37c87b9737db493072d80a92cb0a58ffc0dedcd8441bb43439  t98_wrong_a.patch
d324b9e47e6514781a9ab3fefc0a6de7a0e2498a0d22a78c6c8cab47069129f0  t98_wrong_b.patch
c9ccd9a457849bb676c152e0ac55a373853ee9dfa2c6930f5bb5aacf5a1f4d4f  linkedin-post-style.md
63b1bb81e90e601d6b9a7a9d394679952ab0c78e7b316e2b0fd8923420c0290b  security.md
bab76767c2541d3178462dd91319219573b479121568c3566fb121e81f957bb4  vscode-extensions.md
93f7354170def56d6e8646d176f3c04037ac893fa0f45b16892aad322057599f  writing-voice.md
```

`run_bench.sh` and `verify_models.py` are in `scripts/`, the skill's files in `skills/model-router/`, and the last four are my global rules. The rest are private.

# Results (added 2026-12-19, after all runs)

16 runs, $11.79, all on 2026-12-19, Claude Code 2.1.331. Nothing was re-run or left out.

**It depends on the feature. Mode 3 pays off on the report option and not on the endpoint, so the rules say: no change to the skill.** Step 2 isn't needed.

| Mean per run (4 runs) | Passed | Cost | Cheapest-dearest | Time |
| --- | --- | --- | --- | --- |
| **98, the endpoint:** Opus alone | 4 of 4 | $0.64 (all Opus) | $0.56-0.73 | 2.1 min |
| Opus alone, plus the skill's own $0.12 | | $0.76 | | |
| Mode 3 | 4 of 4 | **$0.80** (Opus handoff $0.52, Haiku $0.04, Opus review $0.24) | $0.76-0.85 | 5.3 min |
| **103, the report option:** Opus alone | 4 of 4 | $0.85 (all Opus) | $0.68-1.02 | 3.7 min |
| Opus alone, plus the skill's own $0.12 | | $0.97 | | |
| Mode 3 | 4 of 4 | **$0.66** (Opus handoff $0.47, Haiku $0.03, Opus review $0.16) | $0.63-0.69 | 4.4 min |

**Against the rules:**

- **98: it doesn't pay off.** Mode 3 cost 5% more, and the rule asked for at least 10% less.
- **103: it pays off.** Mode 3 cost 31% less, and the rule asked for 25%.

**If you don't name the skill, the $0.12 doesn't apply.** Compared with plain Opus, mode 3 cost 24% more on 98 and 22% less on 103.

**What it shows:**

- **The handoff and the review are nearly the whole bill.** Haiku's share was 2 to 5 cents. Opus spent about $0.50 explaining the job and $0.16 to $0.24 checking it, on either feature.
- **So mode 3 costs about the same on both, $0.66 and $0.80. What changes is how much Opus alone costs.** With a fixed cost of about $0.70, there's nothing to save on a job Opus does for $0.64.
- **"Small" wasn't a good enough sign.** Both features fit the definition above and got opposite answers. The line I had planned would have sent both to Opus alone.
- **Mode 3 took longer:** 2.5 times as long on the endpoint, and about a fifth longer on the option. The user also has to start Haiku.

**Not scored, from reading the changes:**

- On the endpoint, the Opus review changed code in 3 of 4 runs: it added the missing `property` filter in one, and worker names in the address in two. On the option it changed nothing in two runs and only docs or the release note in the other two.
- One mode 3 endpoint (`s2`) doesn't handle the `property` filter that buildbot's main build list has. All 4 by plain Opus do. The tests don't check it.
- In one run (`103`, `s3`) Haiku left a test log in the repo, because a guard on my computer stops it from deleting files. It said so, and so did the review.

**Limits:** two features, one codebase, 4 runs each. Every run passed, so this only compares cost. Opus alone varied a lot on 103, from $0.68 to $1.02, so the 31% is rough. Its cheapest run still cost about the same as the dearest mode 3 run ($0.685 against $0.688). Cache reads were 92-95% of mode 3's tokens and 19-28% of its estimated cost.

## The prompts, word for word

**98:** Add a REST endpoint `/workers/{workerid}/running_builds` that lists the builds running on a worker right now, oldest first, in the same format as the other build lists. Follow the conventions of the existing API, with its spec, docs, a release note and unit tests. To test, run from `master/`: `trial -j4 buildbot.test.unit`.

**103:** Add a `min_duration` option, in seconds, to buildbot's `BuildStatusGenerator`, so people don't get messages about very short builds. When it's set, a finished build that took less than that is not reported, and one that took exactly that long or longer is reported as before. Messages about a build that has just started (`report_new`) are still sent. The default is `None`, which changes nothing. A reconfig that only changes this option takes effect. Anything that isn't `None` or a number of at least 0 is a config error. Add unit tests, and update the docs and add a release note. To test, run from `master/`: `trial -j4 buildbot.test.unit`, which must pass.
