# 10. Pure logic is unit-tested off the robot

## Outcome

Pure logic is separated from hardware and unit-tested off the robot.

Pure logic is code that turns numbers into numbers, such as a ticks-to-inches conversion, a lift's height limits, a shot angle or a field flip. It uses no hardware, no `HardwareMap` and no telemetry.

## Why it matters on the robot

Robot time is scarce, and a bug found on the robot costs a build, an install and a run. A unit test runs on the laptop in seconds, with no robot. Logic mixed into hardware code cannot be tested that way, because the FTC SDK's hardware classes need a robot to run.

Tests also let the agent check its own change before anyone takes it to the robot.

## How to tell the repo already does it

- Classes of pure logic import nothing from `com.qualcomm` or `org.firstinspires.ftc.robotcore`.
- Tests for them are under `TeamCode/src/test/java/`.
- `TeamCode/build.gradle` has a `testImplementation` line for JUnit, such as `testImplementation 'junit:junit:4.13.2'`.
- `./gradlew :TeamCode:testDebugUnitTest` passes. On Windows, run `.\gradlew.bat :TeamCode:testDebugUnitTest`.

## How this looks in plain OpModes

Move each calculation out of the OpMode or subsystem into a small class that takes numbers and returns numbers. The subsystem reads its devices, calls that class and writes the result. Write a JUnit test for the class.

## How this looks in CubeLib

CubeLib does not depend on the FTC SDK, so its classes run in a unit test. Its `PIDController` has a constructor that takes a `Clock`, so a test can control the time the controller sees. The Reference Repo keeps its pure logic in `robot/logic/` with a test for each class.

Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/logic/LiftMath.java`
Reference Repo: `TeamCode/src/test/java/org/firstinspires/ftc/teamcode/robot/logic/LiftMathTest.java`
