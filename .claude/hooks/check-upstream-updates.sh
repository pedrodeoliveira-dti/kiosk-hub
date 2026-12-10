#!/usr/bin/env bash
# SessionStart: fetch each repo's integration branch (from workspace.config.json) and report how far
# the local copy is behind, plus which branch is checked out. Never pulls or checks out.
hub="${CLAUDE_PROJECT_DIR:-$(pwd)}"
cfg="$hub/workspace.config.json"
[ -f "$cfg" ] || exit 0
summary=""

while IFS=$'\t' read -r name path branch; do
  dir="$hub/$path"
  [ -d "$dir/.git" ] || { summary+="- ${name}: not cloned at ${path}"$'\n'; continue; }
  current="$(git -C "$dir" rev-parse --abbrev-ref HEAD 2>/dev/null)"
  git -C "$dir" fetch origin "$branch" --quiet 2>/dev/null || { summary+="- ${name}: fetch of origin/${branch} failed (offline or no access); on '${current}'"$'\n'; continue; }
  behind=""
  if git -C "$dir" rev-parse --verify --quiet "$branch" >/dev/null; then
    behind="$(git -C "$dir" rev-list --count "$branch..origin/$branch" 2>/dev/null)"
  fi
  line="- ${name}: on '${current}'"
  [ -n "$behind" ] && [ "$behind" -gt 0 ] 2>/dev/null && line+=", local ${branch} is ${behind} commit(s) behind origin/${branch}"
  [ -z "$behind" ] && line+=", no local '${branch}' branch (work branches should start from origin/${branch})"
  summary+="$line"$'\n'
done < <(jq -r '.repos | to_entries[] | [.key, .value.path, .value.integrationBranch] | @tsv' "$cfg")

[ -z "$summary" ] && exit 0
ctx="Kiosk hub upstream check:
${summary}
Tell the user briefly. If VMS.Kiosk.Mobile is on 'master', remind them that master is the legacy wrapper and native work starts from origin/native. Offer commands; never pull or check out automatically."
python3 -c 'import json,sys; print(json.dumps({"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":sys.stdin.read()}}))' <<<"$ctx"
exit 0
