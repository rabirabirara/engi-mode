# engi-mode design notes

A living document. It records how engi-mode works and the decisions made while designing it, and changes as the design does.

## Purpose

engi-mode turns an agent into an engi agent. An engi agent reads engi's shared rules, and every agent it spawns also runs in engi-mode, so the whole tree of agents works from the same base.

engi is **customizable and configurable**. Roles and playbooks are content the user can add to, replace or edit. Which model and runner each role uses is set in a config file, not in the prompts.

engi-mode's source is **harness-neutral**. The source prompts never name a harness, a tool name or a vendor. Harness-specific output is produced by the build step (see Configuration).

## How an agent loads engi-mode

Context loads in layers, and each layer is read only when needed:

1. **Agent definition.** A short stub for harnesses that have them. It only points to the router and the role card. Without one, the manager's start message gives the same paths.
2. **Router** (`skills/mode/SKILL.md`). The shared rules every engi agent reads in full. It works like a system prompt.
3. **Role card** (`roles/<role>.md`). How this role behaves. Most of engi-mode's operating detail lives in the manager card.
4. **On demand:**
   - `references/`: how to use the environment, such as the brief and report formats and the engi-workspace CLI. `references/principles.md` holds the five principles. Read it before citing one.
   - Playbooks (`skills/<name>/SKILL.md`): step lists for task types. Managers open them by path. The user can also start one directly, such as `/engi:fix-defect <what is wrong>`. It then sends a session that is not in engi mode yet to the router first.

An agent the user starts in engi-mode is a manager. An agent the user starts through engi-command is the captain: it reads the manager card, then the command card. An agent that was spawned follows its role card. A custom role with `kind: manager` reads the manager card first, then its own.

## File tree

```
engi-mode/
├── .claude-plugin/              plugin manifest
├── agents/                      agent definitions (to become build output, see Configuration)
├── docs/
│   └── design-notes.md          this file
├── skills/
│   ├── mode/
│   │   ├── SKILL.md             the router
│   │   ├── roles/               built-in role cards: manager, designer, builder, reviewer, researcher
│   │   └── references/
│   │       ├── brief.md         the brief formats: for a task and for an agent
│   │       ├── principles.md    the five principles
│   │       ├── report.md        the report format every agent ends with
│   │       └── workspace.md     how to use engi-workspace
│   ├── <playbook>/SKILL.md      seven built-in playbooks, one skill each
│   └── setup/                   install and version check
├── README.md
└── TODO.md
```

## Roles and hierarchy

Built-in roles:

| Role | Does | Never |
|---|---|---|
| Manager | Owns a change or a project. Writes briefs, picks the team, runs fan-outs, verifies work, gives the verdict, reports upward | Writes code, except on a tiny or trivial change. Accepts work without a reviewer's PASS on the current revision, except a trivial change |
| Designer | Writes the technical design for a change | Writes production code |
| Builder | Writes code and data files for one unit inside a clear write scope | Writes outside its scope. Reviews its own work |
| Reviewer | Checks one lens on one revision, returns PASS, ISSUES, or BLOCKED with evidence | Edits the change |
| Researcher | Answers one question, with pointers to sources | Changes anything |

Reviewer lenses: code quality, functional, unit testing, spec.

The user can add roles and change what any built-in role is (see Customization).

Vocabulary:

- **Drones** are the roles that do the work and never spawn: designers, builders, reviewers, researchers, and any custom role that doesn't manage.
- **The captain** is the manager at the top, the one the human talks to. It is an ordinary manager given extra context: it owns the human's intent, asks the human questions and reports to the human. engi-command supplies that context as a **command card**, read after the manager card. It covers only what differs from an ordinary manager. engi-mode works without engi-command: the top manager then follows the manager card alone.

The hierarchy:

```
human
  └── captain (a manager)
        ├── drones
        └── managers
              ├── drones
              └── managers ...
```

- **Managers may spawn managers, with no depth limit.** A sub-manager owns one part of the work and reports to the manager that spawned it, never to the human. Only the captain talks to the human.
- **Drones never spawn agents.**
- **Briefs get more prescriptive going down.** Reports get shorter going up: status, what changed, where the files are, open questions.
- **Questions go up one level at a time.** Each level answers what it can and passes up only what it can't. Only questions about intent reach the human.

## Core rules

- **The checker is never the author.** Anything built gets a separate reviewer, unless the whole change is trivial, such as a typo. A reviewer starts fresh and sees the brief, the diff and the builder's report, never the builder's reasoning.
- **One writer per scope.** Each builder owns its files. Split scopes before fanning out.
- **A verdict covers one revision.** Record the revision (such as a commit SHA) before each review. A new revision needs a new verdict. A small fix round needs one reviewer, not the full set.
- **Fresh agent per round.** A fix round goes to a new agent with a combined brief. The one exception: a manager may fix its own tiny change once.
- **The combined result gets its own verdict.** When several units are built, each needs a PASS to move on, and the final revision of the whole needs one too.
- **Start with one unit.** Take one unit through brief, build, review and verdict before fanning out.
- **Judge by what was done.** Read the actual diff or artifact. Status text is not evidence.
- **Every brief** gives the router's absolute path, the role, the workspace path, the scratch folder, the exact task, the write scope (or "read-only") and the effort.

**Team size scales with the change:**

| Size | Team |
|---|---|
| Trivial (can't change behavior or meaning) | Manager (makes the edit), no reviewer |
| Tiny | Manager (makes the edit), 1 reviewer |
| Normal | Manager, 1 designer, 1 builder, 1–2 reviewers |
| Contested (two reasonable designs) | Manager, 2–3 designers, a fresh reviewer picks one, the pick is logged in `decisions.tsv` |
| Large | Manager, designers, one builder per scope, one reviewer per lens |
| Program | Manager splits the work into parts, one team or one sub-manager per part |

**Effort follows the size of the change, not the role.** `xhigh` must be justified in `decisions.tsv`.

## Router and manager card

What `skills/mode/SKILL.md` covers, for every agent:

- **Find your role.** How each agent learns its role, and what it reads next.
- **Core rules.** The ones every agent follows.
- **Workspace.** See below.
- **Proof.** See below.
- **Autonomy.** See below.
- **Context.** Send bulk reading to researchers. Pass paths, not pasted content.
- **Principles.** Five, in short. `references/principles.md` has them in full. The final reply names each principle that changed a decision.
- **Writing the reply.** Answer first. Plain short sentences. Label claims as measured, inferred or a guess. Never invent links or IDs. Say what was not done.

What `roles/manager.md` covers besides the steps for running a team:

- **First message.** State the goal, the problem and the smallest expected change, quoting the spec where there is one. Don't wait for a reply. If the evidence says the request is wrong, show it and stop.
- **Pick a playbook.** Choose one and copy its steps word for word into the todo list. A step that doesn't apply stays as `skip: <reason>`. If none fits, the manager writes its own step list and saves it as `playbook.md` in its folder. The playbook table is generated from the available playbooks.
- **Triggers.** "When X, do Y" rules. For example: reproduce a defect first, the failing test lands before the fix, a cross-module change gets a designer first, anything built gets a reviewer who didn't build it, and big outputs go to the scratch folder.
- **Team.** Roles, how to launch each one, team size, the core rules and effort. The role table is generated from the available roles and the config.

**Built-in playbooks:** investigate, fix-defect, build-from-spec, design, pickup, program, author-skill. Each is a skill that only the user can start as one (`disable-model-invocation: true`). Managers open the file by its path.

**Principles**, all in `references/principles.md`:

1. Reuse and follow patterns
2. Simple and clear
3. Prove it works
4. Fix the root cause
5. Change safely

## Workspace

Every task gets one workspace, managed by the **engi-workspace** CLI, so a fresh agent can pick up a task with no transcript. Its own design is in `engi-workspace/docs/design.md`. `references/workspace.md` teaches agents the commands, the layout and the size limits.

- **Every agent has one folder, and all have the same shape.** The workspace is the top manager's folder. Agents are in `agents/` inside their manager's folder, so sub-managers nest.
- **Read anything, write only your own folder.** A manager also creates its agents' folders and briefs. This is always allowed, even on a read-only task.
- **One team, one workspace.** Independent teams on the same problem have separate workspaces with the same topic.
- **Continue an open workspace. A closed one is finished:** read it, then start a new one. A user who wants a fresh start always gets a new one.
- `status.md` is kept current after every step. The manager card asks for it inside the steps too, because a rule at the end of the card alone was followed only at the end of the task.
- Raw data goes in the scratch folder, never the workspace.

## Proof

"Done" means proved at the levels the brief names. A level that doesn't apply is `skip: <reason>`.

| Level | Means |
|---|---|
| 1 Pointed | A real location backs the claim (`file:line`) |
| 2 Static | Compiles, passes static checks, no new warnings |
| 3 Unit | Tests pass, including one that failed before the fix |
| 4 Functional | Real code runs in a real environment the way a caller uses it |
| 5 Built data | The data the change produced is correct, read from the real store |
| 6 User surface | End to end as a user sees it, with side effects checked |

Each level ends `VERIFIED`, `NOT VERIFIED` or `INCONCLUSIVE`. Inconclusive is not a pass.

## Autonomy

Three tiers:

- **Just do it.** Reading anything, local edits, scratch work, prototypes, spawning agents, workspace edits, tests, commits on the change's own branch.
- **Always pause.** Anything shared, visible to others or hard to undo: messages, merges, force pushes, deletes, writes to shared systems.
- **"Going to bed" mode.** Keep going without asking, and write each always-pause action as a ready-to-run draft in `pending-approvals.md`.

Don't block on the user for reversible work. "No, this doesn't earn its place" is an allowed answer.

## Customization

Roles and playbooks are files, and the user's files sit beside the built-ins:

- **Built-in layer:** role cards in `skills/mode/roles/`, and playbooks in `skills/<name>/SKILL.md`, in the plugin.
- **User layer:** a folder outside the plugin, such as `~/.config/engi/`, holding `engi.json`, `roles/` and `playbooks/`. Plugin updates never touch it.

Merge rules:

- A user file with a new name **adds** a role or playbook.
- A user file with a built-in's name **replaces** it.
- The config can **disable** a built-in.

Each role card and playbook starts with frontmatter that the build uses to generate the role and playbook tables in the manager card:

```markdown
---
name: security-reviewer
kind: drone            # drone or manager
does: Checks a change for security flaws on one revision
never: Edits the change
readOnly: true
---
```

```markdown
---
name: dependency-bump
description: Update a dependency and fix what breaks
disable-model-invocation: true    # only the user starts it as a skill
---
```

A role card's body is the full context for that role, written by whoever owns it. A playbook has the frontmatter of a skill, and its body is its step list.

## Configuration

**Goal:** set, in one place, which runner and model each role uses, without hand-editing prompts.

`engi.json` is the source of truth. A build script merges it with the built-in and user content and compiles the result.

```json
{
  "runners": {
    "native": { "type": "native" },
    "pi": {
      "type": "command",
      "command": "~/.claude/skills/pi-subagents/run.sh",
      "args": ["--model", "{model}", "--thinking", "{effort}"]
    }
  },
  "roles": {
    "manager":    { "runner": "native", "model": "opus" },
    "designer":   { "runner": "native", "model": "opus" },
    "builder":    { "runner": "pi",     "model": "<local-model>" },
    "reviewer":   { "runner": "native", "model": "sonnet" },
    "researcher": { "runner": "native", "model": "sonnet" }
  },
  "disable": { "playbooks": [], "roles": [] }
}
```

### Runners

A runner is how a manager launches a role.

- **`native`:** the harness's own subagent tool. The build generates an agent definition for the role in that harness's format, with the model and tool limits set.
- **`command`:** an external CLI the manager runs from the shell, such as pi through pi-subagents. The manager writes the brief to a file, runs the command, and reads the report back.

What a runner must provide, whatever its type:

- **A way in:** it takes a brief.
- **A way out:** it returns a report in the format `references/report.md` defines: either STATUS, FILES, TESTS and NOTES, or a single QUESTION.
- **Resume:** it can continue an agent, to answer that agent's question.
- **Enforced limits:** `readOnly` and the write scope. `readOnly` must still let an agent write its own workspace file and its scratch folder. Native runners block tools. Command runners enforce limits in their own way, such as pi-subagents' sandbox, which mounts the folder read-only unless given `--rw`.
- **Access to the rules:** the agent must be able to read the router and its role card. A sandboxed runner has to allow reading the engi folder.

### Build output

- The source stays harness-neutral. The build output is concrete. The generated Team section tells a manager exactly how to launch each role with its runner.
- Each supported harness is a build target. The build is the only code that knows harness formats.
- The compiled tree goes to one output folder, and each target installs or links it where its harness looks. It never writes into the installed plugin.
- Language: Python with uv, to match engi-workspace.

## Decisions log

| Date | Decision |
|---|---|
| 2026-12-17 | The source draft is the reference. engi-mode is rewritten, not copied |
| 2026-12-17 | "store" renamed engi-workspace. Subrepos are engi-mode, engi-workspace, engi-command |
| 2026-12-17 | Architect role renamed designer, in prompts and the file tree |
| 2026-12-17 | Managers may spawn managers. Drones never spawn |
| 2026-12-17 | Role models come from a config file compiled into agent definitions, not hard-coded |
| 2026-12-17 | engi-mode is environment-neutral and harness-neutral. Removed the source draft's environment-specific content, `references/track.md`, and the `special-update` and `sql-change` playbooks |
| 2026-12-17 | Roles and playbooks are customizable: users add, replace or disable them |
| 2026-12-17 | No limit on manager depth |
| 2026-12-17 | The captain is an engi-manager with extra context, not a separate role |
| 2026-12-17 | Dropped the `advance-change`, `review-for-someone` and `tool-change` playbooks |
| 2026-12-17 | Roles get a `runner` field: `native` or `command`, such as pi-subagents |
| 2026-12-21 | Every agent reads the full router. No shorter version for drones, since local context is no longer tight |
| 2026-12-21 | Every runner and role uses the pi-subagents report format. Reviewers add VERDICT and REVISION |
| 2026-12-21 | engi-command supplies a command card. The captain reads the manager card, then the command card |
| 2026-12-21 | Per-repo customization in `.engi/` is wanted, but later. Tracked in the engi root `TODO.md` |
| 2026-12-24 | Router and all five role cards written. Defaults chosen where these notes were silent are listed in `plans/01-router-and-role-cards.md` and are open to change |
| 2026-12-24 | One folder per agent, all the same shape, and sub-managers nest. This replaces separate folders for briefs, reports, designs, reviews and findings |
| 2026-12-24 | The brief split stays: one task brief, and one per agent in that agent's folder |
| 2026-12-24 | `new` warns about similar tasks and never stops. Doing a task again from a fresh start is normal |
| 2026-12-24 | Agents write their own `report.md`. Managers read it there |
| 2026-12-24 | Reviewers judge severity by how likely a case is in real use |
| 2026-12-24 | Agent definitions only point to the router and the role card. All rules stay in the cards, because not every harness has agent definitions |
| 2026-12-24 | The plugin is named `engi`, so engi mode is `engi:mode`. The repo is also its own marketplace, for local installs |
| 2026-12-24 | Trivial changes need no reviewer. Anything that changes behavior still does, even one line |
| 2026-12-24 | First trial of engi mode: it built engi-workspace, with 1 designer, 2 builders and 3 reviewers. Rules that confused those agents were fixed |
| 2026-12-24 | Rules only managers use (first message, playbooks, triggers, team) are in the manager card, not the router. Drones still read the whole router |
| 2026-12-24 | The principles are one reference file, `references/principles.md`, not five skills. They are short, and one read gets them all |
| 2026-12-24 | Each playbook is a skill, so that the user can start one directly. There are seven: `custom` is now a rule in the manager card, for when none fits |
| 2026-12-24 | Agent definitions have no `engi-` prefix: `agents/builder.md`, not `agents/engi-builder.md`. The plugin's name already gives it, as in `engi:builder` |

## Open questions

None right now.
