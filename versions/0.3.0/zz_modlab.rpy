# ModLab Universal - universal Ren'Py cheat (Laboratorio de Mods)
# Stage 3: automatic per-game profile, metadata cache, hardened rendering.
# Clean-room original code, no network, no embedded fonts.
# Ren'Py 7 (Python 2) and 8 (Python 3) compatible: no f-strings.
# Drop this file into a game's game/ folder. Button MODLAB or Alt+M.

default _modlab_open = False
default _modlab_tab = "vars"
default _modlab_search = ""
default _modlab_group = "All"
default _modlab_editing = None
default _modlab_edit_text = ""
default _modlab_confirm = None
default _modlab_msg = ""

init 999 python in modlab:
    import ast as _ast
    import glob as _glob
    import json as _json
    import math as _math
    import os as _os
    import re as _re
    import shutil as _shutil
    import sys as _sys
    import time as _time
    import types as _types
    import renpy
    import renpy.exports as _exports
    store = renpy.store
    config = renpy.config

    try:
        _STRING_TYPES = basestring  # Python 2 / Ren'Py 7
    except NameError:
        _STRING_TYPES = str  # Python 3 / Ren'Py 8
    try:
        _INT_TYPES = (int, long)  # Python 2
    except NameError:
        _INT_TYPES = (int,)  # Python 3
    try:
        import builtins as _builtins
    except ImportError:
        import __builtin__ as _builtins
    _LIST = _builtins.list
    _DICT = _builtins.dict
    _SET = _builtins.set
    _TUPLE = _builtins.tuple

    VERSION = "0.3.0"

    # State lives outside the store: never saved, never rolled back.
    _state = _sys.modules.get("_modlab_state")
    if _state is None:
        _state = _types.ModuleType("_modlab_state")
        _sys.modules["_modlab_state"] = _state
    if not hasattr(_state, "history"):
        _state.history = []
    if not hasattr(_state, "watch"):
        _state.watch = []
    if not hasattr(_state, "settings"):
        _state.settings = {
            "show_button": True,
            "show_watch": True,
            "auto_backup": True,
            "mode": "lab",  # "lab" (everything) or "player" (known stats)
        }
    if not hasattr(_state, "backup_done"):
        _state.backup_done = False
    if not hasattr(_state, "current_label"):
        _state.current_label = None
    if not hasattr(_state, "loaded"):
        _state.loaded = False
    if not hasattr(_state, "cache_meta"):
        _state.cache_meta = None
    if not hasattr(_state, "cache_fp"):
        _state.cache_fp = None
    if not hasattr(_state, "cache_labels"):
        _state.cache_labels = None
    if not hasattr(_state, "profile_counts"):
        _state.profile_counts = None
    if not hasattr(_state, "context_seq"):
        _state.context_seq = 0
    if not hasattr(_state, "context_id"):
        _state.context_id = "ctx-0-%d" % id(_state)

    def get_history():
        return _state.history

    def get_watch():
        return _state.watch

    def get_settings():
        return _state.settings

    def get_current_label():
        return _state.current_label

    _SKIP_NAMES = set([
        "renpy", "config", "persistent", "store", "gui", "preferences",
        "main_menu", "modlab",
        # Ren'Py internals that live in the store, not game variables.
        "PY2", "basestring", "unicode", "define", "library", "style",
        "nvl_list", "nvl_variant", "default_transition", "mouse_visible",
        "save_name", "suppress_overlay", "absolute_import", "division",
        "print_function", "unicode_literals", "with_statement",
    ])

    GROUPS = ["All", "Money", "Relationship", "Time", "Progress",
              "Flags", "Text", "Other"]

    _GROUP_KEYWORDS = [
        ("Money", ["money", "cash", "coin", "coins", "gold", "dollar",
                   "dollars", "price", "cost", "salary", "wage", "bank",
                   "wallet", "argent", "currency", "funds", "balance"]),
        ("Relationship", ["love", "affection", "trust", "attraction",
                          "lust", "romance", "relationship", "heart",
                          "friendship", "hostility", "submission",
                          "affinity", "favor", "bond", "desire", "anger"]),
        ("Time", ["day", "days", "time", "hour", "hours", "week", "month",
                  "year", "date", "clock", "minute", "season"]),
        ("Progress", ["progress", "level", "lvl", "xp", "exp", "score",
                      "points", "stage", "chapter", "quest", "mission",
                      "act", "turn", "route", "path", "rank"]),
    ]
    _GROUP_KEYWORD_SETS = [(g, set(kw)) for g, kw in _GROUP_KEYWORDS]

    _ACCENTS = {
        u"á": "a", u"à": "a", u"â": "a", u"ã": "a", u"é": "e", u"ê": "e",
        u"í": "i", u"ó": "o", u"ô": "o", u"õ": "o", u"ú": "u", u"ç": "c",
        u"ä": "a", u"ö": "o", u"ü": "u", u"ñ": "n", u"è": "e", u"ê": "e",
    }

    def _norm(text):
        try:
            text = text.lower()
        except Exception:
            return ""
        try:
            text.encode("ascii")
            return text  # fast path: plain ASCII variable names
        except Exception:
            pass
        for accented, plain in _ACCENTS.items():
            text = text.replace(accented, plain)
        return text

    def escape_text(text):
        # Screen text is built by concatenation; [ and { become literals.
        if not isinstance(text, _STRING_TYPES):
            try:
                text = str(text)
            except Exception:
                text = "?"
        return text.replace("[", "[[").replace("{", "{{")

    # ---------- persistent state (history/settings/watch) ----------

    def _plain(value):
        # Convert to plain builtin types before json.dump: in .rpy code,
        # list/dict literals are revertable types json may not accept.
        if value is None or isinstance(value, (bool, float) + _INT_TYPES):
            return value
        if isinstance(value, _STRING_TYPES):
            return value
        if isinstance(value, (_LIST, _TUPLE)):
            return [_plain(v) for v in value]
        if isinstance(value, _DICT):
            return dict((str(k), _plain(v)) for k, v in value.items())
        return str(value)

    def _state_path():
        try:
            base = config.savedir
        except Exception:
            base = None
        if not base:
            base = config.basedir
        return _os.path.join(base, "modlab.json")

    def save_state():
        data = {
            "version": VERSION,
            "history": _state.history[-200:],
            "watch": _state.watch,
            "settings": _state.settings,
        }
        try:
            path = _state_path()
            folder = _os.path.dirname(path)
            if folder and not _os.path.isdir(folder):
                _os.makedirs(folder)
            tmp = path + ".tmp"
            with open(tmp, "w") as f:
                _json.dump(_plain(data), f, ensure_ascii=True, indent=1)
            try:
                _os.replace(tmp, path)  # Python 3
            except AttributeError:
                if _os.path.exists(path):
                    _os.remove(path)
                _os.rename(tmp, path)  # Python 2
            return True
        except Exception:
            return False

    def load_state():
        _state.loaded = True
        try:
            with open(_state_path(), "r") as f:
                data = _json.load(f)
        except Exception:
            return False
        try:
            if isinstance(data.get("history"), _LIST):
                # Validate every entry: a malformed history must never
                # reach the screen (render crash has no safety net).
                clean = [h for h in data["history"]
                         if isinstance(h, _DICT) and "path" in h
                         and "old" in h and "new" in h
                         and isinstance(h.get("path"), _STRING_TYPES)]
                del _state.history[:]
                _state.history.extend(clean[-200:])
            if isinstance(data.get("watch"), _LIST):
                del _state.watch[:]
                _state.watch.extend([w for w in data["watch"]
                                     if isinstance(w, _STRING_TYPES)])
            if isinstance(data.get("settings"), _DICT):
                saved = data["settings"]
                for key in ("show_button", "show_watch", "auto_backup"):
                    if isinstance(saved.get(key), bool):
                        _state.settings[key] = saved[key]
                mode = saved.get("mode")
                if mode == "jogador":  # pre-0.3 Portuguese value
                    mode = "player"
                if mode in ("lab", "player"):
                    _state.settings["mode"] = mode
        except Exception:
            return False
        return True

    def _ensure_state():
        if not _state.loaded:
            load_state()

    def safe_settings():
        try:
            _ensure_state()
            s = _state.settings
            return {
                "show_button": bool(s.get("show_button", True)),
                "show_watch": bool(s.get("show_watch", True)),
                "auto_backup": bool(s.get("auto_backup", True)),
                "mode": s.get("mode") if s.get("mode") in ("lab", "player")
                        else "lab",
            }
        except Exception:
            return {"show_button": True, "show_watch": True,
                    "auto_backup": True, "mode": "lab"}

    # ---------- discovery and classification ----------

    def _type_name(value):
        if isinstance(value, bool):
            return "bool"
        if isinstance(value, _INT_TYPES):
            return "int"
        if isinstance(value, float):
            return "float"
        if isinstance(value, _STRING_TYPES):
            return "str"
        if isinstance(value, (_LIST, _TUPLE)):
            return "list"
        if isinstance(value, _DICT):
            return "dict"
        if isinstance(value, (_SET, frozenset)):
            return "set"
        return "object"

    def _display_safe(value):
        # Never repr() a whole container/string just to show 60 chars.
        kind = _type_name(value)
        try:
            if kind == "list":
                text = "list[%d] %r" % (len(value), list(value[:3]))
            elif kind == "dict":
                keys = []
                for k in value:
                    keys.append(k)
                    if len(keys) >= 5:
                        break
                text = "dict[%d] %r" % (len(value), keys)
            elif kind == "set":
                text = "set[%d]" % len(value)
            elif kind == "str" and len(value) > 80:
                text = repr(value[:77] + "...")
            elif kind == "object":
                text = "<" + type(value).__name__ + ">"
            else:
                text = repr(value)
        except Exception:
            text = "<read error>"
        if len(text) > 60:
            text = text[:57] + "..."
        return text

    _display = _display_safe

    def _is_simple(value):
        return _type_name(value) in ("bool", "int", "float", "str")

    def classify(path, kind):
        # Type wins for bool/str: route_unlocked is a flag, not progress.
        if kind == "bool":
            return "Flags"
        if kind == "str":
            return "Text"
        tokens = set(_norm(path).replace(".", "_").split("_"))
        for group, keywords in _GROUP_KEYWORD_SETS:
            if tokens & keywords:
                return group
        return "Other"

    # ---------- automatic per-game profile ----------
    # Count += / -= per variable inside choice menus (AST scan, once,
    # cached). An int in Other whose name looks like a character name
    # (Capitalized single word, or a declared Character name) with many
    # choice assignments is a relationship stat in most games.
    # Any failure at all means: no profile, game untouched.

    _PROFILE_MIN = 5
    _CHARACTER_RE = _re.compile(r"^[A-Z][a-z]+$")

    def _count_assignments(source, counts):
        try:
            tree = _ast.parse(source)
        except Exception:
            return
        for node in _ast.walk(tree):
            if not isinstance(node, _ast.AugAssign):
                continue
            if not isinstance(node.op, (_ast.Add, _ast.Sub)):
                continue
            target = node.target
            path = None
            if isinstance(target, _ast.Name):
                path = target.id
            elif (isinstance(target, _ast.Attribute)
                    and isinstance(target.value, _ast.Name)):
                path = target.value.id + "." + target.attr
            if path:
                counts[path] = counts.get(path, 0) + 1

    def _walk_block(block, counts, depth):
        if not block or depth > 10:
            return
        for stmt in block:
            try:
                name = type(stmt).__name__
                if name == "Python":
                    code = getattr(stmt, "code", None)
                    source = getattr(code, "source", None) if code else None
                    if source:
                        _count_assignments(source, counts)
                elif name == "If":
                    for entry in getattr(stmt, "entries", []) or []:
                        _walk_block(entry[1], counts, depth + 1)
                elif name == "While":
                    _walk_block(getattr(stmt, "block", None),
                                counts, depth + 1)
                elif name == "Menu":
                    for item in getattr(stmt, "items", []) or []:
                        if len(item) > 2:
                            _walk_block(item[2], counts, depth + 1)
                else:
                    sub = getattr(stmt, "block", None)
                    if isinstance(sub, (_LIST, _TUPLE)):
                        _walk_block(sub, counts, depth + 1)
            except Exception:
                continue

    def profile_counts():
        if _state.profile_counts is not None:
            return _state.profile_counts
        counts = {}
        try:
            stmts = renpy.game.script.all_stmts
            seen = 0
            for stmt in stmts:
                seen += 1
                if seen > 300000:
                    break
                if type(stmt).__name__ == "Menu":
                    for item in getattr(stmt, "items", []) or []:
                        if len(item) > 2:
                            _walk_block(item[2], counts, 0)
        except Exception:
            counts = {}
        _state.profile_counts = counts
        return counts

    def _character_names(store_dict):
        names = set()
        try:
            for value in store_dict.values():
                try:
                    module = getattr(type(value), "__module__", "") or ""
                    if not module.startswith("renpy.character"):
                        continue
                    name = getattr(value, "name", None)
                    if isinstance(name, _STRING_TYPES) and name:
                        names.add(_norm(name).strip())
                        for token in _norm(name).replace("-", " ").split():
                            names.add(token)
                except Exception:
                    continue
        except Exception:
            pass
        return names

    def _is_character_stat(path, kind, group, counts, char_names):
        if kind != "int" or group != "Other" or "." in path:
            return False
        if counts.get(path, 0) < _PROFILE_MIN:
            return False
        if _CHARACTER_RE.match(path):
            return True
        return _norm(path) in char_names

    def _entry(path, value, counts=None, char_names=None):
        kind = _type_name(value)
        group = classify(path, kind)
        tags = []
        if counts is not None and _is_character_stat(
                path, kind, group, counts, char_names or set()):
            group = "Relationship"
            tags = ["love", "relationship", "character"]
        return {
            "path": path,
            "type": kind,
            "group": group,
            "tags": tags,
            "display": _display_safe(value),
            "editable": kind in ("bool", "int", "float", "str"),
        }

    def discover():
        """Store variables + simple object attributes (one level)."""
        entries = []
        try:
            store_dict = dict(vars(store))
        except Exception:
            return entries
        counts = profile_counts()
        char_names = _character_names(store_dict)
        for name in sorted(store_dict.keys()):
            try:
                if not isinstance(name, _STRING_TYPES):
                    continue
                if name.startswith("_") or name in _SKIP_NAMES:
                    continue
                value = store_dict[name]
                if isinstance(value, _types.ModuleType):
                    continue
                # Internal namespaces (achievement, audio, build...) and ours.
                if type(value).__name__ == "StoreModule":
                    continue
                if getattr(type(value), "__module__", "").startswith("renpy."):
                    # Game list/dict are RevertableList/Dict: keep them.
                    if not isinstance(value, (_LIST, _TUPLE, _DICT, _SET,
                                               frozenset)):
                        continue
                if callable(value):
                    continue
                if _is_simple(value) or _type_name(value) in ("list", "dict",
                                                              "set"):
                    entries.append(_entry(name, value, counts, char_names))
                elif hasattr(value, "__dict__"):
                    attrs = vars(value)
                    added = False
                    for attr in sorted(attrs.keys()):
                        if not isinstance(attr, _STRING_TYPES):
                            continue
                        if attr.startswith("_"):
                            continue
                        attr_value = attrs[attr]
                        if callable(attr_value):
                            continue
                        if _is_simple(attr_value):
                            entries.append(_entry(name + "." + attr,
                                                  attr_value,
                                                  counts, char_names))
                            added = True
                    if not added:
                        entries.append(_entry(name, value, counts,
                                              char_names))
                else:
                    entries.append(_entry(name, value, counts, char_names))
            except Exception:
                # One strange game object must not take the panel down.
                continue
        entries.sort(key=lambda e: e["path"].lower())
        return entries

    # ---------- metadata cache (values are always read fresh) ----------

    _SIMPLE_EXACT = (bool, float) + _INT_TYPES

    def _invalidate_cache():
        _state.cache_meta = None
        _state.cache_fp = None

    def _fingerprint():
        try:
            d = vars(store)
            return (frozenset(d.keys()),
                    tuple((k, id(v)) for k, v in d.items()
                          if type(v) not in _SIMPLE_EXACT
                          and not isinstance(v, _STRING_TYPES)))
        except Exception:
            return None

    def _discover_meta():
        fp = _fingerprint()
        if (_state.cache_meta is not None and fp is not None
                and fp == _state.cache_fp):
            return _state.cache_meta
        meta = []
        for entry in discover():
            meta.append({
                "path": entry["path"],
                "type": entry["type"],
                "group": entry["group"],
                "tags": entry.get("tags", []),
                "editable": entry["editable"],
                "haystack": _norm(entry["path"] + " " + entry["group"]
                                  + " " + " ".join(entry.get("tags", []))),
            })
        _state.cache_meta = meta
        _state.cache_fp = fp
        return meta

    def _matches(entry, query):
        words = _norm(query).strip().split()
        if not words:
            return True
        haystack = entry.get("haystack")
        if haystack is None:
            haystack = _norm(entry["path"] + " " + entry["group"] + " "
                             + " ".join(entry.get("tags", [])))
        for word in words:
            if word not in haystack:
                return False
        return True

    def visible_entries(search="", group="All"):
        _ensure_state()
        words = _norm(search).strip().split()
        player = safe_settings().get("mode") == "player"
        result = []
        for entry in _discover_meta():
            if group != "All" and entry["group"] != group:
                continue
            if player:
                if not entry["editable"]:
                    continue
                if entry["group"] in ("Other", "Text"):
                    continue
            haystack = entry["haystack"]
            ok = True
            for word in words:
                if word not in haystack:
                    ok = False
                    break
            if ok:
                result.append(dict(entry))  # copy: display never enters cache
        # Fresh display only for the rendered rows (screen cap is 100).
        for entry in result[:100]:
            try:
                value = get_path(entry["path"])
            except Exception:
                _invalidate_cache()
                entry["display"] = "<gone>"
                continue
            if _type_name(value) != entry["type"]:
                _invalidate_cache()  # type changed (load/rollback)
            entry["display"] = _display_safe(value)
        return result

    def safe_visible_entries(search="", group="All"):
        try:
            return visible_entries(search, group)
        except Exception:
            return []

    # ---------- safe read/edit ----------

    def get_path(path):
        parts = path.split(".")
        if len(parts) == 1:
            return getattr(store, parts[0])
        obj = getattr(store, parts[0])
        return getattr(obj, parts[1])

    def _set_path(path, value):
        parts = path.split(".")
        if len(parts) == 1:
            setattr(store, parts[0], value)
        else:
            obj = getattr(store, parts[0])
            setattr(obj, parts[1], value)

    def _validate(old, new):
        kind = _type_name(old)
        if kind == "bool":
            if not isinstance(new, bool):
                raise ValueError("expected bool")
        elif kind == "int":
            if isinstance(new, bool) or not isinstance(new, _INT_TYPES):
                raise ValueError("expected int")
        elif kind == "float":
            if isinstance(new, bool) or not isinstance(
                    new, _INT_TYPES + (float,)):
                raise ValueError("expected float")
            new = float(new)
            if _math.isinf(new) or _math.isnan(new):
                raise ValueError("expected a finite float")
        elif kind == "str":
            if not isinstance(new, _STRING_TYPES):
                raise ValueError("expected str")
        else:
            raise ValueError("type not editable yet: " + kind)
        return new

    def _retain():
        # An edit made during a line/menu may not enter the save, because
        # Ren'Py saves the state at the start of the current statement.
        try:
            _exports.retain_after_load()
        except Exception:
            pass

    def _set_msg(text):
        try:
            store._modlab_msg = text
        except Exception:
            pass

    _UI_ACTIONS = set([
        "toggle_panel", "open_panel", "close_panel", "set_tab", "set_group",
        "clear_search", "add", "toggle", "begin_edit", "cancel_edit",
        "save_edit", "toggle_watch", "ask_jump", "confirm_yes", "confirm_no",
        "undo", "clear_history", "toggle_setting", "set_setting",
        "make_backup", "export_diagnostic",
    ])

    def _ui(name, *args):
        # Only door for screen actions. ALWAYS returns None: returning the
        # edited value would let an open choice menu below read it as the
        # chosen option index (IndexError/TypeError in Menu.execute).
        try:
            if name in _UI_ACTIONS:
                fn = globals().get(name)
                if fn is not None:
                    fn(*args)
        except Exception as e:
            _set_msg("Error: " + str(e))
            _restart()
        return None

    def _restart():
        try:
            _exports.restart_interaction()
        except Exception:
            pass

    def edit(path, new_value):
        _ensure_state()
        old = get_path(path)
        new_value = _validate(old, new_value)
        if safe_settings().get("auto_backup") and not _state.backup_done:
            try:
                copied = make_backup()
            except Exception as e:
                # A real backup failure blocks the edit. No save at all
                # only warns: there is nothing to protect yet.
                _set_msg("Backup failed, edit cancelled: " + str(e))
                _restart()
                raise ValueError("backup failed: " + str(e))
            if not copied:
                _set_msg("Warning: no save found to back up before editing.")
        _set_path(path, new_value)
        _retain()
        _state.history.append({
            "path": path, "old": old, "new": new_value,
            "label": _state.current_label, "ts": int(_time.time()),
            "ctx": _state.context_id,
        })
        del _state.history[:-200]
        save_state()
        _restart()
        return new_value

    def add(path, delta):
        try:
            return edit(path, get_path(path) + delta)
        except Exception as e:
            _set_msg("Edit failed for " + path + ": " + str(e))
            _restart()
            return None

    def toggle(path):
        try:
            return edit(path, not get_path(path))
        except Exception as e:
            _set_msg("Toggle failed for " + path + ": " + str(e))
            _restart()
            return None

    def undo():
        _ensure_state()
        if not _state.history:
            _set_msg("Nothing to undo.")
            _restart()
            return None
        last = _state.history[-1]
        if not isinstance(last, _DICT) or "path" not in last \
                or "old" not in last:
            _state.history.pop()
            _set_msg("Discarded a malformed history entry.")
            save_state()
            _restart()
            return None
        if last.get("ctx") != _state.context_id:
            # History from another save/session must not write here.
            _set_msg("Undo blocked: that edit belongs to another "
                     "save/session. Clear history to start fresh.")
            _restart()
            return None
        try:
            current = get_path(last["path"])
            value = _validate(current, last["old"])
        except Exception as e:
            _set_msg("Undo blocked for " + str(last.get("path"))
                     + ": " + str(e))
            _restart()
            return None
        _state.history.pop()
        _set_path(last["path"], value)
        _retain()
        _set_msg("Undid edit to " + last["path"] + ".")
        save_state()
        _restart()
        return last

    def clear_history():
        del _state.history[:]
        save_state()
        _restart()

    def history_lines():
        lines = []
        try:
            entries = list(reversed(_state.history))
        except Exception:
            return lines
        for h in entries:
            try:
                if not isinstance(h, _DICT):
                    continue
                lines.append(str(h.get("path", "?")) + ": "
                             + _display_safe(h.get("old")) + " -> "
                             + _display_safe(h.get("new")))
            except Exception:
                continue
        return lines

    def parse_value(path, text):
        old = get_path(path)
        kind = _type_name(old)
        text = text.strip()
        if kind == "int":
            return int(text)
        if kind == "float":
            value = float(text.replace(",", "."))
            if _math.isinf(value) or _math.isnan(value):
                raise ValueError("use a finite number")
            return value
        if kind == "bool":
            low = _norm(text)
            if low in ("true", "yes", "1", "on"):
                return True
            if low in ("false", "no", "0", "off"):
                return False
            raise ValueError("use true/false")
        if kind == "str":
            return text
        raise ValueError("type not editable yet: " + kind)

    def begin_edit(path):
        store._modlab_editing = path
        try:
            store._modlab_edit_text = str(get_path(path))
        except Exception:
            store._modlab_edit_text = ""
        _set_msg("")
        _restart()

    def cancel_edit():
        store._modlab_editing = None
        store._modlab_edit_text = ""
        _restart()

    def save_edit():
        path = getattr(store, "_modlab_editing", None)
        if not path or not isinstance(path, _STRING_TYPES):
            return False
        try:
            value = parse_value(path, getattr(store, "_modlab_edit_text", ""))
            edit(path, value)
        except Exception as e:
            _set_msg("Invalid value for " + path + ": " + str(e))
            _restart()
            return False
        store._modlab_editing = None
        store._modlab_edit_text = ""
        _set_msg(path + " updated.")
        _restart()
        return True

    # ---------- backup, labels, watch, settings ----------

    def make_backup():
        # Backup by FILE COPY of the newest save, never renpy.save() during
        # an interaction: saving through the engine mid-menu can corrupt
        # the choice state. Returns False when there is no save to copy;
        # raises when a copy was attempted and failed.
        savedir = getattr(config, "savedir", None)
        if not savedir or not _os.path.isdir(savedir):
            _set_msg("Backup: save folder not found.")
            return False
        candidates = [f for f in _glob.glob(_os.path.join(savedir, "*.save"))
                      if not _os.path.basename(f).startswith(
                          ("modlab-backup", "modlab_backup"))]
        if not candidates:
            _set_msg("Backup: no save found to copy.")
            return False
        newest = max(candidates, key=lambda f: _os.path.getmtime(f))
        dest = _os.path.join(
            savedir,
            "modlab-backup-%d.save" % int(_time.time() * 1000))
        _shutil.copyfile(newest, dest)
        _state.backup_done = True
        _set_msg("Backup copied from " + _os.path.basename(newest)
                 + " to " + _os.path.basename(dest) + ".")
        return True

    def labels():
        if _state.cache_labels is None:
            try:
                found = sorted([l for l in _exports.get_all_labels()
                                if isinstance(l, _STRING_TYPES)
                                and not l.startswith("_")])
            except Exception:
                found = []
            _state.cache_labels = [(l, _norm(l)) for l in found]
        return [l for l, _n in _state.cache_labels]

    def visible_labels(search=""):
        query = _norm(search).strip()
        labels()  # fills the cache
        return [l for l, n in _state.cache_labels
                if not query or query in n][:200]

    def safe_visible_labels(search=""):
        try:
            return visible_labels(search)
        except Exception:
            return []

    def ask_jump(label):
        store._modlab_confirm = {"action": "jump", "label": label}
        _restart()

    def confirm_no():
        store._modlab_confirm = None
        _restart()

    def confirm_yes():
        confirm = ui_state()["confirm"]
        store._modlab_confirm = None
        if not confirm:
            return False
        if confirm.get("action") == "jump":
            try:
                make_backup()
            except Exception as e:
                _set_msg("Backup failed, jump cancelled: " + str(e))
                _restart()
                return False
            close_panel()
            _exports.jump(confirm["label"])
            return True
        return False

    def toggle_watch(path):
        _ensure_state()
        if path in _state.watch:
            _state.watch.remove(path)
        else:
            _state.watch.append(path)
        save_state()
        _restart()

    def safe_watch_paths():
        try:
            return [w for w in _state.watch
                    if isinstance(w, _STRING_TYPES)]
        except Exception:
            return []

    def watch_entries():
        _ensure_state()
        result = []
        for path in safe_watch_paths():
            try:
                result.append({"path": path,
                               "display": _display_safe(get_path(path))})
            except Exception:
                result.append({"path": path, "display": "<gone>"})
        return result

    def set_setting(key, value):
        _ensure_state()
        if key in ("show_button", "show_watch", "auto_backup"):
            value = bool(value)
        elif key == "mode" and value not in ("lab", "player"):
            return
        _state.settings[key] = value
        save_state()
        _restart()

    def toggle_setting(key):
        set_setting(key, not safe_settings().get(key))

    def set_tab(tab):
        store._modlab_tab = tab
        _set_msg("")
        _restart()

    def set_group(group):
        store._modlab_group = group
        _restart()

    def clear_search():
        store._modlab_search = ""
        _restart()

    def yes_no_label(prefix, value):
        return prefix + ("Yes" if value else "No")

    def mode_label():
        mode = safe_settings().get("mode")
        return "Mode: " + ("Lab" if mode == "lab" else "Player") \
            + " (tap to switch)"

    # ---------- sanitized UI state for the screen ----------
    # UI variables live in the store (inputs need them) and therefore in
    # saves. Anything malformed coming back from a save is reset here,
    # before the screen renders: render must never crash.

    _TABS = ("vars", "watch", "labels", "history", "config")

    def ui_state():
        state = {"open": False, "tab": "vars", "search": "", "group": "All",
                 "editing": None, "edit_text": "", "confirm": None,
                 "msg": ""}
        try:
            _ensure_state()
            if isinstance(getattr(store, "_modlab_open", False), bool):
                state["open"] = store._modlab_open
            else:
                store._modlab_open = False
            tab = getattr(store, "_modlab_tab", "vars")
            if tab in _TABS:
                state["tab"] = tab
            else:
                store._modlab_tab = "vars"
            search = getattr(store, "_modlab_search", "")
            if isinstance(search, _STRING_TYPES):
                state["search"] = search
            else:
                store._modlab_search = ""
            group = getattr(store, "_modlab_group", "All")
            if group in GROUPS:
                state["group"] = group
            else:
                store._modlab_group = "All"
            editing = getattr(store, "_modlab_editing", None)
            if editing is None or isinstance(editing, _STRING_TYPES):
                state["editing"] = editing
            else:
                store._modlab_editing = None
            edit_text = getattr(store, "_modlab_edit_text", "")
            if isinstance(edit_text, _STRING_TYPES):
                state["edit_text"] = edit_text
            else:
                store._modlab_edit_text = ""
            confirm = getattr(store, "_modlab_confirm", None)
            if (isinstance(confirm, _DICT)
                    and confirm.get("action") == "jump"
                    and isinstance(confirm.get("label"), _STRING_TYPES)):
                state["confirm"] = confirm
            elif confirm is not None:
                store._modlab_confirm = None
            msg = getattr(store, "_modlab_msg", "")
            if isinstance(msg, _STRING_TYPES):
                state["msg"] = msg
            else:
                store._modlab_msg = ""
        except Exception:
            pass
        return state

    # ---------- export diagnostic ----------

    def export_diagnostic():
        data = {
            "modlab_version": VERSION,
            "config_name": getattr(config, "name", None),
            "config_version": getattr(config, "version", None),
            "labels": labels(),
            "variables": discover(),
            "menus": [],
        }
        try:
            import renpy.display.screen as _scr
            data["screens"] = sorted(_scr.screens.keys())
        except Exception as e:
            data["screens_error"] = str(e)
        try:
            for stmt in renpy.game.script.all_stmts:
                if type(stmt).__name__ != "Menu":
                    continue
                try:
                    items = []
                    for item in stmt.items:
                        effects = []
                        block = item[2] if len(item) > 2 else None
                        if block:
                            for sub in block:
                                code = getattr(sub, "code", None)
                                src = getattr(code, "source", None) \
                                    if code else None
                                if src:
                                    effects.append(src)
                                elif type(sub).__name__ == "Jump":
                                    effects.append(
                                        "Jump " + str(getattr(sub, "target",
                                                              "")))
                                elif type(sub).__name__ == "Call":
                                    effects.append(
                                        "Call " + str(getattr(sub, "label",
                                                              "")))
                        items.append({
                            "choice": item[0],
                            "condition": item[1] if len(item) > 1 else None,
                            "effects": effects,
                        })
                    data["menus"].append({
                        "file": getattr(stmt, "filename", None),
                        "line": getattr(stmt, "linenumber", None),
                        "items": items,
                    })
                except Exception:
                    continue
        except Exception as e:
            data["menus_error"] = str(e)
        path = None
        for folder in (getattr(config, "basedir", None),
                       getattr(config, "savedir", None)):
            if not folder:
                continue
            candidate = _os.path.join(folder, "modlab-diagnostic.json")
            try:
                with open(candidate, "w") as f:
                    _json.dump(_plain(data), f, ensure_ascii=True, indent=1)
                path = candidate
                break
            except Exception:
                continue
        if path:
            _set_msg("Diagnostic exported: " + _os.path.basename(path))
        else:
            _set_msg("Diagnostic export failed: no writable folder.")
        _restart()
        return path

    # ---------- panel and hooks ----------

    def open_panel():
        _ensure_state()
        _invalidate_cache()
        _install_hooks()
        store._modlab_open = True
        _restart()

    def close_panel():
        store._modlab_open = False
        store._modlab_confirm = None
        _restart()

    def toggle_panel():
        if ui_state()["open"]:
            close_panel()
        else:
            open_panel()

    _old_label_callback = [None]

    def _label_callback(name, abnormal):
        _state.current_label = name
        _invalidate_cache()
        old = _old_label_callback[0]
        if old is not None and old is not _label_callback:
            try:
                old(name, abnormal)
            except Exception:
                pass

    def _install_hooks():
        # Idempotent: a game (or another mod) that reassigns
        # overlay_screens / label_callback after our init must not make
        # the panel silently disappear.
        try:
            screens = config.overlay_screens
            if isinstance(screens, (_LIST, _TUPLE)):
                if "modlab_overlay" not in screens:
                    if isinstance(screens, _TUPLE):
                        config.overlay_screens = list(screens) \
                            + ["modlab_overlay"]
                    else:
                        screens.append("modlab_overlay")
        except Exception:
            pass
        try:
            current = getattr(config, "label_callback", None)
            if current is not _label_callback:
                _old_label_callback[0] = current
                config.label_callback = _label_callback
        except Exception:
            pass

    def _after_load():
        # New save context: history/backup from before must not leak in,
        # and UI state saved inside the game save starts closed.
        try:
            _state.context_seq += 1
            _state.context_id = "ctx-%d-%d" % (_state.context_seq,
                                               int(_time.time()))
            _state.backup_done = False
            _invalidate_cache()
            store._modlab_open = False
            store._modlab_confirm = None
            store._modlab_editing = None
            _install_hooks()
        except Exception:
            pass

    def _register_callback(list_name, fn):
        try:
            callbacks = getattr(config, list_name, None)
            if isinstance(callbacks, _LIST) and fn not in callbacks:
                callbacks.append(fn)
        except Exception:
            pass

    _install_hooks()
    _register_callback("start_callbacks", _install_hooks)
    _register_callback("after_load_callbacks", _after_load)
    load_state()

screen modlab_overlay():
    zorder 900
    style_prefix "modlab"

    $ _s = modlab.ui_state()
    $ _settings = modlab.safe_settings()
    $ _sw = config.screen_width
    $ _sh = config.screen_height
    $ _pw = min(1180, int(_sw * 0.96))
    $ _ph = min(1100, int(_sh * 0.94)) if _sh > _sw else min(680, int(_sh * 0.94))
    $ _scale = max(0.85, min(1.05, _sw / 900.0)) if _sh > _sw else max(0.72, min(1.1, min(_sw / 1280.0, _sh / 720.0)))
    $ _fs = int(24 * _scale)
    $ _fs_small = int(20 * _scale)
    $ _fs_title = int(32 * _scale)
    $ _narrow = _pw < 820
    $ _list_h = max(180, _ph - int(300 * _scale))

    key "alt_K_m" action Function(modlab._ui, "toggle_panel")

    if _settings.get("show_button", True):
        textbutton "MODLAB":
            align (0.0, 0.0)
            text_size _fs_small
            action Function(modlab._ui, "toggle_panel")

    if not _s["open"] and _settings.get("show_watch", True) and modlab.safe_watch_paths():
        frame:
            align (1.0, 0.0)
            background "#101418cc"
            padding (14, 10)
            vbox:
                spacing 2
                for _w in modlab.watch_entries():
                    text (_w["path"] + ": " + _w["display"]) size _fs_small color "#9fd8c9" substitute False

    if _s["open"]:
        frame:
            modal True
            align (0.5, 0.5)
            xsize _pw
            ysize _ph
            background "#101418f5"
            padding (24, 18)
            vbox:
                spacing int(10 * _scale)
                hbox:
                    spacing 16
                    text "ModLab Universal" size _fs_title color "#ffffff"
                    text modlab.VERSION size _fs_small color "#8a94a6"
                    textbutton "Close" text_size _fs action Function(modlab._ui, "close_panel")
                hbox:
                    spacing 8
                    for _tab, _label in [("vars", "Variables"), ("watch", "Watch"), ("labels", "Labels"), ("history", "History"), ("config", "Config")]:
                        textbutton modlab.escape_text(_label):
                            text_size _fs
                            text_color ("#2ef2a0" if _s["tab"] == _tab else "#ffffff")
                            action Function(modlab._ui, "set_tab", _tab)
                hbox:
                    spacing 10
                    text "Search:" size _fs color "#ffffff"
                    input value VariableInputValue("_modlab_search") color "#ffd479" size _fs xminimum int(_pw * 0.38)
                    textbutton "clear" text_size _fs_small action Function(modlab._ui, "clear_search")
                if _s["msg"]:
                    text _s["msg"] size _fs_small color "#ffd479" substitute False

                if _s["tab"] == "vars":
                    $ _entries = modlab.safe_visible_entries(_s["search"], _s["group"])
                    $ _watch_paths = modlab.safe_watch_paths()
                    if _narrow:
                        hbox:
                            spacing 6
                            for _g in modlab.GROUPS[:4]:
                                textbutton modlab.escape_text(_g):
                                    text_size _fs_small
                                    text_color ("#2ef2a0" if _s["group"] == _g else "#ffffff")
                                    action Function(modlab._ui, "set_group", _g)
                        hbox:
                            spacing 6
                            for _g in modlab.GROUPS[4:]:
                                textbutton modlab.escape_text(_g):
                                    text_size _fs_small
                                    text_color ("#2ef2a0" if _s["group"] == _g else "#ffffff")
                                    action Function(modlab._ui, "set_group", _g)
                    else:
                        hbox:
                            spacing 6
                            for _g in modlab.GROUPS:
                                textbutton modlab.escape_text(_g):
                                    text_size _fs_small
                                    text_color ("#2ef2a0" if _s["group"] == _g else "#ffffff")
                                    action Function(modlab._ui, "set_group", _g)
                    text (str(len(_entries)) + " variables (showing up to 100, refine the search) - mode " + str(_settings.get("mode")) + " - current label: " + str(modlab.get_current_label())) size _fs_small color "#9fd8c9" substitute False
                    if _s["editing"]:
                        hbox:
                            spacing 10
                            text ("Edit " + _s["editing"] + ":") size _fs color "#ffffff" substitute False
                            input value VariableInputValue("_modlab_edit_text") color "#ffd479" size _fs xminimum int(_pw * 0.28)
                            textbutton "Save" text_size _fs action Function(modlab._ui, "save_edit")
                            textbutton "Cancel" text_size _fs action Function(modlab._ui, "cancel_edit")
                    side "c r":
                        xsize (_pw - 48)
                        ysize _list_h
                        viewport id "modlab_vars":
                            xsize (_pw - 92)
                            mousewheel True
                            draggable True
                            vbox:
                                spacing 6
                                for _e in _entries[:100]:
                                    hbox:
                                        spacing 10
                                        text modlab.escape_text(_e["path"]) size _fs color "#ffffff" xminimum int(_pw * 0.30)
                                        text _e.get("display", "") size _fs color "#ffd479" xminimum int(_pw * 0.20) substitute False
                                        if not _narrow:
                                            text modlab.escape_text(_e["group"]) size _fs_small color "#8a94a6" xminimum int(_pw * 0.13)
                                        if _e["type"] in ("int", "float"):
                                            if not _narrow:
                                                textbutton "-10" text_size _fs_small action Function(modlab._ui, "add", _e["path"], -10)
                                            textbutton "-1" text_size _fs_small action Function(modlab._ui, "add", _e["path"], -1)
                                            textbutton "+1" text_size _fs_small action Function(modlab._ui, "add", _e["path"], 1)
                                            if not _narrow:
                                                textbutton "+10" text_size _fs_small action Function(modlab._ui, "add", _e["path"], 10)
                                            textbutton "edit" text_size _fs_small action Function(modlab._ui, "begin_edit", _e["path"])
                                        elif _e["type"] == "bool":
                                            textbutton "toggle" text_size _fs_small action Function(modlab._ui, "toggle", _e["path"])
                                        elif _e["type"] == "str":
                                            textbutton "edit" text_size _fs_small action Function(modlab._ui, "begin_edit", _e["path"])
                                        else:
                                            text "read-only" size _fs_small color "#8a94a6"
                                        textbutton ("unpin" if _e["path"] in _watch_paths else "pin") text_size _fs_small action Function(modlab._ui, "toggle_watch", _e["path"])
                        vbar value YScrollValue("modlab_vars")

                elif _s["tab"] == "watch":
                    text "Pinned variables show in the corner of the screen during the game." size _fs_small color "#9fd8c9"
                    side "c r":
                        xsize (_pw - 48)
                        ysize _list_h
                        viewport id "modlab_watch":
                            xsize (_pw - 92)
                            mousewheel True
                            draggable True
                            vbox:
                                spacing 6
                                for _w in modlab.watch_entries():
                                    hbox:
                                        spacing 12
                                        text modlab.escape_text(_w["path"]) size _fs color "#ffffff" xminimum int(_pw * 0.34)
                                        text _w["display"] size _fs color "#ffd479" xminimum int(_pw * 0.24) substitute False
                                        textbutton "remove" text_size _fs_small action Function(modlab._ui, "toggle_watch", _w["path"])
                                if not modlab.safe_watch_paths():
                                    text "Nothing pinned yet. Use the pin button in the Variables tab." size _fs color "#8a94a6"
                        vbar value YScrollValue("modlab_watch")

                elif _s["tab"] == "labels":
                    $ _labels = modlab.safe_visible_labels(_s["search"])
                    text (str(len(_labels)) + " labels - current: " + str(modlab.get_current_label()) + " - jumping backs up first") size _fs_small color "#9fd8c9" substitute False
                    side "c r":
                        xsize (_pw - 48)
                        ysize _list_h
                        viewport id "modlab_labels":
                            xsize (_pw - 92)
                            mousewheel True
                            draggable True
                            vbox:
                                spacing 6
                                for _l in _labels:
                                    hbox:
                                        spacing 12
                                        text modlab.escape_text(_l) size _fs color "#ffffff" xminimum int(_pw * 0.55)
                                        textbutton "jump" text_size _fs_small action Function(modlab._ui, "ask_jump", _l)
                        vbar value YScrollValue("modlab_labels")

                elif _s["tab"] == "history":
                    $ _lines = modlab.history_lines()
                    text (str(len(_lines)) + " edits recorded (kept between sessions)") size _fs_small color "#9fd8c9" substitute False
                    side "c r":
                        xsize (_pw - 48)
                        ysize _list_h
                        viewport id "modlab_history":
                            xsize (_pw - 92)
                            mousewheel True
                            draggable True
                            vbox:
                                spacing 6
                                for _line in _lines:
                                    text _line size _fs color "#ffffff" substitute False
                                if not _lines:
                                    text "No edits yet." size _fs color "#8a94a6"
                        vbar value YScrollValue("modlab_history")
                    hbox:
                        spacing 14
                        textbutton "Undo last" text_size _fs action Function(modlab._ui, "undo")
                        textbutton "Clear history" text_size _fs action Function(modlab._ui, "clear_history")

                elif _s["tab"] == "config":
                    vbox:
                        spacing int(12 * _scale)
                        textbutton modlab.escape_text(modlab.yes_no_label("Show MODLAB button: ", _settings.get("show_button"))) text_size _fs action Function(modlab._ui, "toggle_setting", "show_button")
                        textbutton modlab.escape_text(modlab.yes_no_label("Watch in screen corner: ", _settings.get("show_watch"))) text_size _fs action Function(modlab._ui, "toggle_setting", "show_watch")
                        textbutton modlab.escape_text(modlab.yes_no_label("Auto-backup before first edit: ", _settings.get("auto_backup"))) text_size _fs action Function(modlab._ui, "toggle_setting", "auto_backup")
                        textbutton modlab.escape_text(modlab.mode_label()) text_size _fs action Function(modlab._ui, "set_setting", "mode", "player" if _settings.get("mode") == "lab" else "lab")
                        textbutton "Back up save now" text_size _fs action Function(modlab._ui, "make_backup")
                        textbutton "Export diagnostic (JSON)" text_size _fs action Function(modlab._ui, "export_diagnostic")
                        text "No network, no embedded fonts. Settings and history live in the game save folder (modlab.json)." size _fs_small color "#8a94a6"

    if _s["confirm"]:
        frame:
            modal True
            align (0.5, 0.5)
            xsize min(640, int(_sw * 0.9))
            background "#1d2733f8"
            padding (26, 22)
            vbox:
                spacing 16
                text ("Jump to label " + _s["confirm"]["label"] + "?") size _fs color "#ffffff" substitute False
                text "A save backup is made first. The story continues from that label." size _fs_small color "#9fd8c9"
                hbox:
                    spacing 16
                    textbutton "Yes, jump" text_size _fs action Function(modlab._ui, "confirm_yes")
                    textbutton "No" text_size _fs action Function(modlab._ui, "confirm_no")

style modlab_button_text:
    color "#ffffff"
    hover_color "#2ef2a0"

style modlab_button:
    background "#1d2733"
    hover_background "#2a3a4d"
    padding (12, 7)
