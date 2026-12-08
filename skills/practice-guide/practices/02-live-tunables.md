# 2. Tunables are live-editable

## Outcome

Tunables are live-editable from Panels or FTC Dashboard.

## Why it matters on the robot

Tuning is a loop of change, watch and change again. A tunable that is only editable in code costs a build and an install for every step. A live-editable one changes on the running robot in seconds, so the team can take many more steps in a practice session.

## How to tell the repo already does it

- Every constants class that holds tunables carries the dashboard's annotation.
- The tunable fields are `public static` and not `final`.
- Code reads the field each time it uses the value. Code that copies the field into another variable once, at init, never sees a change made on the dashboard.

## How this looks with FTC Dashboard

Annotate the constants class with `@Config` (`com.acmerobotics.dashboard.config.Config`). FTC Dashboard shows every `public static` field of the class that is not `final`. Saving a value on the dashboard writes the field on the running robot. FTC Dashboard ignores a class that also carries `@Disabled`. Search the Corpus for FTC Dashboard's configuration variables before you use any other part of it.

## How this looks with Panels

Panels uses the annotation `@Configurable` (`com.bylazar.configurables.annotations.Configurable`). The Corpus does not hold Panels. Say so, and work from how the repo already uses Panels and from the library's source to see which fields it shows before you rely on it.

## How this looks in CubeLib

CubeLib has no tuning construct. The Reference Repo puts FTC Dashboard's `@Config` on every constants class.

Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/constants/LiftConstants.java`
