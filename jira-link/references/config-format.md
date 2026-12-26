# Jira Link Configuration

Private file at `~/.config/jira-link/config.json`, outside any repository. It maps each GitHub organization to
its Jira project.

```json
{
  "orgs": {
    "acme-inc": {
      "jira_project_prefix": "PROJ",
      "jira_site": "https://acme.atlassian.net",
      "statuses": {
        "in_progress": "In Progress",
        "review": "In Review",
        "done": "Done",
        "done_on": "deploy"
      }
    }
  }
}
```

| Field | Required | What it is |
| --- | --- | --- |
| `jira_project_prefix` | Yes | Default project key for the organization |
| `jira_site` | No | Jira address, without a trailing slash. Without it, `$JIRA_URL` or the `jira` CLI config is used |
| `jira_board` | No | Board name, for context |
| `statuses` | No | Turns on moving the issue along with the PR. Without it, the skill never moves an issue |
| `statuses.in_progress`, `.review`, `.done` | No | Status names exactly as they appear in your Jira. Leave one out to skip that move |
| `statuses.done_on` | No | `"deploy"` (default) moves to `done` when the change is in production; `"merge"`, when the PR is merged into the default branch. Either way, only when the whole task is complete |
