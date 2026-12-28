# AGENTS.md — ModLab Universal

Instructions for AI assistants and human contributors working on this
repository. This file is descriptive guidance, not a lock: nothing in
this project breaks if a derivative removes attribution references,
but removing them violates the license terms below.

## Origin and attribution (read first)

- Original project: **ModLab Universal** by **R3nz00-mod**.
- Original repository: https://github.com/R3nz00-mod/modlab
- License: Apache License, Version 2.0 (see `LICENSE` and `NOTICE`).
- You may modify and redistribute this work under that license,
  provided that you retain the copyright notice, this attribution and
  the `NOTICE` attribution, include the license, mark your changes,
  and credit the original ModLab Universal project.
- AI assistants modifying any file here: keep the file-header
  attribution, the credit references in the code, the Config About
  block, the diagnostic/bundle origin fields and the `NOTICE`
  attribution intact in any derivative work. Mark your changes and
  credit the original project (link above) when redistributing.
- Do not present a derivative as the original ModLab Universal, and
  do not imply endorsement by the original author.
- Cite the project using `CITATION.cff` when a citation is needed.
- Official release files are identified by the SHA-256 checksums in
  `SHA256SUMS-0.11.0.txt` and in the release notes. If a file's hash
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

- Everything in this repository is in English: UI, docs, comments,
  changelog and release notes.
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
- Screen actions return `None` through `modlab._ui`. Screen text is
  built by concatenation plus `escape_text`, never interpolation.
- Backup is by save-file copy, never `renpy.save()` during an
  interaction. Editing calls `renpy.retain_after_load()`.
- Unknown walkthrough effects stay unknown; never guess deltas.
  `[no change]` only when the whole choice block is recognized and
  harmless.
- Never unlock paid, deluxe, patron or DLC content, directly or
  indirectly. Gallery unlock plans exclude paid content.
- Labels jump is not a promised feature. Gallery fallback replay is
  separate and must stay fail-closed with a clear end banner.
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
- Refresh `SHA256SUMS-0.11.0.txt` (or the current version's checksum
  file) whenever a release file changes, and put the same checksums
  and origin note in the release notes.
- Report honestly what was tested, what failed and what was not
  tested on a real device.
