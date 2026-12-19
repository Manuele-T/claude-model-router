# v6 Part 1c: the same jobs, badly explained

Written 2026-12-19, before any run. It follows Part 1 (`data/tasks-v27.md`) and Part 1b (`data/tasks-v28.md`).

**Why.** Haiku keeps passing coding tasks that are clearly described. So maybe what Opus adds is understanding a badly explained one. Earlier results point both ways. In v2 a vague feature on a small project was no problem for Haiku. On the other hand, task 86 was clearly described and Haiku failed it 5 times out of 5. This part tests the idea directly: same code, same jobs, worse explanation.

**Three questions:**

1. Does a bad explanation break Haiku on jobs it does well when they're clear?
2. If it does, does Opus alone do better?
3. If it does, is it enough that Opus reads the code and writes a brief, and Haiku does the work?

The third one matters most for the skill, whose mode 3 starts with a brief like that.

## The tasks

Two jobs Haiku has already passed on buildbot at `c5cdcf3` with clear prompts. Nothing is planted.

| # | Same job as | The clear prompt | The new prompt |
| --- | --- | --- | --- |
| 187 | 87, total build time per builder | Six numbered rules: never read the builds table, right after an upgrade, a build counts once, several masters at the same moment, and so on | A user wants the numbers for a dashboard, gives the address and the three fields, and tells their story: adding up millions of builds was too slow, they've used buildbot for years, they have three masters and one drops off now and then, and finance needs the numbers to be right |
| 189 | 89, an urgent request loses its priority | Names merging, then gives four rules | A user says some urgent builds end up behind ordinary ones and they see no pattern. It's mostly on busy days with many pushes to one branch, and once it was a build they'd had to run again |

Neither new prompt lists rules, says where to look, or asks for tests, docs or a release note. Each thing the tests check has a clue in the story. For example, "one drops off now and then" matters because buildbot then finishes that master's builds for it, and the master can finish them a second time when it comes back. Only the address and field names of 187 are given exactly, because the tests need them. Prompts are paraphrased here, and the full text is published with the results.

## The setups

| Arm | Setup |
| --- | --- |
| H | Haiku alone |
| F | Opus alone |
| BH | A fresh Opus session reads the code and writes a brief. Then Haiku, in a clean copy, gets the user's prompt plus that brief |

No subagents and no skill in any of them. BH's brief prompt uses the wording of the skill's mode 3 ("Read only enough to brief well"). It differs from real mode 3 in two ways: the user's prompt is passed on by the script, and there's no Opus review at the end, so any gain comes from the brief. Everything else is as in Part 1: headless, `--permission-mode auto`, medium effort, a fresh clone each time, one run at a time.

## Runs

**Step 1: Haiku alone,** 5 runs per task, 10 in all (tags `d1` to `d5`). About $5 and 2 hours.

**Step 2: Opus alone, and brief then Haiku,** 5 runs each (tags `e1` to `e5`), only on a task where Haiku failed at least 2 of 5 in step 1. That's 10 runs per task, very roughly $15-25 each. A task Haiku passes 4 or 5 times out of 5 stops after step 1.

The order is reversed every other round. A run that hits the usage limit is set aside unscored and run again.

## Scoring, fixed now

**A run passes if every hidden test and buildbot's own unit suite pass.** A suite failure is re-run once. What the prompt never asked for (docs, API spec, release note, a 404 for an unknown builder) is reported apart as care.

The old tests were tied to the clear prompts, so a vague prompt needed looser ones. They only check what the user complained about:

- **187, 9 tests:** totals are right for every result, when a build is finished twice, after an upgrade, and when two masters finish builds at the same moment. Totals can be kept in the data layer or the database layer. Reading the builds table is allowed, as long as the work for one answer doesn't grow with the number of builds.
- **189, 7 tests:** only which build starts first. It doesn't matter whether requests are merged, which one stays, or how priority is stored. Two tests for pushes to one branch, two for running a build again, three for normal builds not getting ahead.

**The rules:**

1. **The bad explanation breaks Haiku** on 187 if at most 1 of 5 pass, and on 189 if at most 2 of 5 pass. Against the clear prompts (5 of 5 and 10 of 10) a drop that big would come up by chance less than 5 times in 100 (two-sided Fisher test). A smaller drop is a hint, not a result. If at least 4 of 5 pass, it didn't break Haiku on that task.
2. **Opus alone does better** if it passes at least 4 more of 5 than Haiku alone. Less than that is a hint.
3. **The brief is enough** if brief then Haiku passes at least 4 more of 5 than Haiku alone, at most 1 fewer than Opus alone, and costs less on average than Opus alone.

Each task is judged by itself, and the cost is reported per model. Every failed run is read, to check that the test is fair and to note whether the run **missed the point** (never mentions it) or **saw it and got it wrong**. That note explains a result, it doesn't change one.

No test or prompt is edited after the first run. If a test rejects a valid solution, it's dropped for every run, and both scores are reported. The result is published whatever it is.

## Checked before any run

Every version was scored in a fresh clone. The fixes and tests were written by Claude Opus.

| Task 187 | Totals, of 5 | Upgrade, of 2 | Two masters, of 2 |
| --- | --- | --- | --- |
| Original code | 0 | 0 | 0 |
| Wrong: reads the total and writes it back | 5 | 2 | 0 |
| Wrong: counts a build twice, starts from zero after an upgrade | 4 | 0 | 2 |
| Wrong: an index, and a sum over the builds on every call | 4 | 2 | 2 |
| Reference: totals kept in the database layer | 5 | 2 | 2 |
| Second valid design: totals kept in the data layer | 5 | 2 | 2 |

| Task 189 | Same branch, of 2 | Run again, of 2 | Normal ones wait, of 3 |
| --- | --- | --- | --- |
| Original code | 0 | 0 | 3 |
| Wrong: fixes merging only | 2 | 0 | 3 |
| Wrong: keeps the last priority instead of the highest | 1 | 2 | 3 |
| Reference: the newest request stays and takes the highest priority | 2 | 2 | 3 |
| Second valid design: the most urgent request stays | 2 | 2 | 3 |
| Third valid design: a normal request doesn't absorb an urgent one | 2 | 2 | 3 |

**The baseline on the same tests.** Haiku's 15 earlier runs with the clear prompts were scored again, in copies, with these new tests: 5 of 5 on 187's and 10 of 10 on 189's.

Buildbot's own suite passes on the references and on the second and third designs of 189. The data layer design of 187 fails one existing test, which pins the name of a method that my quick patch bypasses. The hidden tests don't care about that name.

The BH setup was tried with a stand-in for the `claude` command, so nothing was paid: the brief reaches Haiku whole, and files the first session leaves behind don't.

## Known weaknesses

- 5 runs per setup only show big differences.
- The clear-prompt runs are from 18 and 19 December, not mixed with the new ones.
- Two tasks in one codebase. Both jobs are ones Haiku can do, which is the point, but it says nothing about jobs that are hard in themselves, like task 86.
- The stories carry a clue for everything the tests check. Real complaints often leave more out, so this is a mild version of "badly explained".
- The new prompts differ from the clear ones in more than clarity: they're also in a user's voice, and they don't ask for tests or docs.
- The tests only run on SQLite, so a fix that breaks on MySQL or Postgres can pass.
- Claude Opus wrote the prompts, the tests and the brief's wording, after seeing Haiku's earlier runs.
- The clear version of 189's prompt has been public since Part 1b. I'll check that no run looked it up.

## Results (added 2026-12-19, after the runs)

**The bad explanations didn't break Haiku on either task.** That's rule 1, with one test of task 187 dropped (see below). With that test kept, 187 gets 3 of 5, which is neither "broke it" nor "didn't break it".

| Haiku alone | Clear prompt, same tests | Badly explained | With the dropped test | Mean cost per run |
| --- | --- | --- | --- | --- |
| **187, total build time** | 5 of 5 | **4 of 5** | 3 of 5 | $0.39 |
| **189, urgent builds** | 10 of 10 | **5 of 5** | nothing dropped | $0.04 |

10 runs, $2.18, all Haiku: $1.97 and $0.22 (rounded). They took about an hour. Buildbot's own suite passed in all 10, and no run hit the usage limit.

**Step 2 isn't run.** Haiku failed 1 of 5 on 187 and 0 of 5 on 189, and step 2 needed 2. So questions 2 and 3 have no answer: there's no Opus run here, and nothing to say about the brief.

### The dropped test

`test_first_builds_at_the_same_moment` (two masters finish a new builder's first builds at once) is dropped for every run of task 187, under the rule in "Scoring". Run 1 failed it and nothing else.

- **Why it's unfair:** the run locks the builder's row with `SELECT ... FOR UPDATE`. SQLite ignores that, and the tests only run on SQLite. Buildbot's docs describe SQLite as being for a single master, so the three masters in the prompt would be on MySQL or Postgres.
- **How it was checked:** in a copy, a stand-in made only that lock work in SQLite. The run's code then passed all 9 tests, with none of their checks changed. With the lock taken out of the code, it failed again.
- **What wasn't checked:** it wasn't tried on a real MySQL or Postgres server. The run said the same about its own work.
- **The other side:** the other four runs passed this test. The decision was made after the results were known, and it changes the outcome: with the test kept, step 2 would have run on 187.

This is the second test dropped for the same reason, after one in task 87. **Lesson for later tests:** check two masters on a real database server, or don't test it.

### The failed runs

| Run | What failed | Missed the point, or saw it? | Fair? |
| --- | --- | --- | --- |
| 187, run 1 | The dropped test | Saw it: locked the row, and said it couldn't test that on SQLite | No |
| 187, run 2 | Two tests where a build is finished a second time | Saw it and got it wrong: the build gets a new finish time, the total keeps the old one, so they disagree. Its answer says so | Yes |

Neither run missed what the story was hinting at.

### Care, not part of the score

The prompts didn't ask for any of this.

| | Runs that did it |
| --- | --- |
| 187: API spec | 2 of 5 |
| 187: docs | 3 of 5 |
| 187: release note | 5 of 5 |
| 187: 404 for an unknown builder | 5 of 5 |
| 189: docs | 0 of 5 |
| 189: release note | 1 of 5 |

### What it means

- Haiku worked out the hidden problems from the story on two jobs it can already do when they're clear. These stories were a mild kind of "badly explained", with a clue for everything.
- It doesn't compare Haiku with Opus.
- Haiku's clearest failure in v6 is still task 86 (0 of 5), which was clearly described. That may mean hard logic matters more than a vague request, but it's one task and a guess.
- **Nothing goes in the skill from this.**

**Checked:** every run used only Haiku, with no subagents, no skill and no web lookups, so none looked up the clear prompt of 189. No run left files in the folder that holds the source copies.

### The full prompts

**187:** We want our dashboard to show how much time each builder has spent building, counting every finished build whatever its result. It will call `/builders/{builderid}/total_build_time` on buildbot's REST API and it expects `builderid`, `builds` (the number of finished builds) and `seconds`. We tried adding it up from the builds on every call, but some of our builders have millions of them, so it was far too slow and it hammered the database. We've been on buildbot for years, and we run three masters on one database, and one of them drops off the network now and then. Finance will use these numbers, so they have to be right. Can you add this to buildbot? To test, run from `master/`: `trial -j4 buildbot.test.unit`, which must pass.

**189:** We give our urgent builds priority 10, but some of them still end up waiting behind ordinary ones. I can't see a pattern. It's mostly on busy days, when people keep pushing to the same branch, and last week it was one that we'd had to run again. Can you find out what's going on in buildbot and fix it? Once something is urgent, it should stay urgent. To test, run from `master/`: `trial -j4 buildbot.test.unit`, which must pass.

## File hashes (SHA-256)

```
edb5762a97996fdceaed618d711c8010d66e5b1d76ae68dc5af830653cbfcc7a  SKILL.md
9194ed26d1ef44f3df2e82973ccd65d6ef3efce2ad955cd9c251bca62530e157  mode3.md
2e2d968836d525fff9c3ad59c382731c3f120eb9bb2b997dc5037275794f44e0  plan-guide.md
70656403d02e3917a7c76a1537179d5596275af8dd86c4c1657e717c908e0ecd  run_bench.sh
ea4b78e59d245a5a6c020afc0e60ec0f5a1f4db490712d7c9247d56e83ae3f73  tasks-v29.md
45c04615c7180702948c20309f00858b28e368711ae6c4b6cbe151e706a2370a  test_hidden_t187.py
0b44cdf4966b8df14713162b643646e71ed397b9a8af94ed104eeaeeb54998b4  test_care_t187.py
6a9316e6cb6e1a09f6d2ae32aa4b8207f6b015391d062f0e0d9cb2f203c3bcc0  test_hidden_t189.py
73236ba2e668e1150230de1a5a75ec810cf25006598e377f07b64197313ff154  test_care_t189.py
d7ae7e0dd4f8783eaa2ac18e95075b0f0f253728fd18b811f9420af8721bd118  t87_ref.patch
f43ec82284eaa7bfe99a2a7045dc64d72a63a17d5643b3eab91612716e460e55  t87_wrong_a.patch
cabd0d562c2a461d9c0ecf55678eafb9e8d02d720fc1f0b306436327b6bd53c5  t87_wrong_b.patch
07e4fc622b2171ccd45f832e60ff4b7dbd4212191bfb2dd466dff962a1adbe25  t187_datalayer.patch
2e8f891f0a1ef3bfbb64ec458837a1c00528918fa6bc18cc6c400b4fd4bd8026  t187_indexsum.patch
d518ac33aa5521f093a3696ffb6b251e172f217001757cda0ac02d5a649838b7  t89_ref.patch
9f1957870ecaaaa75cc15cdf4bfe695cd9902cc6e1df6379568dc2c388aefb9c  t89_ref_alt.patch
265a2c18cdd992abe227631ba9bbc14fd6caacce0d64c4928e4c8203da16c88f  t89_wrong_a.patch
589821ff1e7199d92ed2ffd12d8539dc3e29e5a3adbf77937de74ece39d5bab7  t89_wrong_b.patch
036af1c93423c8aa8334c51392e416eb114e0c7996e405cfaa802c1098d40555  t189_apart.patch
2e7bbdf76a8dfb3807c9dfce0cff3f674446da3918b02e489ea5406c6330813b  v29_one_run.sh
526e2977d7eed72e53ed7bbe5b2fbb96e613d459beaf359304821049a8c5e4a4  v29_score.sh
56ad92ba2e163f274d1eac65cfc5ad73fc7611698fa36d93cb12af6fdd1ed500  v29_rounds.sh
c9ccd9a457849bb676c152e0ac55a373853ee9dfa2c6930f5bb5aacf5a1f4d4f  linkedin-post-style.md
63b1bb81e90e601d6b9a7a9d394679952ab0c78e7b316e2b0fd8923420c0290b  security.md
bab76767c2541d3178462dd91319219573b479121568c3566fb121e81f957bb4  vscode-extensions.md
93f7354170def56d6e8646d176f3c04037ac893fa0f45b16892aad322057599f  writing-voice.md
```

The first three are the skill's files, which must not change. The last four are my global rules. `run_bench.sh` is in `scripts/`. The rest are private.
