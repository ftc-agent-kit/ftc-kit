---
name: upgrade
description: Move an FTC robot repo to a new version of the FTC SDK or of a library such as Pedro Pathing or SolversLib, or carry a returning team's code into a new season. Use when a student says 'update to the new SDK', 'move us to Pedro 3', 'upgrade SolversLib', 'set us up for the new season', or when something broke right after a version change.
---

# Upgrade

Upgrade moves a Team Repo to a new version, only when the team asks. It also owns a failure whose cause is a version change.

## Before any change

1. Read the `groundwork` skill of `ftc-kit` and follow the parts that apply.
2. Pick the branch: "The SDK or a library", "A new season", or "A failure after a version change". For a failure, go straight to its part.
3. Ask when the team's next competition is. Advise against starting within a week of one. The team decides.
4. Confirm that the repo builds and its unit tests pass, with the build-only and unit test commands in the Groundwork's "The robot" part. If either fails, say so and fix nothing yet. The team decides whether to go on.
5. If `git status` shows uncommitted changes, ask the team to commit them first. Then create a new git branch for the upgrade. Tell the team how to go back: `git switch <their branch>`.
6. If the repo has the Tracer, read the `tracer` skill of `ftc-kit`. Then, before any change, ask for a run of one autonomous as its "Asking for a run" part says. Keep this Trace as the before Trace.

## The SDK or a library

1. Call `list_sources`. Target the recommended Version Line's pinned release. If it shows no recommended line, say so and ask the team which line they want. If it names a successor library, say that this is a rewrite and not a version move.
2. Move one library at a time. Move libraries together only when one needs the other's new line, such as SolversLib 0.3.6 and later with Pedro Pathing 3.x.
3. Old Version Lines are not in the Corpus. Work from what the new line's docs say about moving up, and from the old library code in the repo's own Gradle cache, whose path the Groundwork's "Library lookups" part gives.
4. For the SDK, the version is set in more than the dependency lines. Compare the repo's root Gradle files and its `FtcRobotController` module with the FtcRobotController repository at the new version's tag, such as `v12.0`, and bring over what changed. Your next install puts the new Robot Controller app on the hub. Tell the team which Driver Station app and hub firmware versions the new SDK needs. Those updates are the team's to do. If the Corpus does not say, search the web and label the answer "from the web, not from the Kit".
5. If the Competition Manual sets a minimum SDK version, cite the rule.
6. Each time the repo reaches a Version Line the Corpus holds, remove the "Staying on ..." Convention line for that library from `AGENTS.md`.
7. List every tuned value whose meaning changed in the new version.
8. Then follow "Show the robot still behaves as before".

## A new season

This branch has never been tried. Tell the team so.

A returning team carries over its season-agnostic code and its Conventions, and nothing else by default.

1. Mark last season's robot code with a git tag. Ask whether to remove that code or keep it as reference.
2. Ask whether the robot is new. If it is, start `ROBOT.md` fresh.
3. Never carry over field poses or the alliance flip. Both come from the new Competition Manual.
4. Move the SDK to the version the new season requires, citing the rule. Follow "The SDK or a library" for the move, which ends with "Show the robot still behaves as before".

## A failure after a version change

Applies when the code broke right after a library or the SDK changed version.

1. Ask what broke: a build error, a crash, or a run that does the wrong thing. Read the error.
2. If `git status` shows uncommitted changes, ask the team to commit them first.
3. Find what changed. Compare the Gradle files with the last commit where the code worked, using `git log -p` on those files.
4. If what changed does not explain the failure, follow the `debug` skill of `ftc-kit` from step 6 of its "Start" part. Do not come back here.
5. Ask the team whether to fix forward on the new version or go back to the old one.
6. To fix forward, follow steps 3 to 7 of "The SDK or a library". To go back, restore the Gradle files, and for the SDK the `FtcRobotController` module too, from the last commit where the code worked.
7. Then follow "Show the robot still behaves as before".

## Show the robot still behaves as before

There are three levels. Never claim "behaves as before" on the first two alone.

1. It builds.
2. Its unit tests pass.
3. A short robot checklist written from the repo. Ask for each run as the Groundwork's "The robot" part says. First name the mechanisms whose tuned values changed meaning. Cap their power in the code first, as for a mechanism's first run. Then check that every OpMode starts, each mechanism moves the right way, and one autonomous ends where it used to. If you have a before Trace, ask for a run of the same autonomous and compare the two Traces.

## Finish

1. End with the Groundwork's closing. In its second part, say which of the three levels were reached.
2. In its third part, list each tuned value whose meaning changed, by name and file. Say that Tune finds the new values when the team asks.
