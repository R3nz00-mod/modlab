# ModLab Universal 0.13.7 — Support Edition (stable)

Same stable cheat panel and same version number as the Standard
Edition in the repository root. This edition is focused on when
something goes wrong.

It includes the same Gallery as Standard: native-gallery unlock
first, ModLab fallback gallery/replay when no safe native gallery
is proven, spoiler guard on by default, and experimental replay
limits, including POV/continue choices to statically scanned sibling labels. The 0.13.7 Support release also includes `zz_diag.rpy`;
note its JSON is not sanitized (values and local paths), unlike
the support bundle below.

Extra tools, in **Config > AI support bundle**:

- Preview a sanitized support bundle before sharing it.
- Copy it for an AI chat or save it as a Markdown file for an issue.
- Embedded prompt telling the AI how to help safely.
- Recent ModLab action names and captured ModLab errors.
- Short error code, for example `ML-1A2B3C4D`, to match equal cases.

The bundle excludes saves, variable values, dialogue, usernames and
personal paths by design. Nothing is sent automatically. Review it
before sharing.

Install only one edition at a time. Drop this `zz_modlab.rpy` into a
game's `game/` folder, back up saves first, and test on a disposable
save. Stable does not mean risk-free.

See [`../SUPPORT.md`](../SUPPORT.md) for the FAQ and support flow.


Licensed under the MIT License. Include the copyright and
permission notice in copies or substantial portions, and please
credit the original ModLab Universal project by R3nz00-mod when
redistributing; see `../LICENSE` and `../NOTICE`.
