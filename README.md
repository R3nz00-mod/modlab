<div align="center">

<img src="assets/modlab-logo-transparent.png" alt="ModLab Universal logo" width="620">

# ModLab Universal

**A universal in-game cheat panel for Ren'Py games.**

One open `.rpy` file. No network, no embedded fonts, no external assets.

![Version](https://img.shields.io/badge/version-0.11.0-0f766e?style=flat-square)
![Status](https://img.shields.io/badge/status-stable-0f766e?style=flat-square)
![Ren'Py](https://img.shields.io/badge/Ren'Py-8.x-121315?style=flat-square)
![Network](https://img.shields.io/badge/network-none-121315?style=flat-square)
![License](https://img.shields.io/badge/license-Apache--2.0-0f766e?style=flat-square)

</div>

> [!WARNING]
> **A stable version exists, but ModLab is still in development.**
> Bugs, errors, crashes and corrupted saves can happen. Stable does
> not mean risk-free: editing variables can break routes, conditions,
> indexes and saved state, and compatibility with any particular game
> is not guaranteed. **Backing up your saves first is mandatory.**
> Test on a disposable save, and never overwrite a good save after
> editing without checking that the game still works.

## Current release

| Edition | File | Version | Purpose |
| --- | --- | --- | --- |
| **Standard Edition** | `zz_modlab.rpy` | **0.11.0 stable** | Normal use |
| **Support Edition** | [`support-edition/zz_modlab.rpy`](support-edition/zz_modlab.rpy) | **0.11.0 stable** | Same panel, focused on when something goes wrong: sanitized AI support bundle with preview/copy/save, captured ModLab errors and error codes |
| Diagnostic | `zz_diag.rpy` | 1.2 | Standalone diagnostic (JSON not sanitized) |

Both editions are stable, share the same version number and cheat
panel, and differ only in the Support Edition's extra support tools.
Install only one at a time. Download the current builds from the
[0.11.0 Standard release](https://github.com/R3nz00-mod/modlab/releases/tag/v0.11.0)
or the [0.11.0 Support release](https://github.com/R3nz00-mod/modlab/releases/tag/v0.11.0-support)
(both include `zz_diag.rpy`), or browse [all releases](https://github.com/R3nz00-mod/modlab/releases).
See [`SUPPORT.md`](SUPPORT.md) for help and the FAQ. Older
builds live in [`versions/`](versions/) and are unstable testing-phase
versions, kept for reference and download only.

## What it does

Tap the **MODLAB** button on screen, or press **Alt+M** on PC. The panel
uses the ModLab logo palette (purple, blue and cyan on near-black)
with rounded embedded-PNG surfaces and clean stroke icons, the game's
own font, and opens instantly. Variables and Gallery are the large
cards at the top of the hub; the other sections sit below them. It starts on a hub: each section opens as its own full-panel
screen with a Back button, and sections that filter put search beside
the section title.

| Area | What you get |
| --- | --- |
| **Variables** | Automatic discovery and search, grouped into Money, Relationship, Time, Progress, Flags, Text and Other. Type-validated tap editing: -10 / -1 / +1 / +10 with a x1 / x10 / x100 / x1000 step multiplier, boolean toggle, exact value and text. The list drag-scrolls with a finger. Character stats are detected from choice menus and grouped under Relationship. |
| **Nested variables** | Containers expand lazily. Only simple leaves reached by string keys through exact Ren'Py `RevertableDict`s are editable, using the same tap buttons and step multiplier as top-level variables; lists, objects, plain dicts and define roots expand read-only. Cycles and truncation are shown in place. |
| **Walkthrough** | A read-only legend listing every visible choice with its detectable effects, such as `[points +3]`, `[no change]`, `[unknown]` or `maybe ...`. Point functions with literal arguments are shown with their source, never as a promised delta. The game's menu is never touched. Corner legend by default; inline mode is experimental and falls back to the corner. |
| **Watch** | Pin variables and watch their values live in the corner of the screen. |
| **Labels** | Searchable label list with the current label tracked. |
| **Gallery** | Native gallery first: detects Ren'Py `Gallery` objects, replay items and corroborated gallery-scene labels, then offers a previewed, two-step unlock. It does not temporarily loosen gallery conditions: it writes the proven seen/image/persistent-boolean targets, after a mandatory persistent-file backup, records a snapshot of the previous values, verifies the result and rolls back on failure. Restore writes back only targets still at the value ModLab applied; targets that diverged afterwards are kept. Paid/deluxe entries are excluded and unknown unlock functions are never called. If no safe native gallery is found, ModLab shows its own searchable, paginated scene/image gallery with spoiler guard (on by default) and confirmed replay, including POV/continue choices that jump or call sibling scene labels. |
| **Persistent** | Lab mode only. Top-level primitive values, internal `persistent._*` fields hidden, two-step confirmation and a versioned backup. Affects all saves. |
| **History** | Every edit recorded, with undo. History, pins and settings persist in `modlab.json` in the save folder. |
| **Config** | Button and watch visibility, auto-backup, walkthrough on/off and position (corner/inline), Gallery spoiler guard, Lab/Player mode, manual save backup and JSON diagnostic export. |

Gallery replay limits, stated plainly:

- The ModLab fallback gallery is experimental. A scene can be
  unavailable, stop at its boundary, or fail safely back to the
  Gallery instead of playing to the end.
- If a display name is missing, ModLab may offer a substitute name
  used only inside that replay. It is not saved to the game, but the
  scene text and branching can differ from the real route.
- Replay can write `persistent` data the same way the game's own
  replay would. Back up saves **and** persistent data first.
- Spoiler guard is on by default; unseen scenes stay masked until
  revealed.

Safety built in:

- Automatic backup by **file copy** of the newest save before the first
  edit of a session. If the copy fails, the edit is cancelled.
- Its own overlay screen. Game screens are never overwritten.
- Unknown structures degrade gracefully instead of breaking the game.
- Button hidden? Tap the top-left corner of the screen, or press Alt+M.

## Screenshots

| Hub | Variables | Gallery |
| --- | --- | --- |
| ![ModLab hub](assets/screenshots/hub.png) | ![ModLab Variables](assets/screenshots/variables.png) | ![ModLab Gallery](assets/screenshots/gallery.png) |

## Install

Download `zz_modlab.rpy` from the
[latest release](https://github.com/R3nz00-mod/modlab/releases/latest)
(Standard), or from the
[Support release](https://github.com/R3nz00-mod/modlab/releases/tag/v0.11.0-support)
if you want the support tools. Install only one edition.

- [ ] **Back up the game's save folder.** This step is not optional.
- [ ] Drop `zz_modlab.rpy` into the game's `game/` folder.
- [ ] Open the game and tap **MODLAB**, or press **Alt+M**.
- [ ] Test on a disposable save before trusting it with a real one.

Test in isolation the first time. Running it together with other
cheats or mods makes any error impossible to attribute.

### Update

Replace `zz_modlab.rpy` with the new version. Ren'Py recompiles it on
the next launch. If an old version still opens, delete `zz_modlab.rpyc`
to force recompilation.

### Remove

Delete both files from the game's `game/` folder:

```text
zz_modlab.rpy
zz_modlab.rpyc
```

Deleting only the `.rpy` leaves the compiled `.rpyc` loading.

## Diagnostic (`zz_diag.rpy`)

A standalone fallback for games where the panel itself does
not open. Drop it into the game's `game/` folder and open the game. It
writes `diag_modlab.json` to the game and save folders with the game
name and version, Ren'Py version, labels, variables, nested samples,
`persistent` variables and every choice menu with file, line, condition
and effects. The **DIAG** button, or **Alt+D**, regenerates it.

It never changes variables or saves; the only files it writes are
the diagnostic JSON copies.

> [!WARNING]
> **The diagnostic JSON is not sanitized.** It contains variable and
> `persistent` **values** plus local game/save **paths**. Review it
> before sharing and redact anything personal. This is different
> from the Support Edition bundle, which is sanitized by design.

Remove it by deleting `zz_diag.rpy` and `zz_diag.rpyc`. For most cases,
the panel's own diagnostic export in Config is enough.

## Old versions

| Location | Status |
| --- | --- |
| `zz_modlab.rpy` in this root folder | **0.11.0 stable Standard Edition** |
| [`support-edition/`](support-edition/) | **0.11.0 stable Support Edition** |
| [`versions/`](versions/) | Unstable testing-phase builds, reference only |

Old versions can break saves and games in ways the stable release
already fixed. Download them only if you know exactly why you need one,
and back up your saves first.

## Status

- **0.11.0 is the stable release**: the definitive logo-palette design
  (rounded surfaces, new icons, mode badge in the header) plus inline
  walkthrough plates anchored to the choice itself. Tested in Ren'Py
  games, including on Android through JoiPlay. It can still go wrong
  in a specific game, which is why the backup warning above applies
  to it too.
- Ren'Py 7 compatibility is designed for, but not yet proven.
- Full history in [`CHANGELOG.md`](CHANGELOG.md).


## License

ModLab Universal is open source under the
[Apache License, Version 2.0](LICENSE). You may use, modify and
redistribute it under that license, provided that you retain the
copyright and attribution notices, mark your changes, include the
license, and credit the original **ModLab Universal** project by
**R3nz00-mod** (see [`NOTICE`](NOTICE)):
https://github.com/R3nz00-mod/modlab

Built for the [Ren'Py Visual Novel Engine](https://www.renpy.org/)
by Tom Rothamel and contributors. Ren'Py is mostly MIT-licensed,
with portions and dependencies under the GNU Lesser General Public
License and other licenses; see the
[full Ren'Py license](https://www.renpy.org/doc/html/license.html).
ModLab Universal does not include or distribute Ren'Py. It is an
independent project and is not affiliated with or endorsed by
Ren'Py, Tom Rothamel or its contributors.

AI assistants and contributors: see [`AGENTS.md`](AGENTS.md) for the
attribution rules and project conventions. To cite this project, use
[`CITATION.cff`](CITATION.cff). Official 0.11.0 release files are
identified by the SHA-256 checksums in
[`SHA256SUMS-0.11.0.txt`](SHA256SUMS-0.11.0.txt); if a downloaded
file's hash does not match, it is not the official build.
