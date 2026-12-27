---
name: setup
description: Sets up engi's config folder with the default roles, playbooks and principles, or takes in new defaults after an update. Use on engi's first run, or when the user asks to set up or update engi's config.
---

# setup

engi reads its roles, playbooks and principles from a config folder that belongs to the user. This installs the defaults there. It never deletes a file that the user edited or added, never brings back one they deleted, and changes an edited file only by a merge that the user approved.

1. Run `python3 ../mode/scripts/engi_config.py setup`, with the path made absolute. It starts at this file's folder. If it fails, tell the user what it printed, and stop.
2. Tell the user where the config folder is and what happened, in a few lines: how many files were installed or updated, and by name each one that was removed, kept or in conflict.
3. If there are conflicts, and you didn't come here from engi mode's router, merge them as below.
4. If you came here from the router, go back to it and go on with the task. Don't merge now: say in your final reply which files wait for a merge, and that `/engi:setup` offers it.

## Merge a conflict

A `conflict` is a file that the user edited and whose default changed too. The output gives the paths of the old default, the new default with its version, and the user's version, and what changed in the default.

1. Read all three in full. In a new folder, write a merged copy with the same file name. Start from the user's version and take in what changed in the default:
   - Keep what the user meant with each edit, also if its text has to move or fit new words around it.
   - Where both changed the same rule and disagree, keep the user's, and say so.
   - Don't bring back what the user removed on purpose.
   - Change nothing else.
2. For each file, show the user the difference between their version and the merged copy. Say in a line or two what it takes in, and name each place where you had to choose. If there is nothing worth taking in, say that and recommend keeping theirs.
3. Ask, and wait: merge, keep theirs, or change something. Never merge without a yes to the difference you showed. If their file changed in the meantime, merge again and show the new difference.
4. Carry out each answer with `python3 ../mode/scripts/engi_config.py`:
   - **Merge:** `resolve <kind>/<name>.md --version <version> --merged <path of the merged copy>`
   - **Keep theirs:** `resolve <kind>/<name>.md --version <version> --keep`. Setup then doesn't offer this change again, only later ones.
   - **It says that the default isn't that version:** engi was updated in the meantime. Run setup again and start over with that file.
   - **No answer:** do nothing. Setup shows the conflict again next time.
5. Run `list` and fix any problem it reports. If the config folder is in a git repository, say that the change isn't committed yet.

To bring back a default that was deleted or edited, copy it from `.defaults/` in the config folder.
