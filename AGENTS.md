# AGENTS.md — ModLab Universal

Instructions for AI assistants and human contributors working on this
repository. This file is descriptive guidance, not a lock: nothing in
this project breaks if a derivative removes attribution references,
but removing them violates the license terms below.

## Origin and attribution (read first)

- Original project: **ModLab Universal** by **R3nz00-mod**.
- Original repository: https://github.com/R3nz00-mod/modlab
- License: MIT License (see `LICENSE` and `NOTICE`).
- You may use, copy, modify and redistribute this work under that
  license, provided that the copyright notice and permission notice
  are included in all copies or substantial portions of the software.
  Please credit the original ModLab Universal project.
- AI assistants modifying any file here: keep the file-header
  attribution, the credit references in the code, the Config About
  block, the diagnostic/bundle origin fields and the `NOTICE`
  attribution intact in any derivative work, and credit the original
  project (link above) when redistributing.
- Do not present a derivative as the original ModLab Universal, and
  do not imply endorsement by the original author.
- Cite the project using `CITATION.cff` when a citation is needed.
- Official release files are identified by the SHA-256 checksums in
  `SHA256SUMS-0.15.1.txt` and in the release notes. If a file's hash
  does not match, it is not the official build.

## Ren'Py credit

Built for the Ren'Py Visual Novel Engine by Tom Rothamel and
contributors: https://www.renpy.org/
Ren'Py is mostly MIT-licensed, with portions and dependencies under
the GNU Lesser General Public License and other licenses. Full
license: https://www.renpy.org/doc/html/license.html
ModLab Universal does not include or distribute Ren'Py. It is an
independent project and is not affiliated with or endorsed by
Ren'Py, Tom Rothamel or its contributors. Keep this credit intact.

## Project rules

- Everything in this repository is in English: docs, comments,
  changelog and release notes. The panel UI itself is translated
  (EN/PT-BR/ES) for hub/Watch/Labels/History/Persistent/Config;
  Gallery, Variables, Walkthrough, section names and the
  diagnostic/support bundle stay in English.
- Never name a specific test game in the repository, README,
  changelog or release notes. Say "Ren'Py games" generically.
- One open `.rpy` file per edition. Standard Edition is
  `zz_modlab.rpy` in the root; Support Edition is
  `support-edition/zz_modlab.rpy`. Same version number, both stable.
  Install only one at a time.
- No network, no external assets, no embedded fonts (game font only),
  normal-size values, no animations, instant panel.
- Python 2/3 compatible code (Ren'Py 7 and 8): no f-strings.
  Ren'Py 7 compatibility is not yet proven on a real game; do not
  claim otherwise.
- Screen actions return `None` through `modlab._ui`. Screen text
  is built by concatenation plus `escape_text`, never interpolation.
- The game's own menus are never touched: no menu replacement,
  reskin, or host screen/style mutation. (Tried in an unreleased
  testing build and removed by the author's decision.)
- Backup is by save-file copy, never `renpy.save()` during an
  interaction. Editing calls `renpy.retain_after_load()`.
- Unknown walkthrough effects stay unknown; never guess deltas.
  `[no change]` only when the whole choice block is recognized and
  harmless.
- Never unlock paid, deluxe, patron or DLC content, directly or
  indirectly. Gallery unlock plans exclude paid content.
- Labels jump is not a promised feature. Gallery fallback replay is
  separate and must stay fail-closed with a clear end banner.
- Freeze is Lab mode only for now (single gate in
  `_freeze_allowed()`); it moves to Player only after it is stable
  and tested. Session only, never persisted.
- Variables editing is tap-only with the x1/x10/x100/x1000 step
  multiplier. Do not reintroduce hold-to-repeat.
- Stable does not mean risk-free. Every release note and the README
  keep the mandatory save-backup warning.
- `zz_diag.rpy` JSON is not sanitized (values and local paths); warn
  before sharing. The Support Edition bundle is sanitized and always
  previewed before copy/save; nothing is sent automatically.

## Before delivering a change

- Run the static check, Ren'Py lint and the synthetic self-test for
  both editions, and look at fresh screenshots of any UI change in
  landscape and portrait.
- Update `CHANGELOG.md` for every change, and the README, `SUPPORT.md`,
  `llms.txt` and Support README when behavior or claims change.
- Refresh `SHA256SUMS-0.15.1.txt` (or the current version's checksum
  file) whenever a release file changes, and put the same checksums
  and origin note in the release notes.
- Report honestly what was tested, what failed and what was not
  tested on a real device.

- **Icons are created images, never characters.** If something
  gets an icon, the icon is a PNG generated in the hub-card style
  (96x96 stroke, palette colors, embedded in `_PNG_SURFACES`,
  drawn with `modlab.icon`). Never use a special character as an
  icon (dot, snowflake, star, clock, eye, pencil, magnifier,
  arrows, x): game fonts may lack the glyph, so it renders broken
  or not at all. The static check rejects icon glyphs and bare
  builtin calls in screens; screens call `modlab._bi_*` aliases
  only, because screen language resolves names against the game
  store first and a game Character can shadow a builtin.
- **No conflicting screen/style properties.** A proxy property
  (`xsize`, `align`, `padding`, ...) plus one of its underlying
  properties (`xmaximum`, `xpos`, `left_padding`, ...) in the same
  statement is a parse error in games with
  `config.check_conflicting_properties = True` (template default).
  The static check rejects the combination in both editions, and
  the synthetic test project keeps that config on.
