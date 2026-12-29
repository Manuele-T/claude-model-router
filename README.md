# claude-model-router

Does delegating work to cheaper models actually save money? I started this project to find out which tasks can go to cheaper models without losing quality, instead of relying on Opus by default. I also wanted to see how and when Opus spawns and coordinates subagents.

> **This is ongoing.** The README now covers **Opus 5.6** only, and it will change as I test more.
>
> Everything from Opus 5.5 is still here for anyone who wants it: the old skill, the results, the charts and what I made of them. It's all in **[Opus 5.5: the old skill, results and charts](docs/opus-5.5.md)**. For a quick read, see the **[5.5 findings, summarised](findings-recap/5.5-findings-summarised.md)**.

This repo has two **skills** (one for Opus 5.6, one for 5.5), a **checker** that shows which model really ran and what it cost, and the results of my benchmark runs.

## Short answer for Opus 5.6, so far

- **Big docs checks: yes, but how much you save depends on the project.** With the new skill, Opus 5.6 and Haiku helpers found at least about as many errors as Opus 5.6 alone on three projects. It cost about a third less on two of them, and only 11% less on the third.
- **Coding: yes, with Sonnet 5.6 alone.** On ten coding jobs in two projects it passed everything Opus 5.6 alone did, for 39% of the cost on one and 42% on the other. It also passed the tests on two harder jobs, for 38% and 29%, but Opus handled more side effects there. Three more tricky jobs, one run each, didn't separate them either. Handing code to Haiku didn't save money once every step is counted.
- **What worked on 5.5 doesn't simply carry over.** The Haiku helpers that cut the cost by about half or more on 5.5 cost 10-20% more than Opus alone on 5.6.

## Which skill to install

| | [`model-router-5-6`](skills/model-router-5-6/SKILL.md) | [`model-router`](skills/model-router/SKILL.md) |
| --- | --- | --- |
| Made for | **Opus 5.6** | Opus 5.5 |
| What it does | Big docs checks with Haiku helpers. Everything else stays with Opus alone | Picks between Opus alone, Haiku helpers, and Haiku followed by an Opus review |
| How to install it | Below | [On the 5.5 page](docs/opus-5.5.md#install-the-55-skill) |

**Install one, not both.** Both load by themselves on big docs checks, and I haven't tested them side by side.

## Install the 5.6 skill

You need Claude Code 2.1.349 or later, because older versions may not allow enough helpers at once. `CLAUDE_CODE_SUBAGENT_MODEL` has to be unset, or every helper runs on whatever model it names.

```bash
git clone https://github.com/Manuele-T/claude-model-router.git
mkdir -p ~/.claude/skills
ln -s "$PWD/claude-model-router/skills/model-router-5-6" ~/.claude/skills/model-router-5-6
```

It's a link, so updates to your clone apply right away. If you linked the old skill before, remove that link first: `rm ~/.claude/skills/model-router`.

**For a big docs check, start Claude Code in your project like this:**

```bash
CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1 claude
```

Then pick Opus 5.6 and ask, for example: `Check docs/ against the code and report every claim that's wrong or out of date.` I tested it at medium effort.

**That setting matters.** With it, Opus waits for all the helpers at once. Without it, Opus is woken by nearly every one that finishes and re-reads the conversation each time. The skill notices, and tells you how to restart. You can also say `go on`, but in my one test the saving fell from about a third to about 12%. Use the setting just for this job, because it also turns off background commands.

It works in local Claude Code sessions only, not in cloud sessions or claude.ai chats.

## What the 5.6 skill does

1. Opus counts the lines of documentation and splits the pages into groups of about 300 lines.
2. Two Haiku helpers check each group against the code. They work separately, and often find different errors.
3. Opus waits for all of them, then checks what they found. A small script prints only the lines it needs.
4. You get one report. Your project files aren't changed.

| The job | What happens |
| --- | --- |
| A docs check of about 5,000 to 10,000 lines | Haiku helpers |
| A docs check over 10,000 lines | It tells you that's more than I've tested, and offers to split it or narrow it down |
| A smaller docs check | Opus alone, unless you ask for helpers |
| Coding, reviews, summaries, small edits | Opus alone |
| Anything, if you say `no routing` | Opus alone |

It loaded by itself in 9 of 9 runs on big docs checks, and stayed out in 8 of 8 runs on other jobs.

**It loads on every big docs check, also where it saves little.** On my third project it was only 11% cheaper than Opus alone. I kept it that way because it still cost less and found at least about as many errors. If speed matters more to you, say `no routing`: Opus alone took 4 minutes there, against 5.5.

## What I found on Opus 5.6

- **Opus 5.6 finds far more by itself.** On a docs check of 85 pages it found 149 real errors, against 30 for Opus 5.5, for $5.71 against $4.43.
- **It reads much more, and that broke my old skill.** Opus read most of the material again after its Haiku helpers, so delegating cost more than working alone. The new skill fixes that for big docs checks.
- **Sonnet 5.6 is the surprise on coding.** It passed every fair test on 15 jobs, for 27-56% of what Opus 5.6 cost. I dropped four tests as unfair, and the full findings say why.

**[All the 5.6 findings, with charts and tables](findings-recap/5.6-findings.md)**

## What I'd use today on Opus 5.6

| What you're doing | What I'd use | Why |
| --- | --- | --- |
| A big docs check | **The 5.6 skill** | At least about as many errors as Opus alone, for 65-68% of the cost on two projects and 90% on a third |
| A big docs check on a tighter budget | **Sonnet 5.6 alone** at medium effort | 12-21% cheaper than the skill, but it found 27% and 42% fewer errors on the two projects |
| A big docs check without the skill | **Sonnet 5.6 alone at high effort** | About as many errors as Opus alone, for 73% and 76% of the cost. It's slower, 10 to 13 minutes a run against about 7 |
| A small docs check | **Opus alone** | Helpers saved less there: 24% on one set of docs, with an earlier version of the skill |
| Coding | **Sonnet 5.6 alone** | It passed the same tests as Opus on all 15 jobs in two projects, for 27-56% of the cost. Three of those jobs had only one or two runs each. You pick it yourself, the skill doesn't do it |
| Tricky logic, where a missed side effect would hurt | **Opus alone** | On the two hard jobs it dealt with side effects that Sonnet left in. It isn't a guarantee: one Opus fix had the same problem |

**Strong hints, not proof:**

- I tuned the skill on buildbot and beets, and it took five versions. On mypy, where I hadn't tuned it on those pages, the saving was much smaller. Yours may differ too.
- On beets it found 11% fewer clear errors than Opus alone.
- The skill's numbers are means of three runs per project, scored blind by Opus 5.5. On buildbot and beets those runs used the last draft. The published version works the same way on docs checks, and has three scored runs on mypy and one on buildbot: 156 real errors on buildbot, for $3.72 (Opus $2.36, Haiku $1.36).
- Costs are API list prices, a stand-in for subscription usage.

**Takeaway: a new model can undo your savings. Measure again when it changes.**

## Check your own transcripts

You don't need the skill for this. The checker reads any Claude Code sessions on your machine, read-only, with plain Python 3.8+ and nothing to install:

```bash
python3 scripts/verify_models.py                       # every session
python3 scripts/verify_models.py --project myrepo      # transcript paths containing this text
```

It shows which model each subagent really ran on, flags mismatches, and totals tokens and estimated cost per model. `--since` filters by date and `--csv` saves one row per subagent. Part of the output for one of my Opus 5.5 runs, with 16 Haiku helpers:

```
Subagents found: 16   mismatches: 0   fallbacks: 0   could not pair with an Agent call: 0

model        calls       input      output     cache rd    cache wr    est. $
haiku          204         408     259,989   12,515,951     997,801      0.38
haiku>100k       3           6       6,596      300,460       8,385      0.04
opus            25          56      21,596    2,243,852     110,064      1.76

Estimated cost as routed:       $2.18
```

On long Opus 5.6 sessions the total can be too low. When Claude Code summarises a conversation to save space, the transcript doesn't show what that cost.

If everything ran on Opus, check that `CLAUDE_CODE_SUBAGENT_MODEL` isn't set.

## Use at your own risk

This applies to any skill, script or other file in this repo, in any version, past or future:

- **It spends usage on your account.** The skill starts subagents and sessions that count toward your Claude plan's limits. Any script that uses an API key bills that key. Set a spend limit on the key first.
- **It runs commands and changes files in your project.** Try it on a throwaway copy or a clean git branch first, and read what it does before you approve it.
- **The results are measurements, not promises.** The savings and accuracy in the results pages come from my own runs on specific tasks. Yours may differ.
- **Anthropic's terms are up to you.** You're responsible for using it within Anthropic's terms for your own account. On a subscription the skill never starts Claude Code sessions by itself; that only happens on an API key.
- **No warranty.** Everything here is provided as is, under the [MIT license](LICENSE). I'm not responsible for costs, lost work or any other damage from using it.

## Credits

The first skill's design (default to Haiku, escalate only with a reason, a routing log, user overrides) follows [Maleko91/claude-code-adaptive-subagents](https://github.com/Maleko91/claude-code-adaptive-subagents), which reports 3-15x token savings. Both skills here were written separately. What this repo adds is the checker, which verifies which model actually ran, and the head-to-head comparison against forced Opus.

## License

[MIT](LICENSE). Use, modify and share it freely; keep the copyright notice so the credit stays with the work.
