---
name: program
description: Run work too large for one team
disable-model-invocation: true
---

# program

If you haven't read engi mode's router in this session, read `../mode/SKILL.md` in full first and follow it. Any text the user typed after the playbook's name is the task.

A phrase like "as 'Set up' says" points to that section of the manager card, `../mode/roles/manager.md`. Both paths start at this file's folder.

## When to use it

Use it when the work has several parts that each need their own team, and each part has a result of its own.

- One manager with a few builders can do it: `build-from-spec`.
- You can't name the parts yet because the behavior is open: `design` first.

## Steps

1. Set up the task, as "Set up" says. Write in the task brief one check that shows the whole thing working from start to end.
2. Split the work into parts that can each be checked alone. For each, write its result, its check and which parts it depends on.
3. Settle what the parts share: interfaces, data formats, names, and who owns each shared file. Get a design for it, as "Plan the team" says, and get it reviewed.
4. Write the shared decisions in the task brief. Copy the ones that apply into the brief of each part.
5. Give each part a team or a sub-manager, as "Sub-managers" says. Check that no write scopes overlap.
6. Run one part to the end, up to its PASS. Choose the one that uses most of what is shared.
7. Correct the split, the shared decisions and the other briefs with what you learned.
8. Run the other parts. Work on parts side by side only when they don't depend on each other.
9. Join each part to the rest when it comes back, and run them together. Don't leave this to the end.
10. Run the check of the whole on the combined revision, then finish as "Finish" says.

## If something shared must change

Pause the parts that depend on it. Decide the change, log it, update every brief it touches and tell those agents. Then go on.

## Done when

- Every part has a PASS, and so does the combined final revision.
- The check of the whole passes on that revision.
