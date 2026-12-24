---
name: author-skill
description: Write or change a skill, role card or playbook
disable-model-invocation: true
---

# author-skill

If you haven't read engi mode's router in this session, read `../mode/SKILL.md` in full first and follow it. Any text the user typed after the playbook's name is the task.

A phrase like "as 'Set up' says" points to that section of the manager card, `../mode/roles/manager.md`. Both paths start at this file's folder.

## When to use it

Use it for any text that tells an agent how to work.

- The text is for people, such as a guide: `build-from-spec`.
- You don't know yet what the agent should do: `design` first.

## Steps

1. Set up the task, as "Set up" says. Write in the task brief who reads the text, and what they must do differently after reading it.
2. Look for existing text that covers this. Choose between changing it and adding a file, and log why. For a change, list everything that points to the text.
3. Choose a realistic task to test the text with. Write down what a right result looks like before the text is written.
4. Get the text written, as "Plan the team" and "Brief and spawn" say. Ask for short sentences, each rule in one place, and the form of similar files nearby.
5. Check the form: the frontmatter is valid, every path in the text exists, and every list that should name the file does.
6. Test it. Give a fresh agent, in the role that will read the text, the realistic task and a scratch copy to work in. Don't tell it what you expect.
7. Compare what the agent did with the right result. Read its files and output, not only its report. List each thing it got wrong or had to guess.
8. Get the text fixed, as "Fix rounds" says, and test again with another fresh agent. Go on when the result is right.
9. Get a PASS on the tested revision, as "Review" says. If the text changes after that, test and review it again.
10. Finish, as "Finish" says. Say what the tests showed.

## Done when

- A fresh agent that followed the text did the realistic task right, without hints.
- No rule in the text repeats or contradicts one that its reader also follows.
- The final revision was tested and has a PASS.
