# engi-mode TODO

Work on engi-mode itself. Work that spans engi as a whole goes in the `TODO.md` one folder up.

- [ ] **Custom playbooks.** Let users add their own playbooks, and replace or disable built-in ones, without editing the plugin. The design is in `docs/design-notes.md`, under Customization.
  - Read them from a user folder outside the plugin, such as `~/.config/engi/playbooks/`, so that updates never touch them.
  - A new name adds a playbook. A built-in's name replaces it. `engi.json` can disable one.
  - Each needs frontmatter with `name` and `description`. Report a playbook that is missing either one, instead of skipping it silently.
  - List them in the manager card's playbook table, between the `engi:playbooks` markers, with a path the manager can open. The card only looks for the built-in playbooks now, in `skills/<name>/SKILL.md`.
  - Option to settle first: built-in playbooks are skills, so a user's own playbook may simply be a skill of their own, instead of a file in the user folder.
  - Done when a manager picks and follows a user's playbook, a replaced one and a disabled one behave as described, and all three still work after a plugin update.
