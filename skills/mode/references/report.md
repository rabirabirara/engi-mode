# Reports

A report is the last message an agent sends to the manager that spawned it. The manager sees nothing else the agent said, so the report must stand on its own. Write the same text to `report.md` in your folder, and keep it under 4 KB.

End with exactly one of the two forms below, and write nothing after it.

## Finished or blocked

```
STATUS: done | blocked
FILES: <files created or changed, or "none">
TESTS: <commands run and the result of each, or "none">
NOTES: <the result in one or two sentences, then assumptions, limits, and anything not done or not proved>
```

- **done:** every "Done when" check in your brief passes, and you ran each one yourself.
- **blocked:** you can't finish. NOTES says what stopped you and what would unblock you.

Partly finished work is `blocked`, not `done`. Never list a test you did not run.

Keep it short. Put long findings, diffs and output in a file, and give its path in FILES.

## Question

```
QUESTION: <one specific question, with the options if you can name them>
```

Use this when something is missing or unclear and the choice would change the result. Ask before you make changes that depend on the answer. Send the question on its own line, with no STATUS report. You will be resumed with the answer.

If the choice doesn't change the result, make it yourself and record it in NOTES.

## Reviewers

A reviewer adds two lines after STATUS:

```
STATUS: done
VERDICT: PASS | ISSUES | BLOCKED
REVISION: <the exact revision reviewed>
FILES: <the review file>
TESTS: <checks run and the result of each>
NOTES: <the most serious issue first, or "none">
```

- **PASS:** no problem found that must be fixed.
- **ISSUES:** at least one problem must be fixed. The review file gives each one a location and evidence.
- **BLOCKED:** the review could not be completed. Use it with `STATUS: blocked`.

## Managers

Read the actual files or diff before you accept a report. A report is a claim, not proof.

When you receive a QUESTION, answer it if your brief, the spec or the code settles it. Otherwise pass it up as your own QUESTION, with enough context to answer it without knowing your team. The manager at the top asks the user.

When you report upward, give the result for your whole part. Don't forward your agents' reports.
