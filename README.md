# claude-model-router

Does delegating work to cheaper models actually save money? I started this project to find out which tasks can go to cheaper models without losing quality, instead of relying on Opus by default. I also wanted to see how and when Opus spawns and coordinates subagents.

**Short answer: it depends on the job.**

- **Big reviews: yes, a lot.** Opus with 16 Haiku helpers found more than twice the errors Opus alone found, for 42% of the cost.
- **Coding: if the job is big enough.** With every step counted, my skill's coding mode cost 34% less than Opus alone on a bigger feature, 22% less on one small feature and 24% more on another.
- **Small reading jobs: not really.** Haiku helpers saved 4-5% on my smallest codebase, and their docs check was the weakest.
- **Left alone, Opus never delegated** in my v1 and v2 runs, not even on an 85-page docs check. It had to be told to.

This repo has the **skill** that picks a setup for you, a **checker** that shows which model really ran and what it cost, and the results of more than 900 benchmark runs.

> Costs were corrected on 13 December 2026, after a Reddit reader spotted a wrong price in my checker. The main conclusions hold. [What changed](docs/cost-corrections.md).

## Install the skill

You need Claude Code 2.1.305 or later, and `CLAUDE_CODE_SUBAGENT_MODEL` unset (or every helper runs on whatever model it names).

```bash
git clone https://github.com/Manuele-T/claude-model-router.git
mkdir -p ~/.claude/skills
ln -s "$PWD/claude-model-router/skills/model-router" ~/.claude/skills/model-router
```

It's a link, so updates to your clone apply right away. Start a prompt with `Use the model-router skill.` and describe the task. Opus picks one of three setups and tells you why in one line:

1. **Small job:** Opus does it alone.
2. **Big reading or review job:** Opus splits it into pieces of about 400 lines for up to 16 Haiku helpers, then checks what they found.
3. **Most coding tasks:** Haiku writes the code, then Opus reviews it and runs the tests. You start Haiku with one command in a second terminal.

It also loads by itself on big report-style reading jobs. `no routing.` turns it off. On new prompts it picked the expected setup in 30 of 30 runs, and loaded only when it should in 18 of 18. Most were clear cases, though. On a small job, asking for it adds about $0.12.

**Local Claude Code sessions only** (terminal or desktop app), not cloud sessions or claude.ai chats. If you have an API key, Opus can start Haiku for you, but everything then bills the key. Read [how to use the skill](skill-instruction.md) before you turn that on.

For bigger features, the skill can also [write a plan in chunks](skills/model-router/plan-guide.md). I've measured that once: it didn't help, and cost about the same as Opus alone.

## What I'd use today

| What you're doing | What I'd use | Why |
| --- | --- | --- |
| A small, testable coding task you'll review yourself | **Haiku alone** | 1-10% of Opus alone's cost on five coding tasks, with working code in every run |
| Coding where care matters | **Haiku, then one Opus review** | 52-61% cheaper than Opus alone when Haiku gets the raw task, 34% with the brief my skill writes first (one feature). The review caught most of what Haiku left out |
| The same, when you want it more reliable | **Opus delegating to Haiku** | Caught a little more than one review did, for about 1.6x its cost on four tasks |
| A small feature Opus would finish in about two minutes | **Opus alone** | Briefing Haiku and checking its work cost more than Opus just doing it, on one feature |
| Hard logic, like fair queueing for locks | **Opus, and check the result** | Haiku failed 5 of 5 runs, Opus 2 of 4 |
| A big review or audit | **Opus with many Haiku helpers, about 400 lines each** | On two checks of 80+ pages, 16 Haiku helpers found more than 1, 4 or 8 did. On one of them, 16 Opus helpers found about the same for 4x the cost |
| A big review on a budget | **A Haiku session with Haiku helpers and Haiku verifiers** | About 90% of the finds for about a quarter of the cost, on one task. You start that session yourself |
| Reviewing code, where every bug counts | **Keep Opus involved** | Haiku alone missed the same subtle bug in 20 of 30 reviews |

**Strong hints, not proof:**

- Most setups ran 2 to 5 times per task, and costs are API list prices, a stand-in for subscription usage.
- Claude Opus wrote the hidden tests and checked the errors. A few tests had flaws, reported in the results.
- Haiku then review isn't flawless: in a later re-run, 13 of 15 coding runs passed every hidden test.
- Up to v5, Haiku got the raw task in the Haiku-then-review runs. The skill has Opus write a brief first, which costs about $0.50. I only counted it in v6.

**Takeaway: cheaper tokens don't necessarily mean cheaper tasks, and the most expensive model isn't always the one doing the useful work. Measure the whole workflow.**

## The experiments

| | What I tested | What I found |
| --- | --- | --- |
| **[v1](docs/v1-results.md)** | Reading code, three codebases up to ~52k lines | Opus plus Haiku saved 4-5% on the smallest, 43% on the middle one and 75% on the biggest, where Opus alone still found the most on the largest docs check |
| **[v2](docs/v2-results.md)** | ~100k lines, writing code, and no Opus at all | Haiku alone wrote working code for 95% less on five harder tasks, but took less care |
| **[v3](docs/v3-results.md)** | Haiku with an Opus review, and 1 to 16 helpers | The review setup cost 61% less than Opus alone. 16 Haiku helpers found 4 times what 1 found, for 47% more money |
| **[v4](docs/v4-results.md)** | Ideas from Reddit | An extra check step, a small Opus team and Haiku reviewing Haiku didn't beat the simple setups. Haiku with no Opus at all came close on a big review |
| **[v5](docs/v5-results.md)** | Does it hold up elsewhere? | Splitting paid off on a second codebase too, but pieces under about 400 lines added nothing. A plan in chunks and a longer review prompt didn't earn a place |
| **[v6](docs/v6-results.md)** | Where does Haiku break, and does the skill pick right? | One task Haiku always fails, and Opus half the time. The skill picks and loads as it should. Its coding mode saves less than I'd said, because I hadn't counted Opus's brief |

Numbers for each run are in [`data/results.md`](data/results.md).

## Three charts

**Big reviews: splitting the work is what helps, not the model** (v3)

<p align="center">
  <img src="charts/v3-splitting.png" alt="85-page docs check on buildbot, mean per run over 5 runs. 1 Haiku helper: 20 real errors, $1.37 (Opus $0.58 + Haiku $0.79), about 7 minutes. 4 Haiku helpers: 69, $2.32 (Opus $1.14 + Haiku $1.18), about 6 minutes. 8 Haiku helpers: 63, $1.86 (Opus $1.27 + Haiku $0.59), about 5 minutes. 16 Haiku helpers: 86, $2.01 (Opus $1.62 + Haiku $0.39), about 4 minutes. 16 Opus helpers: 89, $8.39 (lead $1.43 + helpers $6.96), about 4 minutes. Haiku, then Opus review: 50, $3.42 (Haiku $1.82 + Opus $1.59), about 12 minutes. For comparison, v2 runs re-scored on the same list: Opus alone 37 and 40 for $4.81, Opus plus Haiku 62 and 63 for $2.17 (Opus $1.31 + Haiku $0.85)" width="700">
</p>

**Coding: a cheaper model alone gets a long way** (v2; the "flagged a symptom" line [didn't hold up in later runs](docs/v3-results.md#parts-1b-and-1c-five-runs-for-the-other-setups-too))

<p align="center">
  <img src="charts/haiku-alone.png" alt="Five harder coding tasks: Opus alone $5.49, spontaneous Opus $5.65, skill-routed $5.41, forced Haiku $3.96, Haiku alone $0.28, Sonnet alone $1.32, all with working code. Docs check: Opus alone $4.81 finding 36 and 38 of 92 real errors, spontaneous Opus $4.64 finding 39 and 35, skill-routed $3.56 finding 55 and 70, forced Haiku $2.17 finding 58 and 63, Haiku alone $2.03 finding 42 and 41, Sonnet alone $2.53 finding 39 and 64. Wall time per run: about 21, 22, 24, 27, 13 and 11 minutes for the coding tasks, and about 7, 9, 4, 6, 12 and 6 minutes for the docs check, in the same order" width="700">
</p>

**Handing code to Haiku: it saves if the job is big enough** (v6, with every step counted)

<p align="center">
  <img src="charts/v6-mode3.png" alt="Three buildbot features, v6, mean per run over 4 runs, estimated API cost. Every run passed every test. Bigger feature: Opus alone $1.95, about 6 minutes; the skill's mode 3 $1.29 (Opus brief $0.53, Haiku $0.40, Opus review $0.36), 34% less, about 9 minutes. Small option: Opus alone $0.85, about 4 minutes; mode 3 $0.66 (brief $0.47, Haiku $0.03, review $0.16), 22% less, about 4 minutes. Small endpoint: Opus alone $0.64, about 2 minutes; mode 3 $0.80 (brief $0.52, Haiku $0.04, review $0.24), 24% more, about 5 minutes" width="700">
</p>

## Check your own transcripts

You don't need the skill for this. The checker reads any Claude Code sessions on your machine, read-only, with plain Python 3.8+ and nothing to install:

```bash
python3 scripts/verify_models.py                       # every session
python3 scripts/verify_models.py --project myrepo      # transcript paths containing this text
```

It shows which model each subagent really ran on, flags mismatches, and totals tokens and estimated cost per model. `--since` filters by date and `--csv` saves one row per subagent. Part of the output for one of my runs, an Opus lead with 16 Haiku helpers:

```
Subagents found: 16   mismatches: 0   fallbacks: 0   could not pair with an Agent call: 0

model        calls       input      output     cache rd    cache wr    est. $
haiku          204         408     259,989   12,515,951     997,801      0.38
haiku>100k       3           6       6,596      300,460       8,385      0.04
opus            25          56      21,596    2,243,852     110,064      1.76

Estimated cost as routed:       $2.18
```

If everything ran on Opus, check that `CLAUDE_CODE_SUBAGENT_MODEL` isn't set.

## Use at your own risk

This applies to any skill, script or other file in this repo, in any version, past or future:

- **It spends usage on your account.** The skill starts subagents and sessions that count toward your Claude plan's limits. Any script that uses an API key bills that key. Set a spend limit on the key first.
- **It runs commands and changes files in your project.** Try it on a throwaway copy or a clean git branch first, and read what it does before you approve it.
- **The results are measurements, not promises.** The savings and accuracy in the results pages come from my own runs on specific tasks. Yours may differ.
- **Anthropic's terms are up to you.** You're responsible for using it within Anthropic's terms for your own account. On a subscription the skill never starts Claude Code sessions by itself; that only happens on an API key.
- **No warranty.** Everything here is provided as is, under the [MIT license](LICENSE). I'm not responsible for costs, lost work or any other damage from using it.

## Credits

The routing skill's design (default to Haiku, escalate only with a reason, a routing log, user overrides) follows [Maleko91/claude-code-adaptive-subagents](https://github.com/Maleko91/claude-code-adaptive-subagents), which reports 3-15x token savings. The `SKILL.md` here was written separately. What this repo adds is the checker, which verifies which model actually ran, and the head-to-head comparison against forced Opus.

## License

[MIT](LICENSE). Use, modify and share it freely; keep the copyright notice so the credit stays with the work.
