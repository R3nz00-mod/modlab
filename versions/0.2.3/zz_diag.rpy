# zz_diag.rpy - Diagnostico universal Ren'Py (ModLab)
# Uso: soltar na pasta game/ de qualquer jogo Ren'Py e abrir o jogo.
# Gera diag_modlab.json na pasta do jogo e na pasta de saves.
# Botao DIAG no canto superior direito gera de novo (ex.: depois de carregar save).
# Sem rede. So leitura: nao altera variavel, save nem arquivo do jogo.
# Para remover: apagar zz_diag.rpy e zz_diag.rpyc.

init -999 python in diaglab:
    import json as _json
    import os as _os
    import sys as _sys
    import traceback as _tb

    import renpy.config as _config
    import renpy.exports as _exports
    import renpy.store as _store

    VERSION = "1.1"
    _done_auto = [False]

    def _safe(fn, default=None):
        try:
            return fn()
        except Exception:
            return default

    def _type_name(value):
        if isinstance(value, bool):
            return "bool"
        if isinstance(value, int):
            return "int"
        if isinstance(value, float):
            return "float"
        try:
            if isinstance(value, basestring):
                return "str"
        except NameError:
            if isinstance(value, str):
                return "str"
        name = type(value).__name__
        if name in ("RevertableList", "list"):
            return "list"
        if name in ("RevertableDict", "dict"):
            return "dict"
        if name in ("RevertableSet", "set"):
            return "set"
        return name

    def _short(value, limit=120):
        try:
            text = repr(value)
        except Exception:
            return "<erro ao ler>"
        if len(text) > limit:
            text = text[:limit] + "..."
        return text

    def _describe(value):
        kind = _type_name(value)
        info = {"type": kind}
        if kind in ("bool", "int", "float", "str"):
            info["value"] = _short(value)
        elif kind == "dict":
            keys = _safe(lambda: sorted([str(k) for k in value.keys()])[:80], [])
            info["keys"] = keys
            info["size"] = _safe(lambda: len(value), None)
            # Amostra: subchaves dos primeiros valores dict (ex.: char_stats)
            sample = {}
            for key in keys[:12]:
                sub = _safe(lambda k=key: value.get(k), None)
                if _type_name(sub) == "dict":
                    sample[key] = _safe(
                        lambda s=sub: sorted([str(k) for k in s.keys()])[:40], [])
                elif _type_name(sub) in ("bool", "int", "float", "str"):
                    sample[key] = _short(sub, 60)
            if sample:
                info["sample"] = sample
        elif kind in ("list", "set"):
            info["size"] = _safe(lambda: len(value), None)
            info["sample"] = _safe(
                lambda: [_short(v, 60) for v in list(value)[:10]], [])
        else:
            attrs = _safe(lambda: sorted(
                [a for a in dir(value) if not a.startswith("_")])[:60], [])
            if attrs:
                info["attrs"] = attrs
        return info

    def _store_vars():
        result = {}
        try:
            items = list(vars(_store).items())
        except Exception:
            return result
        for name, value in items:
            if name.startswith("_"):
                continue
            mod = getattr(type(value), "__module__", "") or ""
            if mod.startswith("renpy.") and _type_name(value) not in (
                    "list", "dict", "set"):
                continue
            if _type_name(value) in ("module", "function", "type",
                                     "StoreModule", "MultiPersistent"):
                continue
            result[name] = _safe(lambda v=value: _describe(v),
                                 {"type": "erro"})
        return result

    def _persistent_vars():
        result = {}
        persistent = _safe(lambda: _store.persistent, None)
        if persistent is None:
            return result
        data = _safe(lambda: vars(persistent), {})
        for name, value in data.items():
            if name.startswith("_"):
                continue
            result[name] = _safe(lambda v=value: _describe(v),
                                 {"type": "erro"})
        return result

    def _menus():
        menus = []
        script = _safe(lambda: __import__("renpy.game", fromlist=["game"]).script,
                       None)
        stmts = _safe(lambda: list(script.all_stmts), []) if script else []
        for node in stmts:
            if type(node).__name__ != "Menu":
                continue
            choices = []
            for item in _safe(lambda n=node: list(n.items), []):
                label = item[0] if len(item) > 0 else ""
                condition = item[1] if len(item) > 1 else None
                block = item[2] if len(item) > 2 else None
                effects = []
                for stmt in (block or [])[:6]:
                    code = _safe(lambda s=stmt: s.code.source, None)
                    if code:
                        effects.append(_short(code.strip(), 200))
                    elif type(stmt).__name__ == "Jump":
                        effects.append("jump " + str(
                            _safe(lambda s=stmt: s.target, "?")))
                    elif type(stmt).__name__ == "Call":
                        effects.append("call " + str(
                            _safe(lambda s=stmt: s.label, "?")))
                choices.append({
                    "text": _short(label, 160),
                    "condition": _short(condition, 160) if condition else None,
                    "effects": effects,
                })
            menus.append({
                "file": _safe(lambda n=node: n.filename, None),
                "line": _safe(lambda n=node: getattr(n, "linenumber",
                                getattr(n, "lineno", None)), None),
                "choices": choices,
            })
        return menus

    def collect():
        data = {
            "diag_version": VERSION,
            "game": {
                "name": _safe(lambda: _config.name),
                "version": _safe(lambda: _config.version),
                "screen": [_safe(lambda: _config.screen_width),
                           _safe(lambda: _config.screen_height)],
                "basedir": _safe(lambda: _config.basedir),
                "savedir": _safe(lambda: _config.savedir),
                "gamedir": _safe(lambda: _config.gamedir),
            },
            "renpy_version": _safe(lambda: str(__import__(
                "renpy", fromlist=["version"]).version)),
            "python_version": _sys.version,
            "current_label": _safe(lambda: _exports.get_current_label()),
            "labels": _safe(lambda: sorted(_exports.get_all_labels()), []),
            "screens": _safe(lambda: sorted(
                __import__("renpy.display.screen",
                           fromlist=["screen"]).screens.keys()), []),
            "store_vars": _store_vars(),
            "persistent_vars": _persistent_vars(),
            "menus": _menus(),
        }
        data["counts"] = {
            "labels": len(data["labels"]),
            "screens": len(data["screens"]),
            "store_vars": len(data["store_vars"]),
            "persistent_vars": len(data["persistent_vars"]),
            "menus": len(data["menus"]),
            "choices": sum(len(m["choices"]) for m in data["menus"]),
        }
        return data

    def write():
        data = collect()
        written = []
        for folder in (_safe(lambda: _config.basedir),
                       _safe(lambda: _config.savedir)):
            if not folder:
                continue
            path = _os.path.join(folder, "diag_modlab.json")
            try:
                with open(path, "w") as f:
                    _json.dump(data, f, ensure_ascii=False, indent=1,
                               default=str)
                written.append(path)
            except Exception:
                pass
        return written

    def write_and_notify():
        try:
            written = write()
            msg = "Diagnostico salvo: " + (written[0] if written else "FALHOU")
        except Exception:
            msg = "Diagnostico falhou: " + _tb.format_exc()[-300:]
        _safe(lambda: _exports.notify(msg))
        # Retorno SEMPRE None: retorno de Function vira retorno da interacao
        # e um menu de choice interpreta como indice da opcao.
        return None

    def _auto():
        if _done_auto[0]:
            return
        _done_auto[0] = True
        try:
            write()
        except Exception:
            pass

    try:
        if "diaglab_overlay" not in _config.overlay_screens:
            _config.overlay_screens.append("diaglab_overlay")
    except Exception:
        pass
    try:
        if _auto not in _config.start_callbacks:
            _config.start_callbacks.append(_auto)
    except Exception:
        pass

screen diaglab_overlay():
    key "alt_K_d" action Function(diaglab.write_and_notify)
    textbutton "DIAG":
        align (1.0, 0.0)
        xoffset -8
        yoffset 8
        text_size 20
        text_color "#ffd479"
        action Function(diaglab.write_and_notify)
