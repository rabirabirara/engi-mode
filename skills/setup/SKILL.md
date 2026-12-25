---
name: setup
description: Sets up engi's config folder with the default roles, playbooks and principles, or takes in new defaults after an update. Use on engi's first run, or when the user asks to set up or update engi's config.
---

# setup

engi reads its roles, playbooks and principles from a config folder that belongs to the user. This installs the defaults there. It never changes or deletes a file that the user edited or added, and never brings back one they deleted.

1. Run `python3 ../mode/scripts/engi_config.py setup`, with the path made absolute. It starts at this file's folder. If it fails, tell the user what it printed, and stop.
2. Tell the user where the config folder is and what happened, in a few lines: how many files were installed or updated, and by name each one that was removed, kept or in conflict.
3. For each `conflict`, the output shows what changed in the default. Say which of those changes the user's version lacks, and offer to add them. Change the file only after a yes.
4. If you came here from engi mode's router, go back to it and go on with the task. Don't wait for an answer about conflicts.

To bring back a default that was deleted or edited, copy it from `.defaults/` in the config folder.
