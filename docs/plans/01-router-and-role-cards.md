# Plan: router and role cards

Finished. The workspace choices below were replaced when engi-workspace was built: see `docs/design-notes.md`.

Fill in `skills/mode/SKILL.md` and the five files in `skills/mode/roles/`. The source of truth is `docs/design-notes.md`; the formats in `references/brief.md` and `references/report.md` are already written and are pointed to, not repeated.

## What goes where

| File | Holds | Leaves out |
|---|---|---|
| Router | What every agent needs: finding its role, shared rules, workspace, proof, autonomy, context, principles, writing | Anything only one role follows |
| Manager card | First message, playbooks, triggers, team, then the loop from request to verdict: brief, spawn, check, review, fix rounds, sub-managers, reporting | Rules already in the router |
| Drone cards | What the role receives, its steps, what it hands back, when to ask or stop | How to run a team |

## Constraints

- Harness-neutral: no harness, tool or vendor names.
- Free of any employer-specific content.
- Plain words and short sentences. Smaller local models must be able to follow them.
- Every card starts with the frontmatter from the design notes: `name`, `kind`, `does`, `never`, `readOnly`.
- The role and playbook tables are written by hand for now, between markers the build can replace later.

## Gaps the text must survive

The playbooks, principles, `references/workspace.md` and the engi-workspace CLI do not exist yet.

- A missing or empty file is reported, and the agent goes on with what the router says.
- Each principle gets one line in the router, and each playbook one line in the manager card, enough to act on.
- Without the CLI, the manager makes the workspace folder by hand.

## Choices the design notes leave open

| Choice | Default used |
|---|---|
| Where a hand-made workspace goes | `~/.local/share/engi/workspaces/<date>-<short-name>/` |
| Who writes `status.md` and `decisions.tsv` | Only the manager who owns the workspace |
| Where drones put long output | `designs/`, `reviews/` and `findings/` in the workspace, one file per agent |
| Sub-managers | Each gets its own workspace, which the parent creates, names in the brief and links from its `status.md` |
| Where scratch folders go | `~/.cache/engi/scratch/<task>/<agent-name>/` |
| Where reports are kept | The manager saves each in `reports/<agent-name>.md`, so reviewers can read them |
| Several units | Each needs a PASS to move on. The combined final revision needs its own PASS |
| Rejected review issues | The manager can't overrule a verdict. A fresh reviewer decides |
| Fixing a tiny change | The manager may fix it once. After that it counts as a normal change |
| Who commits | The manager, so parallel builders never race |
| A revision without version control | A checksum over the files under review |
| Endless fix rounds | After three rounds without a PASS, stop fixing and rethink the design or the split |
| A manager that cannot spawn | Does the work itself and reports that nobody independent reviewed it |

## Steps

1. Write the router.
2. Write the manager card, then the four drone cards.
3. Check links, frontmatter and neutral wording by script.
4. A fresh reviewer agent checks the result against the design notes.
5. Fix what it finds and have the new revision checked.
6. Record the choices above in the decisions log.

## Not in this plan

Playbooks, principles, `workspace.md`, the other agent definitions, the plugin manifest and the build.
