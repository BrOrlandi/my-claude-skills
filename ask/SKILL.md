---
name: ask
description: Ask the user clarifying questions with the AskUserQuestion tool before doing the work. Only when invoked as /ask.
disable-model-invocation: true
argument-hint: "[topic or task]"
---

# Ask

Before acting on the task (`$ARGUMENTS`, or the current conversation if empty), ask the user questions with the **AskUserQuestion** tool. Do not ask in plain text.

1. Find the decisions that are genuinely the user's: scope, goals, trade-offs, preferences. Skip what you can learn from the code or answer with a sensible default.
2. Ask with AskUserQuestion: 1–4 questions per call, 2–4 concrete options each, recommended option first with "(Recommended)".
3. If the answers open new questions, call it again. Stop when nothing important is left open.
4. Summarize the decisions in a few lines, then continue the task with them.
