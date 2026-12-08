---
name: practice-guide
description: FTC Practice Guide. The FTC Groundwork and the FTC Kit's Skills read this file. Read it when one of them sends you here. Lists the twelve Practices, each an outcome an FTC robot repo should achieve.
---

# FTC Practice Guide

A Practice is an outcome a Team Repo should achieve, with the reason it matters on an FTC robot. It never prescribes a structure to copy. The Practice Guide is advisory. A Convention in the repo wins over a Practice.

## How to use the Practice Guide

1. Read this whole index.
2. Open a Practice's file only when the task touches the code that Practice is about.
3. Look first for how the repo already achieves the outcome, and work that way.
4. Propose a change only when the repo does not achieve the outcome and the task touches that code. The Groundwork says how to offer it.
5. In a Practice's file, read only the library sections that match the repo:
   - "Plain OpModes" when the repo uses none of CubeLib, SolversLib or NextFTC.
   - "CubeLib" when Gradle has `com.github.kleongf:Cubelib`.
   - "SolversLib" when Gradle has a dependency in the group `org.solverslib`.
   - "NextFTC v2" when Gradle has a `dev.nextftc.v2` dependency.
   - "FTC Dashboard" and "Panels" in Practice 2, when Gradle has `com.acmerobotics.dashboard` or `com.bylazar`.
   - "Pedro Pathing" when Gradle has a dependency in the group `com.pedropathing` itself, such as `com.pedropathing:core` or `com.pedropathing:revhub`. Ivy's group, `com.pedropathing.ivy`, does not count.

A Practice with no section for the repo's library still applies. Work from the outcome and look the library up as the Groundwork says. NextFTC v1 and v2 are two different libraries. Never use a NextFTC v2 section for a NextFTC v1 repo.

## The Practices

1. [Hardware names and tunables live in the subsystem's constants file and nowhere else, tuning OpModes included.](practices/01-constants-file.md)
2. [Tunables are live-editable from Panels or FTC Dashboard.](practices/02-live-tunables.md)
3. [Each hardware device has one owning subsystem. Callers set a wanted state and the subsystem does the writing.](practices/03-one-owner-per-device.md)
4. [Each subsystem updates exactly once per loop.](practices/04-one-update-per-loop.md)
5. [Hub reads are bulk reads, with the cache cleared once per loop.](practices/05-bulk-reads.md)
6. [Hardware writes are skipped when the value has not changed.](practices/06-skip-unchanged-writes.md)
7. [Nothing in the loop blocks: no sleeps and no waiting on a sensor.](practices/07-nothing-blocks.md)
8. [A multi-step action is a command that declares the subsystems it needs.](practices/08-commands-declare-subsystems.md)
9. [Logic used by both teleop and autonomous lives in one place.](practices/09-shared-teleop-auto-logic.md)
10. [Pure logic is separated from hardware and unit-tested off the robot.](practices/10-pure-logic-tested.md)
11. [Season-agnostic code is kept apart from the season's robot code.](practices/11-season-agnostic-apart.md)
12. [Robot logic is written once for both alliances, with one flip function that matches this season's field.](practices/12-one-flip-function.md)

## The Reference Repo

The Reference Repo shows every Practice as working code. Each Practice's file has a line that starts `Reference Repo:` and names the file to read.

- Repository: https://github.com/ftc-agent-kit/reference-repo
- Release the Kit goes with: none yet. Until a release is named here, read the default branch.

To read a file, open `https://github.com/ftc-agent-kit/reference-repo/blob/<release>/<path>`, with the default branch in place of `<release>` until a release is named. Read it as an example of the outcome. Do not copy its structure into a repo that already has its own.

The Reference Repo uses FTC SDK 12.0.0, Pedro Pathing 3.0.2 and CubeLib. A new or empty Team Repo starts from it.
