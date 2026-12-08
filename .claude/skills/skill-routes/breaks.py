#!/usr/bin/env python3
"""Show that routes.py still catches six known breaks of the skill files.

Run from anywhere: python3 .claude/skills/skill-routes/breaks.py [NAME ...] [--keep]

Each break copies the repo (without .git) to a fresh temporary folder, edits one skill file
there, and runs routes.py and scripts/check.py --allow-placeholder on the copy. The repo itself
is never changed. A break is caught when routes.py exits 1 and prints the expected FAIL lines.
Exits 1 when any break is not caught, or when an edit no longer applies because the text it
edits was reworded (update the edit below to break the new text the same way).
"""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[3]
GW, TR, UP = "skills/groundwork/SKILL.md", "skills/tracer/SKILL.md", "skills/upgrade/SKILL.md"


def swap_numbered(text, first, second):
    """Swap two consecutive numbered steps, each with its indented lines, and keep the numbers."""
    lines = text.split("\n")
    i = next(k for k, line in enumerate(lines) if line.startswith(first))
    j = next(k for k in range(i + 1, len(lines)) if lines[k].startswith(second))
    end = next(k for k in range(j + 1, len(lines)) if not lines[k].startswith((" ", "\t")))
    a, b = lines[i:j], lines[j:end]
    number_a, number_b = (re.match(r"\d+", x[0]).group(0) for x in (a, b))
    b[0] = re.sub(r"^\d+", number_a, b[0])
    a[0] = re.sub(r"^\d+", number_b, a[0])
    return "\n".join(lines[:i] + b + a + lines[end:])


def replace_once(old, new):
    def edit(text):
        if text.count(old) != 1:
            raise LookupError(f"expected the text once, found it {text.count(old)} times: {old!r}")
        return text.replace(old, new)

    return edit


# name: (file, edit, FAIL lines routes.py must print)
BREAKS = {
    "robot-steps-swapped": (
        GW,
        lambda t: swap_numbered(t, "2. Build and install", "3. Tell the team"),
        ["FAIL P1", "FAIL P3"],
    ),
    "precaution-pointer-to-step-4": (
        TR,
        replace_once("how to stay safe, as step 3 of", "how to stay safe, as step 4 of"),
        ["FAIL P1", "FAIL P3"],
    ),
    "global-rule-deleted": (
        GW,
        replace_once(' Any change the team will run on the robot follows "The robot", however small.', ""),
        ["FAIL P1"],
    ),
    "asking-calls-whole-robot-part": (
        TR,
        replace_once(
            "1. Build and install as step 2 of the Groundwork's \"The robot\" part says.",
            "1. Build and install as the Groundwork's \"The robot\" part says.",
        ),
        ["FAIL P2"],
    ),
    "upgrade-hands-back-to-debug-start": (
        UP,
        replace_once('from step 6 of its "Start" part', 'from step 1 of its "Start" part'),
        ["FAIL P2"],
    ),
    "asking-steps-2-3-swapped": (
        TR,
        lambda t: swap_numbered(t, "2. Clear the old lines", "3. The first time"),
        ["FAIL P3"],
    ),
}


def run(name, into, keep):
    rel, edit, expected = BREAKS[name]
    copy = into / name
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    path = copy / rel
    try:
        path.write_text(edit(path.read_text(encoding="utf-8")), encoding="utf-8")
    except (LookupError, StopIteration) as error:
        print(f"===== {name}: EDIT NO LONGER APPLIES to {rel}: {error or 'step not found'}")
        return False
    routes = subprocess.run(
        [sys.executable, "-B", str(copy / ".claude/skills/skill-routes/routes.py")], capture_output=True, text=True
    )
    check = subprocess.run(
        [sys.executable, "-B", str(copy / "scripts/check.py"), "--allow-placeholder"], capture_output=True, text=True
    )
    missing = [line for line in expected if line not in routes.stdout]
    caught = routes.returncode == 1 and not missing
    verdict = "caught" if caught else f"NOT CAUGHT (missing {', '.join(missing) or 'exit 1'})"
    last = (check.stdout.strip().splitlines() or ["(no output)"])[-1]
    print(f"===== {name} in {rel}: {verdict}. check.py exit {check.returncode}: {last}")
    print("\n".join(line for line in routes.stdout.splitlines() if line.startswith(("FAIL", "  ", "    "))))
    if keep:
        print(f"Copy kept at {copy}")
    return caught


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("names", nargs="*", help=f"breaks to run (default: all): {', '.join(BREAKS)}")
    parser.add_argument("--keep", action="store_true", help="keep the edited copies for a look")
    args = parser.parse_args()
    unknown = [name for name in args.names if name not in BREAKS]
    if unknown:
        parser.error(f"no break named {', '.join(unknown)}. Breaks: {', '.join(BREAKS)}")
    into = Path(tempfile.mkdtemp(prefix="skill-routes-breaks-"))
    try:
        results = [run(name, into, args.keep) for name in (args.names or BREAKS)]
    finally:
        if not args.keep:
            shutil.rmtree(into, ignore_errors=True)
    print(f"{sum(results)} of {len(results)} breaks caught.")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
