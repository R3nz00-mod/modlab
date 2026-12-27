# Changelog

All notable changes to ModLab Universal. Back up your saves, and
never overwrite a good save while testing.

## 0.9.1 logo update
- Official ModLab logo embedded in the panel header of both the
  Standard and Support editions. Still one `.rpy` file: optimized
  transparent PNG in base64, decoded once, text fallback if decoding
  fails, no network and no external asset.

## 0.9.1 Support Edition — stable, same version
- Separate stable edition in `support-edition/`, same cheat panel and
  version number as the Standard Edition, focused on when something
  goes wrong.
- Config gains an AI support bundle with preview, copy and save:
  sanitized versions/settings, recent ModLab action names, captured
  ModLab errors with short error codes, walkthrough silence reason
  and an embedded prompt for the helping AI.
- Bundle excludes saves, variable values, dialogue, usernames and
  personal paths by design; nothing is sent automatically.
- Added `SUPPORT.md` FAQ/support flow and `llms.txt` helper rules.

## 0.9.1 — 2026-12-26 (stable)
- Animations removed entirely: no ATL transforms, no animation
  timer, no Animations toggle. Panel, tabs and values change
  instantly. The black/mint canvas theme, procedural texture and
  vector icons stay.
- Settings from older versions load safely: unknown or legacy keys
  in `modlab.json` are ignored instead of crashing or being stored
  again. Watch is unchanged.

## 0.9.0 — 2026-12-26
- Black/mint theme drawn by code: rounded surfaces with shadow,
  subtle dark procedural texture (cached per size) and vector icons
  next to labels, all in the single file with the game's own font.
  If canvas drawing fails, it falls back to plain surfaces.
- Values stay normal size, same as their labels.

## 0.8.0 — 2026-12-26
- Walkthrough legend now lists every visible choice, numbered in
  game order. `[no change]` only when the whole choice block is
  recognized and harmless; jump/call/unknown function or code shows
  `[unknown]` or `? name()`, never `[no change]`. Readable
  conditionals show `maybe ...`, unresolved ones
  `[conditional unknown]`, and known effects plus unknown remainder
  `may be more`.
- Legend/panel design refinement; diagnostic gained a per-choice
  status.

## 0.7.1 — 2026-12-26
- Hidden-button recovery: with the MODLAB button hidden and the
  panel closed, tapping the top-left corner (where the button was)
  reopens the panel, so hiding the button can never lock the player
  out on devices without Alt+M. Config explains it next to the
  toggle.

## 0.7.0 — 2026-12-26
- Walkthrough position setting: Corner (default) or Inline
  (experimental). Inline plates sit next to each choice, matched by
  action/AST index, never intercept touch, and any mismatch falls
  back to the corner legend.
- Gain/loss/mixed/neutral annotation colors in both modes; the
  +/- sign stays readable without color.

## 0.6.1-0.6.3 — 2026-12-26
- Design iterations after real-device feedback: oversized values
  removed (values match label size), neutral charcoal/mint theme,
  quieter tabs/chips/rows, framed search, fixed status footer.

## 0.6.0 — 2026-12-26
- Walkthrough point functions: safe static patterns such as
  `add_*_points` and `modify_*_stat` with literal arguments are now
  annotated readably, with the character, stat and literal value
  shown next to the source function. The number shown is the literal argument and
  the source function is named, so no final delta is promised. A
  choice whose only effect is an unrecognized function now shows
  `? name()` instead of silence, and the diagnostic distinguishes
  `function_unknown` from `no_effect`. Nothing is executed.
- Design pass: panel uses 96% of the screen, larger type and touch
  targets, selected tab/chip backgrounds, framed search field, fixed
  status footer, integrated walkthrough legend. No assets or fonts.
  (Refined further in 0.6.1-0.9.1 below.)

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
