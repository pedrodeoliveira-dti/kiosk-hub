---
name: security-review
description: Manual security and privacy lens for VMS Kiosk specs, plans and reviews — unattended shared tablet, visitor PII lifetime, Auth0 session and heartbeat, X-ISN-Account blob, camera/scanner, isnkiosk:// deep links, DevOptions/network inspector/agent bridge kept out of release, secrets files, logging and analytics. Manual only; never runs a scanner. Use when a change touches any of these or when security considerations must be verified.
---

# Security Review (kiosk, manual)

Manual and spec-driven; never runs or simulates an automated scanner (constitution §5). Adds no gate. Used by
`/speckit.review` Stage 2/4 and when writing a spec's considerations.

## Verdicts

Per item: `verified` (name the evidence), `not verified` (looked, absent), `unable to verify` (say why). Say whether
it rests on static inspection or a confirmed run.

## Lens

| Area | Ask |
|---|---|
| Unattended shared device | After a flow ends, is cancelled or times out, is every visitor field, photo, search result and selection gone from memory and screen? Nothing visitor-specific in caches, `DataCache`, files or the task-switcher snapshot? |
| Visitor PII | Names, emails, phones, photos, ISN IDs: masked where the design masks them (check-out tiles), `@Redacted` in State/Action, absent from logs, crash breadcrumbs and analytics params |
| Session | Auth0 credentials only in the platform secure store; session ends only on explicit sign-out or a 401 (heartbeat or any call); sign-out clears user-scoped data (`clearUserScoped`); no visitor can reach sign-out or account/location change |
| `X-ISN-Account` and tokens | Blob and bearer sent only to the kiosk BFF host; never logged (network inspector redaction included); stale/foreign blob → 401 handled |
| Camera and scanner | Permission requested at point of need, denied state handled with manual entry; preview frames never stored or logged; scanned value validated (digits only, ISN ID length) before any call |
| Deep links (`isnkiosk://`) | Registered only in internal builds; parameters untrusted; cannot reach an authenticated action or skip location/session |
| Internal tooling | DevOptions, Chucker/Wormholy, mock environment and the agent bridge exist only in internal builds; check the production flavor/AppStore config and the stripping script |
| Secrets | `shared/secrets/*.properties`, `google-services.json`, `GoogleService-Info.plist`, keystores never read, printed or committed; generated parameter files stay gitignored |
| Contract and BFF | New fields carrying PII justified; error bodies don't echo PII; additive vs breaking stated |
| Third-party SDKs | New/upgraded SDK (Pendo, Firebase…): what it collects from a visitor-facing screen, consent, Firebase name limits |
| Content from outside | Acknowledgement PDFs, course URLs (`exitUrl`), profile photos: loaded from expected hosts only, course webview can't navigate the kiosk elsewhere |

## Method

1. Start from the spec's considerations; add every row above the change touches.
2. Find the code or test that proves each item (`graphify query` first if a graph exists), per lane; one platform
   never vouches for the other.
3. Record verdicts in the review output or `pr-evidence.md`; a risk acceptance names who accepted it.
4. Leaking something sensitive is always a Must Fix. Cite file and line, never the secret or the PII.

## Output

```markdown
Security considerations — <lane>
| Item | Verdict | What was checked (file / test) |
|---|---|---|
```

## Rules

- Mandatory when the change touches session, sign-out, `X-ISN-Account`, visitor data, scanner, deep links, logging,
  analytics or internal tooling, even if the spec listed nothing.
- Never edit CI/CD, signing or secrets as a "fix"; report it.
