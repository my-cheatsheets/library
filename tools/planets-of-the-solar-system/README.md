# Planets of the Solar System: build tools

These scripts make [`sheets/planets-of-the-solar-system`](../../sheets/planets-of-the-solar-system). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.py` | Holds the sheet's text and figures, and writes `sheet.json` and `about.json`. |
| `trace.py` | Downloads NASA photos from Wikimedia Commons, and traces them into `traced/` and `traced-small/`. |
| `drawings.py` | Draws Haumea, Makemake and Eris, which have never been photographed closely. |
| `traced/` | Each body's picture, for its own entry. |
| `traced-small/` | Lighter pictures for the two scale rows, where each body is shown small. |

## Changing the text or figures

Needs Python 3 only.

```bash
python3 tools/planets-of-the-solar-system/build.py
node scripts/check.mjs
```

The moon counts are marked "as of" a date (`MOONS_AS_OF` in `build.py`). Update both together.

## Retracing the pictures

Needs [ffmpeg](https://ffmpeg.org) and [vtracer](https://github.com/visioncortex/vtracer). The committed pictures were made with vtracer 0.6.4. Another version may trace slightly differently.

```bash
python3 tools/planets-of-the-solar-system/trace.py          # all ten
python3 tools/planets-of-the-solar-system/trace.py saturn   # just one
python3 tools/planets-of-the-solar-system/build.py
```

- **Photos:** they download into `photos/`, which isn't committed.
- **Sizes:** the validator allows 512 KB per picture and 4 MB per sheet. The scale rows are built from `traced-small/`, and the planets' row is the largest picture, at about 344 KB.
- **Credits:** each photo's credit is in `TRACED_FROM` in `build.py`, which writes it into `about.json`. If you change a photo, change its credit too.
- **Shadows:** Mercury and Venus were photographed partly in shadow, so their pictures show a dark crescent.
