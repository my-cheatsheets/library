# Contributing

Thank you for helping. Library sheets carry the My CheatSheets name, so every one is checked by a person before it's added. That makes the checks below matter.

## Report a mistake

[Open an issue](https://github.com/my-cheatsheets/library/issues/new/choose) with the sheet, the entry, what's wrong, and where the right answer can be checked.

## Suggest a sheet

Open an issue saying what it should cover, and who it's for. A sheet that covers a set, such as countries or elements, must cover all of it.

## Add or change a sheet

1. **Write the sheet** on [my-cheatsheets.com](https://my-cheatsheets.com), then export it. You can start from the website's AI prompt, but check everything it writes.
2. **Make a folder** in `sheets/`, named by the sheet's library ID: lowercase letters, numbers and hyphens, such as `knots-for-sailing`. The library ID becomes its address, `my-cheatsheets.com/library/knots-for-sailing`, and never changes.
3. **Save the sheet** in the folder as `sheet.json`. Its `id`, straight after its `schemaVersion`, is how the website and the app know the sheet, so it never changes. A sheet exported from the website has one. For a sheet written another way, make one with `node -p "crypto.randomUUID()"`, which works on Windows, macOS and Linux.
4. **Add `about.json`** beside it:

   ```json
   {
     "group": "Geography",
     "licence": "CC-BY-4.0",
     "credits": [],
     "preview": ["algeria", "kenya", "japan", "france"]
   }
   ```

   - `group` is where the sheet is listed on the library page, such as `Computing` or `Geography`. It must be one of the names in [`groups.json`](groups.json). If none fits, add a new name there in the same pull request, and say why in its description. The list holds only the groups in use, so add one only for a sheet that needs it.
   - `licence` is `CC-BY-4.0` unless you choose `CC0-1.0`, to give it away with no conditions, or `CC-BY-SA-4.0`, which you must use if the sheet adapts share-alike material, such as text from Wikipedia. Other licences aren't accepted.
   - `preview` lists the IDs of the entries people see before they add the sheet. See [Choosing the preview](#choosing-the-preview).
   - `credits` lists anything taken from elsewhere that needs a credit, such as an image: `{ "text": "Flag of Oman: Government of Oman, Open Government Licence – Oman 1.0", "url": "https://…" }`. The `url` is optional.
5. **Check it:**

   ```bash
   curl -o validate.mjs https://my-cheatsheets.com/validate.mjs
   node scripts/check.mjs
   ```

   It needs Node.js 24 or later. Or paste the sheet into the website's import page, which uses the same validator. The checks run again on your pull request, and make sure no sheet's `id` has changed.
6. **If you're changing a sheet, keep its IDs.** People's copies are updated by matching sections and entries by ID, so change an entry's wording, not its `id`. A new `id` looks like one entry deleted and another added. Keep the sheet's own `id` too. A draft made with **Copy to my drafts** has an `id` of its own, as it's a copy, so put the library sheet's back in its file.
7. **Open a pull request**, and fill in its checklist.

## What makes a good library sheet

- **Correct.** Only what you're sure of, checked against a reliable source.
- **Complete.** A sheet covering a set covers every member of it.
- **In your own words.** Don't copy descriptions from manuals, support pages or other cheat sheets. Facts, such as a keyboard shortcut or a capital city, are fine. Someone else's wording isn't.
- **Credited.** Anything taken from elsewhere is credited in `about.json`, and its licence allows it to be shared under the sheet's licence.
- **Useful.** The things people really look up, grouped so they're easy to find.
- **Easy to find.** Give the sheet a few tags, under its description on the website's edit page: broad words people might search for that aren't already in its title or description, such as `chemistry` or `geography`. A sheet can have up to 10, each up to 30 characters, but a few is plenty. The library and your sheets are searched by them, on the website and in the app.

Sheets about a company's products are welcome, using the product's name only to say what the sheet covers.

## Choosing the preview

The website and the app show only a sheet's preview until someone adds it. It should show them what the sheet is like, but not be something to use in its place.

- **Pick real content**, never entries that explain how the sheet works.
- **Show the range:** the basics, something with plenty of detail, and an image if the sheet has any. If the sheet covers several versions of something, show different ones.
- **Leave out what people would come back for.** Don't give all ten poker hands, or every letter of an alphabet.
- **Use up to 20 entries**, but no more than a quarter of the sheet, and at least 3. Take them from at least three sections, and never use every entry in a section. Keep the preview under 1,000,000 bytes, as each visit downloads it: choose entries with small images. The checks enforce these.

## For maintainers

**Never rewrite `main`.** Every version a sheet has had is published from `main`'s history, and the website needs the one a copy was made from to update it. A force push or a rewritten history loses versions. To take something back, commit its removal, knowing that the old version stays published.
