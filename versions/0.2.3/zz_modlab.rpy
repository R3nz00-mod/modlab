# ModLab Universal - cheat universal Ren'Py do Laboratorio de Mods
# Etapa 1: nucleo (abas, busca com sinonimos, grupos, edicao exata/texto,
# historico/config/watch persistentes, layout responsivo, exportar diagnostico)
# Clean-room: codigo original, sem rede, sem fontes embutidas.
# Compativel com Ren'Py 7 (Python 2) e 8 (Python 3): sem f-strings.

default _modlab_open = False
default _modlab_tab = "vars"
default _modlab_search = ""
default _modlab_group = "Todos"
default _modlab_editing = None
default _modlab_edit_text = ""
default _modlab_confirm = None
default _modlab_msg = ""

init 999 python in modlab:
    import types as _types
    import json as _json
    import os as _os
    import time as _time
    import shutil as _shutil
    import glob as _glob
    import renpy
    import renpy.exports as _exports
    store = renpy.store
    config = renpy.config

    try:
        _STRING_TYPES = basestring  # Python 2 / Ren'Py 7
    except NameError:
        _STRING_TYPES = str  # Python 3 / Ren'Py 8

    try:
        import builtins as _builtins
    except ImportError:
        import __builtin__ as _builtins
    _LIST = _builtins.list
    _DICT = _builtins.dict
    _SET = _builtins.set
    _TUPLE = _builtins.tuple

    VERSION = "0.2.3"

    import sys as _sys
    _state = _sys.modules.get("_modlab_state")
    if _state is None:
        _state = _types.ModuleType("_modlab_state")
        _state.history = []
        _state.watch = []
        _state.settings = {
            "show_button": True,
            "show_watch": True,
            "auto_backup": True,
            "mode": "lab",  # "lab" (tudo) ou "jogador" (so stats reconhecidos)
        }
        _state.backup_done = False
        _state.current_label = None
        _state.loaded = False
        _sys.modules["_modlab_state"] = _state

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
        # Internos do Ren'Py que moram no store e nao sao variaveis do jogo.
        "PY2", "basestring", "unicode", "define", "library", "style",
        "nvl_list", "nvl_variant", "default_transition", "mouse_visible",
        "save_name", "suppress_overlay", "absolute_import", "division",
        "print_function", "unicode_literals", "with_statement",
    ])

    GROUPS = ["Todos", "Dinheiro", "Relacionamento", "Tempo", "Progresso",
              "Flags", "Texto", "Outros"]

    _GROUP_KEYWORDS = [
        ("Dinheiro", ["money", "cash", "coin", "gold", "dollar", "price",
                      "custo", "preco", "salary", "wage", "bank", "wallet", "argent"]),
        ("Relacionamento", ["love", "affection", "trust", "attraction",
                            "lust", "romance", "relationship", "heart", "friendship",
                            "hostility", "submission", "romance",
                            "friendship", "coracao", "confianca"]),
        ("Tempo", ["day", "dia", "time", "hour", "hora", "week", "semana",
                   "month", "mes", "year", "ano", "date", "clock"]),
        ("Progresso", ["progress", "progresso", "level", "nivel", "xp",
                       "exp", "score", "points", "pontos", "stage",
                       "chapter", "capitulo", "quest", "mission", "act",
                       "ato", "turn", "turno"]),
    ]

    # Busca em PT-BR acha variavel em ingles (e vice-versa pelo grupo).
    _SYNONYMS = {
        "dinheiro": ["money", "cash", "coin", "gold", "dollar", "bank", "wallet", "argent"],
        "grana": ["money", "cash"],
        "ouro": ["gold", "coin"],
        "amor": ["love", "affection", "romance", "heart"],
        "confianca": ["trust"],
        "atracao": ["attraction"],
        "desejo": ["lust"],
        "amizade": ["friendship", "affection"],
        "hostilidade": ["hostility", "anger"],
        "submissao": ["submission"],
        "dia": ["day"],
        "hora": ["hour", "time"],
        "tempo": ["time", "day", "hour"],
        "nome": ["name", "nome"],
        "rota": ["route", "path"],
        "forca": ["strength", "str", "power"],
        "nivel": ["level", "lvl"],
        "pontos": ["points", "score"],
        "progresso": ["progress"],
        "capitulo": ["chapter"],
        "inventario": ["inventory", "items"],
        "vida": ["health", "hp", "life"],
        "energia": ["energy", "stamina"],
    }

    _ACCENTS = {
        u"á": "a", u"à": "a", u"â": "a", u"ã": "a", u"é": "e", u"ê": "e",
        u"í": "i", u"ó": "o", u"ô": "o", u"õ": "o", u"ú": "u", u"ç": "c",
    }

    def _norm(text):
        try:
            text = text.lower()
        except Exception:
            return ""
        for accented, plain in _ACCENTS.items():
            text = text.replace(accented, plain)
        return text

    # ---------- estado persistente (historico/config/watch) ----------

    def _state_path():
        try:
            base = config.savedir
        except Exception:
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
            with open(path, "w") as f:
                _json.dump(data, f, ensure_ascii=True, indent=1, default=str)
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
                del _state.history[:]
                _state.history.extend(data["history"])
            if isinstance(data.get("watch"), _LIST):
                del _state.watch[:]
                _state.watch.extend([w for w in data["watch"]
                                     if isinstance(w, _STRING_TYPES)])
            if isinstance(data.get("settings"), _DICT):
                for key in list(_state.settings.keys()):
                    if key in data["settings"]:
                        _state.settings[key] = data["settings"][key]
        except Exception:
            return False
        return True

    def _ensure_state():
        if not _state.loaded:
            load_state()

    # ---------- descoberta e classificacao ----------

    def _type_name(value):
        if isinstance(value, bool):
            return "bool"
        if isinstance(value, int):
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

    def _display(value):
        try:
            text = repr(value)
        except Exception:
            text = "<erro ao ler>"
        if len(text) > 60:
            text = text[:57] + "..."
        # Escapa colchetes/chaves para o texto da tela nao interpretar tags.
        return text.replace("[", "[[").replace("{", "{{")

    def escape_text(text):
        # Para montar texto de tela por concatenacao: [ e { viram literais.
        return str(text).replace("[", "[[").replace("{", "{{")

    def _is_simple(value):
        return _type_name(value) in ("bool", "int", "float", "str")

    def classify(path, kind):
        tokens = _norm(path).replace(".", "_").split("_")
        for group, keywords in _GROUP_KEYWORDS:
            for token in tokens:
                if token in keywords:
                    return group
        if kind == "bool":
            return "Flags"
        if kind == "str":
            return "Texto"
        return "Outros"

    def _entry(path, value):
        kind = _type_name(value)
        return {
            "path": path,
            "type": kind,
            "group": classify(path, kind),
            "display": _display(value),
            "editable": kind in ("bool", "int", "float", "str"),
        }

    def discover():
        """Lista variaveis do store + atributos simples de objetos (1 nivel)."""
        entries = []
        try:
            store_dict = dict(vars(store))
        except Exception:
            return entries
        for name in sorted(store_dict.keys()):
            if name.startswith("_") or name in _SKIP_NAMES:
                continue
            try:
                value = store_dict[name]
            except Exception:
                continue
            if isinstance(value, _types.ModuleType):
                continue
            # Namespaces internos (achievement, audio, build...) e o nosso.
            if type(value).__name__ == "StoreModule":
                continue
            if getattr(type(value), "__module__", "").startswith("renpy."):
                # Lista/dict de jogo sao RevertableList/Dict: nao filtrar.
                if not isinstance(value, (_LIST, _TUPLE, _DICT, _SET, frozenset)):
                    continue
            if callable(value):
                continue
            try:
                if _is_simple(value) or _type_name(value) in ("list", "dict", "set"):
                    entries.append(_entry(name, value))
                elif hasattr(value, "__dict__"):
                    attrs = vars(value)
                    added = False
                    for attr in sorted(attrs.keys()):
                        if attr.startswith("_"):
                            continue
                        attr_value = attrs[attr]
                        if callable(attr_value):
                            continue
                        if _is_simple(attr_value):
                            entries.append(_entry(name + "." + attr, attr_value))
                            added = True
                    if not added:
                        entries.append(_entry(name, value))
                else:
                    entries.append(_entry(name, value))
            except Exception:
                # Um objeto estranho do jogo nao derruba o painel inteiro.
                continue
        entries.sort(key=lambda e: e["path"].lower())
        return entries

    def _matches(entry, query):
        query = _norm(query).strip()
        if not query:
            return True
        haystack = _norm(entry["path"] + " " + entry["group"])
        for word in query.split():
            if word in haystack:
                continue
            synonyms = _SYNONYMS.get(word, [])
            if any(s in haystack for s in synonyms):
                continue
            return False
        return True

    def visible_entries(search="", group="Todos"):
        _ensure_state()
        result = []
        for entry in discover():
            if group != "Todos" and entry["group"] != group:
                continue
            if _state.settings.get("mode") == "jogador":
                if not entry["editable"]:
                    continue
                if entry["group"] in ("Outros", "Texto"):
                    continue
            if not _matches(entry, search):
                continue
            result.append(entry)
        return result

    # ---------- leitura/edicao segura ----------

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
                raise ValueError("esperado bool")
        elif kind == "int":
            if isinstance(new, bool) or not isinstance(new, int):
                raise ValueError("esperado int")
        elif kind == "float":
            if isinstance(new, bool) or not isinstance(new, (int, float)):
                raise ValueError("esperado float")
            new = float(new)
        elif kind == "str":
            if not isinstance(new, _STRING_TYPES):
                raise ValueError("esperado str")
        else:
            raise ValueError("tipo nao editavel na v1: " + kind)
        return new

    def _ui(name, *args):
        # Unica porta das acoes de tela. Retorna SEMPRE None: se retornasse o
        # valor editado, um menu de choice aberto embaixo interpretaria o
        # retorno como indice da opcao (IndexError/TypeError no Menu).
        try:
            fn = globals().get(name)
            if fn is not None:
                fn(*args)
        except Exception as e:
            try:
                store._modlab_msg = "Erro: " + str(e)
            except Exception:
                pass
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
        if _state.settings.get("auto_backup") and not _state.backup_done:
            try:
                make_backup()
            except Exception:
                pass
        _set_path(path, new_value)
        _state.history.append({
            "path": path, "old": old, "new": new_value,
            "label": _state.current_label, "ts": int(_time.time()),
        })
        save_state()
        _restart()
        return new_value

    def add(path, delta):
        try:
            return edit(path, get_path(path) + delta)
        except Exception as e:
            store._modlab_msg = "Erro ao editar " + path + ": " + str(e)
            _restart()
            return None

    def toggle(path):
        try:
            return edit(path, not get_path(path))
        except Exception as e:
            store._modlab_msg = "Erro ao alternar " + path + ": " + str(e)
            _restart()
            return None

    def undo():
        _ensure_state()
        if not _state.history:
            return None
        last = _state.history.pop()
        try:
            _set_path(last["path"], last["old"])
        except Exception:
            _state.history.append(last)
            raise
        save_state()
        _restart()
        return last

    def clear_history():
        del _state.history[:]
        save_state()
        _restart()

    def parse_value(path, text):
        old = get_path(path)
        kind = _type_name(old)
        text = text.strip()
        if kind == "int":
            return int(text)
        if kind == "float":
            return float(text.replace(",", "."))
        if kind == "bool":
            low = _norm(text)
            if low in ("true", "sim", "1", "ligado", "on"):
                return True
            if low in ("false", "nao", "0", "desligado", "off"):
                return False
            raise ValueError("use sim/nao")
        if kind == "str":
            return text
        raise ValueError("tipo nao editavel: " + kind)

    def begin_edit(path):
        store._modlab_editing = path
        try:
            store._modlab_edit_text = str(get_path(path))
        except Exception:
            store._modlab_edit_text = ""
        store._modlab_msg = ""
        _restart()

    def cancel_edit():
        store._modlab_editing = None
        store._modlab_edit_text = ""
        _restart()

    def save_edit():
        path = getattr(store, "_modlab_editing", None)
        if not path:
            return False
        try:
            value = parse_value(path, getattr(store, "_modlab_edit_text", ""))
            edit(path, value)
        except Exception as e:
            store._modlab_msg = "Valor inválido para " + path + ": " + str(e)
            _restart()
            return False
        store._modlab_editing = None
        store._modlab_edit_text = ""
        store._modlab_msg = path + " atualizado."
        _restart()
        return True

    # ---------- backup, labels, watch, config ----------

    def make_backup():
        # Backup por COPIA DE ARQUIVO do save mais recente, nunca renpy.save()
        # durante a interacao: salvar pelo motor no meio de um menu/choice
        # pode corromper o estado da choice (IndexError no Menu.execute).
        savedir = config.savedir
        candidates = [f for f in _glob.glob(_os.path.join(savedir, "*.save"))
                      if "modlab-backup" not in _os.path.basename(f)]
        if not candidates:
            store._modlab_msg = "Backup: nenhum save encontrado para copiar."
            return False
        newest = max(candidates, key=lambda f: _os.path.getmtime(f))
        dest = _os.path.join(
            savedir, "modlab-backup-%d.save" % int(_time.time()))
        _shutil.copyfile(newest, dest)
        _state.backup_done = True
        store._modlab_msg = "Backup copiado: " + _os.path.basename(dest)
        return True

    def labels():
        try:
            return sorted([l for l in _exports.get_all_labels()
                           if not l.startswith("_")])
        except Exception:
            return []

    def visible_labels(search=""):
        query = _norm(search).strip()
        return [l for l in labels() if not query or query in _norm(l)][:200]

    def ask_jump(label):
        store._modlab_confirm = {"action": "jump", "label": label}
        _restart()

    def confirm_no():
        store._modlab_confirm = None
        _restart()

    def confirm_yes():
        confirm = getattr(store, "_modlab_confirm", None)
        store._modlab_confirm = None
        if not confirm:
            return False
        if confirm.get("action") == "jump":
            try:
                make_backup()
            except Exception:
                pass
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

    def watch_entries():
        _ensure_state()
        result = []
        for path in _state.watch:
            try:
                result.append({"path": path, "display": _display(get_path(path))})
            except Exception:
                result.append({"path": path, "display": "<sumiu>"})
        return result

    def set_setting(key, value):
        _ensure_state()
        _state.settings[key] = value
        save_state()
        _restart()

    def toggle_setting(key):
        set_setting(key, not _state.settings.get(key))

    def set_tab(tab):
        store._modlab_tab = tab
        store._modlab_msg = ""
        _restart()

    def set_group(group):
        store._modlab_group = group
        _restart()

    def clear_search():
        store._modlab_search = ""
        _restart()

    # ---------- exportar diagnostico (ponte para a v2) ----------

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
                if type(stmt).__name__ == "Menu":
                    items = []
                    for item in stmt.items:
                        effects = []
                        block = item[2] if len(item) > 2 else None
                        if block:
                            for sub in block:
                                code = getattr(sub, "code", None)
                                src = getattr(code, "source", None) if code else None
                                if src:
                                    effects.append(src)
                                elif type(sub).__name__ in ("Jump", "Call"):
                                    effects.append(type(sub).__name__ + " " +
                                                   str(getattr(sub, "label", "")))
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
        except Exception as e:
            data["menus_error"] = str(e)
        path = _os.path.join(config.basedir, "modlab-diagnostico.json")
        with open(path, "w") as f:
            _json.dump(data, f, ensure_ascii=True, indent=1, default=str)
        store._modlab_msg = "Diagnóstico exportado: modlab-diagnostico.json"
        _restart()
        return path

    # ---------- painel ----------

    def open_panel():
        _ensure_state()
        store._modlab_open = True
        _restart()

    def close_panel():
        store._modlab_open = False
        store._modlab_confirm = None
        _restart()

    def toggle_panel():
        if getattr(store, "_modlab_open", False):
            close_panel()
        else:
            open_panel()

    def _label_callback(name, abnormal):
        _state.current_label = name
        if _old_label_callback is not None:
            try:
                _old_label_callback(name, abnormal)
            except Exception:
                pass

    _old_label_callback = getattr(config, "label_callback", None)
    config.label_callback = _label_callback

    if "modlab_overlay" not in config.overlay_screens:
        config.overlay_screens.append("modlab_overlay")

    load_state()

screen modlab_overlay():
    zorder 900
    style_prefix "modlab"

    $ _ensure = modlab._ensure_state()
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

    if modlab.get_settings().get("show_button", True):
        textbutton "MODLAB":
            align (0.0, 0.0)
            text_size _fs_small
            action Function(modlab._ui, "toggle_panel")

    if not _modlab_open and modlab.get_settings().get("show_watch", True) and modlab.get_watch():
        frame:
            align (1.0, 0.0)
            background "#101418cc"
            padding (14, 10)
            vbox:
                spacing 2
                for _w in modlab.watch_entries():
                    text (modlab.escape_text(_w["path"]) + ": " + _w["display"]) size _fs_small color "#9fd8c9"

    if _modlab_open:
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
                    textbutton "Fechar" text_size _fs action Function(modlab._ui, "close_panel")
                hbox:
                    spacing 8
                    for _tab, _label in [("vars", "Variáveis"), ("watch", "Watch"), ("labels", "Labels"), ("history", "Histórico"), ("config", "Config")]:
                        textbutton _label:
                            text_size _fs
                            text_color ("#2ef2a0" if _modlab_tab == _tab else "#ffffff")
                            action Function(modlab._ui, "set_tab", _tab)
                hbox:
                    spacing 10
                    text "Buscar:" size _fs color "#ffffff"
                    input value VariableInputValue("_modlab_search") color "#ffd479" size _fs xminimum int(_pw * 0.38)
                    textbutton "limpar" text_size _fs_small action Function(modlab._ui, "clear_search")
                if _modlab_msg:
                    text _modlab_msg size _fs_small color "#ffd479"

                if _modlab_tab == "vars":
                    $ _entries = modlab.visible_entries(_modlab_search, _modlab_group)
                    if _narrow:
                        hbox:
                            spacing 6
                            for _g in modlab.GROUPS[:4]:
                                textbutton _g:
                                    text_size _fs_small
                                    text_color ("#2ef2a0" if _modlab_group == _g else "#ffffff")
                                    action Function(modlab._ui, "set_group", _g)
                        hbox:
                            spacing 6
                            for _g in modlab.GROUPS[4:]:
                                textbutton _g:
                                    text_size _fs_small
                                    text_color ("#2ef2a0" if _modlab_group == _g else "#ffffff")
                                    action Function(modlab._ui, "set_group", _g)
                    else:
                        hbox:
                            spacing 6
                            for _g in modlab.GROUPS:
                                textbutton _g:
                                    text_size _fs_small
                                    text_color ("#2ef2a0" if _modlab_group == _g else "#ffffff")
                                    action Function(modlab._ui, "set_group", _g)
                    text (str(len(_entries)) + " variáveis (mostrando até 100, refine a busca) · modo " + str(modlab.get_settings().get("mode")) + " · label atual: " + modlab.escape_text(modlab.get_current_label())) size _fs_small color "#9fd8c9"
                    if _modlab_editing:
                        hbox:
                            spacing 10
                            text ("Editar " + modlab.escape_text(_modlab_editing) + ":") size _fs color "#ffffff"
                            input value VariableInputValue("_modlab_edit_text") color "#ffd479" size _fs xminimum int(_pw * 0.28)
                            textbutton "Salvar" text_size _fs action Function(modlab._ui, "save_edit")
                            textbutton "Cancelar" text_size _fs action Function(modlab._ui, "cancel_edit")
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
                                        text _e["path"] size _fs color "#ffffff" xminimum int(_pw * 0.30)
                                        text _e["display"] size _fs color "#ffd479" xminimum int(_pw * 0.20)
                                        if not _narrow:
                                            text _e["group"] size _fs_small color "#8a94a6" xminimum int(_pw * 0.13)
                                        if _e["type"] in ("int", "float"):
                                            if not _narrow:
                                                textbutton "-10" text_size _fs_small action Function(modlab._ui, "add", _e["path"], -10)
                                            textbutton "-1" text_size _fs_small action Function(modlab._ui, "add", _e["path"], -1)
                                            textbutton "+1" text_size _fs_small action Function(modlab._ui, "add", _e["path"], 1)
                                            if not _narrow:
                                                textbutton "+10" text_size _fs_small action Function(modlab._ui, "add", _e["path"], 10)
                                            textbutton "editar" text_size _fs_small action Function(modlab._ui, "begin_edit", _e["path"])
                                        elif _e["type"] == "bool":
                                            textbutton "alternar" text_size _fs_small action Function(modlab._ui, "toggle", _e["path"])
                                        elif _e["type"] == "str":
                                            textbutton "editar" text_size _fs_small action Function(modlab._ui, "begin_edit", _e["path"])
                                        else:
                                            text "somente leitura" size _fs_small color "#8a94a6"
                                        textbutton ("desfixar" if _e["path"] in modlab.get_watch() else "fixar") text_size _fs_small action Function(modlab._ui, "toggle_watch", _e["path"])
                        vbar value YScrollValue("modlab_vars")

                elif _modlab_tab == "watch":
                    text "Variáveis fixadas aparecem no canto da tela durante o jogo." size _fs_small color "#9fd8c9"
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
                                        text _w["path"] size _fs color "#ffffff" xminimum int(_pw * 0.34)
                                        text _w["display"] size _fs color "#ffd479" xminimum int(_pw * 0.24)
                                        textbutton "remover" text_size _fs_small action Function(modlab._ui, "toggle_watch", _w["path"])
                                if not modlab.get_watch():
                                    text "Nada fixado ainda. Use o botão fixar na aba Variáveis." size _fs color "#8a94a6"
                        vbar value YScrollValue("modlab_watch")

                elif _modlab_tab == "labels":
                    $ _labels = modlab.visible_labels(_modlab_search)
                    text (str(len(_labels)) + " labels · atual: " + modlab.escape_text(modlab.get_current_label()) + " · pular faz backup antes") size _fs_small color "#9fd8c9"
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
                                        text _l size _fs color "#ffffff" xminimum int(_pw * 0.55)
                                        textbutton "pular" text_size _fs_small action Function(modlab._ui, "ask_jump", _l)
                        vbar value YScrollValue("modlab_labels")

                elif _modlab_tab == "history":
                    text (str(len(modlab.get_history())) + " edições registradas (salvas entre sessões)") size _fs_small color "#9fd8c9"
                    side "c r":
                        xsize (_pw - 48)
                        ysize _list_h
                        viewport id "modlab_history":
                            xsize (_pw - 92)
                            mousewheel True
                            draggable True
                            vbox:
                                spacing 6
                                for _h in reversed(modlab.get_history()):
                                    text (modlab.escape_text(_h["path"]) + ": " + modlab.escape_text(_h["old"]) + " -> " + modlab.escape_text(_h["new"])) size _fs color "#ffffff"
                                if not modlab.get_history():
                                    text "Nenhuma edição ainda." size _fs color "#8a94a6"
                        vbar value YScrollValue("modlab_history")
                    hbox:
                        spacing 14
                        textbutton "Desfazer última" text_size _fs action Function(modlab._ui, "undo")
                        textbutton "Limpar histórico" text_size _fs action Function(modlab._ui, "clear_history")

                elif _modlab_tab == "config":
                    vbox:
                        spacing int(12 * _scale)
                        textbutton ("Botão MODLAB na tela: " + ("Sim" if modlab.get_settings().get("show_button") else "Não")) text_size _fs action Function(modlab._ui, "toggle_setting", "show_button")
                        textbutton ("Watch no canto da tela: " + ("Sim" if modlab.get_settings().get("show_watch") else "Não")) text_size _fs action Function(modlab._ui, "toggle_setting", "show_watch")
                        textbutton ("Backup automático antes da 1ª edição: " + ("Sim" if modlab.get_settings().get("auto_backup") else "Não")) text_size _fs action Function(modlab._ui, "toggle_setting", "auto_backup")
                        textbutton ("Modo: " + ("Laboratório" if modlab.get_settings().get("mode") == "lab" else "Jogador") + " (toque para trocar)") text_size _fs action Function(modlab._ui, "set_setting", "mode", "jogador" if modlab._state.settings.get("mode") == "lab" else "lab")
                        textbutton "Fazer backup de save agora" text_size _fs action Function(modlab._ui, "make_backup")
                        textbutton "Exportar diagnóstico (JSON)" text_size _fs action Function(modlab._ui, "export_diagnostic")
                        text "Sem rede, sem fontes embutidas. Configuração e histórico ficam na pasta de saves do jogo (modlab.json)." size _fs_small color "#8a94a6"

    if _modlab_confirm:
        frame:
            modal True
            align (0.5, 0.5)
            xsize min(640, int(_sw * 0.9))
            background "#1d2733f8"
            padding (26, 22)
            vbox:
                spacing 16
                text ("Pular para a label " + modlab.escape_text(_modlab_confirm["label"]) + "?") size _fs color "#ffffff"
                text "Um backup de save é feito antes. A história continua daquela label." size _fs_small color "#9fd8c9"
                hbox:
                    spacing 16
                    textbutton "Sim, pular" text_size _fs action Function(modlab._ui, "confirm_yes")
                    textbutton "Não" text_size _fs action Function(modlab._ui, "confirm_no")

style modlab_button_text:
    color "#ffffff"
    hover_color "#2ef2a0"

style modlab_button:
    background "#1d2733"
    hover_background "#2a3a4d"
    padding (12, 7)
