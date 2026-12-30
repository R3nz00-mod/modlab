<div align="center">

<img src="assets/modlab-logo-transparent.png" alt="ModLab Universal logo" width="420">

# ModLab Universal

**An in-game cheat panel for Ren'Py games, in one open `.rpy` file.**

No network, no embedded fonts, no external assets.

![Version](https://img.shields.io/badge/version-0.15.1-0f766e?style=flat-square)
![Status](https://img.shields.io/badge/status-stable-0f766e?style=flat-square)
![Ren'Py](https://img.shields.io/badge/Ren'Py-8.x-121315?style=flat-square)
![Network](https://img.shields.io/badge/network-none-121315?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-0f766e?style=flat-square)

[Download](#download) · [Install](#install) · [Features](#features) · [Gallery](#gallery) · [Safety](#safety) · [Help](SUPPORT.md) · [Changelog](CHANGELOG.md)

</div>

> [!WARNING]
> **Back up your saves before using ModLab. This is mandatory.**
> ModLab is still in development. "Stable" does not mean risk-free: bugs,
> crashes and corrupted saves can happen, and editing variables can break
> routes, conditions, indexes and saved state. Compatibility with any
> particular game is not guaranteed. Test on a disposable save, and never
> overwrite a good save after editing without checking that the game
> still works.

## Screenshots

| Hub | Variables |
| --- | --- |
| ![ModLab hub](assets/screenshots/readme-hub.png) | ![ModLab Variables](assets/screenshots/readme-variables.png) |

## What is ModLab?

ModLab is a cheat panel that lives inside the game: edit variables,
see what each choice does, pin values on screen, browse labels and
unlock or replay gallery scenes — without leaving the game, without
network access and without extra files. One open `.rpy` file is the
whole mod.

## Download

| Edition | Choose it if | Download | In the repository |
| --- | --- | --- | --- |
| **Standard** 0.15.1 | You want the panel for normal use | [Standard release](https://github.com/R3nz00-mod/modlab/releases/tag/v0.15.1) | [`zz_modlab.rpy`](zz_modlab.rpy) |
| **Support** 0.15.1 | Something goes wrong and you need help | [Support release](https://github.com/R3nz00-mod/modlab/releases/tag/v0.15.1-support) | [`support-edition/zz_modlab.rpy`](support-edition/zz_modlab.rpy) |

Both editions are stable and have the same cheat panel. The Support
Edition adds a sanitized AI support bundle (preview, copy and save),
captured ModLab errors and error codes.

> [!IMPORTANT]
> Both files are named `zz_modlab.rpy`. **Install only one edition.**

Both releases also include the standalone [diagnostic](#diagnostic-zz_diagrpy),
`zz_diag.rpy` 1.2. See [all releases](https://github.com/R3nz00-mod/modlab/releases).
0.15.1 fixes startup on Ren'Py 7 (the panel crashed during
initialization there) and adds a read-only CI quality gate that
checks both editions on Ren'Py 7.8.7, 8.5.3 and 8.6.2. 0.15.0
added Freeze exact/floor/ceiling in Lab mode, EN/PT-BR/ES
interface for part of the panel, a Config hub with switches, a
choice toast + session choice trail, an unseen-route badge, Jump
Safety in Labels and Gallery, walkthrough follow-jump precision and
a browsable Gallery tab with per-group unlock.

Official 0.15.1 files can be verified against the SHA-256 checksums in
[`SHA256SUMS-0.15.1.txt`](SHA256SUMS-0.15.1.txt). If a hash does not
match, it is not the official build.

## Install

- [ ] **Back up the game's save folder.** This step is not optional.
- [ ] Put `zz_modlab.rpy` into the game's `game/` folder.
- [ ] Open the game and tap **MODLAB**, or press **Alt+M** on PC.
- [ ] Test on a disposable save before trusting it with a real one.

The first time, do not run it together with other cheats or mods. It
makes errors impossible to attribute.

**Button hidden?** Tap the top-left corner of the screen, or press Alt+M.

### Update

Replace `zz_modlab.rpy` with the new file. Ren'Py recompiles it on the
next launch. If the old version still opens, delete `zz_modlab.rpyc` to
force recompilation.

### Remove

Delete both files from the game's `game/` folder:

```text
zz_modlab.rpy
zz_modlab.rpyc
```

Deleting only the `.rpy` leaves the compiled `.rpyc` loading. Removing
the mod does not undo changes you already made to saves or `persistent`.

## Features

The panel starts on a hub, with large **Variables** and **Gallery** cards
above the other sections. Each section opens full-panel with a Back
button, and sections that filter have a search box beside the title. It
uses the game's own font.

| Area | What you get |
| --- | --- |
| **Variables** | Automatic discovery and search, with tap editing. See [details](#variables). |
| **Walkthrough** | Shows the detectable effects of each visible choice. See [details](#walkthrough). |
| **Gallery** | Unlocks the game's own gallery, or offers a ModLab scene gallery. See [details](#gallery). |
| **Watch** | Pin variables and watch their values live in the corner of the screen. |
| **Labels** | Searchable label list with the current label tracked; jumping shows a Jump Safety report first . |
| **Persistent** | Lab mode only. Edits top-level primitive values, with internal `persistent._*` fields hidden, two-step confirmation and a versioned backup. **Affects all saves.** |
| **History** | Records every edit, with conditional undo and redo, plus a read-only session choice trail . History, pins, favorites, recents and settings persist in `modlab.json` in the save folder. |
| **Config** | Button and watch visibility, auto-backup and Backup Manager, walkthrough mode, Gallery spoiler guard, Lab/Player mode, manual save backup, JSON diagnostic export and game-script ZIP export (`.rpy`/`.rpym` plus compiled files without a source sibling, translations excluded unless enabled in Config, for personal diagnosis; scripts belong to the game's author). |

### Variables

- **Groups:** Money, Relationship, Time, Progress, Flags, Text and Other.
  Character stats detected from choice menus go under Relationship.
- **Favorites and recents:** star/clock toggles beside the step
  multiplier; tap the active toggle again to return to the full list.
  Search understands EN/PT synonyms, nested key paths and current
  values.
- **Editing:** type-validated. -10 / -1 / +1 / +10 with a x1 / x10 /
  x100 / x1000 step multiplier, boolean toggle, and exact value or text
  entry. The list scrolls by dragging with a finger.
- **Nested values:** containers expand on demand. Simple values
  reached through exact Ren'Py revertable containers
  (`RevertableDict` keys, `RevertableList` indexes) are editable,
  including a dict inside a list. An expanded revertable list can
  gain a text/number/bool item ("+ add item"); the append is
  recorded, so Undo removes it and Redo puts it back. Objects,
  plain dicts/lists and `define` roots stay read-only, and
  entitlement keys are never listed. Cycles and truncation are
  shown in place.

### Walkthrough

**Inline is the default.** Each choice shows plain metadata below
the game's own text, in this order: the **requirement** first when
the choice is conditional (evaluated against the current state,
for example "requires Katie >= 10 (you have 7)"), then
**Changes:** what the choice does, then **Next:** where it goes.
At most 2 metadata lines in landscape and 3 in portrait. Choices
use ModLab's own slightly translucent box at the left, vertically
centered, growing with the text; long menus scroll. The game's
caption, order and action are untouched.

- An unconditional literal `jump` is followed up to 2 labels deep:
  effects there are marked "in the next scene", a checked path
  with no variable effect says "no variable change before the next
  choice", and choices proven to continue at the same point say
  so (same point, never same outcome).
  `call` is never followed and a paid destination is never
  followed or described.
- Exclusive If/Else branches are shown separately and never summed;
  a literal `jump` inside a branch is followed for that branch
  only. Conditions are named, compound requirements are checked
  against current values without executing them, and anything that
  cannot be proven says "not fully analyzed" instead of guessing.
  Unknown is never hidden.
- Dict/subscript effects with a literal key are named directly; a
  dynamic key stays unknown.
- Point functions with literal arguments are shown with their source,
  never as a promised change in value. A simple leaf function whose
  body is only proven assignment/presentation is annotated by those
  proven effects instead.
- If an annotation cannot be proven visible inline, that choice
  falls back to the corner legend. Config cycles
  Inline -> Corner -> Off; a saved preference is respected.

## Gallery

ModLab first looks for the game's own gallery: Ren'Py `Gallery` objects,
replay items, nested gallery data structures (label/thumb items
grouped by character) and corroborated gallery-scene labels.

### Unlocking the game's gallery

1. You get a preview, and unlocking takes two steps.
2. A backup of the `persistent` file is required before anything is
   written.
3. ModLab **writes** the proven seen, image and persistent-boolean
   targets. It does not temporarily loosen gallery conditions.
4. It records the previous values, verifies the result and rolls back
   if it fails.

**Restore** writes back only the targets that still have the value ModLab
applied. Anything changed afterwards is kept. Paid and deluxe entries
are excluded, and unknown unlock functions are never called.

The Gallery tab lists the detected scenes with search, a seen/unseen
filter and, when the game's own structure proves groups (for example
gallery data grouped by character), a group filter and per-group
unlock. Counts keep unlocked, locked and unknown separate; unknown
is never presented as locked, and no percentage is shown while
anything is unknown. The confirmation states the scope and the
limits of undo: Restore removes only what ModLab added, scenes
watched for real after unlocking are also marked unseen by Restore,
and achievements or cloud-synced state may not revert. The
pre-unlock `persistent` backup is taken once and is not overwritten
by later unlock clicks.

### ModLab fallback gallery (experimental)

Used when no safe native gallery is found. It is a searchable, paginated
gallery of scenes and images, with confirmed replay, including POV and
continue choices that jump to or call sibling scene labels.

- A scene may be unavailable, stop at its boundary, or fail safely back
  to the Gallery instead of playing to the end.
- If a display name is missing, ModLab may offer a substitute name used
  only inside that replay. It is not saved to the game, but the text and
  branching can differ from the real route.
- Replay can write `persistent` data, as the game's own replay would.
  **Back up saves and `persistent` first.**
- Spoiler guard is on by default: unseen scenes stay hidden until you
  reveal them.

### Editing behavior

Editing is **tap-only**: each tap on -10 / -1 / +1 / +10 applies once,
multiplied by the selected step (x1 / x10 / x100 / x1000). There is no
hold-to-repeat, so a value never runs away under your finger. Dragging
scrolls the list; it does not edit. Every edit is recorded in History
and can be undone.

## Safety

- Before the first edit of a session, the automatic backup makes a
  **file copy** of the newest save. If the copy fails, the edit is
  cancelled. Auto-backup is a setting in Config, and it does not replace
  your own backup of the whole save folder.
- ModLab uses its own overlay screen. Only while an annotated inline
  menu is open does it show its own choice box; the next menu uses
  the game's screen again.
- Persistent edits require a verified persistent-file backup, and
  undo/redo refuse to overwrite a value the game changed afterwards.
- Unknown structures degrade gracefully instead of breaking the game.

## Compatibility

- Made for **Ren'Py 8.x**. Tested in Ren'Py games, including on Android
  through JoiPlay. It can still fail in a specific game.
- **Ren'Py 7:** starts, lints, compiles and passes the built-in
  self-test on 7.8.7 in CI; not yet proven in a real Ren'Py 7 game.

## Diagnostic (`zz_diag.rpy`)

A standalone fallback for games where the panel does not open. For most
other cases, the diagnostic export in the panel's Config is enough.

Put `zz_diag.rpy` into `game/` and open the game. It writes
`diag_modlab.json` to the game and save folders with the game name and
version, Ren'Py version, labels, variables, nested samples, `persistent`
variables and every choice menu (file, line, condition and effects). The
**DIAG** button, or **Alt+D**, regenerates it. It never changes variables
or saves; the only files it writes are those JSON copies. To remove it,
delete `zz_diag.rpy` and `zz_diag.rpyc`.

> [!WARNING]
> **The `zz_diag.rpy` JSON is not sanitized.** It contains variable and
> `persistent` **values** and local game and save **paths**. Review it
> and remove anything personal before sharing. The Support Edition bundle
> is different: it is sanitized by design.

## Troubleshooting

- **Panel does not open:** make sure only one `zz_modlab.rpy` exists in
  `game/`, delete `zz_modlab.rpyc` and the game's `cache` folder, then
  reopen the game completely. On Android, confirm the file is in the
  game's own `game/` folder, not a subfolder.
- **Old version still opens after updating:** delete `zz_modlab.rpyc`
  to force recompilation.
- **Button not visible:** tap the top-left corner, or press **Alt+M**.
  Button visibility is a Config setting.
- **A variable is missing:** check the group filter and search, and try
  Lab mode — Player mode shows only known editable stats.
- **Something broke after an edit:** undo it in History, or restore the
  automatic save backup. If the game will not load, remove ModLab and
  restore your own save-folder backup.
- **Still stuck:** use the Support Edition bundle or `zz_diag.rpy`, and
  see [`SUPPORT.md`](SUPPORT.md).

## Limits

- Compatibility with any particular game is not guaranteed; unknown
  structures degrade gracefully instead of being guessed.
- Walkthrough effects that cannot be proven stay unknown; ModLab
  never invents a delta or a destination.
- Gallery fallback replay is experimental and can stop safely.
- Paid, deluxe, patron and DLC content is never unlocked.
- Ren'Py 7 startup is CI-verified on 7.8.7; a real Ren'Py 7 game
  is not yet proven.

## Help

See [`SUPPORT.md`](SUPPORT.md) for help and the FAQ.

## Old versions

The files in [`versions/`](versions/) are **unstable testing-phase
builds**, kept for reference only. They can break saves and games in ways
the stable release already fixed. Use them only if you know exactly why
you need one, and back up your saves first.

## License and credits

ModLab Universal is open source under the
[MIT License](LICENSE). You may use, copy, modify and redistribute
it under that license, provided that the copyright notice and
permission notice are included in all copies or substantial
portions of the software. Please credit the original
**ModLab Universal** project by **R3nz00-mod**
(see [`NOTICE`](NOTICE)):
https://github.com/R3nz00-mod/modlab

Built for the [Ren'Py Visual Novel Engine](https://www.renpy.org/) by Tom
Rothamel and contributors. Ren'Py is mostly MIT-licensed, with portions
and dependencies under the GNU Lesser General Public License and other
licenses; see the
[full Ren'Py license](https://www.renpy.org/doc/html/license.html).
ModLab Universal does not include or distribute Ren'Py. It is an
independent project and is not affiliated with or endorsed by Ren'Py, Tom
Rothamel or its contributors.

AI assistants and contributors: see [`AGENTS.md`](AGENTS.md) for the
attribution rules and project conventions. To cite this project, use
[`CITATION.cff`](CITATION.cff).
