# US Presidents: build tools

These scripts make [`sheets/us-presidents`](../../sheets/us-presidents). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.py` | Holds the sheet's text, and writes `sheet.json` and `about.json`. |
| `verify.py` | Checks every presidency's years, and each president's dates, state of birth and party, against the Miller Center and the House of Representatives. |
| `trace.py` | Downloads the portraits from Wikimedia Commons, and traces them into `traced/`. |
| `portraits.json` | Each portrait's source, licence and Commons page, used for the credits. |
| `traced/` | Each president's portrait, as SVG. |

## After an inauguration

Needs Python 3 only.

1. In `build.py`, set the outgoing presidency's end year, add the new one with `president(...)`, and update `AS_OF`. If the new president is a new person, add their portrait (below).
2. Run:

   ```bash
   python3 tools/us-presidents/verify.py
   python3 tools/us-presidents/build.py
   node scripts/check.mjs
   ```

   `verify.py` downloads the Miller Center's pages into `pages/`, which isn't committed. Add the new presidency's years to `HOUSE_YEARS` in it first.

Keep the wording neutral: what happened, not whether it was good.

## Retracing the portraits

Needs [ffmpeg](https://ffmpeg.org) and [vtracer](https://github.com/visioncortex/vtracer). The committed portraits were made with vtracer 0.6.4.

```bash
python3 tools/us-presidents/trace.py                    # all 45, in colour
python3 tools/us-presidents/trace.py joe-biden          # just one
python3 tools/us-presidents/trace.py --style grey       # or grey, or ink
python3 tools/us-presidents/build.py
```

- **Photos:** they download into `photos/`, which isn't committed.
- **Crops:** `CROPS` in `trace.py` gives where each face is in its photo, and how much of the photo to keep.
- **Sizes:** the validator allows 512 KB per picture and 4 MB per sheet. In colour the 45 portraits come to about 1.7 MB, the largest about 63 KB.
- **A new portrait:** add it to `portraits.json`, only if its Commons page shows it's public domain, CC0 or CC BY, and to `CROPS`.
