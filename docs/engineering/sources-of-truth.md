# Sources of truth

The hub links to these; it never restates them. Paths are relative to each repo root and exist on the repo's
`native` branch (the local checkout may be on `master`, which only has the legacy wrapper).

## VMS.Kiosk.Mobile

| Need | Read |
|---|---|
| Architecture, build commands, folder scheme per screen, conventions | `AGENTS.md` (`CLAUDE.md` imports it) |
| MVI, networking, DI, SKIE, testing, telemetry in depth | `.claude/architecture.md` |
| Tokens, text styles, components, Figma classification | `docs/design-system.md` |
| Presentation, flow container, chrome, keyboard, orientation, PR proof | `docs/plans/kiosk-native-rewrite/native-ux.md` |
| Product plan, requirements, lanes, build plan | `docs/plans/kiosk-native-rewrite/{requirements,build-plan,lanes,design-notes}.md` |
| Business rules of the shipping kiosk (wiki digest) | this hub's `docs/product/product-overview.md` |
| Acceptance criteria (Gherkin, from the STG walkthrough) | `docs/plans/kiosk-native-rewrite/acceptance/*.feature` |
| Screen → API calls → levers | `docs/plans/kiosk-native-rewrite/screen-map/` |
| Feature flags | `docs/feature-flags.md` |
| CI, coverage gate | `docs/ci.md` |
| Lockfiles | `docs/dependency-locking.md` |
| Driving the running app from an agent | `docs/agent-bridge.md` |
| Repo skills | `.claude/skills/{create-feature-screen,add-api-call,generate-previews,pre-flight-check,create-pr}`; vendored third-party: `{kotlin-tooling-agp9-migration,kotlin-tooling-native-build-performance,swift-concurrency,edge-to-edge,camerax,android-intent-security}` (`AGENTS.md` § Third-party skills) |
| Repo agents | `.claude/agents/{KMP-Developer,iOS-Developer,Code-Reviewer,Security-Review,Spec-Driven-Development}.md` |
| PR template | `.github/pull_request_template.md` (native); `.azuredevops/pull_request_template.md` (wrapper) |

## Mockoon (kiosk part only)

| Need | Read |
|---|---|
| BFF contract (OpenAPI 3.1) | `specs/VMS-Kiosk/VmsKiosk_v1.yaml` |
| Mock environment | `mockoon-configs/kiosk/vms-kiosk.json` (local: `npx --yes @mockoon/cli start --data mockoon-configs/kiosk/vms-kiosk.json --port 3002`) |
| Test levers (headers/body values that trigger each response) | `docs/kiosk-levers.md` |

## Known drift (update when found)

| Date | Where | Drift |
|---|---|---|
| 2026-11-26 | repo `.claude/skills/create-pr/SKILL.md` | Text still names `ISN-Software-Corp/ISN.Mobile` and defaults the base to `master`; for native work the base is `native`. `/speckit-pull-request` always passes the base explicitly. |
| 2026-12-04 | repo `docs/review-pr-verify.md` | Points the verify run at the `isn-mobile` mock (`mockoon-configs/mobile/isn-mobile.json`, port 3001), which has no kiosk routes. The kiosk mock is `mockoon-configs/kiosk/vms-kiosk.json` on port 3002 (kmp profile `## Smoke-test recipes`). The install commands in that doc are right. |
| 2026-12-04 | repo `.claude/agents/Code-Reviewer.md` | Tells the reviewer to append judgment calls to the feature's `.ai-logs/` file (architecture.md §13). Hub review agents are read-only, so the hub `code-reviewer` uses that file as a review lens only and never writes `.ai-logs/`. |
| 2026-11-26 | Figma vs Mockoon `policy` | Figma: inactivity modal after 2 min + 30 s; mock policy: 90 s + 30 s. Resolved by the web kiosk decision (ace 379123/393701): 90 s + 30 s. |
| 2026-11-26 | Check-out selection | Wiki/Figma/product overview: one person at a time; web kiosk (ace D13) and the native app allow multi-select. Native verified in code; confirm with the PO that multi-select is intended and update the wiki. |
| 2026-11-26 | Check-out request shape | Contract `POST /check-outs` (`visitIds[]`, all-or-nothing); Mockoon `kiosk-levers.md` says the app sends one call; the app sends one `POST /visits/{id}/check-out` per visit. See `docs/product/features/check-out.md`. |
| 2026-11-26 | Inactivity report | Contract + web: `POST /visits/{visitId}/inactivity-timeouts`; the native app never calls it. See `docs/product/features/inactivity-timeout.md`. |
| 2026-11-26 | Register description limit | Contract `RegisterVisitRequest.description` `maxLength: 500`; app and web 5000. See `docs/product/features/register-visit.md`. |
| 2026-11-26 | Contractor block / lapsed subscription | Mock and contract serve them; generated services lack `Company.isBlocked`, `isSubscriptionExpired` and the error codes, so the app can't react. See `docs/product/features/contractor-check-in.md`. |
| 2026-11-26 | Check-in search calls | Figma: two independent calls (Today's Visits / All Visitors); native: one paginated `GET /check-ins/candidates`. See `docs/product/features/check-in.md`. |
| 2026-11-26 | Orientation: repo `AGENTS.md` vs `native-ux.md` §5 | `AGENTS.md` says landscape only (iOS `OrientationLock.mask = .landscape`, `UIRequiresFullScreen`; Android `sensorLandscape`) while native-ux §5 requires portrait to fill because iPadOS 26 / Android 16 ignore the lock on tablets, and Info.plist still lists portrait. **Unresolved in the repo — ask the native team which rule wins**; until then the hub keeps native-ux §5 (portrait must not break). |
| 2026-11-26 | repo `docs/feature-flags.md` vs `LocalFeatureFlags` | The doc still lists ISN.Mobile flags; the code has only `pendo_enabled`, `min_required_version`, `min_recommended_version`, `empower_app_link`. Re-checked 2026-12-10 on `origin/native` `b3b9fcaa`: the doc lists 7 flags the kiosk does not have (`contractor_search_enabled`, `hazard_assistant_enabled`, `oq_reports_enabled`, `oq_scan_employee_enabled`, `quarterly_verification_enabled`, `scorecard_enabled`, `toolbox_talks_enabled`) and names the Firebase projects `isn-citrus` / `isn-citrus---prod`, while the build points at the `vmskiosk-*` projects (`composeApp/build.gradle.kts:122`). Its 4 real entries match the code. Also: the Remote Config `minimumFetchInterval` (3600 s in store builds) never applies, because both fetch paths force interval 0 (`DefaultFeatureFlagProvider.kt:45`). Catalog: `docs/product/business-rules.md` (PLT). |
| 2026-12-18 | repo `shared/.../services/` (generated) | Generated from Mockoon `e690e47`, four spec commits behind `master`, and no Gradle task or CI step runs `generate_services.py --check`. ADO-429062 regenerated them on 2026-12-22, so the "Contractor block / lapsed subscription" row above no longer holds for the models (`ContractorCompany` has `isBlocked` and `isSubscriptionExpired`); the app still doesn't react to them. |
| 2026-12-18 | STG `GET time-zones` vs the app's zone names | `name` is a display label ("(UTC-06:00) Central Time (US & Canada)"), not a Windows zone id. 12 of the 13 rows match a `SessionHomeZone` entry by IANA id; VMS id 9 is `America/Chihuahua`, where the app maps "Mountain Standard Time (Mexico)" to `America/Mazatlan`. |
| 2026-12-18 | Mockoon kiosk mock, time zones | The mock treats zone id 10 as Central; in VMS id 10 is Arizona and Central is 12 (Pacific is 7). |
| 2026-12-18 | repo `.claude/skills/add-api-call` | Targets the ISN Mobile spec and `mockoon-configs/mobile/isn-mobile.json`; it never mentions `generate_services.py`, which produces the kiosk services from the Mockoon spec. |
| 2026-12-18 | `workspace.config.json` → Mockoon `git` | Says `azure-devops`; the local clone's origin is `github.com/ISN-Software-Corp/Mockoon`. |

## dti-vms-ace (read-only reference)

| Need | Read |
|---|---|
| Digest for the native app | this hub's `docs/product/web-kiosk-reference.md` |
| Web kiosk rules, wiki, specs | paths listed in that digest |
