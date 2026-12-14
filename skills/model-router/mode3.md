# Mode 3: Haiku only, then one Opus review

Read this when `SKILL.md` sends you here, after you've picked mode 3. Section numbers mean sections of `SKILL.md`.

A skill can't switch this session to Haiku, so in this mode you don't do the task. You save two prompts for the user, tell them exactly what to run, wait in the background for Haiku's answer, then review it.

1. Read only enough to brief well: where the relevant code is, how tests run, project conventions. Don't start the work.
2. Get the starting point and make the handoff folder, in one Bash call:

   ```bash
   pwd && d=~/.claude/model-router/handoff/$(basename "$PWD")-$(date -u +%Y%m%dT%H%M%SZ) && mkdir -p "$d" && echo "$d" && git rev-parse HEAD && git status --short && b=$(git stash create) && echo "base: ${b:-$(git rev-parse HEAD)}" && git ls-files --others --exclude-standard > "$d/untracked-at-start.txt"
   ```

   Use the printed folder path, written out in full, everywhere below as `<dir>`, the printed working directory as `<project>`, and the `base:` hash as `<base>`. If there are uncommitted changes, `<base>` is a snapshot of the project as it is now, user's edits included (`git stash create` stores it without touching the files, the index or the stash list), so the review sees only what Haiku changed. Tell the user in one line that their uncommitted changes are kept out of the review. If the folder isn't a git repo (no `base:` line), say the review will have only Haiku's answer to go on, and offer `do it here`.
3. Write the **Haiku prompt**. It must be complete, since that session starts cold and sees only this prompt and the project's CLAUDE.md:
   - the user's task, word for word (for a plan chunk: the whole chunk plus the plan's shared rules);
   - what you already found: files, functions, conventions, how to run the tests;
   - what done looks like: working code, tests that pass, docs and a release note if the project keeps them;
   - "Leave your changes uncommitted. When you're done, write your final answer (what you changed, how you tested it, and anything you didn't do) to `<dir>/haiku-answer.md`, then show the same text as your last message."
4. Write the **Opus review prompt**:

   ```
   Another session was given the task below and has finished working on it in <project>. It started from <base>: a commit or, if the user had uncommitted changes, a snapshot that includes them, so those changes aren't its work. Files that were already untracked then are listed in <dir>/untracked-at-start.txt; they aren't its work either. Its final answer is in <dir>/haiku-answer.md; if that file is missing, review from the diff alone. Review its work: check its changes against that starting point (git status, git diff <base>) and its final answer, against what the task asks. Run the project's tests (<how to run them, if you found it>), and run them again if you change anything. If you can't run them, say so in your final answer. Fix anything that is wrong or missing, then give your own final answer to the task.

   Task:
   <the user's task, word for word (for a plan chunk: the whole chunk plus the plan's shared rules)>
   ```

   In both prompts, refer to secret files generically ("the project's secret files"), never by file name or pattern: a guard hook may block the Bash call that saves them.
5. Save both in `<dir>`, plus a short runner script, so a script can pick them up later and the user's command stays short:

   ```bash
   cat > "<dir>/haiku-prompt.md" <<'ROUTER_PROMPT_END'
   <Haiku prompt>
   ROUTER_PROMPT_END
   cat > "<dir>/review-prompt.md" <<'ROUTER_PROMPT_END'
   <Opus review prompt>
   ROUTER_PROMPT_END
   printf '%s\n' '#!/usr/bin/env bash' "cd '<project>' && exec claude --model haiku \"\$(cat '<dir>/haiku-prompt.md')\"" > ~/.claude/model-router/next.sh
   ls "<dir>" && cat ~/.claude/model-router/next.sh; echo "mode3 file: $(cat ~/.claude/model-router/mode3 2>/dev/null || echo missing)"
   ```

   `~/.claude/model-router/next.sh` always points at the latest handoff, so the user types the same short command every time.

   **Manual or API run.** If the user wrote `haiku api`, or the `mode3 file:` line above says `api` and the user didn't write `haiku manual`, skip steps 6 to 8 and follow "API run" below. Otherwise (the default) carry on with step 6. Never choose an API run by yourself.

6. Show the user exactly this, filled in, and nothing more. Keep it short and in this order, so the two steps are the first thing they see. Put each command in its own fenced block. For the Haiku prompt block, use a fence longer than any backtick run inside the prompt (for example four or five backticks), so the whole prompt copies as one piece:

   ````
   <the mode line>

   Haiku will: <2 to 4 short lines on what the Haiku prompt asks for>.

   **Step 1. Start Haiku** in a second terminal (desktop app: a new Terminal tab):

   ```bash
   bash ~/.claude/model-router/next.sh
   ```

   Check the banner says Haiku. Say yes when it asks to write `haiku-answer.md`. Type `/exit` when it's done.

   **Step 2. Nothing to do.** Keep this session open: I start the review by myself as soon as Haiku saves its answer (I wait up to 60 minutes).

   ---

   **Using an open Haiku chat instead** (desktop app, Haiku picked, folder <project>): if the chat isn't new, type `/clear` on its own first. Then paste this as one message:

   <the full Haiku prompt, exactly as saved in haiku-prompt.md, in one fenced block>

   **If the review doesn't start** after Haiku finishes, paste:

   ```
   Follow <dir>/review-prompt.md
   ```

   Files: <dir>. Everything runs on your normal Claude Code login. Say "do it here" to run it in this session with Haiku helpers instead.
   ````

   In mode 3, skip the separate mode line before your first tool call: this output already starts with it.

7. Start the wait, as a **background** Bash command (`run_in_background`), so this session stays free and you're woken up when it ends:

   ```bash
   for i in $(seq 720); do [ -s "<dir>/haiku-answer.md" ] && sleep 5 && echo "haiku-answer ready" && exit 0; sleep 5; done; echo "no haiku-answer after 60 minutes"; exit 1
   ```

   Then end your turn. Don't do the task yourself unless the user says `do it here`.
8. When the wait ends: if it printed `haiku-answer ready`, do the review step (`SKILL.md`, section 5) right away, without being asked. If it timed out, say so in one line and remind the user of the `Follow <dir>/review-prompt.md` line.

**API run (opt-in, for sessions started on an API key).** Haiku runs headless on the key, started by you, so nobody opens a second terminal.

1. Check that a key is there. This prints two field names and values only, never the key:

   ```bash
   claude auth status 2>/dev/null | grep -E '"(authMethod|apiKeySource)"'
   ```

   If `authMethod` isn't `api_key` or `api_key_helper`, there's no key here: say so in one line and do the manual run (steps 6 to 8). This check shows what a `claude -p` started from here would bill, not who pays for this session, so it can't tell whether the user declined the key when starting `claude`. The user's opt-in covers that.
2. Show the user exactly this, filled in:

   ```
   <the mode line>

   Haiku will: <2 to 4 short lines on what the Haiku prompt asks for>.

   Running Haiku now on your API key, in the background (Haiku capped at $0.50, up to 60 minutes). I review its work by myself when it's done. If you started this session on your subscription, stop me now and say `haiku manual`: Haiku would bill the key while I bill the subscription.

   Files: <dir>.
   ```

3. Start Haiku as a **background** Bash command (`run_in_background`), with full paths, flags exactly as here. Never add `--bare` or `bypassPermissions`:

   ```bash
   cd "<project>" && timeout 3600 claude -p --model haiku --permission-mode auto --disallowedTools Skill --add-dir "<dir>" --max-budget-usd 0.50 --output-format json "$(cat "<dir>/haiku-prompt.md")" > "<dir>/haiku-run.json" 2> "<dir>/haiku-run.err"; echo "haiku exit $?"
   ```

   Then end your turn. Don't do the task yourself.
4. When it ends, check the result:

   ```bash
   python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d.get("subtype"), d.get("is_error"), d.get("total_cost_usd"))' "<dir>/haiku-run.json"; ls -l "<dir>"; tail -5 "<dir>/haiku-run.err"
   ```

   - **Exit 0, `success`, `is_error` False:** if `haiku-answer.md` is missing or empty, save Haiku's final answer from the JSON first:

     ```bash
     python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("result") or "")' "<dir>/haiku-run.json" > "<dir>/haiku-answer.md"
     ```

     Then do the review step (`SKILL.md`, section 5) right away, and add Haiku's cost (`total_cost_usd`) as one line in your final answer.
   - **Anything else** (non-zero exit, 124 = timed out, `is_error` True, another subtype such as a budget stop, no JSON): stop. Say in one line what failed (from the subtype or `haiku-run.err`) and that any changes Haiku made are left in place. Offer `do it here`, or `Follow <dir>/review-prompt.md` to review the partial work. Don't do the task yourself and don't start Haiku again.
