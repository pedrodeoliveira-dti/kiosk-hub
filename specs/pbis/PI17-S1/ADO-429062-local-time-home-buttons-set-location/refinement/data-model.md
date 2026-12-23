# Data model — ADO-429062

Entities and states this work item changes. The wire shapes are in [contracts/locations-list.md](contracts/locations-list.md), and the screen State / Action / Effect in [contracts/session-location-home.md](contracts/session-location-home.md). Decisions: [research.md](research.md).

## Location (as listed)

The list item of `GET /locations` after R1. This is the generated `LocationSummary`, regenerated after the catch-up work item (R2).

| Field | Required | Validation / meaning | Source |
|---|---|---|---|
| `id` | yes | uuid | unchanged |
| `name` | yes | display name; @Redacted | unchanged |
| `timeZone` | yes | `TimeZone {id, name (Windows id), abbreviation, utcOffsetMinutes}` | unchanged |
| `isContractorBadgingEnabled` | yes | kept for installed builds; the new app reads it only when `contractorBadging` is missing, as its `isEnabled` | unchanged |
| `visitorArrivalInstructions` | no | text; @Redacted | **new**, same as `LocationConfiguration` |
| `visitorTypes` | no | list of visitor types with requirements | **new** |
| `contractorBadging` | no | `isEnabled`, `allowTrainingsOnTablet`, `defaultHostId?`, `enableHostNotifications`, `customRequirements` | **new** |
| `automaticCheckout` | no | `atTime?` or `afterCheckInDurationHours?` | **new** |

**Mapping to `KioskLocation`** (domain, unchanged shape, `S/session/core/KioskLocationModels.kt:13-24`): a new `LocationSummary.toKioskLocation()` reuses the existing private helpers. A missing optional field maps to:

| Missing | `KioskLocation` value |
|---|---|
| `visitorTypes` | `emptyList()` |
| `contractorBadging` | `KioskContractorBadging(isEnabled = isContractorBadgingEnabled, allowTrainingsOnTablet = false, defaultHostId = null, enableHostNotifications = false, customRequirements = emptyList())` |
| `automaticCheckout` | `KioskAutomaticCheckout(atTime = null, afterCheckInDurationHours = null)` |
| `visitorArrivalInstructions` | `null` |

Requirement types the app doesn't know are dropped, as the detail mapper does today (`LocationConfigurationMapper.kt:57-72`).

## Location option (Location select)

`SessionLocationOption`, one per listed location:
- **Before**: `id`, `name`, `utcOffsetMinutes`, `timeZoneId` (IANA or null).
- **After**: `location: KioskLocation` only; `id` and `name` are read from it, so a fixture cannot set them apart (the name stays masked through `KioskLocation.name`, @Redacted). The clock's zone is read from `location.timeZone`, so the separate offset and IANA fields go.

## Location clock

| Input | Zone used | Text |
|---|---|---|
| No location (Location select before a pick) | device zone | shared format |
| Location whose `timeZone.name` is one of the 13 `SessionHomeZone` Windows ids | that IANA zone, daylight saving for the instant | shared format |
| Location whose zone is missing or unknown (e.g. "UTC") | **device zone** (was: the fixed `utcOffsetMinutes`) | shared format; one `error` log per location id (R6) |

Shared format: time `h:mm AM|PM` (e.g. "9:18 AM", "12:05 PM") and date `<Weekday>, <Month> <d>` (e.g. "Tuesday, April 19"), with English names whatever the device region or 12/24 h setting. There is no zone label.

`RegisterVisitTime` keeps its fixed-offset path and its abbreviation. It is out of scope (research R5, Risks).

## Home tiles

| Before | After |
|---|---|
| New Visitor, Prescheduled or Returning Visitor, ISN Contractor *(only when badging is on)*, Check Out | New Visitor, Prescheduled or Returning Visitor, ISN Contractor, Check Out: always four, in this order |

## State transitions

```mermaid
stateDiagram-v2
    [*] --> LocationSelect: session open, no saved location
    LocationSelect --> LocationSelect: load list / refresh (GET /locations)
    LocationSelect --> Picked: pick a listed location
    Picked --> LocationSelect: filter hides the pick
    Picked --> Home: Set Location (no request) — session.location = listed KioskLocation
    [*] --> Home: restart with saved location
    Home --> Home: re-check once (GET /locations/{id}) — unchanged
    Home --> LocationSelect: re-check 404 → drop location, "Invalid location"
    Home --> [*]: Sign Out (snapshot removed)
```

**Cleared on exit**: nothing new. Location select keeps no visitor data. The saved snapshot still holds the whole `KioskLocation`, now built from the list item, and is removed on sign-out or a rejected location, as today.
