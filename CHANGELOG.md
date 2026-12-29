# Changelog

All notable changes to ModLab Universal. Back up your saves, and
never overwrite a good save while testing.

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
