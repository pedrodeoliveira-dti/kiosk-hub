# Driving the apps for a parity run

The app repo's own guide is `VMS.Kiosk.Mobile/docs/agent-bridge.md` (it still cites some ISN.Mobile screens; the
mechanics hold). This file keeps what a parity run needs, with the kiosk's real names.

## Two ways in

| | MCP (`isn-agent-bridge` tools in the session) | CLI (always works) |
|---|---|---|
| Start | `connect {"platform":"android"}` or `{"platform":"ios"}` | `python3 VMS.Kiosk.Mobile/scripts/agent_bridge.py serve --android --port 8781 > RUN/relay-android.log 2>&1 &`, then wait for `app connected` in the log (`--ios --udid <UDID>`, another port, for the iPad) |
| Screen + live ViewModels | `stack` | `agent_bridge.py --port 8781 stack` |
| What a screen accepts | `actions {"vm":…}` | `… actions --vm <id>` |
| Its state | `state {"vm":…}` | `… state --vm <id>` |
| Act | `dispatch {"action":…, "args":{…}, "vm":…, "until":{"screen":"Home"}}` | `… do <Action> '<json args>' --vm <id> --until screen=Home` |

The MCP server is registered in the app repo's `.mcp.json`, not in the hub
([hub constitution §8](../../../../constitution/hub/hub-constitution.md#8-mcp-and-external-tooling-boundaries)), so a
session opened in the hub uses the CLI. Both relaunch the app on Landing with no session. One relay per app: check that no one
else's relay owns it first (`adb shell run-as com.isn.vms.kiosk ls files/agent_bridge.json`; iOS:
`ls "$(xcrun simctl get_app_container <UDID> com.isn.vms.kiosk data)/Library/agent_bridge.json"`). Stop only your
own relay (SIGTERM to its pid), which removes its config from the app.

`vm` is an id from `stack` (for example `SessionLandingViewModel#4`). Leave it out when only one live ViewModel
declares the action. An action's arguments come from the state of the screen that offers it (a `visitId` from the
list in `state`).

## Log in on MOCK and reach Home

```
LogInTapped                         (SessionLanding)   → mock sign-in page
LogInLinkTapped                     (MockWebAuth)      → account picker
SelectAccount {"encryptedId":"kAcme01Rfn="}            Acme Refining; other ids are in state of AccountSelection
SubmitSelection                     until screen=Home  (or the location picker, below)
```

If the stored location is not valid for the server the app now points at (it happens after switching between the
dev proxy and Mockoon), the location picker comes first: read the locations in its `state`, then
`LocationTapped {"locationId":"…"}` and `SetLocationTapped` on `SessionLocation`. Mockoon's locations are North Gate
and Refinery Main Entrance (`11111111-0000-4000-8000-000000000002`).

## Opening a feature

Home is `SessionHome`; its tiles are `TileTapped {"tile":…}` with `NEW_VISITOR` (register), `RETURNING_VISITOR`
(check in), `ISN_CONTRACTOR` (contractor scan, only where contractor badging is on) and `CHECK_OUT`. From there,
`actions` on the newest ViewModel says what the screen accepts.

For a screen deep in a flow, the screen launcher opens it directly in a fake session for Acme Refining (mock data
only): iOS with a launch environment (`SIMCTL_CHILD_KIOSK_OPEN_TARGET=<target> xcrun simctl launch
--terminate-running-process <UDID> com.isn.vms.kiosk`, never `simctl openurl`, whose prompt cannot be dismissed),
Android with `isnkiosk://open?target=…`. Targets: Developer Options → Open screen, or the repo guide's "Screen
launcher" section.

### Worked example: check-out

`CheckinCheckoutViewModel`: `QueryChanged {"query"}`, `SearchRequested {"term"}`, `SelectionChanged {"visitIds":[…]}`,
`CheckOutTapped` (opens the confirmation), `CheckOutConfirmed`, `CancelTapped`, `CancelConfirmed`,
`DialogDismissed` (keep checking out / close the confirmation), `LoadMoreRequested`, `BackTapped`.
`CheckinCheckoutSuccessViewModel`: `DoneTapped`. Writes to guard: `POST ^/v1/visits/[^/]+/check-out$`. Search:
`GET ^/v1/check-outs/candidates$`.

## Screenshots

- Android: `adb -s <serial> exec-out screencap -p > android/aNN-<slug>.png`. If it warns about several displays,
  get the id from `adb shell dumpsys SurfaceFlinger --display-id` and add `-d <id>`.
- iPad: `xcrun simctl io <UDID> screenshot ios/iNN-<slug>.png`.
- Foreground `sleep` may be blocked in this harness; for a short settle use
  `perl -e 'select(undef,undef,undef,1.2)'`, or better, the dispatch's own `until`.
- Look at every capture before the next step. A screenshot that shows the wrong thing is worse than none.

## Quirks that cost time

- **Inactivity.** Inside a flow the "Are you still there?" dialog appears after 90 s idle (30 s countdown, then
  Home; the values come from the session policy). Bridge dispatches do not count as activity. Plan a path, run it
  straight through, and recapture if the dialog is in a screenshot. Some screens also close a confirmation by
  themselves (`confirmationInactivitySeconds`), so capture a modal right after opening it.
- **iPad search is debounced.** `QueryChanged` starts a search after a short delay and the new results reset the
  selection. Dispatch the query, wait until `state` shows the results, then `SelectionChanged`.
- **Keyboard.** The iPad simulator keyboard cannot be opened through the bridge: keyboard-open screens are
  placeholders on iPad. On Android, `adb shell input tap <x> <y>` on the field opens it (`adb shell input text` types);
  `adb shell wm size` gives the coordinate space.
- **Taps vs actions.** Android also accepts `adb shell input tap`, which exercises the real view (useful to prove a
  button is enabled). The bridge goes through the ViewModel, so it cannot show that a disabled button really is
  disabled: say which one you used when it matters.
- **After a base URL change** the app relaunches on Landing: log in again, and expect the location picker after a
  switch between STG data and Mockoon.
