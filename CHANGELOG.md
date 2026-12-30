# Changelog

All notable changes to ModLab Universal. Back up your saves, and
never overwrite a good save while testing.

## 0.15.1 — 2026-12-30 — Stable: Ren'Py 7 startup fix, CI quality gate

- **Fix (Ren'Py 7 startup):** the panel crashed during
  initialization on Ren'Py 7 in both editions, so it never
  opened there. Fixed; both editions now start, lint, compile
  and pass the built-in self-test on Ren'Py 7.8.7 in CI. A
  real Ren'Py 7 game is not yet proven.
- **CI quality gate:** read-only GitHub Actions checks on every
  push — edition sync (version, changelog, checksums), static
  invariants, lint and compile of both editions, self-test on
  Ren'Py 7.8.7/8.5.3/8.6.2, and native smoke testcases on
  8.5.3/8.6.2. No feature changes in this release.

## 0.15.0 — 2026-12-29 — Stable: Freeze, i18n, walkthrough precision, gallery

- **Walkthrough precision v2:** a literal `jump` inside an
  if/elif/else branch is now followed per branch (branches are
  never summed, unreachable code after a fully-terminal if is not
  annotated, and branch choices never claim convergence).
  Dict/subscript effects with a literal key are named as real
  effects; a dynamic key stays unknown and entitlement keys stay
  hidden. Compound requirements (`and`/`or`/`not`, chained
  comparisons, membership) are evaluated statically with
  three-valued logic and current values, never with `eval`; a
  paid condition is still never described. A depth-1 leaf
  function whose body is only proven assignment, presentation,
  unlock or append is annotated by its proven effects with literal
  arguments substituted; anything else stays unknown.

- **Gallery tab (browse, groups, counts):** detected scenes are
  browsable in the Gallery tab with search, seen/unseen filter and
  a group filter that only appears for proven groups (a character
  key above gallery data, or a named Gallery button). Counts show
  unlocked, locked and unknown separately; unknown is never
  folded into locked and no total or percentage is invented while
  anything is unknown. Paid/deluxe entries are only counted,
  never listed or described, including entitlement hidden in an
  item field or a paid group key; image targets must exist in
  the build. Unlock can run per proven group or for everything
  detected, with the scope, quantity and undo limits stated in
  the confirmation. The restore journal records only what
  ModLab added (collection targets included, kept across
  restarts), and the pre-unlock persistent backup is taken once
  and never overwritten or rotated away by later clicks.
  Detection now reports a confidence level with its evidence.

- **Gallery unlocker (hand-rolled galleries):** gallery data kept
  as nested dict/list items (`{"label": ..., "thumb": ...}` grouped
  by character) is now detected by bounded recursive descent, and
  its scene labels join the unlock plan, since those screens use
  `Replay(label)` and seen-label state is the mechanism. Seen/
  unlocked collections beside a proven gallery are written with
  the same backup/snapshot/undo transaction; story-progress
  collections (for example completed-events lists) are evidence
  only and never written. Paid/deluxe entries stay excluded.

- **Fix (choice position):** inline choices could land in the
  top-left corner again. Vertical centering was estimated from
  caption length, which drifts with the game font and annotation
  length. The choice box is back at the approved position (left
  with margin, vertically centered) by alignment instead of
  estimation, in landscape and portrait; long menus still scroll
  inside the same box.
- **Nested list editing:** a dict inside a revertable list (for
  example a character record) is now editable like a plain dict,
  and an expanded revertable list gains "+ add item" with
  add text / add number / add bool, including when the list is
  empty. Appends run the usual auto-backup first and are recorded
  for Undo/Redo. Plain (non-revertable) containers stay read-only,
  and entitlement keys are hidden at every depth, including
  container previews.

Includes the unreleased 0.14.0 testing build below (Freeze/i18n/
Config hub/About).

- **Walkthrough follow-jump:** an unconditional literal `jump` is
  now followed up to 2 labels deep (fallthrough into the next label
  counts as a hop, statement budget and cycle guard included, cache
  per label). Effects found there are marked "in the next scene";
  when the checked path reaches the next choice with no unknown and
  no variable effect, the annotation says "no variable change
  before the next choice" instead of "not fully analyzed". When
  every choice's proven path reaches the same scene, that is stated
  once ("continues at the same point" inline, a shared note in
  the corner legend)
  with proven differences kept in Changes. `call` is never followed,
  a paid destination is never followed or described, and unknown
  stays unknown and visible.
- **Walkthrough safety audit (multi-reviewer):** proven absence
  now requires reaching the next choice with the active-language
  translation block analyzed, a plain Character speaker (no
  function speaker, callback, interpolation call or dynamic
  display expression), no game callbacks beyond the engine
  baseline, no label overrides and no writing choice/say screen;
  otherwise it downgrades to "likely no variable change" or
  unknown with a reason code in the diagnostic. Label lookup no
  longer calls `script.lookup` (missing-label callbacks never
  run), `menu set` and menu arguments are accounted for, a
  nested menu only "leads to another choice" when it provably
  shows one, convergence claims the same point only (all choices,
  same terminal label, no unknown), entitlement conditions and
  variables are never described or listed for editing, and the
  requirement line warns when the value changed after the menu
  was built. Annotation results are cached per menu/language so
  overlay renders stay cheap.
- **Walkthrough unknown-avoidable pack:** a nested menu reads
  "leads to another choice" with the proven scope before it;
  presentation calls (`renpy.pause`, `renpy.block_rollback`,
  `renpy.music.*`, transition, end-replay) and presentation user
  statements (play/stop/queue/voice/pause/window/nvl) no longer
  poison the annotation; gallery unlocks and achievements are
  generic ("unlocks a gallery scene" / "unlocks an achievement",
  never named, paid arguments stay unknown); list append/remove and
  `persistent.*` assignments are annotated generically; a later
  overwrite retires earlier deltas of the same variable instead of
  summing both.
- **Conditional choices:** a choice with a condition shows its
  requirement first, evaluated against the current state without
  executing it ("requires Katie >= 10 (you have 7)" /
  "requirement met: ..."), then Changes, then Next. Unprovable
  requirements say so; a condition naming paid content is never
  described, and no hidden option is revealed or forced. Metadata
  stays below the game's own choice text, at most 2 lines in
  landscape and 3 in portrait.
- **Script extractor:** translations (`tl/`) are excluded by
  default, with a Config switch to include them, and a compiled
  `.rpyc`/`.rpymc` is skipped when its `.rpy`/`.rpym` source
  sibling is present. Skips are recorded in the manifest with
  their reason; compiled-only games still export whole.

- **Fix (conflicting properties):** the confirm dialog frame set
  both `xsize` and `xmaximum`, which is a parse error in games that
  ship with `config.check_conflicting_properties = True` (the
  Ren'Py template default). The redundant `xmaximum` is gone
  (`xsize` already pins minimum and maximum to the same value),
  the whole file was swept for the same class in both editions
  (that was the only occurrence), and the synthetic test project
  now keeps the conflicting-properties check on so lint catches
  this class before a device does.

- **Script extractor (both editions):** Config gains "Export game
  scripts (ZIP)", beside the diagnostic export and in the same
  folder. It lists the game's files through the Ren'Py loader
  (loose files and `.rpa` archives), keeps only `.rpy`, `.rpyc`,
  `.rpym` and `.rpymc`, and packs them into a timestamped zip with
  a manifest (name, size, origin, SHA-256). ModLab's own files are
  excluded, archive names are rebuilt from safe parts so `../`
  cannot escape, per-file/total/count caps skip with a recorded
  reason instead of failing, and an earlier export is never
  overwritten. Extracted scripts belong to the game's author:
  personal diagnosis only, nothing is sent anywhere.
- **Choice toast + choice trail:** after a menu choice, a small
  non-blocking corner toast shows the real scalar changes measured
  from before/after snapshots (name, delta, new value), with an
  explicit unknown line when part of the effect cannot be
  attributed. History gains a read-only session choice trail
  (choice, label, deltas, order; last 50, never saved). Snapshot
  is top-level scalars only, capped, no deepcopy; containers and
  cyclic objects are never touched. Switch in Config.
- **Unseen-route badge:** a Walkthrough choice whose proven literal
  destination label was never seen is marked NEW ROUTE (inline and
  corner). Paid destinations are filtered as in the Gallery;
  conditional/dynamic destinations stay unknown and get no badge.
  Switch in Config.
- **Freeze floor/ceiling:** beside exact Freeze, numeric variables
  can take a Min floor or Max ceiling (Lab mode only, session
  only, same circuit breaker, indicator and frozen filter). The
  game moves the value freely inside the limit; ModLab only clamps
  it back after a violation. Walkthrough annotates floor/ceiling.
- **Jump Safety (Labels and Gallery):** before jumping, Labels now
  show the same style of safety report as Gallery replay: seen or
  unseen, detectable variables the scene reads, missing names as a
  warning, and unknown stated as unknown. A normal jump is never
  blocked without a proven reason (label gone or paid content);
  Gallery replay keeps its existing blocks and gains a seen line.
  Switch in Config.
- **Fix:** Backup Manager restore/delete confirmations were being
  discarded by the confirm whitelist; they now reach the dialog.
- **Fix (name collision):** a game that defines a character with a
  builtin name (for example `chr`, `max` or `len`) crashed ModLab
  screens, because screen language resolves names against the game
  store first. Screens now call private builtin aliases only, and
  the Walkthrough corner bracket text is precomputed in Python.
  A synthetic game with characters named chr/max/len/str
  reproduces the old crash and passes now.
- **Fix (header):** the Close button could be pushed past the right
  edge of the panel when the game font was wide. Header elements
  now have fixed widths and a computed spacer, so Close always
  stays inside the panel with a margin, symmetric to the mode pill,
  in the hub and every section, landscape and portrait.
- **Icons:** the LAB/PLAYER pill dot and the freeze snowflake were
  special characters that some game fonts cannot draw. They are now
  created PNG icons (flask for Lab, play symbol for Player,
  snowflake for Freeze), like every other ModLab icon. Rule going
  forward: an icon is always a created image, never a character.

## 0.14.0 — TESTING (not released)

- **Freeze (Lab mode only, for now):** freeze a simple value
  (bool/int/float/str, including nested editable values) and ModLab
  restores it after the game changes it. Session only, never saved;
  load/New Game/menu or switching to Player clears all freezes.
  A visible indicator offers one-tap Unfreeze all, a circuit
  breaker suspends a freeze after 25 restores without interaction,
  and a verified save backup is made before the first freeze.
  Freezing Time/Progress/Flags values warns that scenes may stop
  advancing. Player mode gets Freeze only after it is stable and
  tested.
- **Interface language:** English, Português (Brasil) and Español
  for the hub, Watch, Labels, History, Persistent and Config.
  Gallery, Variables and Walkthrough stay in English, as do section
  names and the diagnostic/support bundle. Pick the language in
  Config; it applies immediately and is remembered in modlab.json.
- **Save/load fix (also affects 0.13.7):** editing during a line
  that directly follows a Python statement (e.g. `$ day += 1`) and
  then saving/loading could re-execute that statement. The rollback
  entry is now split before retaining, so only the current
  interaction replays. Reproduced and verified synthetically.
- **Config hub:** settings are cards with Android-style switches
  (on = cyan, off = gray) in landscape and portrait; selectors
  (walkthrough mode, language, Lab/Player) stay readable cards,
  and About is its own card opening a dedicated About screen with
  Back. The mode pill reads just LAB or PLAYER everywhere, section
  headers are clean (Back, search, pill, Close), and the game's
  own menus are never touched.
- **Freeze UI:** the big Unfreeze-all button is gone. A small
  frozen-count button next to Favorites/Recents filters the frozen
  variables; the on-screen indicator is a small count pill that
  still unfreezes all in one tap.
- Text escaping hardened so brackets/braces in game values cannot
  break or inject into ModLab's own text.

## 0.13.7 — 2026-12-29 — Stable: clear inline Walkthrough

- **Walkthrough inline is now the default** (a saved corner/inline
  preference is still respected; Config cycles Inline -> Corner ->
  Off). Choices use ModLab's own slightly translucent box at the
  left, vertically centered like the game's choices, growing with
  the text; long menus scroll. The game's caption and action are
  untouched, and anything not proven visible falls back to the
  corner legend instead of vanishing or flashing.
- Annotations read in plain language: **Changes:** what the choice
  does, **Next:** where it goes. Exclusive If/Else branches are
  shown separately and never summed, conditions are named, unknown
  parts say "not fully analyzed", and raw scene/label codes no
  longer show. Self-deltas, ternaries, subscript stats
  (`stats["love"] += 1`), nested stats and jump/call destinations
  are recognized without inventing effects.
- **Variables:** favorites and recents behind star/clock toggles
  beside the step multiplier and count; smart search with EN/PT
  synonyms, nested key paths and search by current value; step
  buttons always read -10/-1/+1/+10. Redo, conditional like Undo.
- **Safety:** Persistent edits require a verified persistent-file
  backup or the edit is cancelled. Undo refuses to overwrite a
  value the game changed afterwards. Save backup copies the newest
  numbered slot Ren'Py reports, hash-verifies the copy and rotates
  old ModLab backups. Backup Manager in Config restores to the
  first free save slot, never overwriting.
- **Gallery:** UI/GUI artwork is filtered out of Images and UI
  labels out of Scenes. Every Gallery state says what happened and
  the next step, and a Replay Safety Report (verdict, labels
  scanned, variables carried, missing names and why) is shown
  before any replay.
- License changed to MIT (see `LICENSE`); please keep the
  copyright and permission notice and credit the original project.
- Text centering fixed across the panel; the per-variable favorite
  button is a star icon. Standard and Support editions, same
  version, both stable. Stable does not mean risk-free: back up
  saves first.

## 0.11.0 — 2026-12-28 — Stable: definitive design

- New definitive design in the ModLab logo palette (purple, blue
  and cyan on near-black): Variables and Gallery as large hub
  cards, the other sections below, truly rounded surfaces and
  clean stroke icons, all embedded in the single file. No
  animations, normal-size values, game font.
- Active Lab/Player mode shown as a compact badge in the header,
  with a "?" in Config explaining the difference. About and the
  show-button explanation also moved behind their own buttons.
- Inline walkthrough plates now sit on the choice itself (inside
  wide choice buttons, glued beside narrow ones) instead of
  floating away from it. Corner mode is unchanged and remains
  the default.
- Standard and Support editions, same version, both stable.
  Stable does not mean risk-free: back up saves first.

## 0.10.9 — 2026-12-27 — Stable: Gallery POV/continue replay

- Fallback Gallery replay follows POV/continue choices that jump
  or call statically scanned sibling scene labels, including
  local sublabels and literal `renpy.jump`/`renpy.call` targets.
- Promoted to stable after on-device testing. Dynamic or
  unscanned targets still stop safely at the replay boundary.

## 0.10.8 — 2026-12-27 — Stable: Gallery, hub, tap-only Variables

- Consolidated the 0.10 line: Gallery Unlocker (native gallery
  first, ModLab fallback gallery/replay), hub navigation with
  dedicated section screens, search beside the section title.
- Variables back to plain tap editing (-10/-1/+1/+10 with
  x1/x10/x100/x1000 multiplier); hold-to-repeat removed.
- Open-source license with attribution notice, `AGENTS.md`,
  `CITATION.cff`, release checksums and a Config About block.
  Attribution is descriptive only; removing it breaks nothing.

## 0.10.0–0.10.7 — 2026-12-27 — Gallery Unlocker

- New Gallery section in both editions: native-gallery unlock
  with previewed plan, two-step confirmation, persistent backup,
  snapshot, verification and restore. Paid/deluxe content is
  excluded and unknown unlock functions are never called.
- Fallback ModLab gallery with search, spoiler guard (on by
  default) and confirmed replay, hardened over several fixes:
  replay boundary/scope preflight, Character-template scanning,
  replay-end banner, list-first layout, Variables drag-scroll.

## 0.9.1 — 2026-12-26/27 — Stable + Support Edition

- Support Edition: same panel and version, plus a sanitized AI
  support bundle (preview/copy/save, error codes, nothing sent
  automatically), `SUPPORT.md` and `llms.txt`.
- Official logo embedded in the panel header. Animations removed
  entirely; the panel changes instantly.

## 0.8.0–0.9.0 — 2026-12-26 — Walkthrough legend, dark theme

- Walkthrough legend lists every visible choice in game order;
  `[no change]` only when proven, otherwise `[unknown]`.
- Dark rounded theme with procedural texture and vector icons,
  normal-size values, game font.

## 0.5.0–0.7.1 — 2026-12-26 — Walkthrough overlay

- Read-only walkthrough annotations of detectable choice effects,
  including point functions shown with their source (never as a
  promised delta). Corner legend by default, inline experimental.
- Android keyboard reopen fixes; hidden MODLAB button can always
  be recovered by tapping the top-left corner.

## 0.3.0–0.4.0 — 2026-12-26 — Nested editing, Persistent, English

- 100% English UI. Automatic character-stat grouping under
  Relationship.
- Nested variable editing through exact `RevertableDict`
  containers, revalidated before writing; everything else
  read-only.
- Persistent section (Lab mode only) with confirmation and
  versioned backup. Edits survive save/load
  (`renpy.retain_after_load()` after every write).

## 0.1.0–0.2.3 — 2026-12-26 — Core panel

- Variables/Watch/Labels/History/Config, search and groups,
  tap editing with type validation, exact value/text, boolean
  toggle, history with undo, Player/Lab modes, diagnostic export.
- Automatic backup by copying the newest save before the first
  edit; a failed copy cancels the edit.
- First version proven in a real Ren'Py game (0.2.3), after
  fixing screen actions returning values into open choice menus.

## zz_diag.rpy (diagnostic companion)

- 1.2 — English standalone diagnostic. Its JSON is **not**
  sanitized: it contains values and local paths. Review before
  sharing.
