#!/usr/bin/env bash
# SessionStart: refresh the kiosk graph (graphify over the hub + VMS.Kiosk.Mobile, no LLM) in the background when
# the hub or the app repo changed since the last build, and tell Claude it exists. Never blocks the session:
# the build is detached and logs to graphify-out/kiosk-graph-build.log. See .claude/skills/kiosk-graph/SKILL.md.
# With `stop` (Stop hook, end of every turn): the same background --if-stale refresh, silent, so the graph follows
# each task's edits, commits and branch switches.
mode="${1:-start}"
hub="${CLAUDE_PROJECT_DIR:-$(pwd)}"
script="$hub/.claude/skills/kiosk-graph/scripts/build_graph.py"
state="$hub/graphify-out/kiosk-graph-state.json"
[ -f "$script" ] || exit 0

say() {
  [ "$mode" = "stop" ] && exit 0
  python3 -c 'import json,sys; print(json.dumps({"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":sys.stdin.read()}}))' <<<"$1"
  exit 0
}

bin="$(command -v graphify 2>/dev/null)"
[ -n "$bin" ] || say "Kiosk graph: graphify is not installed, so the graph is unavailable (install: uv tool install graphifyy). Mention it once if the user asks about code search."
py="$(head -1 "$bin" | sed 's/^#!//')"
[ -x "$py" ] || py="python3"

mkdir -p "$hub/graphify-out"
nohup "$py" -I "$script" --if-stale >"$hub/graphify-out/kiosk-graph-build.log" 2>&1 </dev/null &
[ "$mode" = "stop" ] && exit 0

if [ -f "$state" ]; then
  built="$(jq -r '"\(.repo.branch) @ \(.repo.commit[0:9]), built \(.built_at)"' "$state" 2>/dev/null)"
  say "Kiosk graph: graphify-out/graph.json covers the hub docs and VMS.Kiosk.Mobile (code, Markdown, Gherkin, Android/iOS strings); ${built}; refreshing in the background if anything changed. Query it before grepping: graphify query \"<symbol or heading>\" --budget 1500, graphify explain \"<Symbol, @screen- tag or string key>\", graphify path \"A\" \"B\"; then read only the lines it points to. It reflects the checked-out branch: confirm native facts on origin/native. Details: kiosk-graph skill. Do not mention this to the user unless asked."
fi
say "Kiosk graph: first build running in the background (about 1-2 minutes, no LLM). Until graphify-out/graph.json exists, search as usual. Do not mention this to the user unless asked."
