---
name: skill-routes
description: Check every route an agent can take through the Kit's skills/*/SKILL.md files. Every request to run the robot must come after the install step and the precaution step of the Groundwork's "The robot" part. No route may loop. Step pointers must land on the step they assume. Use after any edit to a file under skills/ or to the pointer patterns in scripts/check.py, before a release, and when a step number, a run request or a hand-off between Skills changes.
---

# Skill routes

A student's coding agent follows the Kit's Skill files word for word, up to asking the team to run a real robot. `scripts/check.py` proves that each pointer names a part and a step that exist. This check proves what the pointers add up to, for every route through the files.

## What it proves

- **P1. Install and precautions before every run.** Every request to run the robot comes after the install step, and the precaution step comes after the last install. The harm it prevents is an agent asking students to run a robot with old code on it or with no one told to keep hands clear.
- **P2. No loops.** No part calls itself through pointers, and no cycle of hand-offs between Skills comes back to where it started without a run of the robot. The harm it prevents is an agent going round between files and never finishing.
- **P3. Pointers land on what they assume.** A pointer whose words say what a step does ("install", "stay safe", "cleared", "the check", "attached", "Convention line") lands on a step that holds that text. The harm it prevents is an agent following "as step 2 says" to a step that does something else.

## Run it

From the repo root:

```
python3 .claude/skills/skill-routes/routes.py
```

It needs only Python 3 and takes under one second. It exits 0 when all three properties hold and 1 otherwise. On commit `af1535b` it prints this:

```
Routes: 8 entries, 4656 states, 5955 moves.

P1 holds: every request to run comes after the install step, with the precaution step since it.
P2 holds: no part calls itself, and every cycle between Skills passes a run of the robot.
P3 holds: 13 step pointers land on a step that does what they say.
```

It then lists the step pointers it did not content-check and the table of run requests with the rule that binds each one. Add `--routes` to print each Skill's shortest route to a run. Add `--root PATH` to check another copy of the repo.

To show that the check can still fail, run the seeded breaks:

```
python3 .claude/skills/skill-routes/breaks.py
```

Each break copies the repo to a temporary folder, edits one skill file there, and runs both checks on the copy. The repo is never changed. It must end with `6 of 6 breaks caught.` and `check.py` passes on every break, which shows what this check adds. Name one break to run only that one, and add `--keep` to keep the edited copy for a look.

## Does your change touch it?

Yes, when the change edits any `skills/*/SKILL.md`, or `PART_POINTERS`, `STEP_POINTER`, `SKILL_POINTER`, `body` or `HEADING_LINE` in `scripts/check.py`, which `routes.py` imports. Changes to these parts matter most:

- the Groundwork's "The robot" part, and the line near the top of the Groundwork that says "Any change the team will run on the robot follows "The robot""
- the tracer skill's "Asking for a run" part
- any sentence that asks for a run, points at a step number, or says "follow the `x` skill of `ftc-kit`"

Changes to the README, the manifests or `scripts/` code outside those names do not touch it. Run the check anyway. It is fast.

## Read a failure

Every failure prints the route an agent would follow. Each line is `file:line` and the sentence the agent reads there, or the part it enters, or the install or precaution step it passes. A route starts at the top of a Skill (`onboard`, `build`, `tune`, `debug`, `ask`, `review`, `upgrade`) or the Groundwork alone.

**`FAIL extract` is a gap in the model, not in the Kit.** It comes in two kinds.

- `pointer ... matches no route or reference form` means a sentence points somewhere in a phrasing `routes.py` does not know. Nothing about that sentence was checked. Add a form for it (see the next section).
- `the install step ...` or `the precaution step ... should be in exactly one numbered step` means the text that marks that step moved, was reworded, or now appears twice. Find the step and update the marker.

**`FAIL P1`, `FAIL P2` or `FAIL P3` may be a real break or an over-wide model.** To tell them apart, follow the printed route in the files yourself.

1. Open each `file:line` on the route and read the sentence.
2. At each "If", "When", "On a yes" or "Otherwise" sentence, and at each part the route enters, read the condition. The model takes every condition both ways and enters every part whose "Applies when" line it cannot read. Ask whether one agent, in one real situation, meets all of the conditions on the route together.
3. If it can, the route is real. The Kit text is wrong. Report the route as a counterexample and fix the Skill text, not the model.
4. If no situation meets all of the conditions together, the route is a modeling error. Say which conditions conflict. Fix the model only if you can make it narrower without hiding real routes, and say in your report that you did.

For P3, read the pointer and the step it names. If the pointer's words still describe the step, the purpose word matched the wrong part of the sentence. Narrow its entry in `PURPOSES`.

**Check the run table even when everything passes.** A request to run phrased in a way `RUN_ASK` does not match is not a run in the model, so P1 cannot fail on it. After an edit that adds or rewords a request to run, confirm the request appears in the table at the end of the output, or on a route printed by `--routes`. A row that says `NO RULE` is a run request outside the run parts with no rule that sends it through them.

## Update the model when a change is intended

All the model's knowledge of the wording is in named tables at the top of `routes.py`.

- `TEMPLATES` maps a pointer phrasing to what it does. `call` runs a part and comes back. `handoff` leaves the Skill for another and never comes back. `callfile` reads a skill and follows the parts that apply. `branch` picks one part. `restrict` limits a part to some steps. `rule` and `rule-global` bind bare run requests. `ref` and `describe` mention a part without sending the agent there, and `describe` also records a step pointer for P3. Earlier entries win where two overlap. Pick the kind by what an agent does on reading the sentence.
- `RUN_ASK` finds a request to run that has no pointer of its own.
- `CONDITION` lists the words that make a sentence, and the rest of its block, optional.
- `PURPOSES` maps a purpose word in a step pointer to text its target step must hold.
- `INSTALL_MARK` and `PRECAUTION_MARK` find the two key steps of "The robot". `ROBOT`, `ASKING` and `PROCEDURES` name the parts every run goes through.
- `ENTRIES` lists where routes start.

After any update, run both `routes.py` and `breaks.py`. If a break prints `EDIT NO LONGER APPLIES`, the text it edits changed. Update that entry of `BREAKS` in `breaks.py` so it breaks the new text the same way. Never delete a break to make the run pass.

## Bounds and assumptions

- Every condition is taken both ways, and so is every later sentence in its block. Every part after a Skill's first part may be entered or skipped. The model reaches more routes than any agent can, never fewer, as long as every pointer and run request is classified and every condition starts with a word in `CONDITION`. A new condition word that is not in the list makes its sentence look certain, which hides the route that skips it. Add the word when you see one.
- "Read the `x` skill of `ftc-kit` and follow the parts that apply" enters each of that skill's parts or skips it, in file order. "Read the `x` skill of `ftc-kit`" with no "follow" changes no route.
- A numbered step counts as one message to the team. A run request in the same step as the precaution counts as after it.
- "That part sends you to step 2 below to install, does its own steps, then sends you to step 3 below" in "The robot" step 1 is a description, checked by P3. Calls return to the sentence after the pointer, so "The robot" steps 2 and 3 run again after "Asking for a run" returns. This adds routes and hides none.
- A bare run request outside "The robot" and "Asking for a run" is bound by the nearest rule: a rule in its own step, then a "Rules for every ..." part of its file, then the Groundwork's global rule. Rule sentences outside their step are not run as steps.

## Not covered

- Runs with no sentence that asks for one, such as "a new Trace of the same action" or "two runs in a row".
- Whether a step pointer with no purpose word means what its step does. The output lists these pointers by line.
- Whether a part's "Applies when" condition is true. The model ignores it.
- The practice-guide skill. It has no route pointers and is on no route.
- Anything an agent does that is not written in the files.

## Coverage record

Sync commit `af1535b`.

| Check | Files | Parts |
|---|---|---|
| Extraction and the pointer guard | all ten `skills/*/SKILL.md` | every part |
| P1 | onboard, build, tune, debug, ask, review, upgrade, groundwork, tracer | every part on a route; "The robot" steps 2 and 3 are the markers; four bare run requests bound by rules (debug:22, debug:30, tracer:117, upgrade:59) |
| P2 | the same nine files | every part on a route; seven hand-offs (build:53, debug:16, debug:33, onboard:20, tune:8, tune:35, upgrade:48) |
| P3 | groundwork, tracer, debug | 13 step pointers: debug:41, groundwork:127 (steps 2 and 3), groundwork:131, tracer:46 (twice), tracer:86, tracer:88, tracer:90, tracer:104 (twice), tracer:181, tracer:182 |
| P3, listed but not checked | tracer, tune, upgrade | tracer:84, tune:30, upgrade:48, upgrade:50 |

Move the sync commit forward only after you run `routes.py` and `breaks.py` at the new commit, read the run table, and confirm the model still describes the files as they are. Update the line numbers in this record at the same time.
