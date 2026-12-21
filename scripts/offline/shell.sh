#!/usr/bin/env bash
# Runs one shell command of a benchmark session with no network (localhost still works).
# Claude Code calls it through CLAUDE_CODE_SHELL_PREFIX with the whole command as $1.
exec bwrap --dev-bind / / --unshare-net --die-with-parent -- bash -c "$1"
