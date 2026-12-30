#!/usr/bin/env python3
"""ModLab CI tooling (stdlib only): static invariant check + harness self-test.

Usage:
    python3 tools/modlab_tools.py check
    python3 tools/modlab_tools.py test --sdk <renpy-sdk-dir>

`check` runs static invariants over both editions (zz_modlab.rpy and
support-edition/zz_modlab.rpy). `test` copies each edition into its
synthetic harness under tests/, runs Ren'Py lint and the harness
self-test (MODLAB_AUTOTEST=1), and verifies the result file.
"""
import argparse
import ast
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EDITIONS = [
    ("Standard", ROOT / "zz_modlab.rpy", ROOT / "tests" / "harness"),
    ("Support", ROOT / "support-edition" / "zz_modlab.rpy",
     ROOT / "tests" / "harness-support"),
]
ACTIONS_OK = {"_ui", "NullAction", "Hide", "Show", "ShowMenu", "Return",
              "SetScreenVariable", "ToggleScreenVariable", "i.action", "act"}

STR = re.compile(r"""(?<!\w)([A-Za-z]{0,2})("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(#.*)""")
NETWORK = re.compile(r"\b(?:import|from)\s+(socket|urllib2?|requests|httplib|http|ftplib|subprocess)\b")
EVAL = re.compile(r"(?<![\w.])(eval|exec)\s*\(|renpy\.(?:python\.)?(?:py_eval|py_exec|fetch)\b|os\.system\b")

# Ren'Py proxy style properties: a proxy sets its underlying properties,
# so proxy + underlying in one screen/style statement is a parse error in
# games with config.check_conflicting_properties = True.
PROXY_PROPS = {
    "margin": {"left_margin", "top_margin", "right_margin", "bottom_margin"},
    "xmargin": {"left_margin", "right_margin"},
    "ymargin": {"top_margin", "bottom_margin"},
    "xalign": {"xpos", "xanchor"},
    "yalign": {"ypos", "yanchor"},
    "padding": {"left_padding", "top_padding", "right_padding", "bottom_padding"},
    "xpadding": {"left_padding", "right_padding"},
    "ypadding": {"top_padding", "bottom_padding"},
    "minwidth": {"min_width"},
    "textalign": {"text_align"},
    "slow_speed": {"slow_cps"},
    "left_gutter": {"fore_gutter"},
    "right_gutter": {"aft_gutter"},
    "top_gutter": {"fore_gutter"},
    "bottom_gutter": {"aft_gutter"},
    "left_bar": {"fore_bar"},
    "right_bar": {"aft_bar"},
    "top_bar": {"fore_bar"},
    "bottom_bar": {"aft_bar"},
    "base_bar": {"fore_bar", "aft_bar"},
    "box_spacing": {"spacing"},
    "box_first_spacing": {"first_spacing"},
    "pos": {"xpos", "ypos"},
    "anchor": {"xanchor", "yanchor"},
    "offset": {"xoffset", "yoffset"},
    "align": {"xpos", "ypos", "xanchor", "yanchor"},
    "maximum": {"xmaximum", "ymaximum"},
    "minimum": {"xminimum", "yminimum"},
    "xsize": {"xminimum", "xmaximum"},
    "ysize": {"yminimum", "ymaximum"},
    "xysize": {"xminimum", "xmaximum", "yminimum", "ymaximum"},
    "area": {"xpos", "ypos", "xanchor", "yanchor", "xfill", "yfill",
             "xmaximum", "ymaximum", "xminimum", "yminimum"},
    "xcenter": {"xpos", "xanchor"},
    "ycenter": {"ypos", "yanchor"},
    "xycenter": {"xpos", "ypos", "xanchor", "yanchor"},
}
for _prefix in ("text_", "hover_", "idle_", "selected_", "selected_hover_",
                "selected_idle_", "selected_insensitive_", "insensitive_",
                "activate_", "selected_activate_"):
    for _k, _v in list(PROXY_PROPS.items()):
        if not _k.startswith(("text_", "hover_", "idle_", "selected_",
                              "insensitive_", "activate_")):
            PROXY_PROPS[_prefix + _k] = {_prefix + x for x in _v}
ALL_PROPS = set(PROXY_PROPS) | {x for v in PROXY_PROPS.values() for x in v}


def code_only(line):
    return STR.sub(lambda m: "" if m.group(3) else '""', line)


def blocks(lines, head):
    i = 0
    while i < len(lines):
        m = re.match(head, lines[i])
        if not m:
            i += 1
            continue
        ind, j = len(m.group(1)), i + 1
        while j < len(lines) and (not lines[j].strip()
                                  or lines[j].lstrip().startswith("#")
                                  or len(lines[j]) - len(lines[j].lstrip()) > ind):
            j += 1
        yield i + 1, lines[i + 1:j]
        i = j


def conflicting_props(lines):
    """(line, msg) for incompatible/duplicate props in one screen/style
    statement. Inline props belong to their line; block prop lines
    belong to the enclosing statement. if/else branches are separate
    statements, so alternatives never merge."""
    errors = []
    ranges, i = [], 0
    while i < len(lines):
        if re.match(r"^(screen|style)\s+\w+", lines[i]):
            j = i + 1
            while j < len(lines) and (not lines[j].strip()
                                      or lines[j][0] in " \t"
                                      or lines[j].lstrip().startswith("#")):
                j += 1
            ranges.append((i, j))
            i = j
        else:
            i += 1
    for a, b in ranges:
        stack = []  # [indent, lineno, {prop: lineno}]
        def flush(node):
            names = list(node[2])
            for x in range(len(names)):
                for y in range(x + 1, len(names)):
                    s1 = PROXY_PROPS.get(names[x], {names[x]})
                    s2 = PROXY_PROPS.get(names[y], {names[y]})
                    if s1 & s2:
                        errors.append((node[2][names[y]],
                                      "property %r incompatible with %r "
                                      "(line %d) in one statement"
                                      % (names[y], names[x], node[2][names[x]])))
        for idx in range(a, b):
            raw, n = lines[idx], idx + 1
            if not raw.strip() or raw.lstrip().startswith("#"):
                continue
            indent = len(raw) - len(raw.lstrip())
            code = code_only(raw).strip()
            m = re.match(r"([\w.]+)", code)
            if not m:
                continue
            word = m.group(1)
            while stack and stack[-1][0] >= indent:
                flush(stack.pop())
            if word in ALL_PROPS and stack and not code.endswith(":"):
                parent = stack[-1]
                if word in parent[2]:
                    errors.append((n, "property %r repeated in one statement "
                                     "(line %d)" % (word, parent[2][word])))
                else:
                    parent[2][word] = n
                stack.append([indent, n, {}])
                continue
            node = [indent, n, {}]
            for tm in re.finditer(r"(?<![\w.])([a-z_]+)(?=\s)", code[len(word):]):
                tok = tm.group(1)
                if tok in ALL_PROPS:
                    if tok in node[2]:
                        errors.append((n, "property %r repeated in one "
                                         "statement" % tok))
                    else:
                        node[2][tok] = n
            stack.append(node)
        while stack:
            flush(stack.pop())
    return errors


def check_file(label, path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    errors, warnings = [], []
    for n, msg in conflicting_props(lines):
        errors.append((n, msg))
    for n, raw in enumerate(lines, 1):
        code = code_only(raw)
        if any("f" in m.group(1).lower() for m in STR.finditer(raw) if m.group(2)):
            errors.append((n, "f-string (Python 2/3 compatibility)"))
        if re.search(r"\bnonlocal\b|\byield\s+from\b|\basync\s+def\b", code):
            errors.append((n, "Python-3-only syntax"))
        if NETWORK.search(code):
            errors.append((n, "network/process module import"))
        if EVAL.search(code):
            errors.append((n, "eval/exec/fetch"))
    bare_builtin = re.compile(
        r"(?<![\w.])(chr|len|sum|min|max|int|str|bool|enumerate|any|all|"
        r"getattr|hasattr|list|dict|set|tuple|float|round|sorted|"
        r"reversed|zip|range|abs|isinstance|type|repr|ord|hex)\s*\(")
    icon_glyph = re.compile(
        "[\\u2744\\u25cf\\u2605\\u2606\\u25f7\\u2315\\u25ce\\u270e]"
        "|\\\\u(2744|25cf|2605|2606|25f7|2315|25ce|270e)")
    for start, body in blocks(lines, r"^(\s*)screen\s+\w+"):
        for n, raw in enumerate(body, start + 1):
            s = raw.strip()
            for m in bare_builtin.finditer(code_only(raw)):
                errors.append((n, "bare builtin in screen (use modlab._bi_%s)"
                               % m.group(1)))
            if icon_glyph.search(raw):
                errors.append((n, "icon as special character in screen"))
            if re.match(r"(text|textbutton|label)\b", s):
                for m in STR.finditer(s):
                    if m.group(2) and re.search(r"\[(?!\[)",
                                                m.group(2).replace("[[", "")):
                        errors.append((n, "interpolation [..] in screen text"))
            for m in re.finditer(r"\b(?:action|clicked|alternate)\s+\[?\s*([\w.]+)",
                                 code_only(s)):
                if m.group(1) not in ACTIONS_OK and not (
                        m.group(1) == "Function" and "_ui" in s):
                    errors.append((n, "action outside _ui wrapper: " + m.group(1)))
    funcs = []
    for start, body in blocks(lines, r"^(\s*)(?:init(?:\s+-?\d+)?\s+)?python\b.*:\s*$"):
        try:
            tree = ast.parse(textwrap.dedent("\n".join(body)))
        except SyntaxError as e:
            errors.append((start + (e.lineno or 0), "Python syntax: %s" % e.msg))
            continue
        ast.increment_lineno(tree, start)
        funcs += [f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef)]
    if not any(f.name == "_ui" for f in funcs):
        warnings.append((0, "_ui wrapper function not found"))
    if not re.search(r"shutil\.copy", "\n".join(lines)):
        errors.append((0, "no shutil.copy backup path found"))
    for tag, items in (("ERROR", errors), ("warning", warnings)):
        for n, msg in sorted(set(items)):
            print("%s %s %s:%d %s" % (tag, label, path.name, n, msg))
    print("check %s: %d error(s), %d warning(s)" % (label, len(errors), len(warnings)))
    return not errors


def cmd_check():
    ok = True
    for label, path, _harness in EDITIONS:
        if not path.is_file():
            print("ERROR missing edition file: %s" % path)
            ok = False
            continue
        ok = check_file(label, path) and ok
    return ok


def run(cmd, env_extra=None, timeout=300):
    env = dict(os.environ)
    if env_extra:
        env.update(env_extra)
    p = subprocess.run(cmd, env=env, timeout=timeout,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       errors="replace")
    return p.returncode, p.stdout


def cmd_test(sdk, lint_only=False):
    sdk = Path(sdk).expanduser()
    if not (sdk / "renpy.sh").exists():
        print("SDK not found at %s" % sdk)
        return False
    ok = True
    for label, path, harness in EDITIONS:
        game = harness / "game"
        game.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(path), str(game / "zz_modlab.rpy"))
        for name in ("traceback.txt", "errors.txt", "ci-selftest-result.json"):
            stale = harness / name
            if stale.exists():
                stale.unlink()
        code, out = run(["xvfb-run", "-a", str(sdk / "renpy.sh"),
                         str(harness), "lint", "--error-code"])
        # Known, documented lint warning: the mod intentionally uses
        # init 9999 so its screens register after game styles exist.
        # Any other lint report line fails the job.
        bad = [ln for ln in out.splitlines()
               if re.match(r"game/[^:]+:\d+ ", ln)
               and "init priority (9999)" not in ln]
        # --error-code exits 1 for the allowlisted warning too, so exit
        # code alone is not the verdict. But a parse error or an init
        # crash produces no lint report at all and must fail: require
        # the report header and no traceback.
        if "lint report" not in out or "Traceback" in out:
            bad.append("lint produced no clean report (parse error or "
                       "init crash); see output below")
        print("lint %s: exit %d, %d non-allowlisted report line(s)"
              % (label, code, len(bad)))
        if bad:
            print("\n".join(bad))
            print(out[-2000:])
            ok = False
            continue
        if lint_only:
            continue
        code, out = run(["xvfb-run", "-a", str(sdk / "renpy.sh"), str(harness)],
                        env_extra={"MODLAB_AUTOTEST": "1"})
        result_path = harness / "ci-selftest-result.json"
        if code or not result_path.is_file():
            print("self-test %s FAILED (exit %d, result file %s)"
                  % (label, code, "present" if result_path.is_file() else "missing"))
            print(out[-2000:])
            ok = False
            continue
        result = json.loads(result_path.read_text(encoding="utf-8"))
        print("self-test %s: %d/%d passed"
              % (label, result["passed"], result["total"]))
        if result["passed"] != result["total"] or result["total"] == 0:
            print(json.dumps(result, indent=1)[:2000])
            ok = False
    return ok


def cmd_native_test(sdk, timeout=180):
    """Run the native testsuite (Ren'Py 8.5+) with a log-based verdict.

    Ren'Py 8.5's test framework prints the summary but never quits the
    game (auto-quit after tests arrived in 8.6), so waiting for process
    exit hangs until the job timeout. Verdict rule: once the complete
    summary block is in the log, give the process a short grace period
    to exit on its own, then kill it and judge from the summary --
    Status, case counts, and every expected case name must match.
    No complete summary within the timeout is a failure, never a pass.
    """
    import signal
    import threading
    import time
    sdk = Path(sdk).expanduser()
    harness = ROOT / "tests" / "harness"
    game = harness / "game"
    shutil.copy2(str(ROOT / "zz_modlab.rpy"), str(game / "zz_modlab.rpy"))
    shutil.copy2(str(ROOT / "tests" / "native" / "modlab_test.rpy"),
                 str(game / "zz_ci_test.rpy"))
    expected = [ln.strip() for ln in
                (ROOT / "tests" / "expected-testcases.txt")
                .read_text(encoding="utf-8").splitlines() if ln.strip()]
    proc = subprocess.Popen(
        ["xvfb-run", "-a", str(sdk / "renpy.sh"), str(harness),
         "test", "modlab"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        errors="replace", start_new_session=True)
    chunks = []

    def reader():
        for ln in proc.stdout:
            chunks.append(ln)
            sys.stdout.write(ln)
    t = threading.Thread(target=reader, daemon=True)
    t.start()
    deadline = time.time() + timeout
    summary_at = None
    while time.time() < deadline:
        if proc.poll() is not None:
            break
        if summary_at is None and "Status:" in "".join(chunks):
            summary_at = time.time()
        if summary_at is not None and time.time() - summary_at > 10:
            break
        time.sleep(0.5)
    exited = proc.poll() is not None
    if not exited:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except Exception:
            proc.kill()
    proc.wait()
    t.join(timeout=5)
    out = "".join(chunks)
    m = re.search(r"Test cases\s*:\s*(\d+) \|\s*(\d+) passed \|"
                  r"\s*\d+ xfailed \|\s*(\d+) failed", out)
    status = re.search(r"Status:\s*(PASSED|FAILED)", out)
    missing = [c for c in expected if c not in out]
    print("native-test: process %s, summary %s, cases %s, missing %s"
          % ("exited %d" % proc.returncode if exited else "killed after summary",
             status.group(1) if status else "MISSING",
             m.groups() if m else "MISSING", missing or "none"))
    if not status or not m or missing:
        return False
    total, passed, failed = (int(x) for x in m.groups())
    return (status.group(1) == "PASSED" and failed == 0
            and passed == total == len(expected) and total > 0)


def main():
    ap = argparse.ArgumentParser(description="ModLab CI tooling.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="static invariant checks, both editions")
    t = sub.add_parser("test", help="harness lint + self-test, both editions")
    t.add_argument("--sdk", required=True, help="Ren'Py SDK directory")
    ln = sub.add_parser("lint", help="harness lint --error-code, both editions")
    ln.add_argument("--sdk", required=True, help="Ren'Py SDK directory")
    nt = sub.add_parser("native-test",
                        help="native testsuite, log-based verdict (8.5+)")
    nt.add_argument("--sdk", required=True, help="Ren'Py SDK directory")
    args = ap.parse_args()
    if args.cmd == "check":
        return cmd_check()
    if args.cmd == "native-test":
        return cmd_native_test(args.sdk)
    return cmd_test(args.sdk, lint_only=(args.cmd == "lint"))


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
