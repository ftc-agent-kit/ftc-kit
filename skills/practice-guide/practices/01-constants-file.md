# 1. Names and tunables live in the constants file

## Outcome

Hardware names and tunables live in the subsystem's constants file and nowhere else, tuning OpModes included.

A hardware name is the string the code passes to `hardwareMap.get`. A tunable is a number someone adjusts on the robot, such as a gain, a setpoint or a servo position.

## Why it matters on the robot

A hardware name must match the name in the hub's configuration exactly. `hardwareMap.get` throws `IllegalArgumentException` ("Unable to find a hardware device with name ...") when it does not. A second copy of the string, often in a tuning OpMode, keeps the old name after a rename. That OpMode then fails at init on the robot, far from the change that broke it.

A tunable with two copies splits the same way. A student tunes the copy in the tuning OpMode, and the match code keeps the old value.

## How to tell the repo already does it

- Each string passed to `hardwareMap.get` appears once in the repo, as a constant in a constants file.
- Each tunable is a field in a constants file.
- Tuning OpModes read the same constants as the match code. They hold no string literal for a device and no copy of a gain.

## How this looks in plain OpModes

Give each mechanism one class of constants. Its fields hold the hardware names and the tunables. Match OpModes and tuning OpModes both read those fields.

## How this looks in CubeLib

CubeLib has no constants construct. The Reference Repo gives each subsystem one constants class in `robot/constants/`. The subsystem and its tuning OpMode both read it.

Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/constants/LiftConstants.java`
Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/opmode/tuning/LiftTuner.java`
