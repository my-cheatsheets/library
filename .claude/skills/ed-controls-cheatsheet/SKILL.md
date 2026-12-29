---
name: ed-controls-cheatsheet
description: Build an Elite Dangerous controls cheat sheet from the game's current bindings, as a My CheatSheets JSON file. Use when asked to build, rebuild, refresh or redo an Elite Dangerous controls or bindings sheet, after the bindings have changed, or on /ed-controls-cheatsheet.
---

# Elite Dangerous controls cheat sheet

Builds `Elite Dangerous- My controls.json` from the bindings the game is using now. It runs only on Windows, where the game keeps its bindings.

**Where the sheet goes:** the build needs an output folder. Look for it in your memory. If there's none, ask where to put the sheet, and save the folder to memory for next time. A build keeps the ID of the sheet it writes over, so importing the new sheet on the website or in the app offers to replace the old one. Write over the last sheet, not to somewhere new, or it's a sheet of its own.

## What it reads

- **Active presets:** `%LOCALAPPDATA%\Frontier Developments\Elite Dangerous\Options\Bindings\StartPreset.4.start`, one line each for general, ship, SRV and on-foot controls. This is what the game's Controls screen shows.
- **Bindings:** each preset's newest `.binds` file in the same folder, such as `Custom.4.2.binds`.
- **Button names:** our own, in `scripts/names.mjs`. Prefer them to the names in any device map or community tool you find: those misname several of the VKB grips' buttons.

## The sheet

- One section per group of controls, named after the game's four categories, such as "Ship: Targeting" and "On foot: Combat". The groups, their order and every label are in `scripts/labels.mjs`.
- Only bound controls appear. Each binding is one answer part, so a control with a primary and a secondary binding shows both.
- Key names:
  - **VKB Gladiator NXT EVO grips:** `R` (right, device `231D0200`) and `L` (left, `231D0201`). The friendly name comes first, then the code on the grip in brackets, then any direction, such as `R Ministick (A1) →` or `L Thumb hat (C1) push`. Controls that are clearly labelled, or have no code, have no brackets: `Main trigger half/full`, `Rapid-fire trigger ↑/↓`, `Sw1`, `En1`, `F1`–`F3`, `Stick ↔/↕/twist`.
  - **Xbox controller:** `Pad A`, `Pad RB`, `Pad LS ↑`, and so on. Up on a stick is its negative Y.
  - **Keyboard and mouse:** keys as printed on an en-GB keyboard, such as `Left Shift` and `#`, and mouse buttons as `Right click`.
- A main trigger binding of half + full pull shows as the full pull alone.
- The detail notes toggles, inverted axes and button combinations.

## Steps

1. Run the build, where `<skill>` is this skill's folder:

   ```bash
   node <skill>/scripts/build.mjs --out "<output folder>/Elite Dangerous- My controls.json"
   ```

   `--bindings <folder>` reads bindings from another folder. It prints the presets and files it read, and the counts.

   Before writing, it checks the sheet with the website's validator, fetched from <https://my-cheatsheets.com/validate.mjs>, so it always follows the format's current rules. It needs the internet for that. `--validator <file>` uses a copy of `validate.mjs` already fetched.

   Its exit code says what happened:

   | Code | Meaning |
   |---|---|
   | 0 | The sheet is written and valid, with every bound control. |
   | 1 | The build stopped with an error, and nothing is written. Its message says what to change. For a name missing from `names.mjs`, or an unknown device, see step 3. For others, such as two entries with the same id, follow the message. |
   | 2 | The sheet is written and valid, without some bound controls that have no label. See step 2. |
   | 3 | Nothing is written, as the validator refuses the sheet. The last good sheet stays. See step 4. |

2. If it lists controls that are **bound but not in labels.mjs**, something new has been bound. Add each one to the right group in `scripts/labels.mjs` with a plain label, and search aliases where players use another name, such as `FSD` or `Pips`. If it's unclear which group or what the control does, ask. Then run the build again.

3. If it stops with **no name in names.mjs** or **unknown device**, a button or device has been bound that the names don't cover yet, such as the grip's F3 or a new controller. Add it to `scripts/names.mjs`, and ask what to call anything that isn't clear. If the VKB device ids have changed, update `sides`.

4. If the validator refuses the sheet, it lists each problem. Usually a key is over the format's limit, which is 32 characters: shorten its name in `names.mjs`. Or a label is over 120 characters: shorten it in `labels.mjs`. Then build again.

5. Report what changed since the last sheet, if you can see it, and where the file is. Mention any labels or names you added, so they can be corrected.

## Files

| File | What it holds |
|---|---|
| `scripts/build.mjs` | Finds the presets, builds the sheet, checks it and writes it |
| `scripts/parse.mjs` | Reads a `.binds` file: each bound control, its bindings, modifiers, toggle and inverted settings |
| `scripts/labels.mjs` | Sections, labels and aliases, in the order of the game's menus |
| `scripts/names.mjs` | Names for the grips' buttons, the Xbox controller, keyboard and mouse, and the grips' device ids |
| `scripts/validator.mjs` | Fetches the website's validator and checks a sheet with it |
