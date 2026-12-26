# ModLab Universal

A universal cheat for Ren'Py games, in English, in a single open and
lightweight `.rpy` file. Original clean-room code, no network, no embedded
fonts. The goal is to work in any Ren'Py game, or as many as possible:
when it does not recognize a game's structure, it degrades gracefully
instead of breaking the game.

> ## ⚠️ TESTING PHASE — USE AT YOUR OWN RISK
>
> This project is in a **testing phase** and is **not a stable release**.
> There may be bugs, errors, crashes and unexpected behavior depending on
> the game, the Ren'Py version and the environment (PC, JoiPlay,
> DroidDeck, etc.).
>
> **It can corrupt saves.** Before using it in any game:
>
> 1. Manually back up the game's save folder.
> 2. Test first on a disposable save, never on your main save.
> 3. Do not save over your good save after editing variables without
>    checking that the game still works.
>
> Editing variables can break a game's logic (routes, conditions,
> indexes, state) even when the panel itself works. Jumping to labels can
> leave the game in an inconsistent state. Compatibility with any specific
> game is not guaranteed.

## Current version

- `zz_modlab.rpy` — **0.4.0** (nested editing minimal-safe + Persistent
  tab Lab-only; 0.3 core proven in a real game: Where the Heart Is
  Season 2 via JoiPlay, Ren'Py 8.5.0; 0.4 not yet tested in a real game)
- `zz_diag.rpy` — **1.2** (universal diagnostic, read-only)

## What it does

In-game panel, with a **MODLAB** button on screen and the **Alt+M**
shortcut:

- **Variables**: automatic discovery of the game's variables, search,
  automatic groups (Money, Relationship, Time, Progress, Flags, Text,
  Other) and type-validated editing (-10/-1/+1/+10, boolean toggle, exact
  value and text). Character stats are detected automatically from choice
  menus: an integer named like a character (e.g. `Katie`) that choices
  change often is grouped under Relationship and found by searching
  `love`, `relationship` or `character`.
- **Watch**: pinned variables show in the corner of the screen in game.
- **Labels**: searchable label list, current label tracked, jump with
  confirmation and a backup first.
- **Nested variables**: containers expand lazily in Variables. In this
  version only leaves reached purely by string keys through exact
  Ren'Py `RevertableDict`s are editable (rollback-safe); lists, objects,
  plain dicts and define roots are expandable read-only. Cycles and
  truncation are shown in place.
- **Persistent** (Lab mode only): top-level primitive persistent
  variables, internal `persistent._*` fields hidden, two-step
  confirmation, versioned file backup with SHA-256 check before
  writing. Persistent data affects all saves and never rolls back.
- **History**: every edit recorded, with undo; history, pins and settings
  persist between sessions in `modlab.json` in the save folder. Undo is
  blocked for edits from another save/session and for type mismatches.
- **Config**: show button, show watch, auto-backup, Lab/Player mode,
  manual save backup and JSON diagnostic export.
- Automatic backup by **file copy** of the newest save before the first
  edit of a session (never an engine save in the middle of an
  interaction). If the copy fails, the edit is cancelled.

No network, no embedded fonts, no overwriting game screens: it uses its
own overlay registered in `config.overlay_screens`, and reinstalls its
hooks if a game overwrites them.

## Install

1. Back up the game's save folder.
2. Drop `zz_modlab.rpy` into the game's `game/` folder, next to the game
   files (e.g. next to `archive.rpa`).
3. Open the game and tap the **MODLAB** button (or Alt+M on PC).
4. To uninstall: delete `zz_modlab.rpy` and the generated
   `zz_modlab.rpyc`.

Test in isolation: do not run it together with other cheats/mods the
first time, so you know where any error comes from.

## Universal diagnostic (`zz_diag.rpy`)

Drop it into any Ren'Py game's `game/` folder and open the game. It
writes `diag_modlab.json` to the game folder and the save folder, with
game name/version, Ren'Py version, labels, variables with type and value,
nested dictionary samples, `persistent` variables and every choice menu
with file, line, condition and effects. The **DIAG** button (or Alt+D)
regenerates it, useful after loading a save. Read-only, no network. To
remove, delete `zz_diag.rpy` and `zz_diag.rpyc`.

## Development status

- Stages 0 (API prototype), 1 (core) and 3 (automatic profile) done and
  proven in a synthetic project: clean lint on Ren'Py SDK 8.6.2,
  self-test 50/50, label jump in a separate process, screenshots of all
  five tabs in landscape and portrait.
- Core proven in a real game (Where the Heart Is Season 2, JoiPlay);
  0.3.0 itself still needs a real-game test round.
- Not done yet: automatic walkthrough annotations on choices, nested
  dictionary editing, `persistent` editing, new visual design, and proven
  Ren'Py 7 compatibility.
