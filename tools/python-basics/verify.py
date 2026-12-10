"""Runs every example on the Python Basics sheet, and checks what each line gives.

    python3 tools/python-basics/verify.py                  # python3.14 and python3.15
    python3 tools/python-basics/verify.py python3.13 ...   # these instead
    python3 tools/python-basics/verify.py --shell          # also the venv and pip commands

In build.py, "#> value" after a line is what the line gives, or prints, and "#@ value"
is what the variable at the start of the line holds afterwards. A line run more than
once, as in a loop, gives each value in turn, separated by ", ". An error is given as
its last line, such as "KeyError: 'Bob'".

The examples are the `code` of build.py's entries, which the sheet shows as code blocks.
Each runs in a new, empty folder, with the entry's setup first. Exits with 1
if anything doesn't match.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402

RUNNER = HERE / "runner.py"


def header_check(answer):
    """Code to compile for an answer that's the first line of a block, such as `def f():`."""
    code = answer.split("  #")[0].rstrip()
    word = re.split(r"[\s:(]", code)[0]
    if word in ("except", "finally"):
        return f"try:\n    pass\n{code}\n    pass"
    if word in ("elif", "else"):
        return f"if 0:\n    pass\n{code}\n    pass"
    if word == "match":
        return f"{code}\n    case _:\n        pass"
    return f"{code}\n    pass"


def jobs():
    """Every check, as plain data for runner.py."""
    out = []
    for _, _, entries in build.SECTIONS:
        for e in entries:
            if e.code and not e.shell and not e.output:
                if e.syntax_error:
                    out.append({"id": e.id, "what": "code", "kind": "syntax", "code": e.code, "expect": e.syntax_error})
                else:
                    out.append({"id": e.id, "what": "code", "kind": "run", "code": e.code, "setup": e.setup, "stdin": e.stdin})
            if e.answer_is_code and not e.shell and not e.syntax_error:
                code = e.answer.split("  #")[0].rstrip()
                if code.endswith(":"):
                    out.append({"id": e.id, "what": "answer", "kind": "compile", "code": header_check(e.answer)})
                elif e.run_answer:
                    out.append({"id": e.id, "what": "answer", "kind": "run", "code": e.answer, "setup": e.setup, "stdin": e.stdin})
                else:
                    out.append({"id": e.id, "what": "answer", "kind": "compile", "code": code})
    return out


def run_python(python, checks):
    with tempfile.TemporaryDirectory() as tmp:
        job_file = Path(tmp) / "jobs.json"
        job_file.write_text(json.dumps(checks))
        result = subprocess.run([python, "-I", str(RUNNER), str(job_file)], capture_output=True, text=True)
    for line in result.stderr.splitlines():
        print(f"  {python}: {line}")
    if result.returncode:
        raise SystemExit(f"{python}: runner failed\n{result.stderr}")
    return json.loads(result.stdout)


def check_traceback(python):
    """The traceback entry's example: run the script and compare what Python prints."""
    e = next(e for _, _, es in build.SECTIONS for e in es if e.id == "traceback")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp).resolve()
        (tmp / "shop.py").write_text(e.code.strip("\n") + "\n")
        result = subprocess.run([python, "-I", "shop.py"], cwd=tmp, capture_output=True, text=True,
                                env={"PYTHON_COLORS": "0", "PATH": "/usr/bin:/bin"})
        got = result.stderr.replace(str(tmp), "/home/ada").rstrip("\n")
    want = e.output.strip("\n")
    return [] if got == want else [f"traceback: expected\n{want}\ngot\n{got}"]


def check_shell(python):
    """The venv and pip commands, run for real in a new folder (needs the internet)."""
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        def sh(cmd):
            r = subprocess.run(cmd, shell=True, cwd=tmp, capture_output=True, text=True)
            print(f"  $ {cmd}  -> exit {r.returncode}")
            return r
        if sh(f"{python} --version").returncode:
            problems.append("--version failed")
        r = sh(f"{python} -m pip install requests")
        if "externally-managed-environment" not in r.stderr + r.stdout:
            problems.append("expected externally-managed-environment from the system Python")
        for cmd in (f"{python} -m venv .venv",
                    "test -f .venv/bin/activate && test -f .venv/bin/Activate.ps1",
                    ". .venv/bin/activate && python -m pip install requests",
                    ". .venv/bin/activate && python -m pip install --upgrade requests",
                    ". .venv/bin/activate && python -m pip list",
                    ". .venv/bin/activate && python -m pip freeze > requirements.txt",
                    ". .venv/bin/activate && python -m pip install -r requirements.txt",
                    ". .venv/bin/activate && python -m pip uninstall -y requests",
                    ". .venv/bin/activate && deactivate"):
            if sh(cmd).returncode:
                problems.append(f"failed: {cmd}")
    return problems


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    pythons = [shutil.which(p) or p for p in args or ("python3.14", "python3.15") if shutil.which(p)]
    checks = jobs()
    failed = False
    for python in pythons:
        version = subprocess.run([python, "--version"], capture_output=True, text=True).stdout.strip()
        problems = []
        for check, result in zip(checks, run_python(python, checks)):
            for p in result:
                problems.append(f"{check['id']} ({check['what']}): {p}")
        problems += check_traceback(python)
        if "--shell" in sys.argv:
            problems += check_shell(python)
        print(f"{version}: {len(checks)} examples, {len(problems)} problems")
        for p in problems:
            print("  -", p)
        failed = failed or bool(problems)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
