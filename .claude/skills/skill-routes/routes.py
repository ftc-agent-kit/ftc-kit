#!/usr/bin/env python3
"""Check every route an agent can take through the Kit's skill files.

Run from anywhere: python3 .claude/skills/skill-routes/routes.py [--root PATH] [--routes]

The script reads skills/*/SKILL.md, turns each sentence that points somewhere into a
route instruction, and walks every route from the first step of each Skill and of the
Groundwork, with every condition taken both ways. It checks:

  P1  Every request to run the robot comes after the install step of the Groundwork's
      "The robot" part, with that part's precaution step between the last install and
      the request.
  P2  No route loops: no part calls itself through pointers, and no cycle of hand-offs
      between Skills passes no run of the robot.
  P3  A pointer that says what the step it names does lands on a step that does it.

Exits 1 when a property fails or a pointer phrasing is not classified. Needs only
Python 3.8 or later.
"""

import argparse
import re
import sys
import time
from collections import deque
from pathlib import Path

sys.dont_write_bytecode = True

# The two parts every run goes through, and the text that marks their two key steps.
ROBOT = ("groundwork", "The robot")
ASKING = ("tracer", "Asking for a run")
PROCEDURES = {ROBOT, ASKING}
INSTALL_MARK = ":TeamCode:installDebug"
PRECAUTION_MARK = "keep hands clear and a finger on Stop"

ENTRIES = ["onboard", "build", "tune", "debug", "ask", "review", "upgrade", "groundwork"]

NUMS = r"\d+(?:(?:,? and |, | to )\d+)*"
TGT = (
    r"(?:(?P<gw>the Groundwork's )|the `?(?P<sk>[a-z][a-z-]*)`? skill's |(?P<its>its ))?"
    r"\"(?P<part>[A-Z][^\"]*)\"(?: part| below)?"
)
CONDITION = re.compile(
    r"^(?:If|When|On a (?:yes|no)|Otherwise|Unless|With no|With a|For a|For the|Without|"
    r"The first time|Before a|To fix forward|To go back|Only when)\b"
)
# A bare request to run the robot: an imperative ask with no pointer in its sentence.
RUN_ASK = re.compile(
    r"(?<!you )\b(?:[Aa]sk) (?:for (?:a|the|another|one short)\b[^.]*?\brun\b|them to press Init)"
    r"|\bTell the team which OpMode to select\b"
)

# (name, kind, pattern). Kinds that move the route come first; "ref" kinds mention a part
# without sending the agent there. Earlier entries win where two overlap.
TEMPLATES = [
    ("rule-global", "rule-global", r"Any change the team will run on the robot follows \"(?P<part>[A-Z][^\"]*)\""),
    ("rule-every", "rule", r"\bAsk for (?:every|each) run as " + TGT + r" says"),
    ("rule-before", "rule", r"\bBefore each run, (?:[^.]*?, and )?follow " + TGT),
    ("ref-commands", "ref", r"\bwith the [^.]*?commands? in the Groundwork's \"[^\"]+\" part"),
    ("ref-layout", "ref", r"\bin the layout of the Groundwork's \"[^\"]+\" part"),
    ("ref-path", "ref", r"\bwhose path the Groundwork's \"[^\"]+\" part gives"),
    ("ref-exception", "ref", r"\bthe one exception to the tracer skill's \"[^\"]+\" part"),
    ("ref-find", "ref", r"\bin \"[^\"]+\" part of the `[a-z-]+` skill of `ftc-kit`"),
    ("ref-even-after", "ref", r"\beven after the Groundwork's \"[^\"]+\" part"),
    ("ref-only-through", "ref", r"\bonly through the `[a-z-]+` skill of `ftc-kit`"),
    ("ref-gives", "ref", r"\b[Tt]he `[a-z-]+` skill of `ftc-kit` gives\b"),
    ("ref-names", "ref", r"\bthat the tracer skill's \"[^\"]+\" part names"),
    ("ref-in-step", "ref", r"\bin step \d+,"),
    ("ref-retry", "ref", r"\bstart again from step \d+"),
    ("ref-sends-you", "describe", r"\bsends you to step (?P<s1>\d+) below to (?P<p1>[^,]+), does its own steps, then sends you to step (?P<s2>\d+) below to (?P<p2>[^.]+)"),
    ("ref-finds", "describe", r"\bstep (?P<s1>\d+) of the tracer skill's \"(?P<part>[^\"]+)\" part finds (?P<p1>[^.]+)"),
    ("ref-the-clear", "describe", r"\bThe (?P<p1>clear) in step (?P<s1>\d+)\b"),
    ("ref-cleared", "describe", r"\bbecause step (?P<s1>\d+) of \"(?P<part>[^\"]+)\" (?P<p1>cleared) it"),
    ("handoff", "handoff", r"\bfollow the `(?P<sk>[a-z][a-z-]*)` skill of `ftc-kit`(?: from step (?P<n>\d+) of its \"(?P<part>[A-Z][^\"]*)\" part)?"),
    ("call-skill", "callfile", r"\b[Rr]ead the `(?P<sk>[a-z][a-z-]*)` skill of `ftc-kit`(?: first)? and follow the parts that apply"),
    ("read-skill", "read", r"\b[Rr]ead the `(?P<sk>[a-z][a-z-]*)` skill of `ftc-kit`(?: first)?"),
    ("branch", "branch", r"\bPick the branch: (?P<list>.+)"),
    ("see", "call", r"\bSee \"(?P<part>[A-Z][^\"]*)\" below"),
    ("do-check", "call", r"\bDo the check in (?P<steps>steps? " + NUMS + r") of \"(?P<part>[A-Z][^\"]*)\""),
    ("as-in", "call", r"\bas in \"(?P<part>[A-Z][^\"]*)\""),
    ("restrict", "restrict", r"\bdo (?P<steps>steps? " + NUMS + r") only\b"),
    ("follow", "call", r"\b[Ff]ollow (?:(?P<steps>steps? " + NUMS + r") of )?" + TGT + r"(?:, then \"(?P<part2>[A-Z][^\"]*)\")?"),
    ("as-says", "call", r"\bas (?:(?P<steps>steps? " + NUMS + r") )?(?:of )?(?:" + TGT + r" )?(?:says|say|lays it out)\b"),
]
TEMPLATES = [(name, kind, re.compile(p)) for name, kind, p in TEMPLATES]

# What a pointer's words say the target step does, and the text that step must hold.
PURPOSES = [
    (re.compile(r"\binstall\b"), INSTALL_MARK, "the install"),
    (re.compile(r"stay safe|tell the team what to do"), PRECAUTION_MARK, "the precautions"),
    (re.compile(r"\battached\b"), "attached folder=", "the check that the Tracer attached"),
    (re.compile(r"\bthe check\b"), "check that the Tracer attached", "the check that the Tracer attached"),
    (re.compile(r"\bclear(?:ed)?\b"), "logcat -c", "the logcat clear"),
    (re.compile(r"sdcard/FIRST/tracer/` folder"), "adb shell ls /sdcard/FIRST/tracer/", "the Trace folder listing"),
    (re.compile(r"Convention line"), "Convention line", "the Convention line"),
]

SKILL_MENTION = re.compile(r"\bthe `?([a-z][a-z-]*)`? skill\b", re.IGNORECASE)
FOLLOW_MENTION = re.compile(r"\b[Ff]ollow \"[^\"]+\"")
AS_QUOTED = re.compile(r"\bas \"[A-Z][^\"]*\" says")


class Model:
    def __init__(self, root):
        self.root = root
        sys.path.insert(0, str(root / "scripts"))
        import check  # the repo's own check, for its pointer patterns

        self.check = check
        self.files = {}  # skill -> {"parts": [...], "index": {name: i}}
        self.problems = []  # unclassified pointers and structural failures
        self.rules = []  # (scope, skill, part, step, target, line, text)
        self.step_pointers = []  # (skill, line, clause, sentence, target skill, part, steps)
        for md in sorted((root / "skills").glob("*/SKILL.md")):
            self.parse(md.parent.name, md.read_text(encoding="utf-8"))
        self.compile()

    # Parsing: headings, blocks (paragraphs, bullets, numbered steps), sentences.

    def parse(self, skill, text):
        offset = text[: len(text) - len(self.check.body(text))].count("\n")
        lines = self.check.body(text).splitlines()
        fence = False
        for i, line in enumerate(lines):
            if line.lstrip().startswith("```"):
                fence = not fence
                lines[i] = ""
            elif fence:
                lines[i] = ""
        parts = []
        current = None
        block = None
        for i, line in enumerate(lines):
            number = offset + i + 1
            head = self.check.HEADING_LINE.match(line)
            if head:
                current = {"name": head.group(2).strip(), "level": len(head.group(1)), "line": number, "blocks": []}
                parts.append(current)
                block = None
                continue
            if current is None:
                continue
            if not line.strip():
                if block is not None and block["kind"] == "para":
                    block = None
                continue
            step = re.match(r"^(\d+)\. (.*)$", line)
            bullet = re.match(r"^[-*] (.*)$", line)
            if step:
                block = {"kind": "step", "step": int(step.group(1)), "lines": [(number, step.group(2))]}
                current["blocks"].append(block)
            elif bullet:
                block = {"kind": "bullet", "step": None, "lines": [(number, bullet.group(1))]}
                current["blocks"].append(block)
            elif line.startswith((" ", "\t")) and block is not None and block["kind"] != "para":
                block["lines"].append((number, re.sub(r"^\s*(?:[-*]|\d+\.) ", "", line).strip()))
            elif block is not None and block["kind"] == "para":
                block["lines"].append((number, line.strip()))
            else:
                block = {"kind": "para", "step": None, "lines": [(number, line.strip())]}
                current["blocks"].append(block)
        self.files[skill] = {"parts": parts, "index": {}}
        for i, part in enumerate(parts):
            self.files[skill]["index"].setdefault(part["name"], i)

    @staticmethod
    def sentences(text):
        masked = re.sub(r"`[^`]*`", lambda m: "`" + "x" * (len(m.group(0)) - 2) + "`", text)
        cuts = [m.end() for m in re.finditer(r"(?<=[.!?])\s+(?=[A-Z`\"*\[(])", masked)]
        starts = [0] + cuts
        ends = cuts + [len(text)]
        return [text[a:b].strip() for a, b in zip(starts, ends) if text[a:b].strip()]

    # Compiling: each sentence becomes a list of instructions.

    def part_of(self, skill, name):
        info = self.files.get(skill)
        if info is None or name not in info["index"]:
            return None
        return info["parts"][info["index"][name]]

    def resolve(self, m, skill, line_text, own):
        part = m.group("part")
        if m.groupdict().get("gw"):
            return "groundwork", part
        if m.groupdict().get("sk"):
            return m.group("sk").lower(), part
        if m.groupdict().get("its"):
            named = SKILL_MENTION.findall(line_text[: line_text.find(m.group(0))])
            return (named[-1].lower() if named else skill), part
        if self.part_of(skill, part) is not None:
            return skill, part
        for shared in ("groundwork", "practice-guide", "tracer"):
            if self.part_of(shared, part) is not None:
                return shared, part
        return skill, part

    @staticmethod
    def numbers(text):
        nums = [int(n) for n in re.findall(r"\d+", text)]
        if " to " in text and len(nums) == 2:
            return frozenset(range(nums[0], nums[1] + 1))
        return frozenset(nums)

    def detected_pointers(self, sentence):
        spans = []
        for pattern in self.check.PART_POINTERS:
            spans += [m.span("part") for m in pattern.finditer(sentence)]
        spans += [m.span() for m in self.check.STEP_POINTER.finditer(sentence)]
        spans += [m.span() for m in self.check.SKILL_POINTER.finditer(sentence)]
        spans += [m.span() for m in re.finditer(r"\bThe `[a-z][a-z-]*` skill\b", sentence)]
        spans += [m.span() for m in FOLLOW_MENTION.finditer(sentence)]
        spans += [m.span() for m in AS_QUOTED.finditer(sentence)]
        return spans

    @staticmethod
    def clause(sentence, pos):
        """The comma- or semicolon-separated piece of the sentence that holds pos."""
        cuts = [0] + [m.end() for m in re.finditer(r"[,;] ", sentence)] + [len(sentence) + 2]
        start = max(c for c in cuts if c <= pos)
        end = min(c for c in cuts if c > pos)
        return sentence[start:end - 2].strip()

    def classify(self, skill, part, block, sentence, line, line_text):
        """Return the instructions for one sentence. Records rules and step pointers."""
        claimed = []
        found = []
        for name, kind, pattern in TEMPLATES:
            for m in pattern.finditer(sentence):
                if any(a < m.end() and m.start() < b for a, b in claimed):
                    continue
                if name == "as-says" and not (m.group("steps") or m.group("part")):
                    continue
                claimed.append(m.span())
                found.append((m.start(), name, kind, m))
        for a, b in self.detected_pointers(sentence):
            if not any(x <= a and b <= y for x, y in claimed):
                self.problems.append(
                    f"{skill}:{line}: pointer {sentence[a:b]!r} matches no route or reference form in routes.py. "
                    f"Add a form to TEMPLATES that says what it does. Sentence: {sentence}"
                )
        out = []
        for _, name, kind, m in sorted(found, key=lambda f: f[0]):
            g = m.groupdict()
            if kind == "rule-global":
                self.rules.append(("global", skill, part["name"], None, (skill, m.group("part")), line, sentence))
            elif kind == "rule":
                target = self.resolve(m, skill, line_text, part)
                scope = "file" if part["name"].startswith("Rules for every") else "step"
                self.rules.append((scope, skill, part["name"], id(block), target, line, sentence))
                if scope == "step":
                    out.append(("call", target[0], target[1], None))
            elif kind == "describe":
                target_part = g.get("part") or part["name"]
                target_skill = "tracer" if name == "ref-finds" else skill
                for s, p in (("s1", "p1"), ("s2", "p2")):
                    if g.get(s):
                        self.step_pointers.append(
                            (skill, line, m.group(p), sentence, target_skill, target_part, frozenset([int(m.group(s))]))
                        )
            elif kind == "handoff":
                if g.get("n"):
                    self.step_pointers.append(
                        (skill, line, self.clause(sentence, m.start()), sentence, m.group("sk"), m.group("part"), frozenset([int(g["n"])]))
                    )
                out.append(("handoff", m.group("sk"), g.get("part"), int(g["n"]) if g.get("n") else None))
            elif kind == "callfile":
                out.append(("callfile", m.group("sk"), None, None))
            elif kind == "branch":
                out.append(("branch", skill, tuple(re.findall(r"\"([^\"]+)\"", m.group("list"))), None))
            elif kind == "restrict":
                self.step_pointers.append(
                    (skill, line, self.clause(sentence, m.start()), sentence, skill, part["name"], self.numbers(m.group("steps")))
                )
                out.append(("restrict", skill, part["name"], self.numbers(m.group("steps"))))
            elif kind == "call":
                if g.get("part") is None:
                    target = (skill, part["name"])
                elif name in ("see", "do-check", "as-in"):
                    target = (skill, m.group("part"))
                else:
                    target = self.resolve(m, skill, line_text, part)
                steps = self.numbers(m.group("steps")) if g.get("steps") else None
                out.append(("call", target[0], target[1], steps))
                if steps:
                    clause = self.clause(sentence, m.start())
                    self.step_pointers.append((skill, line, clause, sentence, target[0], target[1], steps))
                if g.get("part2"):
                    out.append(("call", skill, m.group("part2"), None))
        return out

    def compile(self):
        """Turn each part into a list of instructions: (op, a, b, c, step, sentence_id, optional, line, text)."""
        self.code = {}
        self.bare_runs = []
        sid = 0
        pending_runs = []
        for skill, info in self.files.items():
            for pi, part in enumerate(info["parts"]):
                code = []
                for block in part["blocks"]:
                    text = " ".join(t for _, t in block["lines"])
                    if block["kind"] == "step":
                        if INSTALL_MARK in text:
                            code.append(("install", None, None, None, block["step"], sid, False, block["lines"][0][0], text))
                        if PRECAUTION_MARK in text:
                            code.append(("precaution", None, None, None, block["step"], sid, False, block["lines"][0][0], text))
                        sid += 1
                    conditional = False
                    for line, line_text in block["lines"]:
                        for sentence in self.sentences(line_text):
                            sid += 1
                            if CONDITION.match(sentence):
                                conditional = True
                            ops = self.classify(skill, part, block, sentence, line, line_text)
                            if not ops and RUN_ASK.search(sentence):
                                ops = [("run", None, None, None)]
                                if (skill, part["name"]) not in PROCEDURES:
                                    pending_runs.append((skill, part["name"], id(block), line, sentence, len(code)))
                                    ops = [("bare-run", skill, part["name"], id(block))]
                            for op in ops:
                                code.append(op + (block["step"], sid, conditional, line, sentence))
                self.code[(skill, part["name"])] = code
        # Bind each bare request to run to the nearest rule that covers it.
        for skill, part, block, line, sentence, _ in pending_runs:
            rule = (
                next((r for r in self.rules if r[0] == "step" and r[3] == block), None)
                or next((r for r in self.rules if r[0] == "file" and r[1] == skill), None)
                or next((r for r in self.rules if r[0] == "global"), None)
            )
            self.bare_runs.append((skill, line, sentence, rule))
        binding = {(s, l): r for s, l, _, r in self.bare_runs}
        for key, code in self.code.items():
            for i, ins in enumerate(code):
                if ins[0] == "bare-run":
                    rule = binding.get((key[0], ins[7]))
                    if rule is None:
                        code[i] = ("run",) + ins[1:]
                    else:
                        code[i] = ("call", rule[4][0], rule[4][1], None) + ins[4:]
        self.check_structure()

    def check_structure(self):
        for skill, part in PROCEDURES:
            if self.part_of(skill, part) is None:
                self.problems.append(f"skills/{skill}/SKILL.md: no part \"{part}\", which every run goes through")
        for mark, what in ((INSTALL_MARK, "install"), (PRECAUTION_MARK, "precaution")):
            where = [
                f"{key[0]}:{ins[7]}" for key, code in self.code.items() for ins in code if ins[0] == what
            ]
            if len(where) != 1:
                self.problems.append(
                    f"the {what} step is found by the text {mark!r}, which should be in exactly one numbered step. "
                    f"Found in {where or 'none'}. If the step was reworded, update {what.upper()}_MARK in routes.py."
                )

    # Walking: explicit-state search over (call stack, installed, precaution since install).

    def entry_state(self, skill):
        mandatory = -1 if skill == "groundwork" else self.entry_part(skill)
        return ((("F", skill, 0, mandatory),), False, False)

    def entry_part(self, skill):
        parts = self.files[skill]["parts"]
        for i, part in enumerate(parts):
            if part["level"] == 2:
                return i
        return 0

    def push_part(self, stack, skill, part, steps, pos=0):
        if any(f[0] == "P" and f[1:4] == (skill, part, steps) for f in stack):
            return None
        return stack + (("P", skill, part, steps, pos),)

    def successors(self, state):
        """Yield (next state, label, event) for each way the route can go on."""
        stack, installed, safe = state
        if not stack:
            return
        top = stack[-1]
        below = stack[:-1]
        if top[0] == "F":
            _, skill, idx, mandatory = top
            parts = self.files[skill]["parts"]
            if idx >= len(parts):
                yield (below, installed, safe), None, None
                return
            nxt = below + (("F", skill, idx + 1, mandatory),)
            called = self.push_part(nxt, skill, parts[idx]["name"], None)
            label = f"{skill}:{parts[idx]['line']} enters part \"{parts[idx]['name']}\""
            if called is not None:
                yield (called, installed, safe), label, None
            if idx not in (0, mandatory):
                yield (nxt, installed, safe), None, None
            return
        _, skill, part, steps, pos = top
        code = self.code.get((skill, part), [])
        while pos < len(code) and steps is not None and code[pos][4] not in steps:
            pos += 1
        if pos >= len(code):
            yield (below, installed, safe), None, None
            return
        ins = code[pos]
        op, a, b, c, step, sid, optional, line, text = ins
        after = pos + 1
        here = below + (("P", skill, part, steps, after),)
        if optional and (pos == 0 or code[pos - 1][5] != sid):
            skip = pos
            while skip < len(code) and code[skip][5] == sid:
                skip += 1
            yield (below + (("P", skill, part, steps, skip),), installed, safe), None, None
        label = f"{skill}:{line} \"{text}\""
        if op == "install":
            yield (here, True, False), f"{skill}:{line} step {step} of \"{part}\" (the install step)", None
        elif op == "precaution":
            yield (here, installed, True), f"{skill}:{line} step {step} of \"{part}\" (the precaution step)", None
        elif op == "run":
            event = None if installed and safe else (installed, safe)
            yield (here, installed, safe), label, ("run", event)
        elif op == "call":
            if self.part_of(a, b) is None:
                return
            called = self.push_part(here, a, b, c)
            if called is None:
                yield (here, installed, safe), label, ("loop", f"\"{b}\" of {a} calls itself")
            else:
                yield (called, installed, safe), label, None
        elif op == "callfile":
            if a not in self.files:
                return
            if any(f[0] == "F" and f[1] == a for f in here):
                yield (here, installed, safe), label, ("loop", f"the {a} skill is read again while it is being followed")
            else:
                yield (here + (("F", a, 0, -1),), installed, safe), label, None
        elif op == "handoff":
            if a not in self.files:
                return
            if b is None:
                yield ((("F", a, 0, self.entry_part(a)),), installed, safe), label, None
            else:
                pidx = self.files[a]["index"].get(b)
                code_b = self.code.get((a, b), [])
                start = next((i for i, x in enumerate(code_b) if x[4] == c), None)
                if pidx is None or start is None:
                    return
                frames = (("F", a, pidx + 1, -1), ("P", a, b, None, start))
                yield (frames, installed, safe), label, None
        elif op == "branch":
            for name in b:
                called = self.push_part(here, skill, name, None)
                if called is not None:
                    yield (called, installed, safe), f"{label} -> \"{name}\"", None
        elif op == "restrict":
            yield (below + (("P", skill, part, c, after),), installed, safe), label, None
            yield (here, installed, safe), None, None
        else:
            yield (here, installed, safe), None, None

    def explore(self):
        parent = {}
        edges = {}
        violations = []
        queue = deque()
        for skill in ENTRIES:
            if skill in self.files:
                s = self.entry_state(skill)
                if s not in parent:
                    parent[s] = (None, f"{skill}: a Skill's route starts at the top of skills/{skill}/SKILL.md")
                    queue.append(s)
        while queue:
            state = queue.popleft()
            out = []
            for nxt, label, event in self.successors(state):
                is_run = bool(event and event[0] == "run")
                out.append((nxt, is_run))
                if event and event[0] == "run" and event[1]:
                    violations.append(("P1", state, label, event[1]))
                if event and event[0] == "loop":
                    violations.append(("P2", state, label, event[1]))
                if nxt not in parent:
                    parent[nxt] = (state, label)
                    queue.append(nxt)
            edges[state] = out
        return parent, edges, violations

    def first_run(self, skill):
        """The shortest route from one entry to its first request to run, as labels, or None."""
        start = self.entry_state(skill)
        parent = {start: (None, f"{skill}: starts at the top of skills/{skill}/SKILL.md")}
        queue = deque([start])
        while queue:
            state = queue.popleft()
            for nxt, label, event in self.successors(state):
                if event and event[0] == "run":
                    return self.route(parent, state) + [label]
                if nxt not in parent:
                    parent[nxt] = (state, label)
                    queue.append(nxt)
        return None

    @staticmethod
    def route(parent, state):
        steps = []
        while state is not None:
            prev, label = parent[state]
            if label:
                steps.append(label)
            state = prev
        return list(reversed(steps))

    @staticmethod
    def no_run_cycle(edges):
        """A cycle of states with no request to run on it, as a list of states, or None."""
        index, low, on, stack, out = {}, {}, set(), [], []
        counter = [0]
        for root in edges:
            if root in index:
                continue
            work = [(root, iter([n for n, r in edges.get(root, []) if not r]))]
            index[root] = low[root] = counter[0]
            counter[0] += 1
            stack.append(root)
            on.add(root)
            while work:
                node, it = work[-1]
                advanced = False
                for nxt in it:
                    if nxt not in index:
                        index[nxt] = low[nxt] = counter[0]
                        counter[0] += 1
                        stack.append(nxt)
                        on.add(nxt)
                        work.append((nxt, iter([n for n, r in edges.get(nxt, []) if not r])))
                        advanced = True
                        break
                    if nxt in on:
                        low[node] = min(low[node], index[nxt])
                if advanced:
                    continue
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[node])
                if low[node] == index[node]:
                    comp = []
                    while True:
                        x = stack.pop()
                        on.discard(x)
                        comp.append(x)
                        if x == node:
                            break
                    members = set(comp)
                    if len(comp) > 1 or any(n == node and not r for n, r in edges.get(node, [])):
                        out.append(members)
        return out

    def purpose_check(self):
        """P3: each step pointer whose words say what the step does lands on a step that does it."""
        failures, checked, unchecked = [], [], []
        for skill, line, clause, sentence, tskill, tpart, steps in self.step_pointers:
            target = self.part_of(tskill, tpart)
            if target is None:
                continue
            text = " ".join(
                t for b in target["blocks"] if b["kind"] == "step" and b["step"] in steps for _, t in b["lines"]
            )
            # Part names in quotes are not purposes: "Asking for a run" says nothing about step 2.
            bare_clause, bare_sentence = (re.sub(r"\"[^\"]*\"", "", t) for t in (clause, sentence))
            wanted = [p for p in PURPOSES if p[0].search(bare_clause)] or [
                p for p in PURPOSES if p[0].search(bare_sentence)
            ]
            where = f"{skill}:{line} step{'s' if len(steps) > 1 else ''} {', '.join(map(str, sorted(steps)))} of \"{tpart}\""
            if not wanted:
                unchecked.append(where)
                continue
            for _, mark, what in wanted:
                if mark in text:
                    checked.append(where)
                else:
                    failures.append(
                        f"{where}: the pointer says the step does {what}, and the step does not. "
                        f"Pointer: \"{sentence}\" Step: \"{text[:200]}\""
                    )
        return failures, sorted(set(checked)), unchecked


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    here = Path(__file__).resolve()
    parser.add_argument("--root", type=Path, default=here.parents[3], help="the ftc-kit repo (default: this repo)")
    parser.add_argument("--routes", action="store_true", help="print each entry's shortest route to a run")
    args = parser.parse_args()
    started = time.monotonic()
    model = Model(args.root.resolve())
    failed = False
    if model.problems:
        failed = True
        for p in model.problems:
            print(f"FAIL extract: {p}")
        print()
    parent, edges, violations = model.explore()
    by_kind = {}
    for kind, state, label, detail in violations:
        by_kind.setdefault(kind, (state, label, detail))
    print(f"Routes: {len(ENTRIES)} entries, {len(parent)} states, {sum(len(v) for v in edges.values())} moves.")
    print()

    if "P1" in by_kind:
        failed = True
        state, label, (installed, safe) = by_kind["P1"]
        why = "no install step before it" if not installed else "no precaution step since the last install"
        print(f"FAIL P1: a route asks the team to run the robot with {why}. The route:")
        for s in model.route(parent, state) + [label]:
            print(f"  {s}")
        print()
    else:
        print("P1 holds: every request to run comes after the install step, with the precaution step since it.")

    cycles = model.no_run_cycle(edges)
    if "P2" in by_kind:
        failed = True
        state, label, detail = by_kind["P2"]
        print(f"FAIL P2: {detail}. The route:")
        for s in model.route(parent, state) + [label]:
            print(f"  {s}")
        print()
    elif cycles:
        failed = True
        members = min(cycles, key=len)
        first = min(members, key=lambda s: len(model.route(parent, s)))
        print("FAIL P2: a route comes back to where it was without any run of the robot. The route:")
        for s in model.route(parent, first):
            print(f"  {s}")
        print("  then round again:")
        node, seen = first, {first}
        for _ in range(200):
            step = next(((n, l) for n, l, e in model.successors(node) if n in members and not (e and e[0] == "run")), None)
            if step is None:
                break
            node = step[0]
            if step[1]:
                print(f"    {step[1]}")
            if node in seen:
                break
            seen.add(node)
        print()
    else:
        print("P2 holds: no part calls itself, and every cycle between Skills passes a run of the robot.")

    purpose_failures, checked, unchecked = model.purpose_check()
    if purpose_failures:
        failed = True
        for f in purpose_failures:
            print(f"FAIL P3: {f}")
        print()
    else:
        print(f"P3 holds: {len(checked)} step pointers land on a step that does what they say.")
    print(f"   Not content-checked, because their words name no purpose: {', '.join(unchecked) or 'none'}")
    print()
    print("Requests to run with no pointer of their own, and the rule that sends each through a run part:")
    for skill, line, sentence, rule in model.bare_runs:
        bound = f"{rule[1]}:{rule[5]} ({rule[0]} rule)" if rule else "NO RULE"
        print(f"  {skill}:{line} \"{sentence}\" -> {bound}")
    print()
    if args.routes:
        for skill in ENTRIES:
            found = model.first_run(skill)
            print(f"Shortest route from {skill} to a request to run:")
            for s in found or ["  none: this entry never asks for a run"]:
                print(f"  {s}")
            print()
    print(f"Done in {time.monotonic() - started:.2f}s.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
