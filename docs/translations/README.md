# Strings — translation workbooks

One `.xlsx` per feature, named like its doc in `docs/product/features/`, plus an overview. English comes from the app's real
string files (Android XML + iOS String Catalogs on `origin/native`); the workbooks are where translations are typed.

| File | Content |
|---|---|
| [`_overview.xlsx`](_overview.xlsx) | coverage per feature and language, **Parity findings**, **Left out** (ISN.Mobile leftovers, not translated) |
| `sign-in-and-session.xlsx` · `location-and-home.xlsx` · `inactivity-timeout.xlsx` · `sign-out.xlsx` | session features |
| `check-in.xlsx` · `check-out.xlsx` · `register-visit.xlsx` | visit flows |
| `contractor-check-in.xlsx` · `quickcheck-requirements.xlsx` · `requirements-fulfillment.xlsx` | contractor and requirements |
| `common.xlsx` | actions, alerts, flow kit, agreement |

Every feature file has a **Strings** sheet (Screen, ID, English, Context, Placeholders, `es`, `fr`, Rev, Android key,
iOS key, Parity) and a **How to translate** sheet.

```bash
python3 -I .claude/skills/kiosk-translation/scripts/strings_tables.py            # rewrite the files whose strings changed
python3 -I .claude/skills/kiosk-translation/scripts/strings_tables.py --check    # exit 1 if a file is stale/orphaned or a string file belongs to no feature
python3 -I .claude/skills/kiosk-translation/scripts/strings_tables.py --langs es,fr,pt   # add a language column
```

Re-running keeps what translators typed. File-to-feature mapping: `.claude/skills/kiosk-translation/string-features.json`.
Method and rules: `.claude/skills/kiosk-translation/SKILL.md`.
