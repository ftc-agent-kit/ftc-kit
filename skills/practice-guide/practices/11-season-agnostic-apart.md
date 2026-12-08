# 11. Season-agnostic code is kept apart

## Outcome

Season-agnostic code is kept apart from the season's robot code.

Season-agnostic code works on any robot in any season, such as a cached motor wrapper or a bulk-read helper. The season's robot code names this year's mechanisms, game elements and field positions.

## Why it matters on the robot

Each season the team builds a new robot and keeps its tools. When the two kinds of code are mixed, the team either copies last season's repo and strips the game out by hand, or rewrites its tools from scratch. Kept apart, the season-agnostic code carries over whole, and last season's game cannot leak into this season's robot.

## How to tell the repo already does it

- A separate package holds the season-agnostic code.
- That package imports nothing from the season's package.
- Names of this season's game elements, mechanisms and field positions appear only in the season's package.

## How this looks in plain OpModes

Keep two packages, one for reusable code and one for the season's robot. The reusable package never imports from the season's package.

## How this looks in CubeLib

CubeLib is itself season-agnostic code, kept outside the Team Repo as a Gradle dependency. CubeLib does not depend on the FTC SDK, so the Reference Repo keeps the season-agnostic code that does in its own `lib/hardware/` package. The season's code lives in `robot/`, a name that does not change with the game.

Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/lib/hardware/`
Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/`
