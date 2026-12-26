---
name: jira
description: Work with Jira issues from the terminal with the jira CLI and REST API. View, search, create, edit, move, assign and comment, including @mentions that notify people, and report who did what over a period. Use when the user mentions a Jira issue or key, wants to create or update a task, or asks what was done recently.
---

# Jira

Use the `jira` CLI ([ankitpokhrel/jira-cli](https://github.com/ankitpokhrel/jira-cli)); `--help` has the
syntax of each command. Use the REST API v3 for what the CLI lacks. This file covers only what `--help`
does not tell you.

If `jira me` fails, the CLI is not set up: ask the user to create a token at
https://id.atlassian.com/manage-profile/security/api-tokens, export it as `JIRA_API_TOKEN` and run
`jira init`. The token never goes in the chat.

## Which project

Use the first that applies, and pass it with `-p`:

1. The key or project the user named.
2. The choice saved for this repo: `git config --local --get jira.project`.
3. The key used in the branch name and in recent PR titles.
4. The repo's organization in `~/.config/jira-link/config.json`.
5. Ask, listing the options from `jira project list`.

After the user picks or corrects a project, save it with `git config --local jira.project KEY`. That lives in
the clone's `.git/config`: it is personal, never committed, and shared by the clone's worktrees. Do not write
it to `CLAUDE.md` or any tracked file, because each person on a team may use a different project.

## Creating and changing issues

- **Creating**: search the project for an open issue on the same subject first. Then show the title and
  description, and create it only after the user approves. If the user already gave the exact text or said
  to go ahead, that is the approval. Suggest assigning it to them. Do not set a priority they did not ask for.
- **Moving, assigning and commenting**: do it when asked, without a second confirmation.
- **If the result of a create is unclear** (timeout, odd output), search for the issue before trying again.
  Repeating blindly creates duplicates.

## What the CLI gets wrong

- `create` and `comment add` hang on a prompt without `--no-input`. `move` does not accept that flag: if it
  prompts, use the transitions API.
- `@Name` in a CLI comment is plain text and notifies nobody. To mention someone, get their account ID
  (`/rest/api/3/user/search?query=NAME`) and run:

  ```bash
  ~/.claude/skills/jira/scripts/jira_comment_with_mention.sh ISSUE-KEY "ACCOUNT_ID" "Display Name" "Text"
  ```

- For structured data, use `--raw`.

## REST API

```bash
JIRA_CONFIG="${JIRA_CONFIG_FILE:-$HOME/.config/.jira/.config.yml}"
JIRA_URL=$(sed -n 's/^server:[[:space:]]*//p' "$JIRA_CONFIG" | tr -d "\"' " | head -1 | sed 's:/*$::')
JIRA_EMAIL=$(sed -n 's/^login:[[:space:]]*//p' "$JIRA_CONFIG" | tr -d "\"' " | head -1)
curl -s -u "$JIRA_EMAIL:$JIRA_API_TOKEN" "$JIRA_URL/rest/api/3/..."
```

Search with `POST /rest/api/3/search/jql` (the old `/search` is gone); it pages with `nextPageToken`.
Descriptions and comments use the ADF format: see `references/jira-rest-api.md`.

## Who did what

```bash
~/.claude/skills/jira/scripts/jira_activity_report.sh [DAYS] [PROJECT]     # default: 3 days, all projects
```

It lists creations, moves, edits and comments by person. The output is long: save it to a file, then
summarize what the user asked about.
