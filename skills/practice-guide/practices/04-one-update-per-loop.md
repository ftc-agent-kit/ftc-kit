# 4. One update per subsystem per loop

## Outcome

Each subsystem updates exactly once per loop.

## Why it matters on the robot

A subsystem's update reads its sensors, runs its controllers and writes its devices. Run twice in one loop, it does all of that twice. Each extra hub read and each changed write waits for the hub's reply, so the loop gets slower. A controller that measures the time between its calls sees one very short gap and one long gap in every loop, so its derivative term jumps.

The usual cause is two callers: a scheduler that updates every registered subsystem, and robot code that also calls each subsystem's update by hand.

## How to tell the repo already does it

- Follow every call to each subsystem's update method from the OpMode's loop. Exactly one path reaches it per loop.
- If the repo has the Tracer, compare a device's calls per second in the Trace's `#count` lines with the loops per second from `run:loopMs`. A device written every loop by one owner has about one call per loop. Two calls per loop point to a second update.

## How this looks in plain OpModes

The OpMode's loop calls each subsystem's update once, in one place, and nothing else calls it.

## How this looks in CubeLib

The robot class extends CubeLib's abstract `Robot` and passes each subsystem to `register(...)`. The OpMode calls the robot's `periodic()` once per loop. That `periodic()` calls the `CommandScheduler`'s `run()`, which calls each registered subsystem's `periodic()` once and then each running command. Never call a registered subsystem's `periodic()` yourself as well.

Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/ExampleRobot.java`

## How this looks in SolversLib

The `CommandScheduler` calls each registered subsystem's `periodic()` once per `run()`. Make sure `run()` happens once per loop and that no other code calls `periodic()`. Search SolversLib's examples in the Corpus for `CommandOpMode` to see where `run()` is called.

## How this looks in NextFTC v2

Search NextFTC v2's examples in the Corpus for `NextOpMode` and `Mechanism` to see what updates a `Mechanism` each loop. Then check that nothing else updates it.
