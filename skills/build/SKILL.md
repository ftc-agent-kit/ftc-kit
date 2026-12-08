---
name: build
description: Add or change what an FTC robot does, such as a new mechanism, a button, a behaviour, an autonomous routine, or a sensor or camera. Use when a student says 'add an intake', 'make the A button raise the lift', 'add a PID to the arm', 'write an auto that parks', 'use the colour sensor' or 'add a webcam'. Not for tuning numbers (Tune) or for code that does the wrong thing or runs slowly (Debug).
---

# Build

Build adds or changes robot behaviour. It ends when the new code runs on the robot with untuned values, and it tells the team that tuning is next.

## Plan

1. Read the `groundwork` skill of `ftc-kit` and follow the parts that apply.
2. Pick the branch: "A mechanism, button or behaviour", "An autonomous", or "A sensor or camera".
3. Cut a large request into pieces, such as the intake before the shooter. Each piece reaches "Ran on the robot" before the next one starts.
4. Write a few lines saying what you will add. In the same message, ask for every fact you need that the request, the code and `ROBOT.md` do not hold, such as:
   - The mechanism's limits, meaning how far it can travel and where its hard stops are.
   - For a control, which gamepad and which button, and whether the mechanism moves while the button is held or goes to a set position, such as a height. Check the repo's existing mappings for a clash.
   - For a servo, whether anyone has measured its positions.
5. Go ahead on the answers. There is no separate step to approve the plan. The one exception is an autonomous, below.

## Safe the first time it runs

- Cap motor power low for a new mechanism's first run, such as 0.3, as a named constant that clamps whatever the code sends to the motor. Leave a mechanism that already runs as it is. Tune raises the cap. For a motor run by `setVelocity`, cap the velocity the same way.
- Write the limits into the constants file. Clamp every target to them, and for a mechanism moved by power, stop the motor at each limit.
- Never command a servo to a position nobody has measured. If the positions are unmeasured, write the mechanism without the position values and the calls that use them. Close as "Built, not yet run" and name finding the positions, with Tune, as the next step. Finish when the team comes back with them.
- Work out every other new number from a Part's spec, or mark it as a starting guess for Tune. For a spec, search the `parts` scope and name the Source in your closing.
- For a new device, tell the team the exact name and type to add to the active configuration on the Driver Station. Use the name the code asks for.

## A mechanism, button or behaviour

1. Write the code the way the repo already does things.
2. Follow "Run it".

## An autonomous

1. Repeat the routine back in words: where the robot starts, what it does in order, and where it ends. Wait for a yes.
2. Work out each pose from the field dimensions in the Competition Manual (scope `manual`). Mark each pose as untuned.
3. Write the routine for one alliance. Get the other alliance from the repo's flip. If the repo has no flip, write the other alliance the way the repo already does, and check the field's symmetry in the manual. Never assume last season's flip.
4. For the first run, limit the drive speed with the pathing library's own limit or a named constant.
5. Follow "Run it".

## A sensor or camera

1. First write a small OpMode that only shows the readings on the Driver Station.
2. Ask for a run as the Groundwork's "The robot" part says. Ask the team whether the readings make sense. Fix the readings before anything else.
3. Then write the behaviour that depends on them.
4. Follow "Run it".

## Run it

1. If the repo has the Tracer, read the `tracer` skill of `ftc-kit` and ask for the run as its "Asking for a run" part says. Otherwise build, install and ask for a run as the Groundwork's "The robot" part says. Before the run, tell the team what they should see.
2. With a Trace, pull and read it as the tracer skill says, and check that each mechanism moved as commanded. Otherwise ask the team what they saw.
3. Compare the run with what you said to expect. If it does not match and the cause is not plain, follow the `debug` skill of `ftc-kit`.

## Finish

Build has two endings:

- **Ran on the robot.** The team ran it, and a Trace or the team's report matches what you said to expect.
- **Built, not yet run.** It compiles and its unit tests pass. Never call this ending "done" or "working". The closing names the exact check to do at the robot next time.

End with the Groundwork's closing. In its third part:

1. List each untuned value by name and file, and mark each as a starting guess. Include the power cap and any speed limit.
2. Say that tuning is next, and that it starts when the team asks for it.
