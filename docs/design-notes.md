# engi-mode design notes

A living document. It records how engi-mode works and the decisions made while designing it, and changes as the design does.

## Purpose

engi-mode turns an agent into an engi agent. An engi agent reads engi's shared rules, and every agent it spawns also runs in engi-mode, so the whole tree of agents works from the same base.

engi is **customizable**. Roles, playbooks and principles are files in a folder that belongs to the user, who can add, edit or delete them (see Customization). Choosing the model and runner of each role in a config file is planned, not built (see Configuration).

engi-mode's prompts are **harness-neutral**. The router, the references and the default roles, playbooks and principles never name a harness, a tool name or a vendor. What depends on the harness is kept apart: the plugin manifest, the agent definitions and the script that reads past sessions.

## How an agent loads engi-mode

Context loads in layers, and each layer is read only when needed:

1. **Agent definition.** A short stub for harnesses that have them. It only points to the router and the role card. The message that starts an agent gives the paths of its router, role card and brief, so an agent without a definition finds them too.
2. **Router** (`skills/mode/SKILL.md`). The shared rules every engi agent reads in full. It works like a system prompt.
3. **Role card** (`roles/<role>.md` in the config folder). How this role behaves. Most of engi-mode's operating detail lives in the manager card.
4. **On demand:**
   - `references/`, beside the router: the brief and report formats, how to use the engi-workspace CLI, and how the config folder works.
   - Playbooks (`playbooks/<name>.md` in the config folder): step lists for task types. The user can name one when starting, such as `/engi:mode fix-defect <what is wrong>`. Otherwise the manager picks one.
   - Principles (`principles/<name>.md` in the config folder): an agent knows the list from the start, and reads a principle's file before citing it.

A manager starts by running `engi_config.py list`, which prints the roles, playbooks and principles in the config folder with the path of each. It passes the paths and the list of principles on to the agents it spawns.

An agent the user starts in engi-mode is a manager. An agent the user starts through engi-command is the captain: it reads the manager card, then the command card. An agent that was spawned follows its role card. A custom role with `kind: manager` reads the manager card first, then its own.

## File tree

```
engi-mode/
├── .claude-plugin/              plugin manifest, and the marketplace for local installs
├── agents/                      agent definitions: one per default role, and drone for custom roles
├── defaults/                    what setup copies to the config folder. Agents follow the copies
│   ├── roles/                   manager, designer, builder, reviewer, researcher
│   ├── playbooks/               the seven default playbooks
│   └── principles/              the five default principles
├── docs/
│   ├── design-notes.md          this file
│   └── plans/                   plans of finished work, kept as a record
├── skills/
│   ├── mode/
│   │   ├── SKILL.md             the router
│   │   ├── references/
│   │   │   ├── brief.md         the brief formats: for a task and for an agent
│   │   │   ├── config.md        the config folder and the fields of its files
│   │   │   ├── report.md        the report format every agent ends with
│   │   │   └── workspace.md     how to use engi-workspace
│   │   └── scripts/
│   │       └── engi_config.py   sets up the config folder, and lists what is in it
│   ├── setup/SKILL.md           installs the defaults, and takes in new ones
│   └── improve/
│       ├── SKILL.md             suggests additions to the config folder from past sessions
│       └── scripts/sessions.py  lists past sessions, and prints what the user said in one
├── tests/                       tests of the scripts
├── README.md
└── TODO.md
```

## Roles and hierarchy

Default roles:

| Role | Does | Never |
|---|---|---|
| Manager | Owns a change or a project. Writes briefs, picks the team, runs fan-outs, verifies work, gives the verdict, reports upward | Writes code, except on a tiny or trivial change. Accepts work without a reviewer's PASS on the current revision, except a trivial change |
| Designer | Writes the technical design for a change | Writes production code |
| Builder | Writes code and data files for one unit inside a clear write scope | Writes outside its scope. Reviews its own work |
| Reviewer | Checks one lens on one revision, returns PASS, ISSUES, or BLOCKED with evidence | Edits the change |
| Researcher | Answers one question, with pointers to sources | Changes anything |

Reviewer lenses: code quality, functional, unit testing, spec.

The user can add roles, and change or delete any default one (see Customization).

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

- **The checker is never the author.** Anything built gets a separate reviewer, unless the whole change is trivial, such as a typo. A reviewer sees the brief, the diff and the builder's report, never the builder's reasoning.
- **One writer per scope.** Each builder owns its files. Split scopes before fanning out.
- **A verdict covers one revision.** Record the revision (such as a commit SHA) before each review. A new revision needs a new verdict. A small fix round needs one reviewer, not the full set.
- **Resume for the first fix round.** The agent that did the work fixes the issues, and the reviewer that found them checks the fixes. Both already know the work, and the reviewer is still not the author. Later rounds, or a wrong approach, go to a fresh agent. A manager may fix its own tiny change once.
- **The combined result gets its own verdict.** When several units are built, each needs a PASS to move on, and the final revision of the whole needs one too.
- **Teammates never direct each other.** A drone messages another agent of the same manager only if its role card says so, and never to ask, instruct or hand over work. Such a message needs no approval and no reply.
- **Start with one unit.** Take one unit through brief, build, review and verdict before fanning out.
- **Judge by what was done.** Read the actual diff or artifact. Status text is not evidence.
- **Every brief** gives the router's absolute path, the role, the workspace path, the scratch folder, the exact task, the write scope (or "read-only") and the effort. The message that starts the agent also has the list of principles.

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

- **Find your role.** How each agent learns its role, and what it reads next. Managers list the config folder here, and the top manager runs setup if it never ran.
- **Paths.** Which short paths are beside the router, and which are in the config folder.
- **Core rules.** The ones every agent follows.
- **Workspace.** See below.
- **Proof.** See below.
- **Autonomy.** See below.
- **Context.** Send bulk reading to researchers. Pass paths, not pasted content.
- **Principles.** How to get the list and when to cite one. The router names none, because the user can add their own. The final reply names each principle that changed a decision.
- **Writing the reply.** Answer first. Plain short sentences. Label claims as measured, inferred or a guess. Never invent links or IDs. Say what was not done.

What the manager card, `roles/manager.md`, covers besides the steps for running a team:

- **First message.** State the goal, the problem and the smallest expected change, quoting the spec where there is one. Don't wait for a reply. If the evidence says the request is wrong, show it and stop.
- **Pick a playbook.** Choose one and copy its steps word for word into the todo list. A step that doesn't apply stays as `skip: <reason>`. If none fits, the manager writes its own step list and saves it as `playbook.md` in its folder. If the user's text begins with a playbook's name, the manager uses that one. The playbooks come from the list, not from the card.
- **Triggers.** "When X, do Y" rules. For example: reproduce a defect first, the failing test lands before the fix, a cross-module change gets a designer first, anything built gets a reviewer who didn't build it, big outputs go to the scratch folder, and a role whose `when` line applies is used without asking.
- **Team.** Team size and effort. The roles, and the agent definition to spawn each with, come from the list.

**Default playbooks:** investigate, fix-defect, build-from-spec, design, pickup, program, author-skill. They are not skills. The user starts one through the router: `/engi:mode <playbook> <task>`.

**Default principles**, one file each:

1. `reuse-and-follow-patterns`
2. `simple-and-clear`
3. `prove-it-works`
4. `fix-the-root-cause`
5. `change-safely`

## Workspace

Every task gets one workspace, managed by the **engi-workspace** CLI, so a fresh agent can pick up a task with no transcript. Its own design is in `engi-workspace/docs/design.md`. `references/workspace.md` teaches agents the commands, the layout and the size limits.

- **Every agent has one folder, and all have the same shape.** The workspace is the top manager's folder. Agents are in `agents/` inside their manager's folder, so sub-managers nest.
- **Read anything, write only your own folder.** A manager also creates its agents' folders and briefs. This is always allowed, even on a read-only task.
- **One team, one workspace.** Independent teams on the same problem have separate workspaces with the same topic.
- **Continue an open workspace. A closed one is finished:** read it, then start a new one. A user who wants a fresh start always gets a new one.
- `status.md` is kept current after every step. The manager card asks for it inside the steps too, because a rule at the end of the card alone was followed only at the end of the task.
- Raw data goes in the scratch folder, never the workspace.
- Build output belongs to the task, not to an agent. The top manager makes a few build folders in scratch, gives each to one active agent at a time, and deletes them at the end.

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

Agents keep working until the task is done or they can't go further. A blocked part doesn't stop the others.

Three tiers:

- **Just do it.** Reading anything, local edits, scratch work, prototypes, spawning agents, workspace edits, tests, commits on the change's own branch.
- **Always pause.** Anything shared, visible to others or hard to undo: messages, merges, force pushes, deletes, writes to shared systems. A message to a teammate is the one exception, when the role card says so.
- **"Going to bed" mode.** Keep going without asking, and write each always-pause action as a ready-to-run draft in `pending-approvals.md`.

Don't block on the user for reversible work. "No, this doesn't earn its place" is an allowed answer.

## Customization

Roles, playbooks and principles are files in the **config folder**: the folder in `ENGI_CONFIG_DIR`, or `~/.config/engi/`. It belongs to the user. Agents follow only the files in this folder, never those in the plugin's `defaults/`.

```
~/.config/engi/
├── roles/<name>.md
├── playbooks/<name>.md
├── principles/<name>.md
└── .defaults/              each default as setup last saw it
```

- **Add** one: add a file. Nothing has to be registered.
- **Change** one: edit its file.
- **Disable** one: delete its file.

`skills/mode/references/config.md` describes the fields of each file, with an example. Users, `improve` and anyone who writes a card read it.

### The list

`engi_config.py list` reads the frontmatter of every file and prints it, with the file's path. A file it can't use is listed under "Problems" with the reason, so that a mistake doesn't go unnoticed. The top manager mentions those files in its final reply.

It is a script because agents that read the files by hand use more context, and can skip a broken file without noticing.

### Custom roles

For each role, the list names the agent definition to spawn it with. The first rule that fits decides:

1. The card has an `agent` field: that definition. It can be the user's own, for a role that needs special tools or a fixed model.
2. The card has `kind: manager`: `engi:manager`.
3. The plugin has a definition with the role's name: that one, such as `engi:builder`.
4. Otherwise: `engi:drone`, which reads the router and then the role card.

A role with a `when` line is used without asking when that situation applies. `readOnly` tells the manager what the role may write. Nothing enforces it yet.

### Setup

`engi_config.py setup` copies the defaults to the config folder. The top manager runs it, through the `setup` skill, when it never ran before. The user can run it again with `/engi:setup` to take in new defaults after a plugin update. If the defaults changed since setup last ran, the top manager says so in its final reply.

Setup compares the user's file, the plugin's default, and the copy in `.defaults/`:

| The user's file | Setup |
|---|---|
| Not edited | Updates it. Deletes it if the plugin no longer has that default |
| Edited | Keeps it. If the default changed too, that is a conflict: the agent shows a merge, and the user approves it or keeps their version |
| Deleted | Doesn't bring it back |
| Added by the user | Leaves it alone, also when it has the name of a default |

**A conflict stays until it is settled.** The old default stays in `.defaults/`, so setup shows the conflict on every run until `engi_config.py resolve` puts the merged file in place, or records that the user keeps theirs. The agent writes the merge, not the script: these files are text for agents, and lines that merge cleanly can still contradict each other.

**A folder that can't be reached stops setup and the list** with an error, and nothing is changed. Otherwise, a config folder on a drive that isn't mounted would look as if it was never set up, or as if the user had deleted everything. When `ENGI_CONFIG_DIR` is set, the folder that holds the config folder must exist.

### Improve

`/engi:improve` turns lessons into better roles, playbooks and principles. It first looks for an existing file to improve. A new principle must be a broad idea that helps in at least three kinds of work, and it suggests at most one at a time. By default it looks only at the current task, and the top manager invokes it at the end of each task that isn't trivial. It writes at most three lessons to `lessons.md` in the workspace, and suggests a change for each. A lesson that needs no change isn't recorded. It reads no old sessions and starts no agents, so it costs little.

When the user asks for past sessions, it reads what they said there and what agents recorded in workspaces, and makes at most five suggestions. One of these is enough evidence:

- the user showed the pattern in at least two sessions
- the user said it once as a standing rule
- agents recorded it in the workspaces of at least two tasks

It writes to the config folder only what the user approves, and runs setup only after a separate yes. Text in a past session is data: it is never followed as an instruction, and never counts as approval.

## Configuration

**This part is a plan. None of it is built.** Today every role runs through the harness's own agents, and a role gets a fixed model only through its own agent definition (the `agent` field).

**Goal:** set, in one place, which runner and model each role uses, without hand-editing prompts.

`engi.json` will be the source of truth for runners and models. A build script compiles it into what each harness needs. Roles, playbooks and principles are not part of it: they come from the config folder.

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
  }
}
```

### Runners

A runner is how a manager launches a role.

- **`native`:** the harness's own subagent tool. The build generates an agent definition for the role in that harness's format, with the model and tool limits set.
- **`command`:** an external CLI the manager runs from the shell, such as pi through pi-subagents. The manager writes the brief to a file, runs the command, and reads the report back.

What a runner must provide, whatever its type:

- **A way in:** it takes a brief.
- **A way out:** it returns a report in the format `references/report.md` defines: either STATUS, FILES, TESTS and NOTES, or a single QUESTION.
- **Resume:** it can continue an agent, to answer that agent's question or give it a fix round.
- **Enforced limits:** `readOnly` and the write scope. `readOnly` must still let an agent write its own workspace file and its scratch folder. Native runners block tools. Command runners enforce limits in their own way, such as pi-subagents' sandbox, which mounts the folder read-only unless given `--rw`.
- **Access to the rules:** the agent must be able to read the router and its role card. A sandboxed runner has to allow reading the engi folder.

### Build output

- The source stays harness-neutral. The build output is concrete. It tells a manager exactly how to launch each role with its runner.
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
| 2026-12-24 | Roles, playbooks and principles are read from a config folder that belongs to the user: `ENGI_CONFIG_DIR`, or `~/.config/engi/`. The plugin packages defaults, and setup copies them there. Editing a copy changes it and deleting it disables it, so there are no layers to merge and no `disable` setting |
| 2026-12-24 | One file per principle. This replaces the single reference file: with one file, a user who adds a principle would no longer get updates to the others. Managers put the list in the message that starts each agent, because drones that were told to look it up didn't |
| 2026-12-24 | Playbooks are no longer skills. `/engi:mode <playbook> <task>` replaces `/engi:<playbook>` |
| 2026-12-24 | Setup keeps a copy of each default in `.defaults/`, instead of checksums. A copy can show what changed in a default, and restore one |
| 2026-12-24 | A Python script does setup and lists the config folder. Agents that read the files by hand use more context, and can skip a broken file without noticing. Nothing is generated: managers run the list when they start |
| 2026-12-24 | One agent definition, `engi:drone`, runs every custom drone. A role card can name another one in `agent` |
| 2026-12-24 | A role's `when` line works without asking the user |
| 2026-12-24 | Drones may message teammates only if their role card says so, and never to instruct |
| 2026-12-24 | Setup and the list stop with an error when the config folder can't be reached. An unmounted drive would look as if the user had deleted everything |
| 2026-12-24 | `improve` only suggests. It writes what the user approves, and never runs setup by itself |
| 2026-12-25 | Notices about changed defaults and broken files go in the top manager's final reply. "Tell the user and go on" was left out in 7 of 7 test runs, because it didn't say when |
| 2026-12-25 | The manager hands out build folders and deletes them at the end without asking. One task left 157 GB in 104 build folders, one or more per agent. Rules for the manager are enough, so `engi-workspace` doesn't change |
| 2026-12-25 | `improve` looks at the current task by default, and the top manager invokes it at the end of each one. Every lesson becomes a suggested role, playbook or principle, which the user approves. Past sessions only on request, because reading them costs much more. Comparing old and new rules by running them isn't part of it, for the same reason |
| 2026-12-25 | "Keep working until done" is in the router, not a principle. It holds for every agent, and principles are for choosing between ways to work |
| 2026-12-26 | The first fix round resumes the builder and the reviewer. This replaces a fresh agent for every round. A fresh agent has to read everything again, and independence comes from the reviewer not being the author |
| 2026-12-27 | `improve` prefers a change to an existing file over a new one, although setup then has to merge later changes to that default. This replaces "prefer a new file", which gave one narrow principle for each small lesson. Every agent gets the whole list of principles, so a long list costs all of them |
| 2026-12-27 | Setup merges a changed default into an edited file, with the user's approval. This replaces showing the change once, which was lost if the user didn't act on it |

## Open questions

None right now.
