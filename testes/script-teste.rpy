# Projeto sintetico de teste do ModLab Universal (etapas 0 e 1)
# Variaveis de todos os tipos que a v1 precisa descobrir/editar.
# Parametros por ambiente: MODLAB_TEST_W/H/TAB/SEARCH/SHOT/JUMP

init python:
    import os as _os_env
    config.name = "ModLab Teste Sintetico"
    config.version = "0.2"
    config.screen_width = int(_os_env.environ.get("MODLAB_TEST_W", "1280"))
    config.screen_height = int(_os_env.environ.get("MODLAB_TEST_H", "720"))
    config.save_directory = "ModLabTesteSintetico-0001"

    class Heroi(object):
        def __init__(self):
            self.trust = 10
            self.attraction = 5
            self.lust = 0
            self.nome = "Rafael"

default money = 150
default love_points = 3
default dia = 1
default nome_jogador = "Jogador Teste"
default rota_desbloqueada = False
default inventario = ["chave", "mapa"]
default stats = {"forca": 3, "carisma": 7}
default game = Heroi()
default persistent.modlab_teste = 7

image bg teste = Solid("#243447")

init python:
    import json as _json
    import os as _os

    def modlab_selftest():
        checks = {}
        errors = []

        def check(name, fn):
            try:
                checks[name] = bool(fn())
            except Exception as e:
                checks[name] = False
                errors.append(name + ": " + repr(e))

        entries = modlab.discover()
        paths = dict((e["path"], e) for e in entries)

        # Etapa 0 (regressao)
        check("descobre_money", lambda: "money" in paths and paths["money"]["editable"])
        check("descobre_atributo_objeto", lambda: "game.trust" in paths)
        check("descobre_bool", lambda: paths.get("rota_desbloqueada", {}).get("type") == "bool")
        check("lista_somente_leitura", lambda: "inventario" in paths and not paths["inventario"]["editable"])
        check("dict_somente_leitura", lambda: "stats" in paths and not paths["stats"]["editable"])
        check("ignora_internos", lambda: "config" not in paths and "renpy" not in paths and not any(k.startswith(("achievement.", "build.", "modlab.")) for k in paths))

        # Etapa 1: busca com sinonimos e grupos
        def _search_paths(query, group="Todos"):
            return [e["path"] for e in modlab.visible_entries(query, group)]
        check("busca_dinheiro_acha_money", lambda: "money" in _search_paths("dinheiro"))
        check("busca_amor_acha_love", lambda: "love_points" in _search_paths("amor"))
        check("busca_confianca_sem_acento", lambda: "game.trust" in _search_paths("confianca"))
        check("grupo_dinheiro", lambda: _search_paths("", "Dinheiro") == ["money"])
        check("grupo_relacionamento", lambda: "game.trust" in _search_paths("", "Relacionamento"))
        check("classifica_flags", lambda: paths["rota_desbloqueada"]["group"] == "Flags")

        # Edicao, desfazer, backup automatico
        def _edit_money():
            modlab.add("money", 50)
            return store.money == 200
        check("edita_int", _edit_money)
        def _backup_file():
            import glob as _g
            return len(_g.glob(config.savedir + "/modlab-backup-*.save")) >= 1
        check("backup_automatico_na_1a_edicao", _backup_file)

        def _undo_money():
            modlab.undo()
            return store.money == 150
        check("desfazer_restaura", _undo_money)

        def _edit_object():
            modlab.add("game.trust", 5)
            return store.game.trust == 15
        check("edita_atributo_objeto", _edit_object)
        check("alterna_bool", lambda: modlab.toggle("rota_desbloqueada") is True)

        def _invalid_edit():
            try:
                modlab.edit("money", "abc")
                return False
            except ValueError:
                return store.money == 150
        check("rejeita_tipo_invalido", _invalid_edit)

        # Edicao de valor exato e de texto (fluxo da tela)
        def _exact_edit():
            modlab.begin_edit("money")
            store._modlab_edit_text = "500"
            return modlab.save_edit() and store.money == 500
        check("edita_valor_exato", _exact_edit)

        def _exact_invalid():
            modlab.begin_edit("money")
            store._modlab_edit_text = "abc"
            ok = modlab.save_edit()
            modlab.cancel_edit()
            return (not ok) and store.money == 500
        check("valor_exato_invalido_mantem", _exact_invalid)

        def _text_edit():
            modlab.begin_edit("nome_jogador")
            store._modlab_edit_text = "Rafael Teste"
            return modlab.save_edit() and store.nome_jogador == "Rafael Teste"
        check("edita_texto", _text_edit)

        # Watch + config + historico persistentes
        def _watch_persist():
            if "money" not in modlab.get_watch():
                modlab.toggle_watch("money")
            with open(modlab._state_path(), "r") as f:
                data = _json.load(f)
            return "money" in data.get("watch", [])
        check("watch_persiste_json", _watch_persist)

        def _history_persist():
            before = len(modlab.get_history())
            del modlab.get_history()[:]
            modlab.load_state()
            return len(modlab.get_history()) == before and before >= 4
        check("historico_persiste_json", _history_persist)

        def _config_persist():
            modlab.set_setting("show_watch", False)
            modlab.get_settings()["show_watch"] = True
            modlab.load_state()
            return modlab.get_settings().get("show_watch") is False
        check("config_persiste_json", _config_persist)
        modlab.set_setting("show_watch", True)

        def _mode_jogador():
            modlab.set_setting("mode", "jogador")
            visible = [e["path"] for e in modlab.visible_entries("", "Todos")]
            modlab.set_setting("mode", "lab")
            return "money" in visible and "inventario" not in visible and "nome_jogador" not in visible
        check("modo_jogador_filtra", _mode_jogador)

        # Labels e diagnostico
        check("lista_labels", lambda: "start" in modlab.labels() and "cena_teste" in modlab.labels())

        def _diagnostic():
            path = modlab.export_diagnostic()
            with open(path, "r") as f:
                data = _json.load(f)
            return ("cena_teste" in data["labels"] and len(data["variables"]) >= 10
                    and len(data["menus"]) >= 1)
        check("exporta_diagnostico", _diagnostic)

        check("backup_manual", lambda: modlab.make_backup())
        check("ui_retorna_none", lambda: modlab._ui("add", "money", 0) is None)

        result = {
            "checks": checks,
            "errors": errors,
            "total": len(checks),
            "passed": sum(1 for v in checks.values() if v),
            "discovered": sorted(paths.keys()),
            "labels": modlab.labels(),
            "history_len": len(modlab.get_history()),
        }
        path = _os.path.join(config.basedir, "resultado-etapa1.json")
        with open(path, "w") as f:
            _json.dump(result, f, ensure_ascii=False, indent=1, default=str)
        return result

label main_menu:
    $ renpy.jump_out_of_context("start")

label start:
    scene bg teste
    if _os.environ.get("MODLAB_TEST_JUMP"):
        $ modlab.ask_jump("cena_teste")
        $ modlab.confirm_yes()
        "Nao deveria chegar aqui."
    $ _resultado = modlab_selftest()
    $ store._modlab_tab = _os.environ.get("MODLAB_TEST_TAB", "vars")
    $ store._modlab_search = _os.environ.get("MODLAB_TEST_SEARCH", "")
    $ modlab.open_panel()
    pause 1.0
    $ renpy.screenshot(_os.path.join(config.basedir, _os.environ.get("MODLAB_TEST_SHOT", "painel-etapa1.png")))
    $ renpy.quit()

label cena_teste:
    if _os.environ.get("MODLAB_TEST_JUMP"):
        python:
            with open(_os.path.join(config.basedir, "jump-ok.json"), "w") as _f:
                _json.dump({"jump": "ok", "money": money}, _f)
            renpy.quit()
    menu:
        "Escolha de teste para o diagnostico:"
        "Opcao A":
            $ money += 10
        "Opcao B":
            $ love_points += 1
    return
