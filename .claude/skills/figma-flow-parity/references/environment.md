# Environment: data sources, the fault proxy, switching and restoring

## Where the app's data comes from

| Port | What | Owner | Use it for |
|---|---|---|---|
| 3003 | `VMS.Kiosk.Mobile/scripts/vms_dev_proxy.py`: the kiosk contract served from the web kiosk's STG API | the developer (needs VPN + their cookie) | real STG data: search, lists, the screens as a user sees them |
| 3002 | Mockoon, `mockoon-configs/kiosk/vms-kiosk.json` (Mockoon repo, path in `workspace.config.json`) | the developer | success screens, multi-item lists, anything STG lacks or that would write |
| 3004 | this skill's `scripts/fault_proxy.py` | you, for this run | injected errors, and a guard that keeps writes away from STG |

Each app reads its **Mock Base URL** at launch: Android `http://10.0.2.2:<port>/v1` (the emulator's host alias),
iPad `http://localhost:<port>/v1`. `kiosk_mock_url.py` reads, saves, switches and restores it on both (scripts run
from the hub root):

```bash
python3 -I .claude/skills/figma-flow-parity/scripts/kiosk_mock_url.py get
python3 -I .claude/skills/figma-flow-parity/scripts/kiosk_mock_url.py save RUN/state.json          # before anything else
python3 -I .claude/skills/figma-flow-parity/scripts/kiosk_mock_url.py set --port 3004 --android     # relaunches the app on Landing
python3 -I .claude/skills/figma-flow-parity/scripts/kiosk_mock_url.py restore RUN/state.json        # at the end, always
```

On iOS it writes with `simctl spawn <UDID> defaults write <full plist path>`: a domain name writes a device-wide
plist the app ignores, and editing the plist file directly is reverted by cfprefsd. Use the script.

Mockoon also has levers (`docs/kiosk-levers.md` in the Mockoon repo, selected by the `X-ISN-App-Version` suffix
set in Developer Options → Custom Headers). When a lever already produces the case on Mockoon data, it is a fine
alternative to the fault proxy; the fault proxy is the way when the screens must show STG data.

## Fault proxy

```bash
python3 -I .claude/skills/figma-flow-parity/scripts/fault_proxy.py --rules RUN/fault-rules.json --check
python3 -I .claude/skills/figma-flow-parity/scripts/fault_proxy.py --rules RUN/fault-rules.json --port 3004 --upstream 127.0.0.1:3003 2> RUN/fault-proxy.log &
```

The rules file is re-read on every request: switch cases by rewriting it, no restart. A match is
`"<METHOD|*> <regex on the path, no query>"`. Order of decision: first `fail` match → that error; else a `guard`
match → 500 `blocked_by_fault_proxy`; else forwarded. An unreadable rules file blocks everything (500), so a typo
cannot let a write through. It binds to 127.0.0.1 and refuses a non-loopback upstream.

Start every run with the feature's writes guarded and nothing failing:

```json
{ "guard": ["POST ^/v1/visits/[^/]+/check-out$"], "fail": [] }
```

Then per case (check-out shown; take the paths from the feature's screen map entries):

```json
{ "guard": ["POST ^/v1/visits/[^/]+/check-out$"],
  "fail":  [{"match": "GET ^/v1/check-outs/candidates$", "status": 500, "code": "server_error"}] }
```

```json
{ "guard": ["POST ^/v1/visits/[^/]+/check-out$"],
  "fail":  [{"match": "POST ^/v1/visits/[^/]+/check-out$", "status": 409, "code": "visit_not_checked_in"}] }
```

The guarded write with no `fail` rule already answers 500, which is the generic API-error case. Error codes worth
injecting are the ones the contract and the screen map name (`VmsKiosk_v1.yaml` in the Mockoon repo); a code the app
does not know shows its generic error, which is a valid case too.

After each case, check `RUN/fault-proxy.log` for the `(INJECTED)` or `(BLOCKED)` line of the call you meant. No
such line means the app was not on 3004 and the screenshot proves nothing.

Mind the order of a retry: a "load failed, tap Refresh" case needs the `fail` rule removed **before** Refresh, or
the retry fails again.

## Restore checklist

Run it even when the run stopped early:

1. `kiosk_mock_url.py restore RUN/state.json`, then `kiosk_mock_url.py get` shows the original values.
2. Log in again; re-pick the location noted in `run/plan.md` if the picker appears.
3. Stop the fault proxy you started (`lsof -t -iTCP:3004 -sTCP:LISTEN` → kill that pid only if it is yours) and your
   relays. 3003 and 3002 keep running.
4. Delete nothing in the output folder; temporary files of your own outside it can go.
