# engi-mode TODO

Work on engi-mode itself. Work that spans engi as a whole goes in the `TODO.md` one folder up.

In this order. Each builds on the one before.

- [ ] **Plan for parallel features.** Managers now tend to run one or two builders, even on a large project: one design said "best order with two builders" and put 10 of its 13 units in one line.
  - The designer looks for the plan with the most independent features, and says what forces any sequence.
  - If several features need the same file, an early unit splits it up or settles the interfaces. The features can then run side by side.
  - "Large" and "Program" in the team table get a clear meaning, such as three or more independent units.
  - "Start with one unit" applies only when the units share something that hasn't been tried yet.
  - When an agent finishes, the manager starts the next unit that nothing blocks.
- [ ] **One sub-manager per feature.** Each runs its own build, review and fix rounds on its own branch. The top manager plans, merges and tests the whole. Start with at most 3 teams, and let the user set the number: teams share usage limits and memory. Sub-managers have rules already but were never tested, so try them on a small made-up project first.
- [ ] **Separate sessions, one manager each.** For features that the user wants to steer directly. One lead session writes the plan, assigns the files and does the merging. Each other session takes one feature from that plan. Settle how a session finds the plan, claims a feature and hands over its branch.
