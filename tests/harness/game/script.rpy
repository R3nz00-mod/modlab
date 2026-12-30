# Generic synthetic CI harness for ModLab Universal.
# No real game names, saves, or extracted scripts. The edition under test
# is copied in as game/zz_modlab.rpy by CI (exact install name).
# Python 2/3 compatible so the Ren'Py 7.8.7 leg can lint/compile/run it;
# the native testsuite at the bottom only runs on Ren'Py 8.5+.


default money = 150
default love_points = 3
default route_unlocked = False
default hero = {"stats": {"love": 5, "name": "Ana"}, "flags": [True, False]}
default patreon_tier = 0

image bg ci = Solid("#243447")

screen say(who, what):
    window:
        xalign 0.5
        yalign 0.95
        xsize 1100
        ysize 110
        vbox:
            if who:
                text who
            text what id "what"

screen choice(items):
    vbox:
        xalign 0.5
        yalign 0.45
        spacing 16
        for caption, action, chosen in items:
            textbutton caption:
                xalign 0.5
                action action

screen main_menu():
    tag menu
    frame:
        xalign 0.5
        yalign 0.5
        vbox:
            spacing 16
            text "ModLab CI Harness"
            textbutton "Start" action Start()

init python:
    import json as _ci_json
    import os as _ci_os
    import traceback as _ci_tb

    def ci_selftest():
        checks = {}
        errors = []

        def check(name, fn):
            try:
                checks[name] = bool(fn())
            except Exception as e:
                checks[name] = False
                errors.append(name + ": " + repr(e) + "\n" + _ci_tb.format_exc())

        entries = modlab.discover()
        paths = dict((e["path"], e) for e in entries)

        check("discovers_money",
              lambda: "money" in paths and paths["money"]["editable"])
        check("discovers_bool",
              lambda: paths.get("route_unlocked", {}).get("type") == "bool")
        check("entitlement_not_listed",
              lambda: "patreon_tier" not in paths)
        check("search_money",
              lambda: "money" in [e["path"] for e in
                                  modlab.visible_entries("money", "All")])

        def _edit_money():
            modlab.add("money", 50)
            return store.money == 200 and type(store.money) is int
        check("edits_int_type_preserved", _edit_money)

        def _undo_money():
            modlab.undo()
            return store.money == 150 and type(store.money) is int
        check("undo_restores", _undo_money)

        result = {
            "checks": checks,
            "errors": errors,
            "total": len(checks),
            "passed": sum(1 for v in checks.values() if v),
        }
        path = _ci_os.path.join(config.basedir, "ci-selftest-result.json")
        with open(path, "w") as f:
            _ci_json.dump(result, f, indent=1, default=str)
        return result

label main_menu:
    $ renpy.jump_out_of_context("start")

label start:
    scene bg ci
    if _ci_os.environ.get("MODLAB_AUTOTEST"):
        $ _ci_result = ci_selftest()
        $ renpy.quit()
    "Panel test scene."
    menu:
        "Choice A":
            $ love_points += 1
            "Picked A."
        "Choice B":
            "Picked B."
    "End of harness scene."
    return

# Native testcases (Ren'Py 8.5+ only; the 7.8.7 leg never runs `test`).
# Real clicks only in live-menu cases, never direct action calls.
testsuite modlab:
    before testcase:
        run Jump("start")
        advance until screen "modlab_choice"

    testcase choice_flow_consumes_once:
        assert eval (love_points == 3)
        click "Choice A"
        advance until "Picked A."
        assert eval (love_points == 4)

    testcase edit_over_open_choice:
        assert screen "modlab_choice"
        run Function(modlab.add, "money", 50)
        assert eval (money == 200)
        assert eval (type(money) is int)
        assert screen "modlab_choice"
        click "Choice B"
        advance until "Picked B."
        assert eval (money == 200)
