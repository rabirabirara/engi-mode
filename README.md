# engi-mode

engi mode turns a coding agent into a manager with a team. You give it a task. It plans the work, briefs other agents to design, build and review it, checks what they did, and tells you the result. Nobody reviews their own work.

The roles, the step lists and the principles that the agents follow are files in a folder of yours, so you can change them.

## Install

You need Python 3.12 or newer. You also need [uv](https://docs.astral.sh/uv/) and Git for setup to install the `engi-workspace` command.

This repository is also a plugin marketplace that holds one plugin, `engi`. To install it in Claude Code from your copy:

```sh
claude plugin marketplace add /path/to/engi-mode
claude plugin install engi@engi
```

Then start a new session and run `/engi:setup`.

engi keeps the notes of each task with the `engi-workspace` command, from [its own repository](https://github.com/rabirabirara/engi-workspace). Setup installs it from GitHub if it's missing, and upgrades it when you run `/engi:setup` again. To use your own copy instead, install it before setup:

```sh
uv tool install /path/to/engi-workspace
```

Without that command, agents make the same folders by hand.

## Start

```
/engi:mode Users are logged out after a restart. Fix it.
```

You can also ask for "engi mode" in your own words. On the first run, engi sets up your config folder before it starts on the task.

| Command | Does |
|---|---|
| `/engi:mode <task>` | Works on the task as a manager, with a playbook it picks |
| `/engi:mode <playbook> <task>` | The same, with the playbook you name |
| `/engi:setup` | Installs the default roles, playbooks and principles in your config folder, and the `engi-workspace` command. Run it again after an update of the plugin to take in new defaults. If you edited a file whose default changed, it shows you a merge and asks first. It keeps every file you added, and doesn't bring back one you deleted |
| `/engi:improve` | Turns what went wrong in the current task into suggested improvements to your roles, playbooks and principles, and suggests a new one only if none fits. It changes only what you approve. The manager runs it by itself at the end of each task |
| `/engi:improve past sessions` | The same, from your past sessions and engi's workspaces |

A **playbook** is the list of steps for one kind of task. For example:

```
/engi:mode fix-defect Users are logged out after a restart
```

| Playbook | Use it to |
|---|---|
| `investigate` | Answer a question or find a cause, without changing anything |
| `fix-defect` | Fix something that works wrongly |
| `build-from-spec` | Build something whose behavior is already described |
| `design` | Settle how something should work before it is built |
| `pickup` | Continue a task that another agent started |
| `program` | Run work too large for one team |
| `author-skill` | Write or change a skill, role card or playbook |

## Make it yours

Your config folder is `~/.config/engi/`, or the folder in `ENGI_CONFIG_DIR` if you set it. It has one file for each role, playbook and principle:

```
~/.config/engi/
├── roles/<name>.md
├── playbooks/<name>.md
└── principles/<name>.md
```

- **Add** one: add a file. The next manager finds it.
- **Change** one: edit its file. Setup then no longer updates it by itself, but offers a merge when its default changes.
- **Disable** one: delete its file.
- **Restore** a default: copy it from `.defaults/` in the same folder.

For example, this role checks risky changes for security flaws. Save it as `roles/security-reviewer.md`:

```markdown
---
name: security-reviewer
kind: drone
does: Checks a change for security flaws on one revision
never: Edits the change
when: The change touches login, permissions or secrets
readOnly: true
---

# Security reviewer

1. Read your brief and the diff it names.
2. Look for ways to get in without a login, to see another user's data, or to leak a secret.
3. Write each flaw in `review.md` in your folder, with its `file:line` and how someone could use it.
4. Report in the form for reviewers in `references/report.md`.
```

`kind: drone` means that the role does the work itself. A role with `kind: manager` runs its own team. Because of the `when` line, a manager uses this role without being asked when a change touches one of those things.

To see what engi will use, and every file it can't use and why, run this in the folder of this repository:

```sh
python3 skills/mode/scripts/engi_config.py list
```

[The config folder](skills/mode/references/config.md) explains every field, and what goes in a playbook or a principle.

## Settings

engi works without any settings. To keep its folders somewhere else, set these environment variables:

| Variable | Folder for | Default |
|---|---|---|
| `ENGI_CONFIG_DIR` | Your roles, playbooks and principles | `~/.config/engi` |
| `ENGI_WORKSPACES_DIR` | The notes of each task: briefs, status, decisions and reports | `~/.local/share/engi/workspaces` |
| `ENGI_SCRATCH_DIR` | Temporary files: experiments, logs and build output | `~/.cache/engi/scratch` |

For example, in `~/.bashrc`:

```sh
export ENGI_CONFIG_DIR="/path/to/engi-config"
export ENGI_WORKSPACES_DIR="/path/to/engi-workspaces"
export ENGI_SCRATCH_DIR="/path/to/engi-scratch"
```

Put these lines near the top, above any check that stops the file for non-interactive shells. Then open a new terminal and start a new session.

- **Scratch can grow to many GB**, so put it on a drive with enough space. On WSL, the default is inside WSL's virtual disk, which is usually on the Windows C: drive. Don't put scratch inside the workspaces folder.
- **Moving a folder:** the variable only tells engi where to look. Move the files you already have yourself.
- **The config folder's parent must exist.** Setup stops if it can't reach it, for example because a drive isn't mounted.
- **Two systems on one computer**, such as WSL and a dual-booted Linux, can share the config and workspaces. Set the variables on both, to the path that each system has for the same folder.

## More

- [Design notes](docs/design-notes.md): how engi mode works, and why. "Configuration" there describes what is planned but not built.
- [TODO](TODO.md): open work.
- Tests: `python3 -m unittest discover -s tests`
