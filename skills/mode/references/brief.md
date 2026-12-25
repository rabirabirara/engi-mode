# Briefs

A brief tells an agent what to do. The agent that receives it has none of your conversation, so anything you leave out is unknown to it.

There are two kinds:

| Brief | Where | Covers | Written by |
|---|---|---|---|
| Task brief | `brief.md` in the workspace | The whole task. The top manager's agents all read this | The top manager |
| Agent brief | `brief.md` in the agent's own folder | One agent's piece of the task | The manager who spawns that agent |

`engi-workspace` creates both with the headings below, and marks what you must fill in as `<fill in: ...>`. Remove a heading only when it has nothing to say. Keep a brief under 8 KB.

A sub-manager's brief is both: an agent brief for the sub-manager, and the task brief for its team. Its team doesn't read the brief at the top, so the sub-manager's brief must hold everything that applies to them.

Any other agent brief adds to the task brief and never repeats it. If the two disagree, the agent asks.

## Task brief

```markdown
# <task name>

## Goal
What should be true when this is done, and why it matters. One to three sentences.

## Source
Where the request came from. Quote the lines of the spec or request that the work rests on.

## In scope
What will change.

## Out of scope
What will not change, including nearby things an agent might be tempted to fix.

## Done when
- [ ] A check someone else can run, with the result to expect.

## Proof
The proof levels this task needs. Any other level is `skip: <reason>`.

## Constraints
Limits that apply to every agent: patterns to follow, things not to touch, actions that need approval.
```

When the work starts from a written spec, add a **Spec reading** section: each requirement quoted, followed by what you take it to mean. A reviewer with the spec lens checks it before anything is built.

## Agent brief

```markdown
# <agent name>

- Role: <role>
- Router: <absolute path to the mode SKILL.md>
- Workspace: <absolute path of the folder with the task brief>
- Your folder: <absolute path>
- Scratch: <absolute path>
- Build folder: <absolute path, for an agent that builds or installs something large. The command doesn't add this line>
- Write scope: <exact files or folders, or "read-only">
- Effort: <level>
- Lens: <code-quality, functional, unit-testing or spec, for a reviewer>
- Revision: <what to review or start from, such as "commit <hash> on branch <name>">
- Compare with: <the revision before the change, for a reviewer>
- Result file: <absolute path, for a designer, reviewer or researcher>

## Task
The one thing this agent does.

## Read first
Paths, each with a few words on why. Point to files; don't paste them.

## Done when
- [ ] A check this agent can run itself, with the result to expect.

## Already decided
Choices this agent must not reopen, each with a short reason.
```

What each role's brief also needs:

- **Manager:** the part of the work it owns, summed up under "Task" and then given in full under the task brief headings. Every constraint that applies to its part, because its team sees no other task brief. Which decisions it may make without asking.
- **Designer:** the question the design must settle, and the limits it must fit.
- **Builder:** the design to follow. No other active builder may share its write scope.
- **Reviewer:** the lens and the exact revision. Name the revision to compare with, so that it can see the diff, and the path of the builder's report. Never include the builder's reasoning.
- **A role that messages teammates:** a "Teammates" section. For each agent that is running now, give its folder, what it works on, and the address your harness gave you for it when you spawned it.
- **Researcher:** one question, where to look, and what form the answer should take.

## How much to spell out

The further down the tree, the more exact the brief. A manager can be given a goal. A drone should be given a task with its important choices already made.

Before you spawn an agent, check:

- Could someone who has never seen this conversation do the work from these files alone?
- Can "done" be checked without asking you?
- Is there a choice left open that would change the result? Make it now, or tell the agent to ask.

If a brief keeps growing, the task is too big. Split it.
