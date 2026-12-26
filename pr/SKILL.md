---
name: pr
description: Create or update a GitHub pull request from the current branch, following the target repo's own PR rules and calling out new environment variables, feature flags and deploy steps. Stacks it when the branch builds on another open PR. Use when the user asks to create, open or update a PR, prepare PR content, stack PRs, or publish a branch for review.
argument-hint: "[draft|ready] [review] [stack|no-stack]"
---

# PR

Open a PR that follows the target repo's conventions and tells the reviewer what the diff does not: why the
change exists, how it was verified, and what someone must do to ship it.

Create the PR directly and show the result. Only with `review` (or "let me see it first") show the title and
body and wait. `draft` and `ready` set the state; otherwise follow the repo's rule, or open it ready.

## 1. Base and scope

- **Base**: what the user named → the parent PR's branch, if stacked → the branch the repo's docs require →
  the default branch (`gh repo view --json defaultBranchRef -q .defaultBranchRef.name`).
- **Uncommitted changes**: commit the ones that belong to this work with the `commit` skill. Leave the rest
  alone and mention them.
- **Existing PR** for the branch: update it. Keep what the user or a reviewer wrote by hand.
- Read the whole diff against the base before writing. Describe the diff, not the conversation.

**Stacking.** An open PR whose head is an ancestor of this branch is its parent (the closest one, if several):

```bash
git fetch origin --quiet
gh pr list --state open --limit 200 --json number,headRefName -q '.[] | [.number, .headRefName] | @tsv' |
while IFS=$'\t' read -r n head; do
  [ "$head" != "$(git branch --show-current)" ] && git merge-base --is-ancestor "origin/$head" HEAD 2>/dev/null &&
    echo "#$n $head $(git rev-list --count "origin/$head..HEAD") commits above"
done
```

With a parent, or with `stack`, read `references/stacked-prs.md` before creating. `no-stack` skips this.

## 2. The repo's rules come first

Read them from the **base branch**: the PR template, any PR guide or command written for agents, and what
`CLAUDE.md`, `AGENTS.md` and `CONTRIBUTING.md` say about PRs. When they are silent on title or language,
follow the recently merged PRs.

```bash
git ls-tree -r --name-only "origin/$BASE" | grep -iE 'pull_request_template|(pr|pull[-_]?request)[-_](convention|guideline|create)'
git show "origin/$BASE:<path>"
```

**With a template, the body is the template filled in**: same headings, same order, every placeholder
replaced, every checklist item kept. Tick a box only when it is true. Remove a section only if the template
allows it; otherwise say in one line why it does not apply. Compare the final body with the template before
publishing.

**Without one**: `## What`, `## Why`, `## Verification`.

Priority: the user's request → the repo's rules → this skill.

## 3. What every PR must make clear

Check the whole diff for these. Put each in the template's matching section, or in its own section after the
template's last one. Leave out what does not apply.

- **Environment variables**: list every one the diff **adds, removes or modifies** (renamed, new default or
  format, now required or optional, moved between build time and runtime). Look beyond the code: env
  templates, config schemas, Docker, CI, deploy manifests. Document new ones where the repo documents the
  others, in this same PR. Never write a real value.

  | Variable | Change | What it is for | Required | Where to set it |
  | --- | --- | --- | --- | --- |
  | `EXPORT_BUCKET` | Added | Where exports are stored | Yes | API and worker, before the deploy |
  | `LEGACY_EXPORT_URL` | Removed | Old export service | - | Delete after the deploy |

- **Feature flags**: list every one the diff **adds, removes or modifies** (default, audience, or what it
  controls). Say who turns it on and when, if known.

  | Flag | Change | What it controls | When off | State after the merge |
  | --- | --- | --- | --- | --- |
  | `new-export` | Added | The new export screen | The old screen stays | On in staging, off in production |

  Mark what the diff does not tell you as "to confirm" instead of guessing. If the template has its own
  format for these, use it.
- **Deploy order**: migrations, a variable that must exist before the merge, another repo that ships first,
  a removal that must wait. Say who does what, before or after the merge.
- **Risk**: breaking changes, data changes, and how to undo them.
- **Verification**: what was actually run and its result. Say what was not tested. Never list a check that
  did not run.

Write for someone who has not seen the task: the reason first, then behavior, not a list of files. Keep it
as short as the change allows.

## 4. Create

Write the body to a temporary file, push, then:

```bash
gh pr create --base "$BASE" --title "<title>" --body-file <file>     # add --draft for a draft
gh pr edit <number> --title "<title>" --body-file <file>             # when it already exists
```

## 5. After it is open

- **Reviewers**: request only the ones configured for this exact repo, and only when creating it. No entry
  means the skill adds nobody. If the call fails, report it and go on.

  ```bash
  R=$(python3 -c 'import json,sys,os
print(",".join(json.load(open(os.path.expanduser("~/.claude/skills/pr/config.json")))["reviewers"].get(sys.argv[1], [])))' \
    "$(gh repo view --json nameWithOwner -q .nameWithOwner)" 2>/dev/null)
  [ -n "$R" ] && gh pr edit <number> --add-reviewer "$R"
  ```

- **Jira**: run `jira-link` when the repo's organization is configured for it.
- **Screenshots**: run `pr-screenshots` when the change is visible in the UI.

Report the PR link, the base (and the parent, if stacked), what must happen before or after the merge, and
anything left undone.
