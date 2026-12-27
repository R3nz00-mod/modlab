# Changelog

All notable changes to ModLab Universal. Testing phase: expect bugs,
back up your saves, and never overwrite a good save while testing.

## 0.5.1 — 2026-12-26
- Diagnostic export now includes `walkthrough_debug`: toggle and panel
  state, showing screens, whether the `choice` screen was found, the
  current script node (type/file/line), AST items with effects, showing
  items with caption/action type and index, computed lines, and the
  exact silence reason as a code plus English text. Collected
  read-only, without executing game code; walkthrough behavior is
  unchanged.
- Fixed the diagnostic screen list crashing with
  `'<' not supported between instances of 'str' and 'NoneType'`:
  registry keys are `(name, variant)` tuples and the variant may be
  `None`, so names are stringified before sorting.

## 0.5.0 — 2026-12-26
- Walkthrough overlay: read-only annotations of detectable choice
  effects, matched by AST item index so hidden choices cannot shift
  them. No menu wrapper and no choice-text changes; conditional
  effects are marked `maybe`, jump/call/function effects are not
  guessed. Toggle in Config (on by default).
- Android keyboard: search and edit inputs are destroyed/recreated by
  explicit Done/Search and Hide/Show keyboard buttons, so the keyboard
  can be reopened after being hidden.

## 0.4.0 — 2026-12-26
- Nested editing: expandable tree in the Variables tab. Only simple leaf
  values reached by string keys through exact `RevertableDict` containers
  (with a save-tracked root) are editable; objects, lists and plain dicts
  expand read-only. Target is re-resolved and revalidated before writing;
  divergence aborts without writing. Cycles, depth limit and truncation
  are shown on the node. No keys are created or deleted.
- Persistent tab (Lab mode only): top-level primitive values only,
  `persistent._*` internals hidden and blocked, two-step confirmation,
  versioned backup with SHA-256 check, permanent warning that it affects
  all saves. No broad or nested persistent editing.
- Fixed a rendering crash with `{` in container display text.

## 0.3.0 — 2026-12-26
- 100% English: UI, tabs, groups, messages, comments and README.
  Portuguese search synonyms removed.
- Automatic game profile: one cached AST scan counts `+=`/`-=` in choice
  menus; character-named int stats with many assignments are grouped under
  Relationship and found by searching `love`/`relationship`/`character`.
  Any failure degrades to no profile; the game is never touched.
- `renpy.retain_after_load()` after every write, so an edit made during a
  line or menu survives saving without advancing and loading.
- Performance: metadata cache (values always fresh), safe display without
  full `repr()`, label cache.
- Hardening: malformed saved UI state is sanitized before rendering,
  history/settings validated on load, undo validates type and is blocked
  across save/session contexts, real backup failure blocks the edit,
  hooks reinstall if the game overwrites overlay/callback, atomic
  `modlab.json` with builtin types, inf/nan rejected.

## 0.2.3 — 2026-12-26
- Root-cause fix found in a real game: every screen action now goes
  through a dispatcher that always returns `None`. Returning a value let
  an open choice menu below read it as the chosen option index.
- First version proven in a real Ren'Py game: editing, label
  tracking, no errors.

## 0.2.2 — 2026-12-26
- Backup by copying the newest `.save` file instead of calling the
  engine save during interaction/menu.
- Edit errors become a panel message instead of crashing.

## 0.2.1 — 2026-12-26
- Removed all `[expression]` interpolation from screen text (crashed on some
  Ren'Py builds with `KeyError`); screen text is built by
  concatenation with escaping.

## 0.2.0 — 2026-12-26
- Core panel: Variables / Watch / Labels / History / Config tabs,
  search, groups, `-10/-1/+1/+10` editing, boolean toggle, exact value
  and text editing with type validation.
- Automatic backup before first edit, history with undo, persistent
  history/watch/settings in `modlab.json`, watch panel in screen corner,
  label jump with confirmation and backup, Player/Lab modes,
  diagnostic JSON export.
- Responsive landscape/portrait layout, no network, no embedded fonts,
  own overlay screen, 100 rendered rows cap.

## 0.1.0 — 2026-12-26
- Stage 0 prototype: variable discovery/editing/undo/backup, label
  listing, panel with MODLAB button and Alt+M, verified on a synthetic
  project (lint clean, 13/13 runtime checks, zero network).

## zz_diag.rpy (diagnostic companion)
- 1.2 — English.
- 1.1 — Diagnostic button action returns `None` (same root cause as
  ModLab 0.2.3).
- 1.0 — Read-only universal diagnostic: generates `diag_modlab.json`
  with game/Ren'Py versions, labels, screens, store and persistent
  variables, and choice menus with file/line/condition/effects.
