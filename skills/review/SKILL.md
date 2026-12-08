---
name: review
description: Review a team's FTC robot code against the Kit's Practice Guide and hand back a short list of what to improve, on one screen. Use only when a student asks for a review, such as 'review our code', 'look over what we have' or 'how good is our code'. Changes no code until the team picks an item.
---

# Review

Review compares the Team Repo with the twelve Practices and replies in the chat. It writes no file and changes no code until the team picks an item. A picked item becomes ordinary work. It does not judge whether the robot is ready for a competition.

## Check each Practice

1. Read the `groundwork` skill of `ftc-kit` and follow the parts that apply.
2. Read the `practice-guide` skill of `ftc-kit`.
3. Cover all of `TeamCode`, unless the team names a part.
4. For each of the twelve Practices, open its file. This overrides the practice-guide's rule to open a Practice's file only when the task touches its code. Check the code against its "How to tell the repo already does it" section, and read the library sections that match the repo.
5. Sort each Practice into one of four groups:
   - **Achieved.**
   - **Unmet.** Keep a finding only when you can name a specific file and place in the code. Drop it otherwise.
   - **Declined.** `AGENTS.md` has a Convention line about it that ends "(team's choice, date)".
   - **Does not apply** to this repo. Count it as neither achieved nor unmet.
6. Note any bug you see on the way. A bug is not Practice Guide matter.

## Write the review

The whole review fits on one screen. Write it in this order:

1. One line naming the Practices the repo already achieves.
2. At most five unmet Practices, in two groups headed "Worth doing now" and "When you next touch this code". Each gets a few short lines:
   - Where it shows up, by file.
   - What it costs, stated only as something you can point to in the code, such as "each subsystem's `periodic()` runs twice per loop" or "the targeting block is copied in two files". Never predict what could lose a match.
   - How big the fix is.
3. "Your team chose otherwise", with one line per declined Practice and its date. Repeat no argument for it.
4. "Bugs I noticed", a short section, only if there are any.
5. One line saying how many more unmet Practices you found. Show them only when asked.

## Finish

End with one line saying what you read and what you did not check, such as "Read `TeamCode`. Nothing was run on the robot."

When the team picks an item, do it as an ordinary change. The Groundwork applies to it in full.
