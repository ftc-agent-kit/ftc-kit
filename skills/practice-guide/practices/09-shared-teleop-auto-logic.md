# 9. Shared teleop and autonomous logic

## Outcome

Logic used by both teleop and autonomous lives in one place.

## Why it matters on the robot

A scoring sequence, an aiming calculation or a safety limit is often needed in both teleop and autonomous. With two copies, a fix found in teleop practice never reaches autonomous, and the robot behaves differently in the two periods of the same match. With one copy, every hour of driver practice also tests the autonomous code.

## How to tell the repo already does it

- Search teleop and autonomous OpModes for blocks that do the same job, such as the same calculation or the same sequence of device calls. There are none.
- Teleop and autonomous call the same class or schedule the same command for each shared action.
- Each OpMode holds little beyond setup and its own inputs: buttons in teleop, the path in autonomous.

## How this looks in plain OpModes

Put each shared action in its own class with methods both OpModes call. Teleop calls it when a button is pressed. Autonomous calls it at the right step.

## How this looks in CubeLib

Teleop and autonomous schedule the same `Command`. In the Reference Repo, `MainTeleop` and `MainAuto` are abstract OpModes, and both schedule `ScoreCommand`. Each alliance's OpMode, such as `BlueTeleop`, is a short subclass that passes its alliance.

Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/commands/ScoreCommand.java`
Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/opmode/teleop/MainTeleop.java`
Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/opmode/autonomous/MainAuto.java`
