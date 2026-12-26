#!/bin/bash
# Print what is still open in each directory: git, pull request and task tracker.
# Read-only. Anything that could not be checked is printed as "unknown", never omitted.
#
# Usage: session-state.sh [dir ...]   (default: current directory)

MAX_LINES=30
JIRA_LINK_CONFIG="$HOME/.config/jira-link/config.json"
export GH_PROMPT_DISABLED=1 GIT_OPTIONAL_LOCKS=0

# Print a titled list, or "none" when it is empty.
print_list() {
  local title="$1" body="$2" total
  if [ -z "$body" ]; then
    echo "$title: none"
    return
  fi
  total=$(printf '%s\n' "$body" | wc -l | tr -d ' ')
  echo "$title: $total"
  printf '%s\n' "$body" | head -n "$MAX_LINES" | sed 's/^/  /'
  [ "$total" -gt "$MAX_LINES" ] && echo "  ... and $((total - MAX_LINES)) more"
}

# Run a git command and print its output as a list, or "unknown" when it fails.
# stderr stays out of the list: sandboxes make git print warnings even when it succeeds.
git_list() {
  local title="$1" out
  shift
  if out=$(git "$@" 2>/dev/null); then
    print_list "$title" "$out"
  else
    echo "$title: unknown (git $1 failed: $(git "$@" 2>&1 >/dev/null | grep -m 1 -E "^(fatal|error)"))"
  fi
}

print_tracker() {
  local config="$1" slug="$2" owner project login visibility
  echo "config: $config"

  if [ -f "$config" ]; then
    echo "tracker: from config"
    sed 's/^/  /' "$config"
    if command -v python3 >/dev/null && ! python3 -m json.tool "$config" >/dev/null 2>&1; then
      echo "  (invalid JSON: fix it before relying on it)"
    fi
    [ -z "$slug" ] && return
  fi

  if [ -z "$slug" ]; then
    echo "tracker: unset (no GitHub remote)"
    return
  fi

  visibility=$(gh repo view "$slug" --json visibility,hasIssuesEnabled \
    -q '"\(.visibility), issues \(if .hasIssuesEnabled then "enabled" else "disabled" end)"' 2>/dev/null)
  echo "github: $slug (${visibility:-visibility unknown})"
  [ -f "$config" ] && return

  # Project the jira skill saved for this repository.
  project=$(git config --local --get jira.project)
  if [ -n "$project" ]; then
    echo "tracker: jira, project $project (saved by the jira skill)"
    return
  fi

  owner=$(printf '%s' "${slug%%/*}" | tr '[:upper:]' '[:lower:]')
  if [ -f "$JIRA_LINK_CONFIG" ]; then
    if ! project=$(python3 -c '
import json, sys
orgs = json.load(open(sys.argv[1])).get("orgs", {})
match = {name.lower(): org for name, org in orgs.items()}.get(sys.argv[2], {})
print(match.get("jira_project_prefix", ""))
' "$JIRA_LINK_CONFIG" "$owner" 2>/dev/null); then
      echo "tracker: unknown (could not read $JIRA_LINK_CONFIG)"
      return
    fi
    if [ -n "$project" ]; then
      echo "tracker: jira, project $project (default for the $owner organization)"
      return
    fi
  fi

  if ! login=$(gh api user -q .login 2>/dev/null); then
    echo "tracker: unknown (gh is missing, offline or not authenticated)"
  elif [ "$(printf '%s' "$login" | tr '[:upper:]' '[:lower:]')" = "$owner" ]; then
    echo "tracker: github, $slug (the user's own repository)"
  else
    echo "tracker: unset (no rule for $owner)"
  fi
}

print_pr() {
  local branch="$1" slug="$2" out
  [ -z "$slug" ] && return
  if [ -z "$branch" ]; then
    echo "pull request: unknown (detached HEAD)"
    return
  fi
  if ! out=$(gh pr list --repo "$slug" --head "$branch" --state all --limit 3 \
    --json number,title,state,isDraft,url,reviewDecision,mergeable,headRefOid,statusCheckRollup \
    -q '.[] | "#\(.number) \(.state)\(if .isDraft then " (draft)" else "" end) \(.title)\n  \(.url)\n  review: \(if (.reviewDecision // "") == "" then "none" else .reviewDecision end) | mergeable: \(.mergeable) | head: \(.headRefOid[0:9])\n  checks: \([.statusCheckRollup[]? | if (.conclusion // "") != "" then .conclusion else (.state // .status) end] | group_by(.) | map("\(.[0]) \(length)") | join(", ") | if . == "" then "none" else . end)"' 2>&1); then
    echo "pull request: unknown ($(printf '%s' "$out" | head -n 1))"
  elif [ -z "$out" ]; then
    echo "pull request: none for $branch"
  else
    echo "pull request:"
    printf '%s\n' "$out" | sed 's/^/  /'
  fi
}

inspect() {
  local dir="$1" top common root branch remote slug=""
  echo "=== $dir"
  if ! cd "$dir" 2>/dev/null; then
    echo "unknown (directory not found)"
    return
  fi
  if ! top=$(git rev-parse --show-toplevel 2>/dev/null); then
    echo "git: not a working tree"
    print_tracker "$PWD/.personal/done.json" ""
    return
  fi
  cd "$top" || return

  # Linked worktrees share the main checkout's config.
  common=$(cd "$(git rev-parse --git-common-dir)" && pwd)
  root="$top"
  [ "$(basename "$common")" = ".git" ] && root=$(dirname "$common")

  branch=$(git branch --show-current)
  echo "branch: ${branch:-detached} @ $(git rev-parse --short=9 HEAD 2>/dev/null || echo 'no commits')"
  [ "$root" != "$top" ] && echo "worktree of: $root"

  git_list "uncommitted files" status --short
  if [ -z "$(git remote)" ]; then
    echo "commits on no remote: not applicable (the repository has no remote)"
  else
    git_list "commits on no remote" log --oneline HEAD --not --remotes
  fi
  git_list "stashes (shared by all worktrees)" stash list

  remote=$(git remote get-url origin 2>/dev/null)
  case "$remote" in
    *github.com[:/]*)
      slug=${remote#*github.com}
      slug=${slug#[:/]}
      slug=${slug%/}
      slug=${slug%.git}
      ;;
  esac
  print_pr "$branch" "$slug"
  print_tracker "$root/.personal/done.json" "$slug"
}

[ $# -eq 0 ] && set -- "$PWD"
for dir in "$@"; do
  (inspect "$dir" 2>/dev/null)   # failures are reported in the output itself
  echo ""
done
