"""Runs the checks verify.py gives it, in the Python being checked. Not for use on its own.

    python3.14 -I runner.py jobs.json

Prints a JSON list: for each check, a list of problems (empty if it passed).
"""
import ast
import io
import json
import os
import re
import sys
import tempfile
import traceback
from contextlib import redirect_stdout

MARKED = re.compile(r"^(\s*)(.*?)\s+#([>@]) (.*)$")
TARGET = re.compile(r"\s*(?:del\s+)?([A-Za-z_]\w*)")


def last_line(error):
    return traceback.format_exception(error)[-1].strip()


def is_print(stmt):
    try:
        tree = ast.parse(stmt, mode="eval")
    except SyntaxError:
        return None  # a statement, such as an assignment
    call = tree.body
    return isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == "print"


def run(check):
    """Runs one example, with each marked line swapped for a call that records what it gives."""
    seen, expected, lines = {}, {}, []
    for line in check["code"].strip("\n").split("\n"):
        m = MARKED.match(line)
        if not m:
            lines.append(line)
            continue
        indent, stmt, kind, want = m.groups()
        n = len(expected)
        expected[n] = (stmt, want)
        seen[n] = []
        lines.append(f"{indent}__record({n}, {stmt!r}, {kind!r}, globals(), locals())")

    def record(n, stmt, kind, g, l):
        out = io.StringIO()
        value = None
        try:
            with redirect_stdout(out):
                if kind == "@":
                    exec(stmt, g, l)
                    value = repr(eval(TARGET.match(stmt).group(1), g, l))
                elif is_print(stmt) is False:
                    result = eval(stmt, g, l)
                    if result is not None or not out.getvalue():
                        value = repr(result)
                else:
                    exec(stmt, g, l)
        except Exception as error:  # the example shows the error
            value = last_line(error)
        sys.stdout.write(out.getvalue())
        seen[n].append(value if value is not None else out.getvalue().rstrip("\n"))

    problems = []
    namespace = {"__name__": "__main__", "__record": record}
    sys.stdin = io.StringIO(check.get("stdin", ""))
    try:
        with redirect_stdout(io.StringIO()):
            exec(check.get("setup", ""), namespace)
            exec(compile("\n".join(lines), "<example>", "exec"), namespace)
    except Exception as error:
        problems.append(f"raised {last_line(error)}")
    for n, (stmt, want) in expected.items():
        got = ", ".join(seen[n])
        if got == want:
            continue
        if got.startswith(want) and re.match(r"\. Did you mean", got[len(want):]):
            print(f"note: {stmt}  adds {got[len(want):]!r}", file=sys.stderr)
            continue  # a newer Python adds a hint; the sheet shows the message without it
        problems.append(f"{stmt}  expected {want!r}, got {got!r}")
    return problems


def main():
    checks = json.load(open(sys.argv[1]))
    results = []
    start = os.getcwd()
    for check in checks:
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                if check["kind"] == "run":
                    results.append(run(check))
                elif check["kind"] == "compile":
                    try:
                        compile(check["code"], "<answer>", "exec")
                        results.append([])
                    except SyntaxError as error:
                        results.append([f"doesn't compile: {error.msg}"])
                else:  # must be a SyntaxError with this message
                    try:
                        compile(check["code"].strip("\n"), "<example>", "exec")
                        results.append(["compiled, but should be a SyntaxError"])
                    except SyntaxError as error:
                        results.append([] if error.msg == check["expect"] else [f"SyntaxError {error.msg!r}"])
            finally:
                os.chdir(start)
    print(json.dumps(results))


if __name__ == "__main__":
    main()
