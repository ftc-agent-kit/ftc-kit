---
name: tracer
description: FTC Tracer. Read before installing or removing the Tracer, adding Tracer.log calls, asking a team for a run on the robot, or pulling and reading a Trace. Also holds the adb commands for reading a Control Hub's files, configuration and log over the USB cable. A request that matches a Skill of the Kit goes to that Skill first.
---

# FTC Tracer

The Tracer is a library a team adds to its Team Repo. It records what happens during each OpMode run on the robot, and stores one Trace per run on the Control Hub. You read a Trace to see what the robot did.

Each part below opens with the condition under which it applies. Skip a part whose condition does not hold.

Nothing about the Tracer has run on a robot yet. If a command or a file below does not behave as described, tell the team exactly what you saw.

## Finding adb

Applies before any adb command in this file.

adb is the tool that talks to the Control Hub over the USB cable. Find it through the Android SDK that the repo's build already uses.

1. Read `sdk.dir` in `local.properties` at the root of the Team Repo.
2. On Windows, the value has backslash escapes, such as `C\:\\Users\\sam\\AppData\\Local\\Android\\Sdk`. Remove one level of escaping to get the real path: `C:\Users\sam\AppData\Local\Android\Sdk`.
3. adb is `<sdk.dir>/platform-tools/adb` on a Mac and `<sdk.dir>\platform-tools\adb.exe` on Windows.
4. If `local.properties` is missing, ask the team to open the Team Repo in Android Studio once, which writes it.

Write adb commands for the shell you have:

- In zsh or bash on a Mac: `"/Users/sam/Library/Android/sdk/platform-tools/adb" devices`
- In PowerShell: `& "C:\Users\sam\AppData\Local\Android\Sdk\platform-tools\adb.exe" devices`
- In bash on Windows: `"C:/Users/sam/AppData/Local/Android/Sdk/platform-tools/adb.exe" devices`

The rest of this file writes plain `adb` in place of the full path. The arguments are the same in every shell except Git Bash on Windows. In Git Bash, put `MSYS_NO_PATHCONV=1` before any adb command that has a path starting with `/`, as in `MSYS_NO_PATHCONV=1 adb shell ls /sdcard/FIRST/tracer/`. Without it, Git Bash turns `/sdcard/...` into a Windows path. This file puts patterns in double quotes, because single quotes do not work in `cmd.exe`. Neither point has been tried on Windows.

Check the connection with `adb devices`. A line that ends in `device` means the hub is connected. If no line ends in `device`, ask the team to plug the USB cable into the Control Hub and the laptop. If more than one line ends in `device`, ask which one is the Control Hub, and put `-s <serial>` after `adb` in every command, with the serial from that line.

## Offer and install

Applies when a Skill needs a Trace or the team asks for the Tracer, and no Gradle file of the repo has `io.github.ftc-agent-kit:tracer` or a `tracer-*.jar` line.

1. If `AGENTS.md` records that the team declined the Tracer, do not offer it again. Tell the team you have no Trace to read, and work without one.
2. Otherwise ask one yes-or-no question that names what the team gets and what it costs. Example: "I can add the Tracer. It records every run on the robot, so I can read what happened when something goes wrong. It's one Gradle line and no change to your OpModes. Want it?"
3. On a no, record the decline as a Convention line, as the Groundwork's "Recording a Convention" says. Example: `- No Tracer in this repo. (team's choice, 2026-12-07)`
4. On a yes, search the repo's Java files for `TracerHook` and `package org.ftcagentkit.tracer`. A match is a copy of the Tracer's code, such as an earlier prototype. Show where it is and ask the team to remove it before you go on. Two copies would each record every run.
5. Open the Gradle file that holds the repo's `repositories` and `dependencies` blocks. That is `build.dependencies.gradle` at the root, or `TeamCode/build.gradle`.
6. If the `repositories` block of that file, or of the root `build.gradle`, has no `mavenCentral()` line, add one. The FTC template already has it.
7. Add `implementation 'io.github.ftc-agent-kit:tracer:0.2.0'` to the `dependencies` block.
8. Build and install as step 2 of the Groundwork's "The robot" part says. Change no OpMode. The Tracer attaches itself when the app starts. Check that it attached, as steps 2 and 3 of "Asking for a run" say.

The Tracer builds against FTC SDK 12.0.0, 11.1.0 and 11.0.0. It has not run on a hub with any of them. On another SDK version, tell the team it has not been tried there.

## Where Traces are stored

Applies whenever you look for a Trace on the hub.

Traces live on the hub in `/sdcard/FIRST/tracer/`, one file per run, named `<run>-<OpMode name>-<yyyyMMdd>-<HHmmss>.txt`, such as `00042-Shooter_TeleOp-20261207-174422.txt`. The run number has at least five digits and is one more than the highest run number in the folder. In the OpMode name, each character other than a letter, a digit or `_` becomes `_`, and the name is cut to 40 characters. The time is the hub's clock when Init was pressed.

Before each run, the Tracer deletes the oldest Traces until the folder holds at most 448 MiB, so all Traces together stay under 512 MiB. Pull a Trace you need before many more runs bury it.

## What to trace

Applies when a task needs a value from a run.

First check whether the Baseline Trace already holds it. The Baseline Trace is everything the Tracer records with no edits to the team's code:

- Commands to motors, servos and CR servos, such as `dev:lift.setPower`, when the value passed changes.
- Motor reads the code makes, such as `dev:lift.getCurrentPosition`, when the value returned changes.
- Driver Station telemetry, as `tel:<caption>` for `addData` and `line:<n>` for an `addLine(text)`. n counts every `addLine` call since the last `update()` or `clear()`, with or without text, from 1.
- Gamepad fields, as `pad1:<field>` and `pad2:<field>`, sampled every 20 ms.
- The Tracer's own records: `run:lifecycle` (`init`, `start`, `stop`), `run:loopMs` and `run:lookupFailed`.

If the value is not there, add a Team Event. Add `import org.ftcagentkit.tracer.Tracer;` and a call `Tracer.log(name, value)`. The value is text, a number or a boolean. Examples of what to log: a target, a state, or why a shot was blocked. If the value has no variable yet, create one.

- The Trace records it as `log:<name>`.
- `Tracer.log` writes an entry only when the value changes, so a call every loop is fine.
- Use a short, fixed name. Never build a name from a changing value, such as a loop count. A run holds at most 4096 names. Records under any further name go to `run:nameOverflow`.

For a `LinearOpMode`, the Trace has a loop time only if `Tracer.loopStart();` is the first line inside `while (opModeIsActive())`. Add it when the task needs the loop time. An iterative `OpMode` needs no call, and its first two loops after Start are left out of the loop time.

Keep a list of every call you add. The cleanup part needs it.

## Asking for a run

Applies when a change has to run on the robot.

With no Tracer in the repo, do steps 1 and 5 only, and ask the team what they saw.

1. Build and install as step 2 of the Groundwork's "The robot" part says.
2. Clear the old lines from logcat: `adb logcat -c`.
3. The first time you ask for a run in a session, check that the Tracer attached. Ask the team to choose Restart Robot on the Driver Station and wait until it is ready. Then run `adb logcat -d -s Tracer` and look for a line `attached folder=<path>`. If there is none, or there is a `not attached` warning, tell the team the Tracer is not running. For the rest of the session, ask for runs as with no Tracer. The clear in step 2 removes the `attached` line until the next Restart Robot, so look for it only after a Restart Robot. Then read the mode: `adb shell cat /sdcard/FIRST/tracer/mode`. No such file means `FULL`. `LOG_ONLY` records no motors, servos or telemetry, and `OFF` records nothing. If the task needs more than the mode records, tell the team and ask them to change it with the Driver Station OpMode **Tracer: Settings and Self-Test** (dpad up records more). Do not change the mode yourself. The team may have turned it down on purpose.
4. Note the newest Trace now on the hub: `adb shell ls /sdcard/FIRST/tracer/`. Write down the highest run number. If the folder does not exist yet, no run has been recorded, so any run number is new.
5. Tell the team what to run and how to stay safe, as step 3 of the Groundwork's "The robot" part says. Ask them to press Init, Start and then Stop.

## Pulling

Applies when the team has run the OpMode.

If the cable stayed in, wait for the stop line:

```
adb logcat -s Tracer:I -e "^stop run=" -m 1
```

The command returns when a run stops. Give it a time limit of about 10 minutes in your shell tool. If adb rejects `-e` or `-m`, run `adb logcat -d -s Tracer:I` every few seconds instead and search its output for a line that starts `stop run=`. That fallback has not been tried on a hub.

If no stop line has come about 10 seconds after the team pressed Stop, stop waiting and run `adb logcat -d -s Tracer`. A warning names the cause. An `init run=` line for the run proves the Tracer is attached. With no `init run=` line, the run was not recorded. A missing `attached` line here proves nothing, because step 2 of "Asking for a run" cleared it. Do the check in step 3 of "Asking for a run" before you ask for another run. Also ask the team whether the run has stopped and whether the cable is in.

If the cable was unplugged during the run, wait until it is back in, then read the stop lines still held in logcat:

```
adb logcat -d -s Tracer:I -e "^stop run="
```

Take the last line that holds `stop run=`. If there is none, list the folder with `adb shell ls /sdcard/FIRST/tracer/` and take the file with the highest run number.

The stop line looks like `stop run=42 file=/sdcard/FIRST/tracer/00042-Shooter_TeleOp-20261207-174422.txt entries=1234 bytes=56789 dropped=0 truncated=false syncMaxMs=4 opmode=Shooter TeleOp`. The file is complete when the stop line appears.

1. If the stop line has `off=true`, as in `stop run=? file=? off=true opmode=Shooter TeleOp`, the Tracer mode was `OFF` and there is no Trace. Pull nothing. Tell the team, as in step 3 of "Asking for a run".
2. If the stop line has `failed=true`, as in `stop run=42 file=... failed=true opmode=Shooter TeleOp`, the run has no complete Trace. Run `adb logcat -d -s Tracer:W` for the cause and tell the team. With `file=?` there is no file, so pull nothing. A named file holds only what was written before the failure and has no `#end`. Pull it only if that part helps.
3. Check the run. The `opmode=` value is the OpMode you asked for, and the run number is higher than the one you wrote down. If either check fails, tell the team and ask for the run again.
4. Make sure `.traces/` is in the repo's `.gitignore`. Add the line `.traces/` if it is missing. If the folder `.traces` does not exist at the root of the repo, create it with `mkdir .traces`.
5. Pull the file into `.traces/`, with the path exactly as `file=` prints it: `adb pull /sdcard/FIRST/tracer/00042-Shooter_TeleOp-20261207-174422.txt .traces/`. On a hub the path may start `/storage/emulated/0/FIRST/tracer/`. That is the same folder.

To see Tracer warnings, such as a device it could not record, run `adb logcat -d -s Tracer:W`.

While a run is live and the cable is in, you can read the end of its file on the hub with `adb shell tail -n 50 <file>`.

Without a cable, the team can download a Trace in a browser on the robot's Wi-Fi from `http://192.168.43.1:8080/tracer`. The page lists the Traces newest first and opens each as text. Ask the team to save the file into `.traces/` under its own name. It is for the pits. Never ask for it during a match.

## Reading

Applies when a Trace is in `.traces/`.

Never load the whole Trace. It can grow to 64 MiB. Use your search tool on the file.

1. Read the header: every line that starts with `#` before the first entry. `#opmode`, `#opmodeKind` and `#hubTime` say which run this is. `#mode` is `FULL` or `LOG_ONLY`. A Trace with no `#mode` line is from an older Tracer and is `FULL`. Each `#device` line names a configured device and says `recorded` or `not recorded`. A device with several names in the configuration is recorded under the alphabetically first one, which may not be the name the code uses.
2. Read the summary lines. Search for lines that start with `#summary`, `#loop`, `#lookupFailed`, `#dropped`, `#faults`, `#truncated` and `#end`.
3. Then search for the names and the time span you need.

The file is tab-separated text. Each entry is `<ms>\t<name>\t<value>`. `ms` is the time since Init in milliseconds, with three decimals. Entries are in time order. An entry is written only when the value differs from the last one for that name.

| Line | What it says |
| --- | --- |
| `#summary <name> <calls> <changes> <last value>` | `calls` counts every record of the name, changed or not. `changes` counts the entries written for it. |
| `#loop <source> <samples> <mean ms> <min ms> <max ms>` | Loop time. The source is `OpMode.time`, `loopStart` or `none`. With no samples, the three times are absent. |
| `#count <second> <name> <calls>` | Calls of one name during one whole second since Init. These lines appear among the entries of later seconds. |
| `#lookupFailed <count> <failure text>` | A `hardwareMap` lookup that failed, such as `get DcMotorEx "lift"`. |
| `#dropped <records>` | Records lost because more than 32768 came in 100 ms. |
| `#faults <count> [<first fault>]` | Tracer errors. A fault lost a record. It never affected the OpMode. |
| `#truncated <ms> <bytes>` | The Trace hit 64 MiB. After this line the file holds only the summary. |
| `#end <ms> <entries> <bytes>` | The last line. A Trace with no `#end` is from a run still going, a run cut off, for example by a power loss, or a run with a failed stop line. |

For arithmetic over many entries, such as an average or the time between two events, write a throwaway script and keep it outside the repo.

Values are written as the code passed them, before the SDK clips them or applies the motor's direction. A whole number has no decimal point. Enum values appear by name, such as `BRAKE`. For `addData(caption, null)` the Trace says `null`, while the Driver Station shows nothing.

## What a Trace cannot show

Applies before you draw any conclusion from a Trace. State the limits that touch your conclusion.

- A `LOG_ONLY` Trace has no `#device` lines and no `dev:` or `tel:` entries. It holds the lifecycle, the gamepads, `Tracer.log` and `Tracer.loopStart`. An iterative OpMode has a loop time in it only if it calls `Tracer.loopStart()`.
- Only devices of the SDK's `DcMotorImplEx`, `ServoImplEx` and `CRServoImplEx` classes are recorded. IMUs, sensors, odometry computers, cameras, `LynxModule`, voltage sensors, custom drivers and subclasses are not. Their `#device` line says `not recorded`.
- Motor `getPower`, `isBusy`, `setPIDFCoefficients`, `setTargetPositionTolerance`, `setPowerFloat` and `setCurrentAlert` are not recorded. Neither are servo `getPosition`, `getPulseWidth`, `scaleRange` and `setPwmRange`. On SDK 12, `setPulseWidth` on a servo or CR servo is recorded as `dev:<servo>.setPulseWidth`.
- Telemetry given as a function, `telemetry.log()`, `Line.addData`, `Item.setValue` and `speak` are not recorded. FTC Dashboard packets are not recorded.
- Gamepad presses shorter than 20 ms are missed.
- The Tracer makes no hub reads of its own. It records only what the code asked for. A sensor the code never read leaves nothing.
- A write that a team's wrapper skipped never reached the device, so the Trace has nothing for it.
- The Tracer's own cost per loop has not been measured on a hub.
- With the Tracer, `addData` with a format, or with an object other than text, a number, a boolean, a character or an enum, makes its text on every call, on the team's thread. The SDK alone makes it once per transmit, every 250 ms by default. If an object's `toString()` reads the hardware, that read happens on every such call. This cost on a hub has not been measured either.
- Code that casts `telemetry` to the SDK's `TelemetryImpl` throws `ClassCastException` while the Tracer is attached.
- While the Tracer is attached, `hardwareMap.getAll(...)` can list motors and servos in a different order on each run. Without it, the order stays the same for the whole app session. This was read in the SDK's code and has not been seen on a hub.

## Cleaning up

Applies when a fix is confirmed on the robot.

1. Remove every `Tracer.log` call and every `Tracer.loopStart()` call you added for the investigation.
2. Keep a call only if the team asks to keep it.
3. List the calls you kept in your closing.

## Taking the Tracer out

Applies when the team asks to remove the Tracer, or the Tracer stops the team's code from working as it does without it.

1. Remove every `Tracer.log` call, every `Tracer.loopStart()` call and every `import org.ftcagentkit.tracer.Tracer;`. The build fails while any is left.
2. Delete the Tracer's Gradle line: `implementation 'io.github.ftc-agent-kit:tracer:...'`, or `implementation files('libs/tracer-0.2.0.jar')` together with `TeamCode/libs/tracer-0.2.0.jar`. Leave the `mavenCentral()` line, which other libraries use.
3. Build and install as step 2 of the Groundwork's "The robot" part says. The Traces stay in `/sdcard/FIRST/tracer/` until someone deletes them.
4. If the team asked for the removal, record it as a Convention line, as step 3 of "Offer and install" says.

## Sharing a run

Applies when the student asks to share a run, such as "share this run".

1. Tell the student the Trace's size.
2. If it is over 50 MB, do not commit it, because GitHub warns above that size. Offer to commit the run's stop line and the Trace's summary lines in its place, as a text file in `traces/`.
3. Otherwise copy that one Trace from `.traces/` to `traces/` at the root of the repo, and commit it.
4. Push only when the student asks.

Share one Trace at a time. Each one is large.

## With no agent at hand

Applies when the team wants a Trace without the agent, such as at a competition.

Any device on the robot's Wi-Fi can download a Trace from the hub's built-in web server. Open `http://192.168.43.1:8080/downloadFile?name=FIRST/tracer/<file>` in a browser, with the Trace's file name in place of `<file>`. The address `192.168.43.1` is the Control Hub's address on its own Wi-Fi as the Kit's research found it. The `downloadFile` route was read in the FTC SDK's source and has not been tried on a hub. The file name is on the hub's list from `adb shell ls /sdcard/FIRST/tracer/`, or the team reads it from the stop line.

The agent itself keeps using adb over the cable, because a laptop on the robot's Wi-Fi has no internet.

## Reading the hub's configuration

Applies when you need hub ports or device types, which live in the hub's configuration and not in the code.

1. List the configurations: `adb shell ls /sdcard/FIRST/`. Each configuration is an `.xml` file.
2. Ask the team which configuration is active on the Driver Station.
3. Read it: `adb shell "cat '/sdcard/FIRST/<name>.xml'"`. The inner quotes keep a name with a space in one piece on the hub.

## Reading the SDK's log

Applies when you need what the SDK itself logged, such as a crash's stack trace, with or without the Tracer.

The Robot Controller app writes its log to `/sdcard/robotControllerLog.txt`. That path was read in the FTC SDK 12.0.0 code and has not been tried on a hub.

1. Make sure `.traces/` is in `.gitignore` and the folder exists, as in "Pulling".
2. Pull the log: `adb pull /sdcard/robotControllerLog.txt .traces/`
3. Never load the whole log. It is long. Search it with your search tool, such as for the OpMode's name or `Exception`.
