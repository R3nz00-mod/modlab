# Changelog

All notable changes to ModLab Universal. Back up your saves, and
never overwrite a good save while testing.

## 0.10.9 — 2026-12-27 — Stable release: Gallery replay POV/continue choices

- Repository and author references updated to the new GitHub
  username: R3nz00-mod (https://github.com/R3nz00-mod/modlab).
- Gallery replay no longer ends the scene when a POV/continue choice
  jumps or calls a sibling scene label. The replay preflight now scans
  literal jump/call targets from menu choices, POV screens
  (`call screen` / `show screen` with `Jump("...")` / `Call("...")`
  actions), literal `jump expression "..."` / `call expression "..."`,
  and literal `renpy.jump("...")` / `renpy.call("...")` in Python,
  including local POV sublabels. Branching scenes may now scan up to
  128 labels.
- Promoted to stable after on-device testing confirmed POV/continue
  replay choices work. This is the current stable release; stable
  does not mean risk-free, so back up saves first.
- Safety is unchanged: only statically scanned literal targets are
  allowed during replay, with their referenced names preflighted into
  scope. Dynamic expression jumps and unscanned labels still stop at
  the replay boundary instead of leaking into normal story flow, and
  End replay stays visible. A continue choice that jumps into story
  code is indistinguishable from a scene branch, so it is followed
  only when that target was statically scanned and preflighted.

## 0.10.8 — 2026-12-27 — Stable release: Gallery, hub screens, tap-only Variables

- Licensing: Apache License, Version 2.0, with NOTICE attribution to
  the original ModLab Universal project by R3nz00-mod. Modifying and
  redistributing are allowed under the license with credit retained,
  changes marked and the license included. Attribution references
  were added to both editions and the diagnostic; Config shows a
  discreet about line. Ren'Py credit follows the official license:
  mostly MIT, with LGPL portions/dependencies, full license linked;
  ModLab does not include or distribute Ren'Py and is not affiliated
  with or endorsed by Ren'Py, Tom Rothamel or its contributors.
  Safe attribution layers only: origin (project, author, repository,
  license, version) is included in the exported diagnostic, the
  standalone diagnostic JSON and the Support Edition bundle, and file
  headers ask AI assistants to keep attribution/NOTICE credit and
  mark changes. Nothing breaks if a derivative removes them; they are
  descriptive references, not a lock. Added `AGENTS.md` with the
  attribution and project rules for AI assistants and contributors,
  `CITATION.cff` for citing the original project, SHA-256 checksums
  for the official 0.10.8 release files (`SHA256SUMS-0.10.8.txt`,
  also in the release notes with an origin note), and a discreet
  About block at the end of Config in both editions (author,
  repository, license, Ren'Py credit). Still descriptive only:
  removing any of it does not break the mod.

- Visual patch: Persistent rows now use the same dark card surface as
  Variables, with mint only as the left accent strip. The full mint
  row fill is gone.

- Variables is back to plain tap buttons, the version that worked
  cleanly on device: -10 / -1 / +1 / +10 apply exactly once per tap,
  with the x1 / x10 / x100 / x1000 step multiplier kept so big jumps
  stay one tap away. Hold-to-repeat, its raw-event displayable, event
  readout and timers are removed, so finger drag-scroll works exactly
  as before. Nested rows use the same tap buttons and multiplier.
- Gallery is unchanged from 0.10.7.
- This consolidated the 0.10 line:
  Gallery unlocker with native-gallery priority and ModLab fallback
  gallery/replay, hub navigation with dedicated section screens, and
  search beside the section title. Stable does not mean risk-free:
  back up saves first.

## 0.10.7 — 2026-12-27 — Gallery list space + Variables drag scroll

- Gallery is list-first again: status, count and page share one compact
  line, plan/last-replay details moved behind the "?" button, controls
  and Previous/Next are compact, and the scene/image list gets the
  remaining panel height in landscape and portrait. The replay-end
  banner is one compact strip and no longer crushes the list; the
  mode/label footer stays visible.
- Variables drag-scrolls with a finger again, like Gallery/Labels.
  Hold +/- buttons no longer consume DOWN/motion/up or restart the
  screen on press: a press stays pending, a tap applies once on
  release, a stationary hold applies after 0.30s then repeats with
  gradual acceleration, and moving more than 8px (or the Variables
  scroll adjustment moving more than 8) cancels the pending tap/hold
  so the viewport drag wins.

## 0.10.6 — 2026-12-27 — Nested Character templates + replay end banner

- Replay preflight now scans Character name/prefix/suffix templates
  transitively: an outer Character named `[inner_char]` whose own name
  is `[Anickname]` carries the current real `Anickname` value into the
  replay scope instead of crashing with NameError. Covers dynamic
  Character names, cycle-safe, capped at 200 scanned Characters
  (overflow blocks the replay instead of scoping partially).
- Returning from a replay is no longer silent: Gallery reopens with a
  clear banner (finished / ended by you / stopped at scene boundary /
  stopped safely on error) saying you are back where you were in the
  game, with Watch again and OK buttons.

## 0.10.5 — 2026-12-27 — Hold stuck fix (real-device duplicate events)

- Fixed a real JoiPlay runaway (`down,down,down,up_outside`): one
  tap could keep repeating and needed several outside taps to stop.
  Now there is one global hold, a DOWN never restarts or replaces an
  active press (duplicate mouse+finger downs are ignored), and the
  first UP/cancel on any button or anywhere stops before any
  position test. A 0.35s brake after release eats trailing synthetic
  downs, sliding more than ~30px cancels, navigating/closing/loading
  or a stale tick over 1s stops, and a hard 4s cap bounds a lost UP.
- The visible event readout now shows relative timing; diagnostics
  record hold id, time, button, local x/y, button w/h, source and
  pressed state.

## 0.10.4 — 2026-12-27 — Hold events and gallery replay recovery

- +/- buttons are now raw-event displayables (mouse/finger down/up/leave), so hold-to-repeat works with touch instead of depending on hover/screen key events. Tap applies once; holding repeats with gradual acceleration; release/leave/close stops. One history entry per hold. A step selector (x1/x10/x100/x1000) and a visible hold-event readout are included as fallback/diagnostic.
- Gallery replay no longer ends on Ren'Py's internal `_start_replay` label or before the scene's first line (bounded pre-dialogue transitions). Missing display names are recovered from persistent/script literal values when available; otherwise the player can explicitly play with a typed substitute name used only inside that replay. Missing code/condition variables still block with a visible reason. Replay errors return to Gallery instead of crashing, and `gallery_debug` now includes last replay, label/abnormal/said log, hold events and step scale.

## 0.10.3 — 2026-12-27 — Hold to repeat +/- buttons
- Hold -10/-1/+1/+10 (Variables and nested rows) to keep applying:
  press applies one step immediately, after 0.45s repeats accelerate
  gradually (interval 0.25s shrinking x0.85 per step, floor 0.06s).
  Release, slide off the button, close the panel or switch section
  stops at once; a stale tick (app backgrounded) or 15s hold also
  stops instead of burst-applying missed time.
- One history entry per hold (value before -> value after), so Undo
  returns to before the hold. Backup runs on the first step through
  the normal edit path; state is saved once on release.

## 0.10.2 — 2026-12-27 — Gallery replay Character-template fix + search in header
- Fixed the remaining real-game replay crash (`unknown` in
  `prefix_suffix`): the scene scan only read Say text, but a
  Character name/prefix template such as `Character("[unknown]")`
  reads state at say time. The scan now covers Say/TranslateSay
  text and speaker, the referenced Character's name/prefix/suffix
  templates, Python loads, if/while/menu conditions and jump/call
  expressions, following literal jump/call targets.
- Scope carries only referenced names with real current values:
  primitives, copied small containers of primitives, and dynamic
  Character objects by reference. A needed name that does not exist
  now, or a dynamic object/function, makes replay unavailable with
  a clear message instead of inventing a value. Assignments inside
  conditional blocks no longer count as guaranteed.
- Jump/call to a label the scan never reached now ends the replay
  at that boundary instead of leaking into story code.
- Search moved into the section header: beside the section title
  in landscape, second header line in portrait, only on sections
  that filter (Variables, Labels, Gallery, Persistent).

## 0.10.1 — 2026-12-27 — Gallery replay boundary fix
- Fixed a real-game crash where a ModLab gallery scene without
  `return`/`end_replay` fell through into normal story code and hit
  variables created with `$` in normal flow, which do not exist in
  Ren'Py's clean replay store (for example `unknown`, while only a
  default such as `unknown1` existed).
- Replay now scans the scene's interpolated names. Scope carries
  only those names, only when they exist right now with real
  primitive values, plus the `_modlab_replay` flag. If a needed name
  is missing, replay is unavailable instead of inventing a value.
- Navigation is now a hub: opening ModLab shows section cards,
  each section opens full-panel with a Back button to the hub, and
  search/filters/scroll state is preserved per section.
- A label callback ends the replay before a fallthrough into the
  next top-level story label; jump/call targets and local labels
  stay allowed. An End replay button stays visible during replay.

## 0.10.0 — 2026-12-27 — Gallery Unlocker + ModLab gallery
- New Gallery tab in both Standard and Support editions.
- Native gallery first: evidence-based detection of Ren'Py Gallery
  objects, replay items and corroborated gallery-scene labels.
- Unlock is a closed preview plan with two-step confirmation,
  mandatory persistent-file backup, snapshot, verification and
  restore. Unknown unlock functions are never called and
  paid/deluxe/patron content is excluded.
- If no native gallery is detected, or its mechanism is opaque,
  ModLab provides its own searchable/paginated scene and image
  gallery with seen state, spoiler guard and confirmed replay.
- Diagnostic export gains a gallery summary with reason codes.

## 0.9.1 logo update — 2026-12-27
- Official ModLab logo embedded in the panel header of both the
  Standard and Support editions. Still one `.rpy` file: optimized
  transparent PNG in base64, decoded once, text fallback if decoding
  fails, no network and no external asset.

## 0.9.1 Support Edition — 2026-12-26 — stable, same version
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
