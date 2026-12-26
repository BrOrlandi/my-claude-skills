# Task tracker per repository

`/done` reads `.personal/done.json` at the root of the repository's **main checkout**, so every linked
worktree shares the same file. Outside git, it is `.personal/done.json` in the current directory.

The file is personal and never committed. The folder ignores itself, through a `.personal/.gitignore`
whose only content is `*`, so the repository's own `.gitignore` does not change.

It is optional. Without it, `/done` uses Jira for repositories where the `jira` skill saved a project and
for organizations mapped in `~/.config/jira-link/config.json`, GitHub issues for the user's own repositories, and asks otherwise.

## Format

```json
{
  "tracker": "jira",
  "project": "PROJ",
  "type": "Task",
  "labels": ["tech-debt"],
  "instructions": "Put them under the epic PROJ-100 and assign them to me."
}
```

| Key | Applies to | Meaning |
| --- | ---------- | ------- |
| `tracker` | all | Required. `github`, `jira`, `other`, or `none` (never suggest registering; only list) |
| `repo` | `github` | `owner/name` that receives the issues. Default: the current repository |
| `project` | `jira` | Project key. Required for `jira` |
| `type` | `jira` | Issue type. Default: the `jira` skill's choice |
| `labels` | `github`, `jira` | Labels to apply. Use only ones that exist |
| `instructions` | all | Free text with anything else. Required for `other` |

A project that keeps its tasks in a file:

```json
{
  "tracker": "other",
  "instructions": "Append to docs/TODO.md, under 'Next', as a checkbox."
}
```

## Saving

Get the path from the `config:` line of `scripts/session-state.sh`. Then:

1. Create the `.personal` folder, and its `.gitignore` with `*` if it is missing.
2. Write `done.json`, keeping the keys of an existing file that the user did not change.
3. Run `git status --short` and confirm that `.personal` does not show up.
4. Tell the user in one line what was saved and where.

Never put tokens or passwords in it.
