# ModLab Universal

A universal cheat for Ren'Py games, in English, in a single open and
lightweight `.rpy` file. Original clean-room code, no network, no
embedded fonts or assets. The goal is to work in any Ren'Py game, or
as many as possible: when it does not recognize a game's structure, it
degrades gracefully instead of breaking the game.

> **Back up your saves first.** Editing variables can break a game's
> logic (routes, conditions, indexes, state) even when the panel
> itself works. Test on a disposable save, and do not save over a good
> save after editing without checking the game still works.
> Compatibility with any specific game is not guaranteed.

## Current version

- `zz_modlab.rpy` — **0.9.1** (stable; tested in Ren'Py games)
- `zz_diag.rpy` — **1.2** (universal diagnostic, read-only)

## What it does

In-game panel, with a **MODLAB** button on screen and the **Alt+M**
shortcut. Black/mint theme drawn by code (rounded surfaces, subtle
procedural texture, vector icons), game font, instant panel with no
animations:

- **Variables**: automatic discovery, search, automatic groups
  (Money, Relationship, Time, Progress, Flags, Text, Other) and
  type-validated editing (-10/-1/+1/+10, boolean toggle, exact value
  and text). Character stats are detected automatically from choice
  menus and grouped under Relationship.
- **Nested variables**: containers expand lazily. Only simple leaves
  reached by string keys through exact Ren'Py `RevertableDict`s are
  editable (rollback-safe); lists, objects, plain dicts and define
  roots expand read-only. Cycles and truncation are shown in place.
- **Walkthrough**: read-only overlay listing every visible choice
  with its detectable effects (e.g. `[points +3]`, `[no change]`,
  `[unknown]`, `maybe ...`). Point functions with literal arguments
  are shown with their source, never as a promised delta. It never
  touches the game's menu. Corner legend by default; inline mode is
  experimental and falls back to the corner. Toggle in Config.
- **Watch**: pinned variables show in the corner of the screen.
- **Labels**: searchable label list, current label tracked, jump with
  confirmation and a backup first.
- **Persistent** (Lab mode only): top-level primitive values,
  internal `persistent._*` fields hidden, two-step confirmation,
  versioned backup with SHA-256 check. Affects all saves.
- **History**: every edit recorded, with undo. History, pins and
  settings persist in `modlab.json` in the save folder. Undo is
  blocked across save/session contexts and on type mismatch.
- **Config**: show button (hidden? tap the top-left corner or press
  Alt+M to reopen), show watch, auto-backup, walkthrough, Lab/Player
  mode, manual save backup and JSON diagnostic export.
- Automatic backup by **file copy** of the newest save before the
  first edit of a session. If the copy fails, the edit is cancelled.

No network, no embedded fonts, no overwriting game screens: it uses
its own overlay in `config.overlay_screens` and reinstalls its hooks
if a game overwrites them. If the canvas drawing ever fails, it
falls back to plain surfaces instead of crashing.

## Install

1. Back up the game's save folder.
2. Drop `zz_modlab.rpy` into the game's `game/` folder.
3. Open the game and tap **MODLAB** (or Alt+M on PC).
4. To update, replace `zz_modlab.rpy`. To uninstall, delete
   `zz_modlab.rpy` and the generated `zz_modlab.rpyc`.

Test in isolation the first time: do not run it together with other
cheats/mods, so you know where any error comes from.

## Universal diagnostic (`zz_diag.rpy`)

Drop it into any Ren'Py game's `game/` folder and open the game. It
writes `diag_modlab.json` to the game and save folders: game
name/version, Ren'Py version, labels, variables, nested samples,
`persistent` variables and every choice menu with file, line,
condition and effects. The **DIAG** button (or Alt+D) regenerates it.
Read-only, no network. Remove by deleting `zz_diag.rpy` and
`zz_diag.rpyc`. The panel's own diagnostic export covers most cases;
this standalone file is a fallback for games where the panel itself
does not open.

## Old versions

Unstable testing-phase builds are archived in `versions/` for
reference and download, clearly marked as unstable. The stable
release is the `zz_modlab.rpy` in this root folder.

## Status

- 0.9.1 is the stable release, tested in Ren'Py games.
- Ren'Py 7 compatibility is designed for but not yet proven.
- See `CHANGELOG.md` for the full history.
