---
name: debug
description: Find and fix why FTC robot code does the wrong thing or nothing, when the cause is not known yet. Covers a bad run on the robot, code that will not build or install, a slow loop, and code that asks for a device the hub's configuration does not have. Use when a student says 'the robot did X instead of Y', 'the lift won't move', 'it crashed', 'Gradle fails', 'it won't deploy', 'the loop is slow', 'unable to find a hardware device' or 'it worked yesterday'.
---

# Debug

Debug finds an unknown cause and fixes it. Once the cause is known to be a number, Tune takes over. A failure caused by a version change belongs to Upgrade.

## Start

1. Read the `groundwork` skill of `ftc-kit` and follow the parts that apply.
2. Ask what the team expected, what they saw, and whether it ever worked.
3. Find out whether the code has ever run on the robot. Build may have ended "built, not yet run".
4. Read the "Known problems" in `ROBOT.md`. They are evidence.
5. If the failure started with a version change, such as a new SDK or library version, follow the `upgrade` skill of `ftc-kit`.
6. Pick the branch: "A bad run", "Will not build or install", "A slow loop", or "Code and hub configuration disagree".

## Rules for every branch

- Make no fix until a Trace line, a log line or a code path shows the cause.
- When a Trace lacks what you need, add `Tracer.log` calls and ask for another run.
- Make one change at a time.
- When you first need a Trace, read the `tracer` skill of `ftc-kit` and follow the parts that apply. Debug never requires the Tracer.
- Ask for every run as the tracer skill's "Asking for a run" part says. That part also covers a repo without the Tracer.
- If the team declines the Tracer, work from the SDK's own log, the student's account and telemetry you add. The SDK's log holds crash stack traces. Read it as the tracer skill's "Reading the SDK's log" part says. Your closing says what you could not see.

## A bad run

1. Ask for a run of the action that fails. If the failure moved the robot hard or the wrong way, first say how to make the repeat safe, such as the drive wheels off the floor and a low power cap. For a sensor or camera, reuse the readings OpMode Build left, if the repo has one.
2. Read the Trace, or without one, what the team saw. Compare what the code commanded with what the team expected.
3. If the Trace shows the right command and the mechanism did not follow, the problem is physical. Say what to check on the robot. Record it in `ROBOT.md` under "Known problems" once the team confirms it.
4. If the cause turns out to be a number, ask once whether to tune it now. On a yes, follow the `tune` skill of `ftc-kit`.
5. Otherwise fix the code and follow "Proof".

## Will not build or install

1. Read the Gradle or adb error.
2. Change only files in the repo.
3. Ask before anything that removes the app from the hub or installs software on the laptop.
4. Build and install again as step 2 of the Groundwork's "The robot" part says.

## A slow loop

The scale for loop rate:

| Loop rate | Verdict |
| --- | --- |
| Under 20 Hz | Bad |
| 30 Hz | Acceptable |
| 50 Hz | Fine |
| Above 50 Hz | Good |

1. Measure first. Read the loop time from the Trace's `#loop` line. Work out hub calls per loop from the `#count` lines of the `dev:` names and the `#loop` line. For a `LinearOpMode`, add the loop-time call that the tracer skill's "What to trace" part names.
2. Sensors, odometry computers and bulk reads are not in a Trace, so find those in the loop's code.
3. Name the biggest costs, with numbers. The Kit has no time per call, so state none from memory.
4. Fix one at a time, such as a missing bulk read, a repeated write of an unchanged value, or a call that blocks. Practices 5, 6 and 7 of the Practice Guide describe these. Measure again after each fix.
5. These fixes are the task the team asked for, so they need no separate yes.
6. Stop at 50 Hz unless the team asks for more.

The Tracer's own cost per loop is unmeasured, so a loop time from a Trace includes it. Say so when you report the number.

## Code and hub configuration disagree

1. If the repo has the Tracer, read the configured devices and the failed lookups from a Trace. Without it, read the hub's configuration as the tracer skill's "Reading the hub's configuration" part says.
2. Show the names the code asks for beside the names the hub has. Ask which side is right.
3. Make a code-side fix yourself. The student makes a hub-side fix on the Driver Station. Never push a configuration file to the hub.

## No robot at hand

Work from the code, any Trace already pulled, and the student's account. Change behaviour only when the evidence in hand proves the cause, such as a stack trace. Otherwise add `Tracer.log` calls for the next run, and end with "likely cause, not confirmed" and the exact check to do at the robot.

## Proof

1. A fix is confirmed only when a new Trace of the same action no longer shows the failure.
2. With no Tracer, the team's report counts. Say in the closing that the fix rests on it.
3. Clean up as the tracer skill's "Cleaning up" part says. Remove any telemetry you added the same way.
4. End with the Groundwork's closing.
