# The config folder

It belongs to the user and holds what they can change about engi. It is the folder in `ENGI_CONFIG_DIR`, or `~/.config/engi/` if that isn't set.

```
~/.config/engi/
├── roles/<name>.md
├── playbooks/<name>.md
├── principles/<name>.md
└── .defaults/              the defaults as setup last saw them. Don't edit
```

- **Add** a role, playbook or principle: add a file. The next manager finds it.
- **Change** one: edit its file. Setup then no longer updates it by itself. When its default changes, setup offers a merge, which you approve or refuse.
- **Disable** one: delete its file. Setup doesn't bring it back.
- **Restore** a default: copy it from `.defaults/`.

If the config folder can't be reached, setup and `list` stop with an error and change nothing. When `ENGI_CONFIG_DIR` is set, the folder that holds the config folder must exist.

`python3 scripts/engi_config.py list` shows what agents will see, and every file that can't be used and why.

## Frontmatter

Each file starts with it. Write each value as plain text on one line. `name` is the file's name without `.md`.

| File | Must have | May have |
|---|---|---|
| Role | `name`, `kind`, `does`, `never` | `when`, `agent`, `readOnly` |
| Playbook | `name`, `description` | |
| Principle | `name`, `description` | |

- `kind`: `drone` for a role that does the work itself, `manager` for one that runs its own team.
- `when`: a situation. When it applies, a manager uses the role without being asked.
- `agent`: the name of your own agent definition to run the role with, such as `engi-security`. Use it when the role needs special tools or a fixed model. Without it, engi's `drone` or `manager` runs the card.
- `readOnly`: `true` if the role writes only its own folder and scratch.

The body is written for the agent. A role card says what the role does step by step, and what it reports. A playbook has "When to use it", "Steps" and "Done when". A principle has the rule, what to do, and signs of breaking it. Follow the form of the defaults.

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
...
```
