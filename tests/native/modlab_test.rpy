# Native testcases (Ren'Py 8.5+ only). Kept OUT of the harness game/
# folder so the Ren'Py 7.8.7 leg never parses testsuite syntax it does
# not know; CI copies this file into tests/harness/game/ only for the
# native-test step on 8.5+ legs.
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
