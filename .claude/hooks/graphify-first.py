#!/usr/bin/env python3
"""Graph first: the first code search of each user prompt (and of each subagent) must be a kiosk graph query.

  pre    (PreToolUse, Bash|Grep|Glob): a `graphify query|explain|path` call marks the graph as consulted. A grep / rg /
         find / git grep / Grep / Glob that targets VMS.Kiosk.Mobile before that is denied, with the command to run.
  prompt (UserPromptSubmit): forgets the mark, so every new request starts from the graph again.

Searches outside the app repo (hub artifacts, build logs, the scratchpad) are never gated. Nothing is gated when
graphify or graphify-out/graph.json is missing. Any error lets the call through. See .claude/skills/kiosk-graph.
"""
import json, os, re, shutil, sys

HUB = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
APP = os.path.join(HUB, "VMS.Kiosk.Mobile")
STATE = os.path.join(HUB, ".claude", ".hook-state", "graphify-first")
GRAPH_CALL = re.compile(r"\bgraphify\s+(query|explain|path)\b")
SEARCH_CALL = re.compile(r"(^|[|;&(`\s])(grep|egrep|rg|ag|find|git\s+(-C\s+\S+\s+)?grep)\s")
UNGATED = re.compile(r"/build/|\.log\b|/scratchpad/|/private/tmp/|/tmp/|graphify-out")


def key(data):
    return os.path.join(STATE, re.sub(r"\W", "_", f"{data.get('session_id', 'x')}-{data.get('agent_id', 'main')}"))


def in_app(path):
    return os.path.abspath(path).startswith(APP + os.sep) or os.path.abspath(path) == APP


def targets_app(data):
    tool, inp, cwd = data.get("tool_name"), data.get("tool_input") or {}, data.get("cwd") or HUB
    if tool in ("Grep", "Glob"):
        path = inp.get("path") or cwd
        return in_app(path if os.path.isabs(path) else os.path.join(cwd, path)) and not UNGATED.search(path)
    cmd = inp.get("command", "")
    if not SEARCH_CALL.search(cmd) or UNGATED.search(cmd):
        return False
    if "VMS.Kiosk.Mobile" in cmd:
        return True
    outside = [t for t in re.findall(r"(?<![\w.])/[\w./-]+", cmd) if not in_app(t)]
    return in_app(cwd) and not outside


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "pre"
    data = json.load(sys.stdin)
    os.makedirs(STATE, exist_ok=True)
    if mode == "prompt":
        for f in os.listdir(STATE):
            if f.startswith(re.sub(r"\W", "_", data.get("session_id", "x"))):
                os.remove(os.path.join(STATE, f))
        return
    cmd = (data.get("tool_input") or {}).get("command", "")
    if data.get("tool_name") == "Bash" and GRAPH_CALL.search(cmd):
        open(key(data), "w").close()
        return
    if os.path.exists(key(data)) or not shutil.which("graphify"):
        return
    if not os.path.exists(os.path.join(HUB, "graphify-out", "graph.json")) or not targets_app(data):
        return
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": (
            "Graph first: query the kiosk graph before searching VMS.Kiosk.Mobile in this request. Run "
            "`graphify query \"<symbol or topic>\" --budget 1500` (or `graphify explain \"<Symbol>\"`, "
            "`graphify path \"A\" \"B\"`) from the hub, read the lines it points to, then search if still needed."),
    }}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
