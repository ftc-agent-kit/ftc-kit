# 7. Nothing in the loop blocks

## Outcome

Nothing in the loop blocks: no sleeps and no waiting on a sensor.

## Why it matters on the robot

The loop is the only place the robot reacts. While one part of the code sleeps or waits, the drivers' sticks do nothing, every other subsystem stops updating, and every controller holds its last output. A `sleep(500)` in teleop freezes the whole robot for half a second. A loop that waits for a sensor that never trips holds the robot until someone presses Stop.

A path follower suffers the same way. It only follows a path while the loop keeps updating it.

## How to tell the repo already does it

- Inside the main loop, and in everything it calls, there is no `sleep(...)`, no `Thread.sleep(...)` and no inner `while` that waits for a condition.
- A wait is a timer or a condition that the loop checks once per pass, and the code moves on when it holds.
- An autonomous runs as steps that the loop advances. It is not a list of calls with sleeps between them.

## How this looks in plain OpModes

Use an `ElapsedTime`: call `reset()` when a wait begins, and check `seconds()` or `milliseconds()` on each pass. Keep a small state variable for which step is running, and move to the next step when the time or the sensor says so.

## How this looks in CubeLib

A CubeLib command runs a `StateMachine` of `State`s, one step per loop. A `State` moves on through a `Transition` built from a `BooleanSupplier`. The `State` checks that supplier each time it runs, once per loop. `minTime` and `maxTime` are in milliseconds. A transition fires only after `minTime`, and the state ends at `maxTime` even if no transition fired. Give a state that waits on a sensor a `maxTime`, so a sensor that never trips cannot stall the command.

To show which step is running, give each `State` a name, as in `new State("park")`, and put `getCurrentStateName()` in telemetry. It returns null for a state with no name and once the machine has stopped. It needs CubeLib 1.0.0-beta.3 or later. An older CubeLib has no such method, so a repo on one keeps the step's name in its own field.

Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/commands/ScoreCommand.java`

## How this looks in SolversLib

A SolversLib command extends `CommandBase`, and the `CommandScheduler` advances it on each `run()`. Search SolversLib's examples in the Corpus for a wait or a sequence before you write one.

## How this looks in NextFTC v2

NextFTC v2 takes its commands from Ivy. Search the Ivy scope in the Corpus for a wait or a sequence before you write one.

## How this looks in Pedro Pathing

The follower moves the robot only while the loop updates it. Never wait for a path to finish inside the loop. Check each pass whether the follower is still busy, and move on when it is not. Search Pedro Pathing's scope in the Corpus for the follower's update and busy calls at the repo's Version Line.
