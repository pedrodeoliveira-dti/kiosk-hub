#!/usr/bin/env bash
# Forwards VMS.Kiosk.Mobile's own Claude hooks when a hub-rooted session edits a file inside the repo.
# A session started in the hub never loads the repo's .claude/settings.json, so without this the repo's
# guards (own_folders.py: per-task folder ownership via .task-folders) and reminders
# (telemetry-classification, comment-narration) would silently not run.
# Usage: run-repo-hooks.sh pre|post. No-op if the repo or its hooks are absent (e.g. on master).
set -uo pipefail

mode="${1:-}"
input="$(cat)"
file_path="$(jq -r '.tool_input.file_path // empty' <<<"$input")"
[ -z "$file_path" ] && exit 0

hub="${CLAUDE_PROJECT_DIR:-$(pwd)}"
repo_rel="$(jq -r '.repos["VMS.Kiosk.Mobile"].path // "VMS.Kiosk.Mobile"' "$hub/workspace.config.json" 2>/dev/null || echo VMS.Kiosk.Mobile)"
repo="$(cd "$hub" && cd "$repo_rel" 2>/dev/null && pwd -P)" || exit 0

case "$file_path" in "$repo"/*) ;; *) exit 0 ;; esac
hooks="$repo/.claude/hooks"
[ -d "$hooks" ] || exit 0

case "$mode" in
  pre)
    # own_folders.py prints a deny decision as JSON on stdout; pass it through unchanged.
    [ -f "$hooks/own_folders.py" ] && printf '%s' "$input" | CLAUDE_PROJECT_DIR="$repo" python3 "$hooks/own_folders.py"
    exit 0
    ;;
  post)
    # Reminders exit 2 with stderr to feed the model; keep that exit code.
    rc=0
    for h in telemetry-classification-reminder.sh comment-narration-reminder.sh; do
      [ -f "$hooks/$h" ] || continue
      printf '%s' "$input" | CLAUDE_PROJECT_DIR="$repo" bash "$hooks/$h"
      r=$?
      [ "$r" -eq 2 ] && rc=2
    done
    exit "$rc"
    ;;
esac
exit 0
