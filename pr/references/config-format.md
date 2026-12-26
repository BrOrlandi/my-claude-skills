# PR Skill Config Format

Optional, private configuration for the `pr` skill: who to request as reviewers, per repository. It lives at
`pr/config.json` (reachable at `~/.claude/skills/pr/config.json` through the install symlink) and is
**gitignored**, so your repositories and teams never reach the public repo.

```bash
cp ~/.claude/skills/pr/config.example.json ~/.claude/skills/pr/config.json
```

## Format

```json
{
  "reviewers": {
    "acme-inc/api": ["acme-inc/developers"],
    "acme-inc/website": ["acme-inc/frontend", "octocat"]
  }
}
```

- Each key is a repository as `owner/repo`, exactly as `gh repo view --json nameWithOwner -q .nameWithOwner`
  prints it (case-sensitive).
- Each value lists GitHub usernames and teams. Teams use the `org/team-slug` form.

## Rules

- A repository that is not listed gets no reviewers from the skill. There is no organization-wide default.
- Reviewers are requested only when the PR is created, not on later updates.
- If a repository has a `CODEOWNERS` file, GitHub already requests those reviewers: leave it out of this file.

## Coming from the old format

Until 2026-12-26 the file was keyed by organization (`orgs.<org>.team_reviewers`). That format is now ignored:
list each repository under `reviewers`.
