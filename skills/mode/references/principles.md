# Principles

Five principles for choosing between ways to do the work. Each has the rule, what to do, and signs that you are breaking it.

## reuse-and-follow-patterns

Look for existing code that already does this before you write new code. When you do write, match how the code around it is written.

Do:

- Search by what the code does, not only by the name you would give it.
- Read a nearby file that solves a similar problem. Follow its structure, naming, error handling and tests.
- Use an existing helper if it fits. If it almost fits, compare a small change to it with writing a new one, and check who else uses it.
- If you leave a pattern on purpose, say why in your report.

Signs that you are breaking it:

- You wrote a helper and never searched for one.
- The project now has two ways to do the same thing.
- A reader can tell which lines are yours by their style.

## simple-and-clear

Make the smallest change that solves the whole problem. Write it so that someone new to it can follow it.

Do:

- Start with the most direct solution. Add a part only when the task needs it now.
- Choose names that say what a thing is or does.
- Prefer plain code to clever code, even if it is a few lines longer.
- Read your diff at the end. Remove every line the task doesn't need.

Small doesn't mean incomplete. Keep the error handling and tests that the task needs.

Signs that you are breaking it:

- You added an option, a layer or a setting that nobody asked for.
- You built something general for a single use.
- The diff contains cleanup that has nothing to do with the task.
- You need a long comment to explain what the code does.

## prove-it-works

Run the real thing and look at the result. An argument that it should work is not proof.

Do:

- Decide how you will check the result before you start.
- Run it the way its user or caller will run it.
- Look at the output itself, not only at whether the command succeeded.
- Try the cases most likely to break: empty input, wrong input and a second run.
- Make sure that the check can fail. A test that passes with and without your change proves nothing.
- After any later change, run the check again.

Signs that you are breaking it:

- Your report says "should work" or "looks correct".
- You ran the tests, but never the thing itself.
- You tested a copy or a stand-in, and didn't say so.
- You saw an odd result and didn't look into it.

## fix-the-root-cause

Find out why the problem happens before you change anything. Then fix that cause, not the place where it shows.

Do:

- Reproduce the problem first.
- Follow the wrong value or state back to where it first goes wrong.
- State the cause in one sentence, and test it: it must explain everything you saw.
- Look for other places with the same cause. Fix those in your scope, and report the rest.
- If you can only treat the symptom for now, say so and name the cause that remains.

Signs that you are breaking it:

- You can't explain why the fix works.
- You added a retry, a delay, a default value or a caught error to make a failure go away.
- You are trying changes one after another to see what helps.
- The same problem comes back in another form.

## change-safely

Keep every change easy to undo, and find out who depends on a thing before you change it.

Do:

- Search for everything that uses what you change: callers, settings, documents, stored data and other projects.
- Keep the behavior that others rely on. If it must change, update everything that depends on it. If any of that is outside your scope, ask first.
- Make changes in small steps that each work and can each be undone.
- Before you delete or overwrite something, look at what it holds and make sure that it can be restored.
- Try a risky step on a copy first.

Signs that you are breaking it:

- You can't say how to undo the change.
- You renamed or removed something without searching for its uses.
- One change mixes several unrelated things.
- You found out who depended on it because it broke.
