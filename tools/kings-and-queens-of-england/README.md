# Kings and Queens of England and Britain: build tools

These scripts make [`sheets/kings-and-queens-of-england`](../../sheets/kings-and-queens-of-england). Edit them, not the sheet's JSON, so a rebuild doesn't lose your change.

| File | What it does |
|---|---|
| `build.py` | Holds the sheet's text and reign dates, works out each reign's length and the records from the dates, and writes `sheet.json` and `about.json`. |
| `trace.py` | Downloads each portrait from Wikimedia Commons, crops it to head and shoulders, and traces it into `traced/`. |
| `pictures.json` | Each portrait's source file, licence and credit, which `build.py` reads. |
| `PICTURES.md` | Each portrait's source and licence, as a table, which `build.py` writes and the sheet's credit links to. |
| `traced/` | The traced portraits, one per monarch. |

## Changing the text or dates

Needs Python 3 only.

```bash
python3 tools/kings-and-queens-of-england/build.py
python3 tools/kings-and-queens-of-england/build.py --figures   # every reign, longest first, to check the sums
node scripts/check.mjs
```

- **Dates:** each reign's dates are in `build.py`, as (year, month, day). They follow Wikipedia's List of English monarchs and List of British monarchs, which follow the Handbook of British Chronology, and were checked against the years on the Royal Family's website. Keep to one source, so the sheet stays consistent.
- **Before 1752:** dates are Old Style (Julian), as written at the time, with the year starting on 1 January. A reign that crosses the change to the Gregorian calendar, George II's, is counted without the 11 skipped days.
- **Uncertain dates:** where a reign's dates aren't known to the day, such as Sweyn Forkbeard's, the entry gives its own `when` and `length` text, and it's left out of the longest and shortest reigns.
- **Charles III:** his reign is counted to `TODAY` in `build.py`. Change it when you rebuild, as the "So far" length and the records note use it.

## Retracing the portraits

Needs [ffmpeg](https://ffmpeg.org) and [vtracer](https://github.com/visioncortex/vtracer). The committed portraits were made with vtracer 0.6.4. Another version may trace slightly differently.

```bash
python3 tools/kings-and-queens-of-england/trace.py              # all of them
python3 tools/kings-and-queens-of-england/trace.py henry-viii   # just one
python3 tools/kings-and-queens-of-england/trace.py --licences   # each picture's licence, from Commons
python3 tools/kings-and-queens-of-england/build.py
```

- **Pictures:** each monarch's picture is a file on Wikimedia Commons, named in `SOURCES` in `trace.py`. They download into `pictures/`, which isn't committed. Commons refuses quick downloads of original files, so `trace.py` asks for its standard thumbnail sizes (up to 960 wide) and waits between them. The first run takes several minutes.
- **Crops:** each picture is cropped to the head and shoulders, as `(left, top, width)` fractions of the picture. The frame is 4 wide by 5 high, so the crop's height follows from its width. It's traced at 120 × 150 and shown at 96 × 120.
- **Styles:** manuscripts are traced with fewer colours than paintings and photographs (`STYLES`), which keeps them small. Paintings need more colours, or faces turn into flat blobs. A slight median filter first evens out gold leaf and canvas texture.
- **Licences:** only public domain, CC0, CC BY or the Open Government Licence, so the sheet can stay CC BY 4.0. No share-alike pictures, and no paintings or photos still in copyright in the UK, even where Commons marks them public domain in the US. `pictures.json` gives each one's file, licence and credit. The public domain ones share one credit in `about.json`, which links to `PICTURES.md`, and any other licence gets a credit of its own there. If you change a picture, change its entry there too. The photographs since 1900 are the ones to watch: a named photographer's copyright lasts 70 years from their death in the UK, so George VI's and Charles III's are official photographs, and Edward VIII's is a studio's from 1922 whose photographer isn't known.
- **Which pictures:** the Anglo-Saxon and Danish kings come from one genealogical roll of about 1300 (British Library, Royal MS 14 B V), so they share a style. The medieval kings come from manuscripts and church art, mostly made long after they died, so they aren't likenesses. From the Tudors, they're paintings made in the monarch's lifetime or copied from one, and the last four are photographs.
- **Sizes:** the validator allows 512 KB per picture and 4 MB per sheet. `trace.py` prints each portrait's size and the total.
