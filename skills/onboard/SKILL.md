---
name: onboard
description: Set the FTC Agent Kit up on a team's robot repo, or start a new team's repo from the Kit's Reference Repo. Use when a student says 'set up the Kit on our repo', 'help us get set up', 'onboard us', 'get the Kit ready for our code' or 'we are a new team with no code yet'. Records the repo's conventions and first robot facts and offers the Tracer. Changes no robot code. Not for a returning team's new season (Upgrade).
---

# Onboard

Onboard writes down facts about a Team Repo so that later sessions start right. It writes the Kit's section in `AGENTS.md` and a first `ROBOT.md`, and offers the Tracer. It changes no robot code and makes no Practice offer.

## Start

1. Read the `groundwork` skill of `ftc-kit` and follow the parts that apply.
2. Call `list_sources`. If it fails or asks for a sign-in, follow the Groundwork's "Signing in" part.
3. Look in `TeamCode` for an OpMode of the team's own, which is a class marked `@TeleOp` or `@Autonomous`. If there is one, follow "An existing repo". If there is none, follow "A new or empty repo".

## An existing repo

1. Match each Gradle dependency to the Corpus, as the Groundwork's "Library lookups" part says. Note each library's version and whether the Corpus holds its Version Line. Write the list in no file, because Gradle already holds it.
2. For each library on a Version Line the Corpus does not hold, look in `AGENTS.md` for a Convention line about it. If there is none, say it once, as a fact about the Kit and not a verdict on the repo. Example: "The Kit's Pedro Pathing docs cover 3.x and your repo is on 2.1.0. I'll answer from 3.x and check each call against your build, so expect an occasional mismatch. Moving to 3.x would make that exact, and I can do it whenever you ask."
3. If the team stays on its line, record a Convention line such as `- Staying on Pedro Pathing 2.1.0. (team's choice, 2026-12-07)`. If the team wants to move, finish Onboard first, then follow the `upgrade` skill of `ftc-kit`. Onboard changes no version.
4. Read the code for the repo's Conventions. Keep only a Convention an agent would guess wrong from reading a file or two, such as the base class every subsystem extends, where hardware names live, or how the code picks the alliance. Write each as one short line, about ten lines at most.
5. Show the lines to the team and ask them to correct them. Write the corrected lines under `### Conventions`, in the layout of the Groundwork's "Recording a Convention" part. If the Kit's section is there already, keep its lines and add only new ones.
6. Follow "Robot facts", then "The Tracer".

## A new or empty repo

1. Find the Reference Repo's repository and release in "The Reference Repo" part of the `practice-guide` skill of `ftc-kit`.
2. Clone it into a temporary folder outside the Team Repo: `git clone --depth 1 --branch <release> <repository> <folder>`. While no release is named, leave out `--branch <release>`. If the clone fails, show the error and stop.
3. If the Team Repo folder is not a git repository yet, run `git init` in it.
4. List the files in the Team Repo that the copy would replace, as a count per folder. Tell the team the copy also brings the Reference Repo's own `README.md`, which describes the Reference Repo, and its licence file if it has one. If the clone's FTC SDK version, on the `org.firstinspires.ftc` lines of `build.dependencies.gradle`, differs from the Team Repo's, name both. The copy brings the clone's. If nothing would be replaced, go on without asking. Otherwise show the list and wait for a yes.
5. Copy every file of the clone except `.git` into the root of the Team Repo. Then delete the clone.
6. If the team asks for SolversLib or NextFTC, keep the same layout and replace the Reference Repo's library classes with that library's. Look each class up as the Groundwork's "Library lookups" part says. Do not ask about libraries otherwise.
7. Run the unit tests with the command in the Groundwork's "The robot" part. If Gradle cannot find the Android SDK, ask the team to open the Team Repo in Android Studio once, and say in the closing that the tests were not run.
8. Add the Kit's section to `AGENTS.md`, as the Groundwork's "Recording a Convention" part lays it out, with no Convention lines yet.
9. If the copy brought a `ROBOT.md`, it describes the Reference Repo's example robot. Delete the paragraph above the headings that says so, and every entry under the headings. Keep the headings.
10. Follow "Robot facts", then "The Tracer".

## Robot facts

Ask for these facts in one message, and only those that `ROBOT.md` and the code do not already hold. In a new repo the copied code describes the example robot, so ask for all of them:

- Which side of the robot is the front.
- The point on the robot that measurements are taken from.
- For the drivetrain, each drive motor's Part and what sits between it and its wheel, and the odometry Part.

"We don't know yet" is a fine answer to any of them. Record nothing for that fact, so it stays unknown until a Skill needs it. Leave every other device to the Skill that first needs it. Write each confirmed answer to `ROBOT.md` as the Groundwork's "Asking the team" part says.

## The Tracer

Read the `tracer` skill of `ftc-kit` and follow the parts that apply. Offer the Tracer as its "Offer and install" part says. On a yes, add the Gradle lines as that part says, then check that the code still builds with the build-only command in the Groundwork's "The robot" part. If it does not build, take the lines out and say so. Do not install. The install happens at the team's next run. These Gradle lines are the one build change Onboard makes.

## Finish

Onboard is done when the Kit's section in `AGENTS.md` and `ROBOT.md` are written or the team declined them, and the team has answered the Tracer offer.

1. Leave every file uncommitted, for the team to review.
2. End with the Groundwork's closing. In its first part, list each library and version from Gradle and say whether the Corpus holds its Version Line.
3. For a new repo, say in the closing's third part that the example robot's subsystems, OpModes and hardware names are placeholders. Building the team's own mechanisms in their place is the next step.
