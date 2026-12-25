# A big docs check with Haiku helpers

For one kind of job: checking about 5,000 lines of documentation or more against the code, with a report as the result. The measured setup is an Opus 5.6 lead with Haiku helpers. If the docs turn out to be under about 5,000 lines and the user didn't ask for helpers, do the job alone (section 3 of `SKILL.md`).

The saving comes from three things: you don't read what the helpers read, no helper gets so much that Haiku's price goes up (over 100,000 tokens of context it costs five times as much), and you wait for all reports at once instead of being woken by each one.

## 1. Can you wait for all helpers?

Run `echo "wait: ${CLAUDE_CODE_DISABLE_BACKGROUND_TASKS:-off}"`.

- **It prints 1 or true:** good, helpers run in the foreground and you go on when all have replied.
- **Anything else:** helpers would run in the background, and each one that finishes would wake you and make the user pay to re-read the conversation. Say this, then end your turn and wait for the answer:

  > This docs check is cheaper if I can wait for all helpers at once. Close this session, start a new one in the same folder with `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1 claude`, and ask again. Use it only for this job, because it also turns off background commands. Or say `go on` and I do it here, for about $1.50 more at API prices. That takes away most of the saving.

  If the user says `go on`, or said so before, start the helpers anyway. Each time you're woken before all are done, reply with one short line and do nothing else.

Never change this setting yourself, and never write it to a settings file.

## 2. Split

1. List the doc pages and count their lines (`wc -l`). Don't open them, not even to plan the split.
2. Number of groups = total doc lines ÷ 300, rounded up, at most 25. Count only docs, not code.
3. Cut the pages into that many groups of about equal line count, in path order. Keep whole pages together where you can. Cut a page longer than one group at a section heading (find headings with a search, not by reading), and give its parts as line ranges.
4. Over 10,000 doc lines is more than anything tested. Tell the user, offer to narrow the scope or to do it in parts, and wait for their answer.

Every group gets **two helpers with the same prompt**. They work separately and often find different errors. Don't tell them about each other.

## 3. Brief and start

1. Copy `docs-brief.md` from this skill's folder to your scratchpad as `brief.md`. Don't rewrite it. Add only a last section to it, `## Where the code is`: the project's root folder, which folders hold the code for these docs, the base classes and shared helpers they build on, and where defaults, options and plugin names are defined. Look up only what this needs. Finding the right files is enough, so don't read through them.
2. Each helper's prompt is short: read `<scratchpad>/brief.md` first and follow it exactly, then its pages (or line ranges) with full paths, then the main code files for those pages.
3. Log all helpers in one command, one line each.
4. Start all helpers in **one message**, each with `model: "haiku"`. Don't start on their pages yourself.

## 4. Check and report

- Merge the findings that both helpers of a group made.
- Look at the findings **only with `show-lines.py`** from this skill's folder. Run it from the project's root folder and give it the doc line and the code line of each finding, as the helpers named them. The script decides how much to print:

  ```bash
  python3 "<skill folder>/show-lines.py" docs/page.rst:12 src/mod.py:340 docs/page.rst:51 src/other.py:88-95
  ```

  Put the lines of about 40 findings in one call, and make all calls in one message. Don't print docs or code with `sed`, `cat`, a script of your own or the Read tool: you'd take in far more than you need, and the user pays for all of it.
- If a finding is still undecided, ask for that one line again with a `+` at the end (`src/mod.py:340+`, 25 lines), or run one or two narrow searches (`grep -n`, without extra lines around the match). Do this for a few findings, not for most.
- Then keep it, correct it or drop it. Keep every finding the code confirms, also when it looks minor. Drop what you can't confirm. Something the docs only leave out isn't an error, unless that makes them wrong.
- Check by reading only. Don't run the project, its examples or its tests, and don't build anything to make it run.
- Don't go looking for errors the helpers missed, and don't print lines you already have.
- If a helper's report is empty or broken and its twin's is fine, use the twin's. If both are, do that group yourself and log it with reason `escalated: <what went wrong>`. A short report isn't a broken report.

The final answer is the whole report in one piece, as section 4 of `SKILL.md` says.
