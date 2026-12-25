# Cost corrections (13 December 2026)

[Back to the README](../README.md) · [Opus 5.5 overview](opus-5.5.md) · [v1.0](v1-results.md) · [v2.0](v2-results.md) · [v3.0](v3-results.md) · [v4.0](v4-results.md) · [v5.0](v5-results.md) · [v6.0](v6-results.md)

Every cost I published before 13 December 2026 was off, because my checker had two price errors. A Reddit reader spotted the first one. I found the second while fixing it. This page has the figures as I first published them next to the corrected ones, and what that changes.

Only costs changed. Errors found, test scores, false claims, times and token counts are the same as before.

## What was wrong

| | The checker used | The real price | Effect |
| --- | --- | --- | --- |
| Sonnet 5.5 cache reads, per million tokens | $0.20 | $0.10 | Runs with Sonnet looked too expensive |
| Cache writes in main sessions | 1.25x the input price (5-minute cache) | 2x the input price (1-hour cache) | Every main session looked too cheap, Opus-led ones most |

In my transcripts, main sessions wrote only 1-hour caches and subagents only 5-minute ones. So the helpers' cost was already right, unless the helper was Sonnet. The prices are from Anthropic's pricing page, read on 13 December 2026.

**How I checked the fix.** Claude Code saves its own cost for each headless run. I compared the fixed checker with it on the 652 runs where I still have both. 651 match within 1 cent. The other one was my comparison counting a second run that had hit the usage limit; without it, it matches too. The old checker was off by more than 1 cent on 567 of them.

Then I rebuilt every figure below at the old prices first, to be sure I was using the same runs. All but one came out within 2 cents of what I'd published. The exception is v1's spontaneous Opus on everyday tasks: I'd published $3.77, a sum of rounded numbers, and it rebuilds as $3.75.

## What changes

- **Sonnet costs less than I said.** Sonnet alone on the 85-page docs check is $2.53, not $3.21: 47% cheaper than Opus alone, not 22%. On the five harder coding tasks it's 76% cheaper, not 70%.
- **My claim that Sonnet's cached reads cost the same as Opus's was wrong.** They cost half as much.
- **My first routing skill, which mostly picked Sonnet, did better than I said.** On buildbot's three reading tasks it was 9% cheaper than Opus alone, not 13% more expensive. On rich it was 8% cheaper, not 11% more expensive. On beets it was 49% cheaper, not 38%. On the small codebase it cost the same or 14% more, not 14-30% more.
- **Haiku helpers still beat Sonnet helpers on cost.** On the same buildbot tasks, Opus with Haiku helpers cost 48% less than the skill's Sonnet-heavy runs, and found about as many real errors. So leaving Sonnet out as a helper still looks right.
- **Opus-led runs cost more than I said,** usually 10-30% more. Opus alone went up too, so most percentages against it barely moved.
- **16 Opus helpers cost about 4 times as much as 16 Haiku helpers,** not almost 5.
- **v5 Part 1's "16 helpers are the best value" is closer than it looked.** 8 helpers are now 9% behind on real errors per dollar, not 12%. That's inside my rule's 10% tie band, where the setup that found more wins, so it's still 16.

**What doesn't change:** I re-checked every rule I'd fixed before a run that uses cost. All of them give the same answer as before. The main conclusions hold too: splitting big reviews across Haiku helpers pays, Haiku plus one Opus review is still 61% cheaper than Opus alone on four coding tasks, and small jobs barely save anything.

## Published and corrected, per setup

Means per run, as in the results pages. Where a setup uses more than one model, the corrected cost is split per model. Percentages compare with the first row of each table.

### v1: reading code (total per round of the tasks, against forced Opus)

**Everyday tasks, 10 tasks**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Opus only, forced | $3.81 | baseline | **$5.01** | baseline |
| Opus only, spontaneous | $3.77 | -1% | **$4.76** | -5% |
| Skill-routed | $4.34 | +14% | **$5.03** (Opus $3.66, Sonnet $1.24, Haiku $0.13) | 0% |
| Forced Haiku | $3.63 | -5% | **$4.80** (Opus $4.45, Haiku $0.34) | -4% |

**Reading-heavy tasks, 5 tasks**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Opus only, forced | $1.80 | baseline | **$2.36** | baseline |
| Opus only, spontaneous | $1.50 | -16% | **$1.94** | -18% |
| Skill-routed | $2.33 | +29% | **$2.69** (Opus $1.93, Sonnet $0.71, Haiku $0.05) | +14% |
| Forced Haiku | $1.79 | 0% | **$2.24** (Opus $1.81, Haiku $0.43) | -5% |

**rich, 2 tasks**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Opus only, forced | $2.38 | baseline | **$2.92** | baseline |
| Opus only, spontaneous | $2.06 | -14% | **$2.45** | -16% |
| Skill-routed | $2.64 | +11% | **$2.68** (Opus $1.37, Sonnet $1.26, Haiku $0.04) | -8% |
| Forced Haiku | $1.41 | -41% | **$1.66** (Opus $1.42, Haiku $0.24) | -43% |

**beets, 3 tasks**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Opus only, forced | $13.49 | baseline | **$15.37** | baseline |
| Opus only, spontaneous | $9.20 | -32% | **$10.86** | -29% |
| Skill-routed | $8.34 | -38% | **$7.92** (Opus $2.73, Sonnet $5.19) | -49% |
| Forced Haiku | $3.33 | -75% | **$3.86** (Opus $2.75, Haiku $1.11) | -75% |

### v2: bigger code, coding, and cheaper models alone (against Opus alone, blocked)

**buildbot, 3 reading tasks**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Opus alone | $8.98 | baseline | **$10.69** | baseline |
| Opus, spontaneous | $8.26 | -8% | **$9.80** | -8% |
| Skill-routed | $10.19 | +13% | **$9.69** (Opus $3.06, Sonnet $6.63) | -9% |
| Opus plus Haiku | $4.44 | -51% | **$5.02** (Opus $3.03, Haiku $1.98) | -53% |

**85-page docs check**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Opus alone | $4.11 | baseline | **$4.81** | baseline |
| Opus, spontaneous | $4.02 | -2% | **$4.64** | -3% |
| Skill-routed | $3.88 | -5% | **$3.56** (Opus $1.17, Sonnet $2.39) | -26% |
| Opus plus Haiku | $1.93 | -53% | **$2.17** (Opus $1.31, Haiku $0.85) | -55% |
| Haiku alone | $1.93 | -53% | **$2.03** | -58% |
| Sonnet alone | $3.21 | -22% | **$2.53** | -47% |

**2 simple coding tasks**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Opus alone | $0.89 | baseline | **$1.17** | baseline |
| Opus, spontaneous | $1.04 | +17% | **$1.34** | +15% |
| Skill-routed | $1.05 | +18% | **$1.21** (Opus $0.85, Sonnet $0.36) | +3% |
| Opus plus Haiku | $0.70 | -21% | **$0.93** (Opus $0.89, Haiku $0.04) | -21% |

**5 harder coding tasks**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Opus alone | $4.36 | baseline | **$5.49** | baseline |
| Opus, spontaneous | $4.49 | +3% | **$5.65** | +3% |
| Skill-routed | $4.71 | +8% | **$5.41** (Opus $4.14, Sonnet $1.23, Haiku $0.04) | -1% |
| Opus plus Haiku | $3.16 | -28% | **$3.96** (Opus $3.72, Haiku $0.24) | -28% |
| Haiku alone | $0.26 | -94% | **$0.28** | -95% |
| Sonnet alone | $1.31 | -70% | **$1.32** | -76% |

**16 short trap tasks**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Opus alone | $7.00 | baseline | **$8.84** | baseline |
| Opus plus Haiku | $6.30 | -10% | **$8.14** (Opus $7.78, Haiku $0.36) | -8% |
| Sonnet alone | $2.30 | -67% | **$2.40** | -73% |
| Haiku alone | $0.36 | -95% | **$0.42** | -95% |

### v3: Haiku with an Opus review, and splitting (against Opus alone)

**4 buildbot coding tasks**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Opus alone (v2 runs) | $2.23 | baseline | **$2.75** | baseline |
| Opus plus Haiku (v2 runs) | $1.81 | -19% | **$2.29** (Opus $2.18, Haiku $0.11) | -17% |
| Opus plus Haiku (5 new runs) | $1.34 | -40% | **$1.71** (Opus $1.65, Haiku $0.06) | -38% |
| Haiku, then Opus review | $0.86 | -61% | **$1.08** (Opus $0.92, Haiku $0.16) | -61% |

**85-page docs check**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Opus alone (v2 runs) | $4.11 | baseline | **$4.81** | baseline |
| 1 Haiku helper | $1.25 | -70% | **$1.37** (Opus $0.58, Haiku $0.79) | -71% |
| 4 Haiku helpers | $2.12 | -48% | **$2.32** (Opus $1.14, Haiku $1.18) | -52% |
| 8 Haiku helpers | $1.63 | -60% | **$1.86** (Opus $1.27, Haiku $0.59) | -61% |
| 16 Haiku helpers | $1.69 | -59% | **$2.01** (Opus $1.62, Haiku $0.39) | -58% |
| 16 Opus helpers | $8.12 | +98% | **$8.39** | +75% |
| Haiku, then Opus review | $3.04 | -26% | **$3.42** (Opus $1.59, Haiku $1.82) | -29% |

### v4: ideas from Reddit (against the live baseline of the same part)

**85-page docs check, 16 Haiku helpers unless noted**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Live baseline | $1.88 | baseline | **$2.24** (Opus $1.85, Haiku $0.38) | baseline |
| + Haiku verifiers | $2.74 | +46% | **$3.21** (Opus $2.76, Haiku $0.45) | +44% |
| + Opus verifiers | $8.05 | +328% | **$8.53** (Opus $8.17, Haiku $0.36) | +282% |
| Haiku only | $0.32 | -83% | **$0.33** | -85% |
| Haiku only, with verifiers | $0.49 | -74% | **$0.51** | -77% |
| Lean helpers | $1.65 | -12% | **$2.00** (Opus $1.75, Haiku $0.25) | -11% |
| Fresh Opus merge, live | $4.91 | +161% | **$5.32** (Opus $4.91, Haiku $0.41) | +138% |
| Small Opus team, 3 Opus helpers | $3.59 | +91% | **$3.75** | +68% |
| Fresh Opus merge, same wording | $2.09 | +11% | **$2.39** (Opus $2.01, Haiku $0.38) | +7% |
| Fresh Opus merge, gentle wording | $1.19 | -37% | **$1.38** (Opus $0.99, Haiku $0.38) | -38% |
| Fresh Opus merge, with the skill's sentence | $2.53 | +35% | **$2.92** (Opus $2.54, Haiku $0.38) | +31% |
| Haiku merge, gentle wording | $0.46 | -76% | **$0.47** | -79% |
| Haiku merge with the sentence, medium | $0.68 | -64% | **$0.72** | -68% |
| Haiku merge with the sentence, xhigh | $1.59 | -15% | **$1.68** | -25% |

**4 coding tasks, Haiku review loop**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Haiku, then Opus review | $1.30 | baseline | **$1.56** (Opus $1.20, Haiku $0.36) | baseline |
| + 2 Haiku reviews first | $1.06 | -18% | **$1.31** (Opus $1.06, Haiku $0.25) | -16% |

**beets plugin docs, the merge sentence**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| Live baseline | $1.84 | baseline | **$2.16** (Opus $1.78, Haiku $0.38) | baseline |
| Fresh Opus merge, same wording | $2.20 | +20% | **$2.47** (Opus $2.09, Haiku $0.38) | +14% |
| Fresh Opus merge, with the skill's sentence | $2.33 | +27% | **$2.60** (Opus $2.22, Haiku $0.38) | +20% |

### v5: does it hold up elsewhere?

**beets plugin docs, the split sweep (against 1 helper)**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| 1 Haiku helper | $1.29 | baseline | **$1.43** (Opus $0.71, Haiku $0.72) | baseline |
| 4 Haiku helpers | $1.54 | +19% | **$1.72** (Opus $1.02, Haiku $0.71) | +20% |
| 8 Haiku helpers | $1.49 | +16% | **$1.72** (Opus $1.28, Haiku $0.44) | +20% |
| 16 Haiku helpers | $1.69 | +31% | **$2.01** (Opus $1.66, Haiku $0.35) | +40% |

**beets, first quarter of the plugin docs (against 6 helpers)**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| 6 Haiku helpers | $0.99 | baseline | **$1.21** (Opus $1.09, Haiku $0.13) | baseline |
| 16 Haiku helpers | $1.24 | +25% | **$1.52** (Opus $1.35, Haiku $0.18) | +25% |

**mypy, the error-code pages (against 6 helpers)**

| Setup | Published | vs baseline | Corrected | vs baseline |
| --- | --- | --- | --- | --- |
| 6 Haiku helpers | $1.18 | baseline | **$1.40** (Opus $1.22, Haiku $0.18) | baseline |
| 16 Haiku helpers | $1.81 | +53% | **$2.12** (Opus $1.85, Haiku $0.27) | +51% |

## What I left as it was

- **The designs** (`data/tasks*.md`). They were committed before the runs, so their cost estimates and limits stay at the old prices. Limits written as "twice the baseline" are re-checked at the corrected prices.
- **The per-run tables in [`data/results.md`](../data/results.md).** They still show the costs as first published. The corrected cost of every run is in [its last section](../data/results.md#corrected-costs-2026-12-13).
- **The judging costs.** They came from Claude Code's own figures, so they were right.
- **One run that hit the usage limit** (v5 Part 1, 16 helpers, round 4, $0.72). Its transcript is gone, so I can't recalculate it. It was never counted in a mean.
- **Tags and releases up to v4.0, and my posts on Reddit and LinkedIn.** They show the old figures.
