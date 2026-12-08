# 12. One flip function for both alliances

## Outcome

Robot logic is written once for both alliances. Alliance-specific poses and directions come from one flip function, and that function matches the season's field symmetry as the Competition Manual describes it.

## Why it matters on the robot

Code written twice, once per alliance, drifts. A fix made on red never reaches blue, and the team finds out in a match on the other alliance. With one flip function, both alliances run the same code and differ only in the poses it returns.

The field's symmetry changes from season to season. Some seasons mirror the field across a line, and some rotate it about its centre. A flip copied from last season can send the robot to the wrong place on one alliance. A flip that moves x and y but leaves the heading alone points the robot the wrong way.

## Confirm this season's symmetry first

Never assume the symmetry. Before you write or change a flip, search the `manual` scope of the Corpus for the field layout and its symmetry, and read the figure it names.

For the BIOBUZZ season, the Competition Manual (revision TU12, Figure 9-2) shows a 180° rotation about the centre of the field. In a field frame with its origin at a corner and 144 in. sides, the flip is `(x, y, heading)` to `(144 - x, 144 - y, heading + 180°)`. Check the manual's current revision in `list_sources` and the pathing library's field frame before you rely on this.

## How to tell the repo already does it

- One function or class maps a pose for one alliance to the other. Every alliance-specific pose goes through it.
- The function flips the heading as well as x and y.
- Each alliance's OpMode is a thin wrapper that passes its alliance to shared code.
- A unit test checks the flip on a few known poses.

## How this looks in plain OpModes

Write one function that takes a pose and the alliance and returns the pose for that alliance. Write a test for it.

## How this looks in CubeLib

CubeLib's `Flipper` gives three flips: `mirrorX(fieldWidth)`, `mirrorY(fieldLength)` and `rotate180(fieldWidth, fieldLength)`. Each returns a `Flipper` with `flipX`, `flipY` and `flipHeading`. For `rotate180`, `flipHeading` adds π and wraps the angle, so it works in radians. CubeLib's `Alliance` has `RED` and `BLUE`. The Reference Repo's `FieldFlip` is built on `rotate180` and covers x, y and heading.

Reference Repo: `TeamCode/src/main/java/org/firstinspires/ftc/teamcode/robot/logic/FieldFlip.java`
Reference Repo: `TeamCode/src/test/java/org/firstinspires/ftc/teamcode/robot/logic/FieldFlipTest.java`

## How this looks in Pedro Pathing

Every pose a path uses for one alliance goes through the flip, including the start pose. Search Pedro Pathing's scope in the Corpus at the repo's Version Line for its field coordinates and its pose class before you write the flip.
