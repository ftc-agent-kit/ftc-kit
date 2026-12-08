# 5. Bulk reads, cache cleared once per loop

## Outcome

Hub reads are bulk reads, with the cache cleared once per loop.

## Why it matters on the robot

Without bulk caching, every read of an encoder position, a motor velocity, a digital input or an analog input is its own command to the hub, and the code waits for the reply. A bulk read gets all of those values for one hub in one command. Fewer round trips make a shorter loop, and a shorter loop makes every controller on the robot react sooner.

The cache also has to be cleared at the right time. In `MANUAL` mode the cached values stay until code calls `clearBulkCache()`, so a loop that never clears it reads the same stale values forever. A loop that clears it more than once does more bulk reads than it needs.

A bulk read covers digital inputs, motor encoder positions, motor velocities, motor busy flags, motor over-current flags and analog inputs. It does not cover I2C devices, such as an IMU or a color sensor, or a motor's current draw. Each read of those is still its own command.

## How to tell the repo already does it

- At init, the code calls `setBulkCachingMode` on every `LynxModule` from `hardwareMap.getAll(LynxModule.class)`.
- With `MANUAL`, the code calls `clearBulkCache()` on each hub exactly once per loop, before any subsystem reads.
- With `AUTO`, each value is read at most once per loop. In `AUTO` the SDK clears the cache when code reads the same value a second time, which costs another bulk read.

## How this looks in plain OpModes

At init, set every hub to `LynxModule.BulkCachingMode.MANUAL`. At the start of each loop, call `clearBulkCache()` on every hub, then run the subsystems. Look up `LynxModule` in the FTC SDK's scope in the Corpus before you write the calls.

## How this looks in CubeLib

CubeLib does not depend on the FTC SDK, so it has no hub code. The Reference Repo keeps the hub code in its season-agnostic `lib/hardware/` package. `BulkRead` sets every hub to manual caching, and the robot's `periodic()` clears the cache once at the start of each loop.

Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/lib/hardware/BulkRead.java`
Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/ExampleRobot.java`

## How this looks in SolversLib

SolversLib has `CommandScheduler.setBulkReading(HardwareMap, LynxModule.BulkCachingMode)`. It sets every hub's caching mode. With `MANUAL`, the scheduler's `run()` then clears every hub's cache at its end, once per loop. Check whether the repo already calls `setBulkReading` before you add a clear of your own. If it does, the cache is already cleared once per loop. Look the method up in SolversLib's scope in the Corpus before you write the call.

## How this looks in NextFTC v2

NextFTC v2 has `BulkReadHook`. Search NextFTC v2's examples in the Corpus for `BulkReadHook` to see how it sets the caching mode and when it clears the cache.
