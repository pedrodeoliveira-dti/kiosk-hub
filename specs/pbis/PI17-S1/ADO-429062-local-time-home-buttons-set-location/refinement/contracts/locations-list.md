# Contract — location list carries the setup (BFF contract + kiosk Mockoon)

**Change type: Additive.** Files: Mockoon `specs/VMS-Kiosk/VmsKiosk_v1.yaml`, its copy `mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml` (kept byte-identical), `mockoon-configs/kiosk/vms-kiosk.json`, `docs/kiosk-levers.md`. Decisions R1 and R9 in [research.md](../research.md).

## `GET /locations` (operationId `get-locations`)

| | Before | After |
|---|---|---|
| Description | "Light payload; the kiosk configuration of the chosen location comes from `GET /locations/{locationId}`" | Each location carries its kiosk setup; the kiosk sets a location from the list without another call. `GET /locations/{locationId}` stays for the restart re-check and installed builds |
| `LocationSummary` required | `id`, `name`, `timeZone`, `isContractorBadgingEnabled` | unchanged |
| `LocationSummary` optional | — | `visitorArrivalInstructions`, `visitorTypes`, `contractorBadging`, `automaticCheckout`, each `$ref`-ing (or matching) the schema `LocationConfiguration` uses |
| Example `LocationsTwo` (key kept) | North Gate, Refinery; CDT/-300 | North Gate (Central, VMS id 12), Refinery (Pacific, VMS id 7), Harbor Office `…0003` ("UTC", id 0), each with the same setup as its detail example |
| Example `LocationsNone` | `[]` | unchanged |
| 401 / 426 / 500 | — | unchanged |

## `GET /locations/{locationId}` (operationId `get-location`)

Unchanged schema. Examples change zones as above, and a new 200 example is added for `…0003`.

## `TimeZone`

Schema unchanged: `name` stays a Windows zone id (spec FR-005). Example values use standard time, because a static mock can't carry the "current offset".

## Mock routes (`vms-kiosk.json`)

| Route | Response | Before | After |
|---|---|---|---|
| `v1/locations` `795bc2bb…` | 200 default `62fe32e4…` | 2 light items | 3 items with full setup and real zones |
| | 200 `+mock-nolocations`, 401, 426, 500 | — | unchanged |
| `v1/locations/:locationId` `49467abb…` | 200 `…0001`, `…0002` | CDT/-300 | Central id 12 CST/-360; Pacific id 7 PST/-480 |
| | 200 `…0003` | — | **new** rule `params.locationId == 11111111-0000-4000-8000-000000000003` |
| | 404 default, 401, 426, 500 | — | unchanged |

New response UUIDs must not collide (`merge-configs.js`).

## Levers (`docs/kiosk-levers.md`)

| Lever | Effect | Status |
|---|---|---|
| `…0001` North Gate | Central zone; badging off | zone changed |
| `…0002` Refinery Main Entrance | Pacific zone; badging on | zone changed |
| `…0003` Harbor Office | zone "UTC", which the app can't resolve: clock on device time, one error log | **new** |
| `+mock-nolocations` | empty list | unchanged |

## Consumers and installed builds (hub constitution §9)

| Consumer | Impact |
|---|---|
| Native app, this change | Reads the setup from the list; makes no detail call at Set Location |
| Native app, installed builds | Ignore the new keys (`ignoreUnknownKeys`) and keep calling the detail at Set Location; the detail is unchanged |
| Kiosk BFF (real) | Must build the same list and send `timeZone.name` as a Windows id. Separate work item for the BFF team; not awaited |
| STG dev proxy (app branch `chore/stg-apis-temporary-proxy`) | Optional fields absent → the new app decodes the list. Zone "UTC" → device time |
| Web kiosk, wrapper, other ISN apps | Not affected (the web calls VMS directly) |
| `mockoon-configs/kiosk-qa/` | Out of `kioskScope`; not changed. Its list stays light, so the new app shows Home with no setup there |

## App side (after the catch-up regeneration, R2)

`generate_services.py --spec <Mockoon branch spec>` regenerates `LocationSummary` (`KioskModels.kt`), `KioskSamples.kt`, `KioskSampleJson.kt`, `FakeLocationsApiService.kt` and the generated tests, plus the header hash in every generated file. Never edited by hand.
