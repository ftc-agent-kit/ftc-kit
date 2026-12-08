# 3. One owner per device

## Outcome

Each hardware device has one owning subsystem. Callers set a wanted state and the subsystem does the writing.

A wanted state is what the caller wants, such as a lift height or "claw open". It is not a motor power or a servo position.

## Why it matters on the robot

Two pieces of code that write the same motor in one loop fight. The hub gets each write in turn, so the motor follows whichever came last, and it can jitter between the two. With one owner there is one place that writes the device, one place for its limits, such as the lift's top and bottom, and one place to look when the device does something wrong.

## How to tell the repo already does it

- Each device is fetched from `hardwareMap` in exactly one class.
- Other classes call that class's methods, such as `setWantedHeight`, and never call `setPower` or `setPosition` on its devices.
- Only the owning class writes the device, and it writes it from its update.

## How this looks in plain OpModes

Give each mechanism one class that fetches its devices in its constructor. The class has methods that set a wanted state and one update method that writes the devices. The OpMode calls the update once per loop.

## How this looks in CubeLib

A CubeLib subsystem implements `Subsystem`, which has `init`, `start` and `periodic`. The subsystem keeps its wanted state in a field and writes its devices in `periodic()`.

Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/subsystems/Lift.java`

## How this looks in SolversLib

A SolversLib subsystem extends `SubsystemBase`. It owns its devices and writes them in `periodic()`, which the `CommandScheduler` runs. Search SolversLib's examples in the Corpus for a subsystem before you write one.

## How this looks in NextFTC v2

NextFTC v2 has the `Mechanism` construct for a part of the robot. Search NextFTC v2's examples in the Corpus for a `Mechanism` before you write one.
