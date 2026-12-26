---
name: jira-link
description: Link a GitHub PR to its Jira issue in both directions, with the issue key at the start of the PR title, a clickable link in the PR body and the PR as a web link on the issue, and move the issue as the PR advances. Use right after creating a PR, when a PR is approved, merged or deployed, when a PR title is being written or changed, when a Jira key comes up together with a PR, or when the user asks to link, connect or associate a PR with a task. Only acts on its own in GitHub organizations mapped to a Jira project.
---

# Jira Link

Three independent actions. Do the ones that are missing and skip the ones already done:

1. **Title**: `KEY: <rest of the title>`.
2. **Body**: the key links to the issue, because GitHub does not make titles clickable.
3. **Issue**: the PR appears as a web link on the Jira issue.

## When it applies

Look up the owner of the PR's repository in `~/.config/jira-link/config.json`
(format in [references/config-format.md](references/config-format.md)):

- **Mapped**: go ahead without asking.
- **Not mapped, and the user did not ask for a link**: stop without saying anything.
- **Not mapped, but the user asked**: ask for the project key and the Jira address, save them, and go on.

## Which issue

Use the first that applies:

1. The key the user named.
2. The key already in the PR title.
3. The key in the branch name.
4. Ask. List the user's open issues in the project saved with `git config --local --get jira.project`, or
   in the organization's `jira_project_prefix`, and let them pick one, type another or skip:

   ```bash
   jira issue list -p PROJ -q "assignee = currentUser() AND statusCategory != Done" --plain --no-truncate
   ```

A key from the title or the branch counts whatever its project is: a repository may serve several.

## 1. Title

Move the key to the start and remove it, with its brackets, from where it was:
`fix(api): retry upload [PROJ-111]` becomes `PROJ-111: fix(api): retry upload`.

Leave the title alone when the key is the commit scope (`fix(PROJ-111): retry upload`) or when the repo's own
PR rules ask for another format.

## 2. Body

Only when the user is the PR's author. On someone else's PR, leave the body alone and say so.

```bash
S=~/.claude/skills/jira-link/scripts; T=$(mktemp -d)
URL=$(python3 $S/jira_remote_link.py url --org OWNER)
gh pr view N --repo OWNER/REPO --json body -q .body > $T/body.md
python3 $S/link_jira_in_body.py --key KEY --jira-url "$URL" --body-file $T/body.md > $T/new.md &&
  gh pr edit N --repo OWNER/REPO --body-file $T/new.md     # skip it when the script says "unchanged"
```

The script links the first mention of the key, or adds a `Jira:` line at the top if there is none. It leaves
code, URLs and existing links alone. Change nothing else in the body.

## 3. Issue

```bash
python3 $S/jira_remote_link.py add --org OWNER --key KEY --pr-url PR_URL --title "PR #N: <PR title>"
```

Running it again updates the same link instead of creating another. It needs `JIRA_API_TOKEN`; without it,
do steps 1 and 2 and report that this one is missing.

## Issue status

Move the issue along with the PR, without asking, when the organization has `statuses` in the config. Without
it, move nothing. A status that is not configured is skipped.

| What happened | Move to |
| --- | --- |
| PR opened, or moved out of draft | `in_progress` |
| PR approved | `review` |
| PR merged into the default branch (`done_on: "merge"`), or live in production (`done_on: "deploy"`, the default) | `done` |

```bash
jira issue view KEY --raw | python3 -c 'import json,sys; print(json.load(sys.stdin)["fields"]["status"]["name"])'
jira issue move KEY "<status>"
```

- **`done` is for the whole task, not for one PR.** Before moving, read the issue and compare it with what was
  delivered: requirements still missing, open subtasks, or other open PRs with the same key mean it stays
  where it is. Say what is missing. If you cannot tell, ask.
- With `done_on: "deploy"`, a merge is not enough: the repo's docs must say that merging there deploys to
  production, or the user must say it is live.
- Merging a stacked PR into its parent's branch does not count as merged.
- Check the current status first. Never move an issue backwards, and never reopen a finished one.
- If Jira refuses the move, report it and go on. The user's explicit request always wins over this table.

## Report

One line with the issue link, what changed and the status the issue moved to, if any. Say which step was skipped and why.
