# 6. Skip unchanged writes

## Outcome

Hardware writes are skipped when the value has not changed.

## Why it matters on the robot

Each motor power or servo position the code sends is a command to the hub, and the code waits for the hub's reply before it goes on. A loop that writes every motor every time spends much of its time waiting.

The FTC SDK already skips a motor's `setPower` or a servo's `setPosition` when the value is exactly equal to the last one sent within about half a second. It does not skip a value that differs by a tiny amount. A controller's output almost never repeats exactly, so most of its writes still reach the hub. Skipping a write when the change is below a small tolerance removes those. `setVelocity` has no such check in the SDK, so every call is sent.

Choose the tolerance with care. A tolerance that is too large leaves the motor at an old power.

## How to tell the repo already does it

- Motor and servo writes go through a wrapper or a library class that compares the new value with the last one sent and skips small changes.
- If the repo has the Tracer, a device's `#summary` line shows `calls` and `changes`. The Tracer records the value the code passed, so many changes per second from a controller's tiny steps show writes that a tolerance would skip.

## How this looks in plain OpModes

Keep the last value sent for each motor and servo. Write only when the new value differs from it by more than a tolerance, or when the new value is exactly zero, so that a stop is never skipped.

## How this looks in CubeLib

CubeLib does not wrap hardware. The Reference Repo's `lib/hardware/` package has `CachedMotor` and `CachedServo`, which skip a write below a tolerance. Subsystems use them in place of the SDK's motor and servo.

Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/lib/hardware/CachedMotor.java`
Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/lib/hardware/CachedServo.java`

## How this looks in SolversLib

`MotorEx` and `ServoEx` skip a write that is within `cachingTolerance` of the last one. The default tolerance is effectively off, so set it. Search SolversLib's API in the Corpus for `cachingTolerance` before you set it.

## How this looks in NextFTC v2

`NextMotor` and `NextServo` skip a write within `cacheTolerance` of the last one, and the tolerance is on by default. Search NextFTC v2's API in the Corpus for `cacheTolerance` to see its default.
