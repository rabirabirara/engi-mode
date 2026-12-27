# Workspaces

`engi-workspace` creates and finds workspaces. After that you read and write the files yourself. The router says who writes what.

## Layout

```
k3f9-fix-login/              the workspace, and the top manager's folder
├── task.json                written only by the tool
├── brief.md
├── status.md
├── decisions.tsv
└── agents/
    ├── designer-1/          brief.md, report.md, design.md
    ├── builder-1/           brief.md, report.md
    └── api-team/            a sub-manager: the same files as the top, and its own agents/
```

An **address** names a folder: `k3f9` is the workspace, `k3f9/builder-1` an agent, `k3f9/api-team/builder-1` an agent of a sub-manager.

## Commands

| Command | Does |
|---|---|
| `engi-workspace find [words]` | Finds tasks, best match first. Without words, lists them |
| `engi-workspace show <address>` | Prints the goal, status, last decisions and every agent's state. Start here when you pick up a task |
| `engi-workspace new "<title>" --goal "<text>"` | Creates a workspace, and lists similar tasks |
| `engi-workspace agent <address> <name> --role <role>` | Creates an agent's folder, brief and scratch folder |
| `engi-workspace check [address]` | Finds missing files, unfinished briefs, bad reports and files over their limit |
| `engi-workspace done <id> --outcome "<text>"` | Closes a finished task. `--reopen` undoes it |

Add `--help` to a command for all its options.

### Finding a task

- Run it from inside the repository. It looks at that repository's tasks first. Use `--all` for every repository, or `--topic <topic>` for one topic.
- Use the few words that say most: `find session timeout`, not a whole sentence.
- If nothing matches, it lists open and recent tasks. Read that list: the task may be there under other words.
- Only a poor match? Try other words for the same thing before you decide that the task is new.

### Creating a workspace

- The title and goal are how others find it. Use the words someone would search for, and say what should be true at the end.
- Independent teams on the same problem each have their own workspace. Give those the same `--topic`.
- It always creates the workspace. If it lists a similar open task that is the same one, continue that one and close yours, unless the user wanted a fresh start. Tasks under "Done before" are for reading only.

### Creating an agent

- Name it by role and number, such as `builder-1`. A fresh agent gets the next number and a folder of its own. An agent that is resumed keeps its folder.
- Options fill in the brief: `--scope`, `--effort`, `--revision`, `--compare`, and `--router` with the absolute path of the router.
- For a custom role that runs its own team, add `--manager`.

## Limits

| File | At most |
|---|---|
| `brief.md` | 8 KB |
| `status.md`, `report.md` | 4 KB |

Put anything longer in its own file in your folder, and give its path. Raw data goes in scratch.

## Without the command

If `engi-workspace` isn't installed, say so in your report or reply, and do the same by hand:

1. Look through the folder in `ENGI_WORKSPACES_DIR`, or `~/.local/share/engi/workspaces/` if that isn't set, for a `brief.md` about the same task.
2. If there is none, create `<date>-<short-name>/` there, with `brief.md`, `status.md`, `decisions.tsv` and `agents/`. Don't write a `task.json`.
3. Create each agent's folder in `agents/`, with a complete `brief.md` as `references/brief.md` describes. Create its scratch folder, `<workspace folder name>/<agent-name>/`, in the folder in `ENGI_SCRATCH_DIR`, or in `~/.cache/engi/scratch/` if that isn't set.

The tool can find workspaces made this way later.
