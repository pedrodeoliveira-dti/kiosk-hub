#!/usr/bin/env bash
# PreToolUse (Edit|Write|MultiEdit). Enforces constitution/hub/hub-constitution.md §11: a session writes in at most ONE UI lane
# of VMS.Kiosk.Mobile (android = composeApp/, ios = iosApp/, wrapper = wrapper/). shared/, Mockoon and
# hub files are never gated, because a shared/ change is normally bundled with the first UI lane.
# State is per session_id, so parallel sessions (one Android, one iOS) never see each other's lock.
set -euo pipefail

input="$(cat)"
session_id="$(jq -r '.session_id // "unknown"' <<<"$input")"
file_path="$(jq -r '.tool_input.file_path // empty' <<<"$input")"
[ -z "$file_path" ] && exit 0

hub="${CLAUDE_PROJECT_DIR:-$(pwd)}"
repo_rel="$(jq -r '.repos["VMS.Kiosk.Mobile"].path // "VMS.Kiosk.Mobile"' "$hub/workspace.config.json" 2>/dev/null || echo VMS.Kiosk.Mobile)"
repo="$(cd "$hub" && cd "$repo_rel" 2>/dev/null && pwd -P || echo "$hub/$repo_rel")"

case "$file_path" in
  "$repo"/composeApp/*) lane="android" ;;
  "$repo"/iosApp/*)     lane="ios" ;;
  "$repo"/wrapper/*)    lane="wrapper" ;;
  *) exit 0 ;;
esac

state_dir="$hub/.claude/.hook-state"
mkdir -p "$state_dir"
lock="$state_dir/${session_id}.lane-lock"
switch_ok="$state_dir/${session_id}.lane-switch-ok"

if [ ! -f "$lock" ]; then echo "$lane" > "$lock"; exit 0; fi
locked="$(cat "$lock")"
[ "$locked" = "$lane" ] && exit 0

if [ -f "$switch_ok" ]; then
  rm -f "$switch_ok"; echo "$lane" > "$lock"; exit 0
fi

reason="Hub rule (constitution/hub/hub-constitution.md §11): one UI lane per session. This session already wrote in the '${locked}' lane; blocking a write in the '${lane}' lane. Use a separate session for '${lane}'. If the user has explicitly confirmed switching lanes for this task, run: touch ${switch_ok} — then retry."
jq -n --arg r "$reason" '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"deny",permissionDecisionReason:$r}}'
