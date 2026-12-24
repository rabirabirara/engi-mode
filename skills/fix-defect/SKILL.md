---
name: fix-defect
description: Fix something that works wrongly
disable-model-invocation: true
---

# fix-defect

If you haven't read engi mode's router in this session, read `../mode/SKILL.md` in full first and follow it. Any text the user typed after the playbook's name is the task.

A phrase like "as 'Set up' says" points to that section of the manager card, `../mode/roles/manager.md`. Both paths start at this file's folder.

## When to use it

Use it when something does the wrong thing, fails or stopped working.

- They only want to know why: `investigate`.
- It works as intended, but should work in another way: `design`, or `build-from-spec` if the new behavior is already described.

## Steps

1. Set up the task, as "Set up" says. Write in the task brief what the user saw, in their words, and what they expected.
2. Reproduce the problem the way the user saw it. Save the exact steps and the output.
3. Find the cause. Follow the wrong result back to where it first goes wrong. State the cause in one sentence that explains everything you saw.
4. Search for other places with the same cause. List them, and mark which ones are in scope.
5. Size the fix and choose the team, as "Plan the team" says. The test and the fix are one unit, for one builder.
6. Get a test that fails because of the cause. See it fail before anything is fixed.
7. Get the cause fixed in every place that is in scope. See the new test and the area's tests pass.
8. Repeat the saved steps from when you reproduced the problem. See that the problem is gone.
9. Get a PASS, as "Review" and "Fix rounds" say. After any fix round, repeat the saved steps.
10. Finish, as "Finish" says. Give the cause, the fix, and the places you found but didn't change.

## If you can't reproduce it

- Compare your version, settings and data with the user's. Try again with theirs.
- Look for traces of the failure, such as logs.
- Still nothing: don't fix a guess. Report what you tried, and ask for the one thing that would help most.

## Done when

- The new test failed before the fix and passes after it.
- The user's own steps now give the right result on the final revision.
- Every place with the same cause is fixed or reported.
