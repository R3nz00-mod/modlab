# ModLab support

> [!WARNING]
> Stable does not mean risk-free. Back up saves before editing,
> updating, removing or troubleshooting. Test on a disposable save.

## Two stable 0.13.7 editions

| Edition | File | Use it when |
| --- | --- | --- |
| Standard Edition | `zz_modlab.rpy` in the root | Normal use |
| Support Edition | `support-edition/zz_modlab.rpy` | Something went wrong and you want help, including from an AI |

Both are stable and have the same version number and cheat panel.
Both 0.13.7 releases also include the standalone `zz_diag.rpy`
diagnostic.
The Support Edition only adds support tools: recent ModLab actions,
captured ModLab errors with a short error code, and a sanitized
support bundle with preview, copy and save. Install only one edition
at a time; both use the same filename inside a game's `game/` folder.

## Something went wrong

1. Stop editing and back up the save folder.
2. Note what you tapped, what you expected and what happened.
3. Test whether it happens without ModLab, on a copy of the game/save.
4. In Support Edition, open **Config > AI support bundle**.
5. Preview the bundle. Nothing is sent automatically.
6. Copy it into an AI chat, or save the file and attach it to a
   GitHub issue. Describe the problem in your own words.
7. If the game crashed before the panel opened, also attach
   `traceback.txt` or `log.txt` if the game created one.

The bundle excludes saves, variable values, dialogue, usernames and
personal paths by design. Review it anyway before sharing.

## FAQ

### The panel does not open
Check `zz_modlab.rpy` is directly inside `game/`, remove a stale
`zz_modlab.rpyc`, and test without other mods. If it still fails,
try the standalone `zz_diag.rpy` diagnostic.

### The MODLAB button disappeared
Tap the top-left corner or press Alt+M, then check Config.

### Walkthrough says "not fully analyzed" or shows no annotation
That is intentional when an effect cannot be proven safely. Open the
choice, open ModLab over it and export the diagnostic, or generate a
support bundle in the Support Edition.

### Editing broke a route or save
Restore the backup made before the first edit. Do not overwrite a
good save after editing until the game is checked.

### Keyboard will not reopen
Use the explicit search/edit and Hide/Show keyboard buttons in the
panel; Android may hide the keyboard without clearing Ren'Py focus.

### Gallery says no game gallery was detected
That means ModLab could not prove a safe native gallery mechanism,
so it shows its own fallback gallery instead. Unknown unlock
functions are never called, and paid/deluxe entries are excluded.

### A gallery scene will not play, or stops early
Fallback replay is experimental. POV/continue choices that jump or call statically scanned sibling scene labels are followed; dynamic or unscanned targets still stop safely. A scene can be unavailable, stop
at its boundary, or fail safely back to the Gallery. Back up saves
and persistent data before replaying; replay can write persistent
data the same way the game's own replay would.

### What is the substitute name in Gallery replay?
If a display name is missing from the current game state, ModLab
may offer a substitute used only inside that replay. It is not
saved to the game, but scene text and branching can differ from
the real route. If a needed code/condition variable is missing,
replay stays unavailable instead of inventing a value.

### Is `zz_diag.rpy` safe to share?
No, not blindly. Its JSON is not sanitized: it contains variable
and persistent values plus local paths. Review and redact it first.
The Support Edition bundle is the sanitized option.

### What should I send an AI?
The support bundle, your description, whether it happens without
ModLab, and `traceback.txt`/`log.txt` after a crash. Never send a
save or personal data unless you understand why it is needed.


## License and credit

ModLab Universal is licensed under the Apache License, Version 2.0.
Modified or redistributed copies must retain the copyright and
attribution notices, mark changes, include the license and credit
the original ModLab Universal project by R3nz00-mod. See
[`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
