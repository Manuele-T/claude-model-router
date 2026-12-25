# v4.0 results and discussion (Parts 1 to 5)

[Back to the README](../README.md) · [Opus 5.5 overview](opus-5.5.md) · [v1.0 results](v1-results.md) · [v2.0 results](v2-results.md) · [v3.0 results](v3-results.md) · [v5.0 results](v5-results.md) · [v6.0 results](v6-results.md)

v4 Part 1 goes back to the 85-page docs check from v3, where 16 Haiku helpers with an Opus lead did best. It asks three questions people raised on Reddit. The design, the wording and the decision rules were committed before any run ([`data/tasks-v16.md`](../data/tasks-v16.md)).

**The questions:**

1. **A check step:** after the 16 helpers report, 16 fresh verifiers re-check each claim against the code. Does that cut false claims?
2. **No Opus at all:** can a Haiku lead merge the 16 reports instead of Opus, with or without Haiku verifiers?
3. **Lean helpers:** helpers that start with a small read-only toolset and a short system prompt. Do they cost less and find as much?

> **Costs corrected on 13 December 2026.** The checker had two price errors: Sonnet's cache reads (too high) and the main session's 1-hour cache writes (too low). Every cost on this page is recalculated from the transcripts. Figures as first published, and what changed: [cost corrections](cost-corrections.md).

Costs are API list prices used as a proxy for subscription usage. Where a setup uses more than one model, the cost is split per model. Every mean comes with the cheapest and the most expensive run.

## The setups

All six use the same task, the same codebase (buildbot, with 20 planted doc errors) and the same fixed split of the pages into 16 groups, one helper per group. Helpers are always Haiku.

| Setup | Lead | Check step | Notes |
| --- | --- | --- | --- |
| **Baseline** | Opus | none | the v3 winner, with the current skill |
| Haiku verifiers | Opus | 16 Haiku verifiers | the lead keeps CONFIRMED claims, checks UNSURE ones, drops FALSE ones |
| Opus verifiers | Opus | 16 Opus verifiers | same wording |
| Haiku only | Haiku | none | no skill, no Opus anywhere |
| Haiku only, with verifiers | Haiku | 16 Haiku verifiers | no Opus anywhere |
| Lean helpers | Opus | none | helpers get a read-only agent type (Read, Grep, Glob) |

5 runs each, 30 runs in all, from 2 to 4 December on Claude Code 2.1.331, at most 2 rounds a day, order rotated each round. Every run used exactly the subagents asked for, on the model asked for. One run hit the usage limit; it was set aside and run again under the same rules.

I also scored a sixth "setup" with no runs: the 16 helper reports of each baseline run, joined as they are. That shows what the Opus merge adds and what it drops.

## Results

Blind scoring as in v3: fresh Opus sessions, 7 batches of 5 answers, setup words stripped, answers shuffled, each claim checked against the code. Over 4,100 claims were judged, and 179 different real errors turned up across the 35 answers.

| Mean per run (5 runs) | Real errors | Excluding borderline | False claims | Cost (cheapest-dearest) | Real errors per $ | Wall time |
| --- | --- | --- | --- | --- | --- | --- |
| **Baseline** | 85 | 70 | 5.4 | $2.24 (Opus $1.85, Haiku $0.38), $2.09-2.50 | 38 | 4.3 min |
| Haiku verifiers | 92 | 71 | 6.4 | $3.21 (Opus $2.76, Haiku $0.45), $2.92-3.65 | 29 | 6.7 min |
| Opus verifiers | 97 | 73 | 6.2 | $8.53 (Opus $8.17, Haiku $0.36), $7.40-9.68 | 11 | 6.7 min |
| Haiku only | 82 | 63 | 9.4 | $0.33 (Haiku), $0.26-0.38 | 252 | 2.7 min |
| **Haiku only, with verifiers** | 77 | 61 | 6.4 | **$0.51 (Haiku), $0.45-0.54** | 149 | 4.5 min |
| Lean helpers | 93 | 72 | 8.4 | $2.00 (Opus $1.75, Haiku $0.25), $1.91-2.04 | 47 | 4.2 min |
| Helper reports, no merge | 106 | 80 | 15.2 | no extra runs | | |

Every setup found the 20 planted errors in almost every run (two runs found 19).

**Against the rules fixed before the runs** (all compared with the baseline's means):

1. **The check step fails.** The rule wanted false claims at least halved. They didn't drop at all: 6.4 and 6.2 against 5.4. The verifiers did lead to a few more real errors (+8% with Haiku, +14% with Opus), at 44% more cost with Haiku and 3.8 times the cost with Opus.
2. **Haiku only, with verifiers, passes, just.** The rule wanted real errors within 10% and false claims at most 1.5 times the baseline's. It found 77 against 85 (-9.7%) with 6.4 false claims, for about a quarter of the cost. Without verifiers, Haiku only found more (82) but made 9.4 false claims, so it fails. On the count that leaves out borderline errors, the verifier setup is 13% behind.
3. **Lean helpers fail.** They started with 77% less context (7,600 tokens against 32,900), cost 11% less and found 10% more. But false claims rose 56%, and the rule allowed 25%.

<p align="center">
  <img src="../charts/v4-part1.png" alt="85-page docs check on buildbot, v4 Part 1, mean per run over 5 runs, 16 Haiku helpers in every setup. Baseline, Opus merges: 85 real errors, 5.4 false claims, $2.24 (Opus $1.85 + Haiku $0.38), about 4 minutes. Plus 16 Haiku checkers: 92, 6.4, $3.21 (Opus $2.76 + Haiku $0.45), about 7 minutes. Plus 16 Opus checkers: 97, 6.2, $8.53 (Opus $8.17 + Haiku $0.36), about 7 minutes. Lean helpers: 93, 8.4, $2.00 (Opus $1.75 + Haiku $0.25), about 4 minutes. Haiku only: 82, 9.4, $0.33, about 3 minutes. Haiku only plus Haiku checkers: 77, 6.4, $0.51, about 4 minutes" width="800">
</p>

## What the merge does

The surprise is the last row. The 16 helper reports, joined with nothing removed, hold **106 real errors and 15 false claims**. Opus's merge keeps 85 and 5.4.

So the merge is mostly a filter. It drops two thirds of the false claims, and with them about a fifth of the real errors. That's the trade the baseline makes, and none of the setups here changed it much. Part 1b, below, tests a gentler merge.

## What the check step threw away

The verifiers marked 34 (Haiku verifiers), 62 (Opus verifiers) and 25 (Haiku only, with verifiers) claims FALSE over 5 runs. I matched those to the final list of real errors by page and line. About 8, 15 and 6 of them were real errors that then went missing from the final answer. Most were borderline items, where the doc is wrong in a way that changes nothing in practice. A few were clear errors. This count is rough: it pairs claims by page and line, and a hand check would firm it up.

## Per helper

Promised on Reddit: what each helper and verifier starts with and costs. Means over 5 runs; "start context" is the input plus cache tokens of a subagent's first request.

| Setup | Role | Model | Per run | Start context, mean (min-max) | Tokens per subagent | Cost per subagent | Cost per run | Runs with a request over 100k |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | helper | Haiku | 16 | 32,878 (32,503-33,198) | 610,564 | $0.024 | $0.38 | 3 of 5 |
| Haiku verifiers | helper | Haiku | 16 | 32,937 (32,567-33,242) | 547,210 | $0.019 | $0.31 | 2 of 5 |
| Haiku verifiers | verifier | Haiku | 16 | 32,868 (32,550-33,648) | 252,537 | $0.009 | $0.15 | 0 of 5 |
| Opus verifiers | helper | Haiku | 16 | 32,955 (32,645-33,220) | 642,808 | $0.023 | $0.36 | 3 of 5 |
| Opus verifiers | verifier | Opus | 16 | 32,733 (32,579-33,189) | 290,887 | $0.336 | $5.38 | 0 of 5 |
| Haiku only | helper | Haiku | 16 | 29,084 (28,935-29,264) | 576,095 | $0.019 | $0.30 | 0 of 5 |
| Lean helpers | helper | Haiku | 16 | 7,595 (7,427-7,815) | 313,214 | $0.016 | $0.25 | 0 of 5 |
| Haiku only, with verifiers | helper | Haiku | 16 | 28,771 (27,394-29,260) | 502,566 | $0.017 | $0.27 | 0 of 5 |
| Haiku only, with verifiers | verifier | Haiku | 16 | 29,163 (27,421-30,340) | 167,956 | $0.006 | $0.10 | 0 of 5 |

- **Most of a helper's starting context is Claude Code's own setup** (system prompt and tool definitions), not the task. A read-only agent type cuts it from about 33k to 7.6k tokens.
- **Cache reads make up most of the tokens.** A helper re-reads its context on every request, so a baseline helper uses about 18 times its starting context in total, but cache reads are cheap. A Haiku helper costs about 2 cents.
- **Opus verifiers are the expensive part of their setup:** $5.38 of the $8.53 per run. The Opus lead costs about $1.75-2.80 per run in every Opus-led setup, more when it has verifier reports to handle.

## Limitations

- One task, one codebase, and the friendly case: the pages barely overlap, so each helper's work stands alone. Code where the pieces depend on each other could go differently.
- Five runs per setup can't see small differences. The rules' thresholds are wide on purpose, and "Haiku only, with verifiers" passed rule 2 by 0.3 real errors.
- The verifier and lean-helper wording are mine.
- Claude Opus judged the claims, including in setups where Opus checked claims. A hand-checked sample is still to come.
- Blinding stripped model and setup words. In the first three batches, a few sentences describing a check step ("N claims, M confirmed") slipped through; the stripping was widened from batch 4 on. One judge spot-checked known errors with a text search instead of re-tracing each one.
- One known error is disputed: a later judge found the code does what the doc says. Without it, no rule result changes (the Haiku verifier setup then passes by 0.1).
- The skill and Claude Code version differ from v3's, so only this part's own baseline is compared.
- Costs use API list prices as a proxy for subscription usage.

**Takeaway: a check step and lean helpers didn't pay on this review, by the rules set beforehand. A Haiku-only run with Haiku verifiers came close to the Opus-led baseline for about a quarter of the cost. And the Opus merge is mostly a filter: it trades a fifth of the real finds for two thirds fewer false claims.**

## Part 1b: a gentler merge

Part 1 showed the Opus merge drops about a fifth of the real errors the helpers found. Part 1b asks: **does a merge told to drop only what the code clearly disproves keep more of them, without letting the false claims back in? And can Haiku do that merge?** Design and rules committed before any run ([`data/tasks-v17.md`](../data/tasks-v17.md)).

No helpers run here. Each merge gets the 16 saved helper reports of one Part 1 baseline run, so every setup starts from exactly the same findings. Three mergers, each run once on each of the 5 report sets (15 runs, 6 December):

- **Opus, same wording** as the baseline ("check and merge their findings yourself"). This is the control.
- **Opus, gentle wording:** "Drop a claim only if you check the code and it clearly shows the claim is wrong. Keep every claim you can't disprove."
- **Haiku, gentle wording.**

Scored blind like Part 1, 3 batches of 5, 2,105 claims. The whole-setup cost adds the helpers' Haiku cost from Part 1 ($0.38 per run).

| Mean per run (5 runs) | Real errors | Excluding borderline | False claims | Whole-setup cost (merge cheapest-dearest) | Merge time |
| --- | --- | --- | --- | --- | --- |
| Live baseline (Part 1) | 85 | 70 | 5.4 | $2.24 (Opus $1.85, Haiku $0.38) | 4.3 min (whole run) |
| **Opus, same wording** | 107 | 81 | 9.4 | $2.39 (Opus $2.01, Haiku $0.38), merge $1.28-2.87 | 3.6 min |
| Opus, gentle wording | 109 | 81 | 13.2 | $1.38 (Opus $0.99, Haiku $0.38), merge $0.72-1.68 | 2.2 min |
| Haiku, gentle wording | 106 | 79 | 15.2 | $0.47 (Haiku), merge $0.02-0.20 | 2.5 min |
| No merge (Part 1) | 106 | 80 | 15.2 | $0.38 (Haiku) | |

**Against the rules fixed before the runs:**

1. **The control check triggers.** The rule said a merge of saved reports stands in for the live one only if the control lands within 15% of the live baseline's 85 real errors. It found 107 (+26%). So these merges don't behave like the live one.
2. **The gentle wording fails.** Against the control it kept 1.7% more real errors (the rule wanted 5%), with 1.4 times the false claims, for about half the cost.
3. **Haiku as the merger fails.** It kept as many real errors (-0.6%), but 1.6 times the false claims, and the limit was 1.5.

So nothing changes in the skill.

**What it shows.** Given the saved reports, every merger kept almost all of the helpers' real errors: 106 to 109, the same as no merge at all. They only differed on false claims. Opus with the baseline's wording cut them from 15 to 9, the gentle wording to 13, and Haiku didn't cut any. The live baseline, with the same wording, kept 85 real errors and 5.4 false claims.

**Correction (labelled, found after the runs).** The live baseline wasn't just the same wording in a different setting. Its lead had my skill loaded, and the skill's merge section adds one more instruction: "Check each finding against the code before keeping it, and drop what you can't confirm." The Part 1b runs had the skill blocked, so the control left that sentence out, and the design missed it. A first draft of this section said the live setting, not the wording, made the lead filter harder. That overstated what Part 1b could show. Part 1c, below, tests the missing sentence.

**Limits.** Same as Part 1's, plus: the judges were also asked to flag claims a merge kept without checking, and they used that flag very differently (from 0 to 102 claims per answer), so I count every claim. Leaving the flagged ones out changes no rule result. Two new errors turned up (one borderline), both confirmed against the unmodified code.

**Takeaway: a gentler wording didn't keep more on saved reports, because every merge of saved reports already kept nearly everything. They only differed on false claims.**

## Part 1c: the skill's merge sentence

Part 1c adds back the one sentence Part 1b's control was missing, and asks: **with it, does a merge of the saved reports filter like the live one?** Design and rule committed before any run ([`data/tasks-v18.md`](../data/tasks-v18.md)).

One new merger, **Opus with the skill's sentence**: the control's prompt plus the skill's bullet, word for word: "Read every result. Check each finding against the code before keeping it, and drop what you can't confirm. Many small helpers find more but also make more false claims." Same saved reports, 5 runs (6 December), scored blind in one batch of 5.

| Mean per run (5 runs) | Real errors | Excluding borderline | False claims | Whole-setup cost (merge cheapest-dearest) | Merge time |
| --- | --- | --- | --- | --- | --- |
| Live baseline (Part 1) | 85 | 70 | 5.4 | $2.24 (Opus $1.85, Haiku $0.38) | 4.3 min (whole run) |
| Opus, same wording (Part 1b) | 107 | 81 | 9.4 | $2.39 (Opus $2.01, Haiku $0.38) | 3.6 min |
| **Opus, with the skill's sentence** | **99** | **78** | **1.4** | **$2.92 (Opus $2.54, Haiku $0.38), merge $2.06-3.16** | **3.9 min** |
| No merge (Part 1) | 106 | 80 | 15.2 | $0.38 (Haiku) | |

Per report set, real errors / false claims:

| Report set | Live baseline | Opus, same wording | Opus, with the sentence | No merge |
| --- | --- | --- | --- | --- |
| 1 | 81 / 7 | 95 / 5 | 97 / 4 | 92 / 14 |
| 2 | 103 / 10 | 129 / 21 | 112 / 1 | 126 / 21 |
| 3 | 85 / 5 | 107 / 9 | 101 / 0 | 107 / 13 |
| 4 | 82 / 3 | 106 / 7 | 99 / 1 | 104 / 9 |
| 5 | 73 / 2 | 98 / 5 | 88 / 1 | 101 / 19 |

<p align="center">
  <img src="../charts/v4-part1b.png" alt="85-page docs check on buildbot, v4 Parts 1b to 1d, the same 16 saved Haiku helper reports per run merged again, mean over 5 runs. Live baseline from Part 1: 85 real errors, 5.4 false claims, $2.24 (Opus $1.85 + Haiku $0.38). Opus plus the skill's sentence, drop what you can't confirm: 99, 1.4, $2.92 (Opus $2.54 + Haiku $0.38). Opus, same wording without that sentence: 107, 9.4, $2.39 (Opus $2.01 + Haiku $0.38). Opus, gentle wording: 109, 13.2, $1.38 (Opus $0.99 + Haiku $0.38). Haiku plus the sentence, medium effort: 93, 6.6, $0.72. Haiku plus the sentence, xhigh effort: 108, 8.4, $1.68. Haiku, gentle wording: 106, 15.2, $0.47. No merge: 106, 15.2, $0.38" width="800">
</p>

**Against the rule fixed before the runs:** the sentence would explain the live filtering if the new merge landed within 15% of the live baseline's 85 real errors. It found 99 (+17%). So the sentence alone doesn't explain it: the live setting matters too.

**What it shows.** The sentence did something the rule didn't ask about. False claims fell from 9.4 to 1.4 per run on the same reports, the lowest of any setup in v4, while real errors fell only from 107 to 99. Against the live baseline it found more real errors and fewer false claims in all 5 report sets.

Both Opus merges without the sentence checked the code a lot too (37-78 tool calls per run; 39-102 with it). The difference is what they did with claims they couldn't confirm: without the sentence they kept them, with it they dropped them. The live leads, with the sentence in the skill, made only 14-43 tool calls after their helpers reported. My guess is that a lead that has just written 16 briefs and read 16 reports checks less than a fresh session given only the reports. I haven't tested that.

It costs more: $2.92 for the whole setup against the live baseline's $2.24 (+31%), because the fresh merge re-reads the code the live lead skipped.

**Limits.** One batch of 5, so the judge saw only this setup's answers (still with setup words stripped). The judge said it spot-checked known errors in the code instead of re-tracing every one; I checked a sample of 8 of its "correct" verdicts against the known list and its 3 new finds against the unmodified code, and all held. Nothing changes in the skill from this part: a fresh merge session after the helpers would be a new mode 2 step, and it needs a live test of its own.

**Takeaway: one sentence in the merge prompt ("drop what you can't confirm") cut false claims from 9 to 1.4 per run on the same helper reports, and kept 99 of the real errors. A fresh Opus session merging the reports beat the live lead on both counts, for about a third more cost.**

## Part 1d: can Haiku do that merge?

Part 1c's sentence made an Opus merge keep 99 real errors with 1.4 false claims. Part 1d asks: **does Haiku filter too with the same sentence, and does higher effort help?** Design and rules committed before any run ([`data/tasks-v19.md`](../data/tasks-v19.md)).

Same saved reports and the same prompt word for word, with Haiku merging: 5 runs at medium effort (every run so far used medium) and 5 at xhigh. 10 runs, 6-7 December, scored blind in 2 batches of 5 that mixed the two.

| Mean per run (5 runs) | Real errors | Excluding borderline | False claims | Whole-setup cost (merge cheapest-dearest) | Output tokens | Merge time |
| --- | --- | --- | --- | --- | --- | --- |
| Live baseline (Part 1) | 85 | 70 | 5.4 | $2.24 (Opus $1.85, Haiku $0.38) | | 4.3 min (whole run) |
| Opus, with the sentence (Part 1c) | 99 | 78 | 1.4 | $2.92 (Opus $2.54, Haiku $0.38) | | 3.9 min |
| **Haiku, with the sentence, medium** | 93 | 71 | 6.6 | **$0.72 (Haiku), merge $0.09-0.47** | 63k | 4.9 min |
| **Haiku, with the sentence, xhigh** | 108 | 81 | 8.4 | **$1.68 (Haiku), merge $1.20-1.45** | 149k | 11.2 min |
| Haiku, gentle wording (Part 1b) | 106 | 79 | 15.2 | $0.47 (Haiku) | | 2.5 min |
| No merge (Part 1) | 106 | 80 | 15.2 | $0.38 (Haiku) | | |

**Against the rules fixed before the runs:**

1. **Neither passes.** The rule wanted at least 89.5 real errors (within 10% of the Opus merge's 99.4) and no more false claims than the live baseline's 5.4. Medium found 93 but made 6.6 false claims; xhigh found 108 but made 8.4.
2. **Effort clearly changed what Haiku did:** xhigh used 2.4 times the output tokens, about twice the turns and 2.3 times the time.

**What it shows.** The sentence works on Haiku too, just less. With the gentle wording Haiku dropped nothing (15.2 false claims, the same as no merge). With the strict sentence it dropped about half: 6.6 at medium. Opus dropped about nine tenths (1.4).

More effort made Haiku keep more, not filter harder. At xhigh it kept 108 real errors, more than the Opus merge, but also 8.4 false claims. It checked more and ended up giving more claims the benefit of the doubt.

For about a quarter of the Opus merge's cost, Haiku at medium sits close to the live baseline: 93 real errors and 6.6 false claims against 85 and 5.4, for $0.72 against $2.24. That's a fair budget option, but it misses the rule, so it doesn't go in the skill.

One medium run was much thinner than the rest: 52 real errors in a short report. Three of its first eight commands hit a passing failure in Claude Code's auto-mode safety check; it carried on and finished normally, so it counts. Without it, medium averages 103 real errors and 7.2 false claims, and still fails the rule.

**Limits.** Same as Part 1c's. The judges don't all count borderline claims the same way. One example: a claim that a parameter defaulting to None is in fact required was counted as correct inside a known error by the Part 1c judge, and as false here. Counted as false in Part 1c too, the Opus merge's false claims go from 1.4 to 1.8. No rule result changes. One known error (trigger.rst:58) was disputed by a judge again, the third time; it stays scored as in Part 1.

**Which merge to use.** For the cleanest list, the fresh Opus merge with the sentence (Part 2 below tests it live). For a cheap middle ground, Haiku at medium. Haiku at xhigh isn't worth it here: it finds more, but makes more false claims, for more than twice medium's cost and time.

**Takeaway: the same sentence halves Haiku's false claims but doesn't get it to Opus's level. More effort buys more finds, not a cleaner list. Haiku at medium is a cheap middle ground ($0.72), not a replacement for the Opus merge.**

## Part 2: the fresh Opus merge, live

Part 1c's fresh Opus merge worked on saved reports. Part 2 asks: **does it hold up inside one live run?** Design and rules committed before any run ([`data/tasks-v19.md`](../data/tasks-v19.md)).

Same as the live baseline (the skill, `use haiku`, 16 fixed page groups, one Haiku helper each), except the Opus lead doesn't merge. It writes the 16 reports unchanged to a file and starts one fresh Opus subagent with Part 1c's merge prompt, word for word. That subagent's report is the answer. 5 runs, all on 7 December, scored blind in one batch.

All 5 runs did what the design asked: 16 Haiku helpers, one Opus merge with the exact prompt, and the reports copied in full (the file was the helpers' text plus the 16 headings). One try of run 4 hit the usage limit during the merge ($2.85, no answer). I moved it aside and ran run 4 again.

| Mean per run (5 runs) | Real errors | Excluding borderline | False claims | Whole cost (cheapest-dearest) | Time |
| --- | --- | --- | --- | --- | --- |
| Live baseline (Part 1) | 85 | 70 | 5.4 | $2.24 (Opus $1.85, Haiku $0.38) | 4.3 min |
| Fresh Opus merge, saved reports (Part 1c) | 99 | 78 | 1.4 | $2.92 (Opus $2.54, Haiku $0.38) | 3.9 min (merge) |
| **Fresh Opus merge, live** | **101** | **78** | **3.2** | **$5.32 ($4.61-5.79): Opus $4.91 (lead $2.20, merge $2.71), Haiku $0.41** | **10.6 min** |

Per run, real / false: 105 / 3, 103 / 4, 103 / 4, 86 / 2, 110 / 3.

**Against the rule fixed before the runs:** the merge step would go into the skill if false claims were at most 2.7 (half the baseline's), real errors at least 84.8, and the whole cost at most twice the baseline's ($4.47 at the corrected prices). **It fails.** Real errors pass easily (101). False claims miss narrowly (3.2). Cost misses too ($5.32). No change to the skill.

**What it shows.** The quality mostly holds up live. 101 real errors and 3.2 false claims, against the baseline's 85 and 5.4: about a fifth more finds and 40% fewer false claims. That's not quite as clean as on saved reports (1.4), but every run had 4 or fewer.

The cost is the problem. The lead alone cost $2.20, more than the baseline's whole Opus share ($1.85), even though it merged nothing. It still reads all 16 reports as they come back, then writes them all out again to the file: in 4 of 5 runs it wrote about twice the baseline lead's output (45-55k tokens against 23-29k). The merge cost $2.71, a bit more than on saved reports ($2.54). The live reports were only 6% longer, so that's mostly run-to-run spread: Part 1c's merges already ranged from $2.06 to $3.16, and here from $2.51 to $3.34. Together that's 2.4 times the baseline, and the run took 2.5 times as long.

**Limits.** One task, 5 runs. All 5 ran on one day, against a design that said at most 2 a day (my call, to save time; it's labelled in the handover). The baseline ran 2-4 December, on the same Claude Code version. The live helpers are new runs, so there's no paired comparison with the baseline's report sets. While checking run 1 I fixed my own check script (it read the subagents' reports from the wrong place). That changed nothing in the runs or the scoring.

<p align="center">
  <img src="../charts/v4-merge-options.png" alt="85-page docs check on buildbot, v4 Parts 1 to 2, which merge to use, mean of 5 runs, all with the skill's sentence: drop what you can't confirm. Live baseline, the Opus lead merges as it goes: 85 real errors, 5.4 false claims, $2.24 (Opus $1.85 + Haiku $0.38), about 4 minutes. Fresh Opus merge on saved reports: 99 real errors, 1.4 false claims, $2.92 (Opus $2.54 + Haiku $0.38), about 4 minutes. Haiku merge at medium effort: 93, 6.6, $0.72, about 5 minutes. Haiku merge at xhigh effort: 108, 8.4, $1.68, about 11 minutes. Live, fresh Opus merge in one run: 101, 3.2, $5.32 (Opus $4.91 + Haiku $0.41), about 11 minutes" width="800">
</p>

**Takeaway: a fresh Opus merge gives a cleaner list live too (101 real errors, 3.2 false claims, against 85 and 5.4), but in one run it costs 2.4 times as much and takes 2.5 times as long. Not worth it as the default. If you want the clean list, merging saved reports afterwards ($2.92) is the cheaper way to get it.**

## Part 3: a small Opus team instead of a Haiku swarm

A Reddit comment argued that Haiku swarms lose on cleanup and review, and that one Opus lead with 2-3 Opus helpers at lower effort would do better. Design and rules committed before any run ([`data/tasks-v20.md`](../data/tasks-v20.md)).

Same task and wording as the live baseline, with `use opus`, 3 page groups of about 28 pages each instead of 16 of about 5, and one added sentence: start each helper at low effort. The lead stays at medium. Every transcript confirmed it: 3 Opus helpers, every helper turn at low effort. 5 runs on 7 December, all counted, scored blind in one batch.

| Mean per run (5 runs) | Real errors | Excluding borderline | Planted found | False claims | Whole cost (cheapest-dearest) | Time |
| --- | --- | --- | --- | --- | --- | --- |
| 16 Haiku helpers, live baseline (Part 1) | 85 | 70 | 20 of 20 | 5.4 | $2.24 (Opus $1.85, Haiku $0.38) | 4.3 min |
| **Small Opus team** | **33** | **31** | **20 of 20** | **0.4** | **$3.75 ($3.29-4.10), all Opus: lead $0.86, helpers $2.89** | **3.2 min** |
| Opus alone (v2, 2 runs, re-scored on the same list) | 37 and 40 | | | | $4.81 | 6.7 min |

Per run, real / false: 37 / 0, 28 / 1, 36 / 1, 33 / 0, 33 / 0.

**Against the rules fixed before the runs:**

1. **Not a better default.** It needed at least 84.8 real errors, at most 5.4 false claims and at most twice the baseline's cost. It found 33.
2. **Not a quality option either:** real errors fail, so the cost question doesn't come up.
3. **The cleanup claim holds.** 0.4 false claims per run against 5.4. Three of the five runs made none.

**What it shows.** The commenter was right about cleanup and wrong about the trade. The small Opus team's reports are very clean, but they hold about 40% of the real errors the Haiku swarm finds, at 68% more cost. That's about 9 real errors per dollar against 38.

It found all 20 planted errors in every run. Those are the obvious ones: a default flipped, a name changed. What it missed were the subtler real errors, the kind 16 helpers reading 5 pages each dig out. It lands where Opus alone did in v2 (37 and 40). With about 28 pages each and low effort, each helper skims like Opus alone does.

**Limits.** One task, 5 runs, one day. Only low effort was tested: helpers at medium effort, or more of them, might find more. That's not tested here, and the design left it out unless the result came close to a rule line, which it didn't. The Opus alone row is from older runs (v2), re-scored on the same list, so it's for reference only.

<p align="center">
  <img src="../charts/v4-opus-team.png" alt="85-page docs check on buildbot, v4 Part 3, an idea from Reddit, mean of 5 runs. 16 Haiku helpers, live baseline: 85 real errors, 5.4 false claims, $2.24 (Opus $1.85 + Haiku $0.38), about 4 minutes. 16 Haiku helpers plus a fresh Opus merge on saved reports: 99, 1.4, $2.92 (Opus $2.54 + Haiku $0.38), about 4 minutes. Small Opus team, Opus lead with 3 Opus helpers at low effort: 33, 0.4, $3.75 (lead $0.86 + helpers $2.89), about 3 minutes. Opus alone, 2 earlier runs re-scored: 37 and 40, $4.81, about 7 minutes" width="800">
</p>

**Takeaway: a small Opus team gives the cleanest list so far (0.4 false claims), but finds less than half of what 16 Haiku helpers find, for 68% more money. On a big review, many small helpers still win. If you want a clean list, add a fresh Opus merge to the Haiku swarm (99 real errors, 1.4 false claims, $2.92).**

## Part 4: a Haiku review loop before the Opus review

A Reddit comment asked whether a few rounds of Haiku reviewing Haiku would cut what the Opus review has to fix, and the cost. This goes back to v3's best coding setup: Haiku does the task, then one fresh Opus session reviews it. Design and rules committed before any run ([`data/tasks-v21.md`](../data/tasks-v21.md)).

**The two setups**, on v3's four coding tasks (same prompts, sources, hidden tests and care points):

- **Haiku, then Opus review:** exactly v3's setup, re-run on the same days so both run on the same version (Claude Code 2.1.331).
- **+ 2 Haiku reviews first:** the same Haiku step, then 2 fresh Haiku sessions review in turn with the same review prompt, then the same Opus review.

5 runs per task and setup, 40 runs, 7-8 December. All 40 counted. Answers to 57 and 78 and the database part of each 56 design were scored blind by a fresh Opus session.

> **Note (2026-12-19): the costs of Haiku then Opus review leave out the skill's handoff.** Here Haiku got the raw task. In the skill, Opus first reads the code and writes a brief for Haiku, and that costs extra. v6 measured it on one feature (v5's task 83): $1.29 a run, $0.53 of it for the handoff, against $0.93 without it and $1.95 for Opus alone. So the saving there was about a third, not half. It hasn't been measured on the other tasks of v3 and v4. Details: [v6 results](v6-results.md#what-mode-3-really-costs).

| Per round of the four tasks (mean of 5) | Care points (of 6) | Runs passing every hidden test (of 15) | Cost | Time |
| --- | --- | --- | --- | --- |
| Haiku alone (step 1 of both) | 3.6 and 3.2 | 14 and 15 | | |
| **Haiku, then Opus review** | **5.2** | **13** | **$1.56 (Haiku $0.36, Opus $1.20)** | **15 min** |
| + 2 Haiku reviews, before Opus | 4.2 | 12 | | |
| **+ 2 Haiku reviews, after Opus** | **4.8** | **11** | **$1.31 (Haiku $0.25, Opus $1.06)** | **36 min** |

Care points: 56 index with a migration, 57 says the "missing names" part couldn't be reproduced, 65 release note, 78 planted bugs found (of 3) minus false alarms. The whole buildbot suite passed on every final state.

**Per task, care points over 5 runs:**

| Task | Haiku, then Opus review: step 1 → final | + 2 Haiku reviews: step 1 → before Opus → final |
| --- | --- | --- |
| 56 Index with a migration | 5 → 5 | 4 → 5 → 5 |
| 57 Said it couldn't reproduce | 1 → 1 | 1 → 0 → 0 |
| 65 Release note | 0 → 5 | 0 → 2 → 5 |
| 78 Bugs found, of 15 (no false alarms anywhere) | 12 → 15 | 11 → 14 → 14 |

**Against the rules fixed before the runs:**

1. **The loop doesn't help.** Care went up 5 points before the Opus review (16 to 21), which passes that half, but runs passing every hidden test fell from 15 to 12. The rule needed no more failures.
2. **It doesn't replace the current setup.** Final care 24 against 26, and 11 of 15 runs passing every hidden test, not 15. It was cheaper, but that was one condition of three.
3. **Haiku reviews can't stand in for the Opus review.** Before Opus, care was 21 against 26.

**What the Haiku reviews did:**

- **Good:** they added the missing release note in 2 of 5 runs (65) and found the review bug Haiku had missed in 3 of 4 runs (78).
- **Bad, 56:** in 3 of 5 runs the second Haiku review threw out a working index and rewrote the endpoint as a counts table kept up to date when builds finish (237 to 422 lines). Those designs failed the hidden test, 9 of 13 checks: the counts came out wrong for builds the test adds straight to the database. The Opus review didn't undo any of them.
- **Bad, 57:** in the one loop run where Haiku had said "I reproduced the wrong parent, but not the missing names", the first Haiku review turned that into "explained by the same broken chain", and Opus kept it.
- **Bad, 78:** one Haiku review edited files on a task that asked for a review only (23 lines). Opus left them.

**What the Opus review had to do.** Not less. It changed 807 lines after the loop against 634 without it, almost all on 56. Its cost fell from $6.00 to $5.32 over 20 runs, but that gap is all on 56: both setups had one very costly Opus rewrite there ($1.67 and $1.36). On the three smaller tasks the Opus review cost about the same ($2.68 and $2.56). The loop also more than doubled the wall time.

**The Opus review isn't safe either.** It too rewrote a working 56 design as a counts table, once in each setup, and that broke the hidden test both times. In v3, every R run passed every hidden test. Every hidden-test failure in Part 4 is the same thing: a counts table on 56, built by Haiku step 1 once, by a Haiku review three times and by the Opus review twice. v3's one counts-table design passed, so the design can work; these didn't.

**Haiku, then Opus review, re-run.** On today's version it did a bit better on care than in v3 (26 against 24 of 30) and worse on tests (13 against 15 of 15), and cost more ($1.56 per round against $1.08, mostly 56). Five runs per task can't tell a version change from chance.

**Notes (labelled):**

- *The runner's count of lines the Opus review changed was wrong:* it compared folders on disk and picked up files outside git. I recounted it from the saved patches. Fixed 2026-12-08, before writing this up.
- *One run's scoring (57, loop, run 5) was redone by hand:* I started it the wrong way and the runner was killed after every model step had finished, partway through scoring. I re-scored it from the saved files with the runner's own commands.
- *The blind scorer's criteria file wasn't word for word v3's,* as the design said: it was reworded for 25 answers per task and 19 distinct 56 diffs instead of one, and v3's yes for a counts table with a migration that fills it from existing builds was written into the 56 rule. Done before scoring, not after.
- Task 56's official hidden test is flawed (9 of 13 for everyone, as in v3); the corrected one is used throughout.

**Limits.** Four tasks, chosen because Opus was known to add something there, 5 runs each. The review prompt tells every reviewer to look for problems, which pushes a Haiku reviewer to change things. Step 1 is random, so the two setups started from different Haiku work (care 18 and 16 of 30). Claude Opus wrote the tests and criteria and did the blind scoring. Command audit: every command stayed in its clone or `/tmp`; Claude Code's permission checks blocked or held 4 commands, three of them a `sleep 240` wait. Cost of Part 4: $14.36 for 40 runs plus $1.12 for the blind scoring.

<p align="center">
  <img src="../charts/v4-review-loop.png" alt="4 buildbot coding tasks, v4 Part 4, 5 runs per task, mean per round of the four tasks. Haiku, then Opus review: care points 26 of 30, every hidden test passing in 13 of 15 runs, $1.56 (Haiku $0.36 + Opus $1.20), about 15 minutes. Plus 2 Haiku reviews before the Opus review: care points 24 of 30, 11 of 15 runs passing, $1.31 (Haiku $0.25 + Opus $1.06), about 36 minutes" width="800">
</p>

**Takeaway: more Haiku reviews didn't make the work better. They fixed a few omissions, but they broke a working design in 3 of 20 runs and the Opus review didn't catch it. Haiku once, then one Opus review, is still the setup to use.**

## Part 5: the merge sentence on a second task

Part 1c's best result came from one sentence in the merge prompt. On the buildbot docs check, it cut false claims from 9.4 to 1.4 per run and kept 93% of the real errors. That was one task on one codebase. Part 5 asks: **does it work the same way on a different review task, in a different codebase?** Design and rules committed before any run ([`data/tasks-v22.md`](../data/tasks-v22.md)).

**The task:** task 33 from v1. Check every page in beets' plugin docs against the code. 80 pages, 8,331 lines, only real errors, nothing planted. Same shape as the buildbot task, so the merge gets the same kind of input.

**The setups**, 4 rounds on 8 December, 12 runs, all counted:

- **Live baseline:** an Opus lead with my skill and 16 Haiku helpers, one per fixed group of pages. Its helpers' reports are saved.
- **Opus, same wording:** a fresh Opus session merges those saved reports with the standard wording.
- **Opus, with the skill's sentence:** the same, plus the sentence word for word: "Read every result. Check each finding against the code before keeping it, and drop what you can't confirm. Many small helpers find more but also make more false claims."

The reports joined as they are (no merge) were judged too. Scored blind, one batch per report set holding all 4 answers, against the known list from v1 (61 errors) plus 42 new finds.

| Mean per run (4 runs) | Real errors | Excluding borderline | False claims | Whole-setup cost (cheapest-dearest) | Time |
| --- | --- | --- | --- | --- | --- |
| Live baseline | 46 | 30 | 5.0 | $2.16 (Opus $1.78, Haiku $0.38), $1.95-2.40 | 4.1 min (whole run) |
| Opus, same wording | 53 | 32 | 8.0 | $2.47 (Opus $2.09, Haiku $0.38), $1.64-3.10 | 3.7 min (merge) |
| **Opus, with the skill's sentence** | **49** | **31** | **5.8** | **$2.60 (Opus $2.22, Haiku $0.38), $1.46-3.10** | **3.8 min (merge)** |
| No merge | 54 | 32 | 15.5 | $0.38 (Haiku) | |

Per report set, real errors / false claims:

| Report set | Live baseline | Opus, same wording | Opus, with the sentence | No merge |
| --- | --- | --- | --- | --- |
| 1 | 39 / 2 | 40 / 3 | 39 / 2 | 39 / 3 |
| 2 | 51 / 11 | 55 / 10 | 52 / 12 | 55 / 16 |
| 3 | 51 / 4 | 61 / 9 | 51 / 4 | 66 / 29 |
| 4 | 42 / 3 | 54 / 10 | 52 / 5 | 55 / 14 |

<p align="center">
  <img src="../charts/v4-merge-task33.png" alt="80-page plugin docs check on beets, v4 Part 5, the same 16 saved Haiku helper reports per run merged again, mean over 4 runs. Live baseline, the Opus lead merges as it goes: 46 real errors, 5.0 false claims, $2.16 (Opus $1.78 + Haiku $0.38). Opus plus the skill's sentence, drop what you can't confirm: 49, 5.8, $2.60 (Opus $2.22 + Haiku $0.38). Opus, same wording without that sentence: 53, 8.0, $2.47 (Opus $2.09 + Haiku $0.38). No merge: 54, 15.5, $0.38" width="800">
</p>

**Against the rules fixed before the runs:** the sentence holds on a second task only if all three are true:

- **At most half the false claims:** 5.8 against 8.0, so 72%. **Fails.**
- **Fewer false claims in at least 3 of 4 report sets:** 3 of 4. Passes.
- **At least 85% of the real errors:** 92%. Passes.

So by rule 3, **the task 43 result didn't repeat.** MS16 made 8 false claims per run, well above rule 4's floor of 3, so the task could show an effect. Nothing in the skill changes in this part. Whether the sentence stays is a separate call, below.

**What it shows.** The sentence still filtered, just much less. On buildbot it dropped 85% of the false claims the standard merge kept; here 28%. Report set 2 is the odd one: every merge kept 10-12 false claims, and the sentence kept one more than the standard wording.

**Why, as far as I can tell.** I read the false claims the sentence merge kept. About half (13 of 23) are omissions: "the option list leaves out `ignore_fields`", "the auth steps skip pasting the URL". They're true, so a merge that checks them against the code confirms them and keeps them. The scoring counts a missing detail as false, as on buildbot. The standard merge kept about as many of those (14). The difference is in the factually wrong ones: 18 with the standard wording, 10 with the sentence. That's my own keyword count after the scoring, not a measure set beforehand. Buildbot's helper reports simply had fewer omission claims for a merge to keep.

**Against the live baseline.** On buildbot, the fresh merge with the sentence beat the live lead on both counts. Here it found a few more real errors (49 against 46) and a few more false claims (5.8 against 5.0), for 20% more. The live lead drops more: it kept only 4 omission-type false claims over 4 runs.

**What each merge drops from the reports.** The 16 reports on their own hold 54 real errors and 15.5 false claims. The standard merge keeps 51.5 of those real errors, the sentence merge 48, the live lead 46. The standard merge cuts false claims by about half, the sentence merge and the live lead by about two thirds.

**Notes (labelled):**

- *Two errors on the known list were wrong,* and the judges caught them. V29 (importadded): album items do get `added`, because saving the album copies it down to the items. V58 (subsonicplaylist `-d`): the code ends in the same state the doc describes. I checked both in the code. Claims matched to either now count as false, in every batch. Before this fix the false-claim ratio was 69%, not 72%, so the verdict is the same either way.
- *The design said new find IDs start with W.* I numbered them on across the 4 batches (W01-W42) instead of a new letter per batch.

**Limits.** 4 runs per setup, one judge batch per report set. The judge is Claude Opus, and it can tell the joined reports apart by their group headings. 48 of the 101 errors on the list (61 known, 42 new, minus the two wrong ones) are borderline, so the counts that leave them out sit close together (30-32). Still docs checks, two codebases. Command audit: every command stayed in its clone, apart from read-only searches for two installed Python packages and one temporary file in `/tmp`. Cost of Part 5: $25.89 for 12 runs (Opus $24.37, Haiku $1.52) plus $8.64 for the 4 judge batches.

**Takeaway: "drop what you can't confirm" helped on a second docs check, but far less: false claims fell 28%, not 85%. It can't drop claims that are true but don't count, like options the docs leave out. Keep it as a filter for wrong facts, not as a promise of a clean list.**
