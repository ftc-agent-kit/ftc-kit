---
name: tune
description: Find the right numbers for FTC robot code that works but not well enough, such as PID and feedforward gains, Pedro Pathing tuning, servo positions, lookup table rows, or lifting a power cap. Use when a student says 'tune the lift', 'the arm overshoots', 'the lift oscillates around its target', 'the flywheel is slow to reach speed', 'tune Pedro' or 'find the claw's open position'. If the cause is not yet known to be a number, use Debug. Not for a value the student already chose.
---

# Tune

Tune finds values once the cause of a problem is known to be a number. If the cause is unknown, follow the `debug` skill of `ftc-kit` instead.

## Start

1. Read the `groundwork` skill of `ftc-kit` and follow the parts that apply.
2. Find the values to tune. Build's closing lists its untuned values by name and file, and Upgrade's lists the tuned values whose meaning changed. Otherwise ask the team which mechanism.
3. Pick the branch: "A controller", "Values found by hand", or "A library's own tuning procedure", such as Pedro Pathing's.
4. When you first need a Trace, read the `tracer` skill of `ftc-kit` and follow the parts that apply.

## Lifting Build's power cap

This applies while the mechanism still runs under Build's cap. Raise the cap in steps, each on the team's yes. Ask for each yes only after a run at the current cap showed the mechanism moving the right way and stopping at the limits the code enforces, short of the hard stops. Tune gains after the cap is lifted, because the gains depend on it.

## Agree on good enough

1. Before the first run, propose a goal in physical terms, such as "within 50 rpm of the target inside one second". The team confirms or corrects it.
2. Tuning is done when two runs in a row meet the goal.
3. If the team's goal is open-ended, such as "make it better", report the measured numbers after each round. The team says when to stop.
4. If several rounds bring no gain, stop. Say so, and name the likely mechanical cause.

## A controller

1. Use the repo's tuning OpMode for this mechanism if it has one. If it lacks one of the values in step 2, add it as step 2 says, and leave how it moves the target as the repo has it. Otherwise write one in the repo's tuning folder, reading the hardware names from the constants file. Leave it there.
2. A new OpMode steps the target back and forth by itself. Keep every target inside the limits Build wrote into the constants file. If there are none, ask for them first. Start with a small step in the middle of travel. The OpMode logs the target, the measured value, the controller's output and the battery voltage with `Tracer.log`. The Tracer reads nothing from the hub, so the OpMode reads the voltage itself from the SDK's `VoltageSensor`. With no Tracer, the OpMode shows the same values as telemetry, and the student reports them or graphs them on FTC Dashboard.
3. To save deploys, one run may try a few candidate values back to back, ordered from the gentlest to the strongest. Log which candidate is active. If the measured value leaves the limits, the OpMode stops the motor and tries no further candidate.
4. Change a value by an edit and a redeploy. The student may instead change values live in Panels or FTC Dashboard. The OpMode logs each value, so the Trace shows which one ran.
5. Before each run, follow the Groundwork's "The robot" part. Never ask a student to hold or move a mechanism by hand after Start, or during Init of an OpMode that sends power on Init.
6. After each run, read the Trace. Say what to change and why. If the first Trace shows a cause that is not a number, such as two writers to one motor or a loop under 20 Hz, follow the `debug` skill of `ftc-kit`.

Tune the terms in this order:

- Feedforward first, then P. Find a holding feedforward from the Trace, as the output while the mechanism holds still.
- For a mechanism that already has gains, check that the feedforward holds, then lower P before adding D.
- A flywheel gets no D. Elsewhere, add D only when the Trace shows overshoot or oscillation that P alone does not settle.
- Keep I at zero in most subsystems, because the sum winds up while the mechanism is held back. If you add I, limit the sum and say why it was needed.

## Values found by hand

Servo positions, the rows of a measured table, autonomous poses and other single numbers, such as a timeout, are the student's work, with the gamepad or FTC Dashboard, whichever the team uses. You do not run this loop and you do not pick the values.

1. If the repo has no tuning OpMode for this, write one that lets the student move the servo or mechanism and shows the value. It sends no position until the student presses a button, starts from a position the student names, and moves in small steps, such as 0.01 per press. If the repo has one, read it for the same three things before the first run. Tell the team which it lacks and offer to add them.
2. Before each run, follow the Groundwork's "The robot" part. Before a servo's first command, ask the team to take the load off the mechanism with the OpMode stopped.
3. If the student marks a value with a gamepad button and the OpMode logs it, read the value from the Trace. Otherwise ask the student for it.
4. Write each value the student reports into the constants file.

## A library's own tuning procedure

This branch covers Pedro Pathing and any other library that ships its own tuners.

1. Search the library's scope for its tuning procedure. Follow it in the library's order, with the tuners the library ships. Write no tuners of your own.
2. Before each run, name the next tuner and what to watch for, and follow the Groundwork's "The robot" part.
3. For an automatic tuner, look for its result in the Trace's telemetry entries and write it into the constants file. If the Trace does not hold it, ask the student to read it off the Driver Station.
4. For a manual tuner, the student changes values live, as the library's docs say, and reads the final values to you. Write them into the constants file.

## Live tuning from a second device

Panels and FTC Dashboard work over the robot's Wi-Fi. When the team uses them, tell the student that a second device, such as a phone, has to join the robot's Wi-Fi. The laptop keeps its own internet. For a run that drives on the floor, its USB cable still comes out, as the Groundwork's "The robot" part says.

## Finish

1. Keep the tuning OpMode and its `Tracer.log` calls. This is the one exception to the tracer skill's "Cleaning up" part. Remove any other calls you added, as that part says, and list the kept calls in the closing.
2. End with the Groundwork's closing. In its first part, give each value's old and new number.
