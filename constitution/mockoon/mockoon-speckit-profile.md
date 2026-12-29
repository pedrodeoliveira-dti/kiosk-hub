# Spec Kit profile — Mockoon (kiosk scope)

Read by every `speckit-*` skill for the `mockoon` lane. Format: [`speckit-specify` → Repo profile](../../.claude/skills/speckit-specify/SKILL.md#repo-profile-shared-with-the-later-spec-kit-skills).
Adapted from empower-hub's Mockoon profile on 2026-12-04, limited to the kiosk files. The Mockoon repo is shared with other projects: only the paths in `workspace.config.json` → `repos.Mockoon.kioskScope` may change. The repo's own documentation wins on conflict (hub constitution §4).

## Identity

| Item | Value |
|---|---|
| Repo path | `workspace.config.json` → `repos.Mockoon.path` (a clone shared with empower-hub) |
| Default branch | `master`; the pipeline deploys to the dev App Service **from `master` only** |
| Protected branches | `master`, `main` |
| Hosting / PR tool | GitHub `ISN-Software-Corp/Mockoon` (moved from Azure Repos) → `gh pr create --draft --base master`, body linked with `AB#<id>` |
| PR template | None |
| Branch types | `feature/ADO-<id>-<slug>`, `bugfix/ADO-<id>-<slug>` (same name as the app branch) |
| Kiosk scope | `mockoon-configs/kiosk/` (includes the contract copy `mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml`, kept in sync), `specs/VMS-Kiosk/VmsKiosk_v1.yaml`, `docs/kiosk-levers.md` |

## Lanes

| Lane | Folder | What it holds |
|---|---|---|
| `mockoon` | `mockoon-configs/kiosk/` + the kiosk contract and levers doc | Kiosk BFF mock environment, routes, responses, levers |

## Rule sources

1. `README.md` — environments, URL prefixes, how to serve an environment locally.
2. `docs/kiosk-levers.md` — request-driven scenario levers for the kiosk.
3. `specs/VMS-Kiosk/VmsKiosk_v1.yaml` — the kiosk BFF contract (OpenAPI 3.1).
4. `scripts/merge-configs.js` — the merge the pipeline runs.
5. Hub: [`docs/engineering/sources-of-truth.md`](../../docs/engineering/sources-of-truth.md) (known contract / mock drift).

## Quality gates

1. Every changed environment file is valid JSON.
2. `merge-configs.js` exits 0 (no duplicate UUID across files, URL-safe folder names) and introduces no new duplicate `METHOD endpoint` warning.
3. The kiosk environment starts with the Mockoon CLI on port 3002.
4. The changed route returns the shape the contract declares, for every lever the spec names; the mock never answers with a shape `VmsKiosk_v1.yaml` does not declare (hub constitution §7, §9).
5. A contract change says additive or breaking; `mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml` matches `specs/VMS-Kiosk/VmsKiosk_v1.yaml`.
6. A new lever is documented in `docs/kiosk-levers.md`.
7. Nothing outside the kiosk scope changes; no change to `azure-pipelines.yml` or `Dockerfile` (hub constitution §5).

## Architecture and layer order

- `mockoon-configs/kiosk/vms-kiosk.json` (port 3002, URL prefix `/v1`); `_base.json` holds shared server settings. A route is `{uuid, method, endpoint, responses[]}`; each response has `statusCode`, `body` or `filePath`, `rules[]` and one `default`.
- Task order: contract diff → route/response JSON → assets (if FILE bodies) → lever docs → verification. The `mockoon` lane runs before `shared` when the contract or a lever changes.

## Build, lint and test

| Item | Value |
|---|---|
| **Who runs them** | **The agent** |
| JSON check | `python3 -m json.tool mockoon-configs/kiosk/vms-kiosk.json > /dev/null` |
| Merge check | `node scripts/merge-configs.js --input ./mockoon-configs --output <scratchpad>/merged.json` (never write `merged.json` into the repo) |
| Serve locally | `npx --yes @mockoon/cli start --data mockoon-configs/kiosk/vms-kiosk.json --port 3002` |
| Route check | `curl` the changed route with each lever the spec names; record status and body |
| Contract copy | `diff specs/VMS-Kiosk/VmsKiosk_v1.yaml mockoon-configs/kiosk/assets/vms-kiosk-openapi.yaml` |

## Test policy

No test suite. The commands above are the evidence; record their real output.

## Repo skills

None. All work is hand-written. The app repo's `add-api-call` has `mockoon_route.py`, which reads routes from this repo.

## Localization

Not applicable.

## Feature flags

Not applicable.

## Commit messages

Not documented in the repo. Use `<type>: <description>` with the app's types unless the team says otherwise (see Open questions).

## Agent protocol

Nothing documented. Hub rules apply.

## Smoke-test recipes

- **No-code levers (Batch A):** request-driven — `X-ISN-App-Version` suffix `+mock-<scenario>` (e.g. `+mock-server-error`, `+mock-fast-timers`), `X-ISN-Account`, query, path or body values (e.g. `notfound@example.com`), as listed in `docs/kiosk-levers.md`. The app sets the header from DevOptions → Custom Headers.
- **No lever available:** temporarily flip a response's `default` or edit its body. JSON can't hold the `// SMOKE-TEST-SETUP` marker, so record each temporary edit in `smoke-tests.md`, keep a copy of the original in the scratchpad, and restore with `git -C <Mockoon path> restore <file>`; confirm with `git status`.
- A branch can only be smoke-tested against a local CLI instance; the deployed mock follows `master`.

## Out-of-code checklist

| Changed path | Action outside the code |
|---|---|
| Any merged change to `master` | Deploys to the dev App Service; tell the app team which routes and levers changed |
| `azure-pipelines.yml`, `Dockerfile` | Out of scope for the hub; flag for the repo owners |
| `specs/VMS-Kiosk/VmsKiosk_v1.yaml` | The real BFF team must implement the same contract; record the consumer impact (hub constitution §9) |

## Open questions

- No commit-message convention is documented.
- Known contract/mock/app drift (check-out request shape, inactivity report, register description limit, contractor block fields): `docs/engineering/sources-of-truth.md`.
