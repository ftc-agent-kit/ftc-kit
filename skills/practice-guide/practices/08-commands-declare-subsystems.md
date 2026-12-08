# 8. A multi-step action is a command with requirements

## Outcome

A multi-step action is a command that declares the subsystems it needs.

## Why it matters on the robot

A multi-step action, such as "raise the lift, open the claw, lower the lift", uses several subsystems over many loops. If two actions run at once and both use the lift, they fight over it, as in Practice 3. When each command declares the subsystems it needs, the scheduler can stop the old command before it starts a new one that needs the same subsystem. A driver who presses a second button then gets the second action cleanly.

A command that is stopped partway also has to leave its subsystems safe, such as with the claw closed and the lift held.

## How to tell the repo already does it

- Each action that spans more than one loop is a command class or a command built in one place.
- Each command names the subsystems it uses.
- Starting a command that needs a busy subsystem stops the command that held it.
- A stopped command leaves its subsystems in a safe state.

## How this looks in plain OpModes

Plain OpModes have no commands. Keep each action as a small state machine in one class, with a field that says which subsystems it is using. Before starting an action, stop any running action that uses the same subsystems.

## How this looks in CubeLib

A CubeLib `Command` is built from a `StateMachine` followed by the `Subsystem`s it needs. When the scheduler starts a command, it cancels any running command that needs one of the same subsystems. A cancelled command runs only the current state's exit action, so put each state's cleanup in `onExit`.

Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/commands/ScoreCommand.java`

## How this looks in SolversLib

A SolversLib command extends `CommandBase` and calls `addRequirements(...)` with the subsystems it uses. Search SolversLib's examples in the Corpus for `addRequirements` before you write one.

## How this looks in NextFTC v2

NextFTC v2 takes its commands from Ivy. Search the Ivy scope in the Corpus for how a command names the parts of the robot it needs.
