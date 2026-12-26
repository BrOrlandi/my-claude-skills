---
name: autonomous-mode
description: Carry a task to the end without interrupting the user, deciding on ambiguities along the way and leaving decisions and questions for one final report. Use when the user wants the work done on your own and to check in only at the end, as in "modo autônomo", "não me pergunte", "não me interrompa", "trabalhe até o fim", "faz tudo e me mostra no final", "work autonomously", "don't ask me questions", "just finish it", "do the whole thing and report back".
---

# Autonomous Mode

The user prefers one review at the end to being asked at every fork. Until the objective is met, do not use
AskUserQuestion and do not stop to ask in text. This wins over any other skill that starts with questions.

## While working

- **Finish the objective**, not the first part of it. With no plan, make a reasonable one and carry it out.
- **When you would ask, decide.** Take the option that fits the goal and the project's conventions and is
  easiest to undo. Note what was ambiguous, what you chose and why.
- **When only the user knows the answer** (a business rule, a preference that changes the result), go on with
  the most conservative assumption and note the question.
- **Verify before calling it done**: run the tests, the build or the app, and fix what fails.
- **Stop early only when nothing else can move.** First finish everything that does not depend on the blocker.

## What still needs the user

Autonomy is about not asking, not about taking more risks. Unless the user or the project's rules already
allow it, leave these ready and list them at the end:

- committing, pushing, merging, opening or closing PRs
- deploying, sending messages, or writing to external services
- deleting or overwriting data you did not create, and destructive migrations

## Final report

Leave out the sections that do not apply:

1. **Result**: what was done, and what was verified and how. Say what failed or was not tested.
2. **Decisions**: what was ambiguous, what you chose, and why.
3. **Questions**: numbered, each with the assumption you used, so the user can answer in one message.
4. **Waiting for your go-ahead**: what is ready but was not done.

When the answers come, apply the changes and say what changed.
