---
name: groundwork
description: FTC groundwork. Read before changing code in an FTC robot repo (one with TeamCode and FtcRobotController), whatever the request. A request that matches a Skill of the Kit goes to that Skill first. Covers where the Practices are, how to look a library up at this repo's version, and where the robot's physical facts are recorded.
---

# FTC groundwork

Kit version: 0.1.0

This file is the Groundwork of the FTC Agent Kit. Every Skill of the Kit starts here. Read it also for any change to robot code that no Skill covers.

Each part below opens with the condition under which it applies. Skip a part whose condition does not hold. A fix to one value or one expression usually needs none of the first four parts. Any change the team will run on the robot follows "The robot", however small.

The Kit's tools are `list_sources`, `search_corpus` and `get_entry`. Your agent shows them with a prefix. Call them by whichever full name your agent lists.

## Practices

Applies when the change adds or restructures code, such as a new class, moved logic or a change to the loop.

1. Read the `practice-guide` skill of `ftc-kit`. Open only the Practices the task touches.
2. Do the task the way the repo already does things. A Convention in the repo wins over a Practice.
3. Finish the task first. Then offer at most one Practice change, the one with the most effect on the robot.
4. Ask the offer as one yes-or-no question in three parts: what the repo does now and where, what that costs on the robot, and what would change.
5. Never put the Practice change into the task's diff without a yes.
6. If the team says no, record the decline as a Convention line. See "Recording a Convention" below. Never offer that change again unless the team asks for a review.

Example offer: "Done. One thing I noticed: `PositionTuner` uses its own copies of the hardware names, so renaming a servo in the constants file would silently break tuning. I can point it at the constants file, about 10 lines. Want that?"

### Recording a Convention

Conventions live in `AGENTS.md` at the root of the repo, under the heading `### Conventions` inside the section `## FTC Agent Kit`.

1. If `AGENTS.md` is missing, create it.
2. If it has no `## FTC Agent Kit` section, add this section at the end:

   ```markdown
   ## FTC Agent Kit

   Before changing robot code, read the Kit's Groundwork.
   Confirmed facts about the robot are in `ROBOT.md`.

   ### Conventions
   ```

3. Add one bullet under `### Conventions`. End a line that records a team's choice with "(team's choice, YYYY-MM-DD)", using today's date. Example: `- Hardware names stay in each OpMode. (team's choice, 2026-12-07)`
4. If the repo has a `CLAUDE.md` with no line `@AGENTS.md`, add that line to `CLAUDE.md`. Claude Code reads `AGENTS.md` only through that import.

Keep the section to about ten lines. Every session reads it.

## Library lookups

Applies when the change calls a library or the FTC SDK.

Look a call up in the Corpus before you write it. The only exception is a call the repo already makes the same way. This rule covers the FTC SDK too. Never write a library call from memory, because the repo's version may differ from the one you remember.

1. Read the repo's Gradle dependencies each time. They are in `build.dependencies.gradle` at the root, in `TeamCode/build.gradle`, or in both. Never rely on a list someone wrote down.
2. Call `list_sources`. It lists each library's scopes, written `<library>@<line>`, with the Maven coordinates and the release each one holds.
3. Match each dependency to a scope by its Maven coordinate, or by its group when its artifact is not listed.
4. Call `search_corpus` with that scope and a plain question, a class name or a method name. Call `get_entry` for any Entry you need in full.

If the repo is on a Version Line the Corpus does not hold:

- Tell the team plainly that the Corpus holds a different Version Line.
- Unless `AGENTS.md` has a Convention line about that library, recommend once that the team move to the recommended Version Line, with the reason and what the move involves. Record the answer as a Convention line, such as `- Staying on Pedro Pathing 2.1.0. (team's choice, 2026-12-07)`, and do a move only through the `upgrade` skill of `ftc-kit`.
- Search the nearest line the Corpus holds, and label what you found with that line.
- Before you write a call, check it against the library in the repo's own build. Gradle keeps each library under `~/.gradle/caches/modules-2/files-2.1/<group>/<artifact>/<version>/`. On Windows that is `%USERPROFILE%\.gradle\caches\modules-2\files-2.1\`.
- Never upgrade a library as a side effect of another task.

If the Corpus does not hold the library at all, such as CubeLib or a team's own layer, say so. Work from how the repo already uses it and from the library's source.

Game Manual 0 (scope `gm0`) and the Competition Manual (scope `manual`) have no versions. Search them by name.

## Robot facts

Applies when the change depends on something physical, such as a direction, a gear ratio, a wheel size or which Part is installed.

1. Read `ROBOT.md` at the root of the repo. It is the Robot Manifest. It holds facts that neither the code nor the hub's configuration can show.
2. A missing file or a missing entry means the fact is unknown. Never guess it from a name or a comment. A code comment that says "312 rpm" is a reason to ask.
3. For a Part's specs, such as encoder counts, search the `parts` scope with the Part the entry names.
4. For hub ports and device types, read the hub's configuration. The `tracer` skill of `ftc-kit` gives the adb commands.
5. If `ROBOT.md` disagrees with the code, a Trace or what the student just said, show both and ask which is right. Then correct the one that was wrong.

## Asking the team

Applies when a physical fact the change needs is in none of `ROBOT.md`, the code or the hub's configuration.

1. Ask the team. Say how they can find out, such as "with the robot switched off, count the teeth on both gears".
2. If nobody knows, carry on from an assumption you state plainly, if the work allows it. Record nothing.
3. A direction is never an assumption. Ask for one short run at a low power cap, as "The robot" below says, and ask which way it moved.
4. When the student confirms a fact, write it to `ROBOT.md` in the same change. Do not ask again for permission to save it.

Write `ROBOT.md` in this layout. Create the file if it is missing. Put the confirmation date on each line and no person's name. The values below are made up.

```markdown
# Robot Manifest

Confirmed facts about this robot that the code and the hub's
configuration can't show. Correct it by hand when the robot changes.

## Robot

- Front: the intake side. (2026-12-07)
- Measurement origin: centre of the drivetrain, at floor level. (2026-12-07)

## Devices

### lift_motor

- Part: goBILDA 5203 Yellow Jacket, 312 RPM. (2026-12-07)
- Drives: the lift's spool. (2026-12-07)
- Between: direct to a 38 mm spool. (2026-12-07)
- Direction: positive power raises the lift. (2026-12-07)

## Known problems

- `back_left_drive` encoder cable drops out in hard turns. (2026-12-07)
```

- Each device entry uses the hardware name the code uses. Give it only the lines that apply and that the code does not already say.
- Leave out hub ports, tuned values, field facts and Part specs. Hub ports are in the hub's configuration. Tuned values are in code. Field facts come from the pathing library and the Competition Manual. Part specs come from the Corpus. The exception is a Part the Corpus does not hold. For that Part, record the spec the team confirms, with where the number came from.
- When a change renames a hardware name, rename the entry in the same change. When a device disappears from the code, ask whether it is off the robot before you remove its entry.

## The robot

Applies when the change has to run on the robot to be checked.

1. If the repo has the Tracer, read the `tracer` skill of `ftc-kit` first. Ask for the run as its "Asking for a run" part says. That part sends you to step 2 below to install, does its own steps, then sends you to step 3 below to tell the team what to do. Its other parts say how to read what happened.
2. Build and install the app over the USB cable from the root of the repo: `./gradlew :TeamCode:installDebug` on a Mac, `.\gradlew.bat :TeamCode:installDebug` on Windows. If Gradle stops because of the Java version, set `JAVA_HOME` to the JDK inside Android Studio. On a Mac that is `/Applications/Android Studio.app/Contents/jbr/Contents/Home`. Install only while no OpMode is running. If the Driver Station has not reconnected about a minute after the install, ask the team to turn the robot off and on.
3. Tell the team which OpMode to select and what to do with the robot. Say what will move, how far, and whether it moves on Init or on Start. Ask the team to keep hands clear and a finger on Stop. The one exception is an OpMode that sends no power during Init, such as one that reads an encoder while a student moves a lift by hand. Say so when you ask, and ask that nobody press Start while hands are on it. Also see to each of these that fits the run:
   - A mechanism's first run: its motor power capped low in the code, such as 0.3, by a named constant.
   - The first run of new or changed drive code, the first run after the SDK or a library the drive uses changed version, or the first run with the Tracer: the drive wheels off the floor. The first run with the Tracer is the one where step 4 of the tracer skill's "Asking for a run" part finds the hub's `/sdcard/FIRST/tracer/` folder missing or with no Trace in it.
   - The first run of an autonomous that is new, or whose code, pathing library or SDK version changed: the drive speed limited in the code. It runs first with the wheels off the floor, then on the floor. Off the floor the path may never finish, because the odometry sees no motion. Say which way the wheels should turn first, and ask the team to press Stop after a few seconds.
   - Any run that drives on the floor: clear floor around the robot. Ask the team to unplug the USB cable just before they press Init, after your last adb command, and to plug it back in after the run.
4. The team always starts and stops the OpMode. You never start or stop it.
5. Never push a configuration file to the hub.

To check that the code builds without the robot, run `./gradlew :TeamCode:assembleDebug`. To check pure logic, run the repo's unit tests with `./gradlew :TeamCode:testDebugUnitTest`. On Windows, use `.\gradlew.bat` in place of `./gradlew`.

## Closing

Applies every time, after any change.

End with these four parts, in this order. Use words a student who has not read the diff can follow.

1. What changed and why.
2. What was checked and what was not, such as "built and unit-tested, not yet run on the robot".
3. What to do on the robot next, and what the team should see if it worked.
4. Anything written to `ROBOT.md`, and any assumption you made.

A Practice offer, if there is one, comes after the four parts.

## Kit updates

Applies the first time in a session that you call `list_sources`.

1. Read the line `Newest FTC Agent Kit version: X.` at the top of its result.
2. Compare X with the `Kit version` line at the top of this file. If X is "not set" or equal to it, do nothing.
3. If they differ, tell the student once in the session that a newer Kit is available. Give the update command for the agent you are running in:
   - Claude Code: `claude plugin marketplace update ftc-agent-kit`, then `claude plugin update ftc-kit@ftc-agent-kit`, then restart Claude Code.
   - Codex: `codex plugin marketplace upgrade ftc-agent-kit`.
   - Antigravity: `agy plugin install https://github.com/ftc-agent-kit/ftc-kit`.
4. Never run the command yourself.

## Signing in

Applies when a Kit tool asks for a sign-in, says the account is on no team, or cannot be reached. An error about the call itself, such as an unknown scope, is yours to correct. A sign-in lasts about a month.

1. Tell the student how to sign in with Google, then call the tool again:
   - In Claude Code, run `/mcp` and choose the server whose name ends in `ftc`.
   - In Codex, run `codex mcp login ftc` in a terminal. On a Mac, if `codex` is not found, put `/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/` in front of it. This comes from Codex's docs and has not been tried with the Kit.
   - In Antigravity, the sign-in page should open in the browser by itself. If it does not, ask the student to run `agy plugin list` and check that `ftc-kit` is there and enabled. This has not been tried with the Kit.
2. A student on no team yet lands on the Kit's team page. There they create a team, or join one with the join link from their team's admin, then press **Finish connecting**. If team creation is closed, only the join link works. If more than 15 minutes pass, start again from step 1.
3. If the tool still fails, show the error and say that the Kit's Corpus cannot be reached. Work as "Library lookups" says for a library the Corpus does not hold, and say so in the closing. A fact from the Competition Manual, such as a rule or a field dimension, has no such fallback. Never give one from memory. Ask the team to read it from the manual.
