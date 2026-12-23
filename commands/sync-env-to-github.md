---
description: Copy environment variables from a local env file to GitHub environment secrets, without exposing the values
argument-hint: "<VAR_NAME ...> [from <env file>] [to <environment ...>]"
allowed-tools: Bash(gh repo view:*), Bash(gh api:*), Bash(gh secret list:*), Bash(gh secret set:*), Bash(git ls-files:*), Bash(git check-ignore:*), Read, Edit, AskUserQuestion
---

# Sync Environment Variables to GitHub

Set GitHub **environment secrets** from the values in local env files: `$ARGUMENTS`

**Never show or type a secret value.** Do not open the env files with a reading tool, print a value, or put
one in a command, a message or a commit. Values go from the file straight to `gh`.

## 1. Find out where things are

```bash
gh repo view --json nameWithOwner -q .nameWithOwner
gh api 'repos/{owner}/{repo}/environments' --jq '.environments[].name'      # names are case-sensitive
git ls-files -co -- '.env*' '**/.env*' ':!:**/node_modules/**'
```

- **Source file** of each environment: the one the user named, else the env file that matches it
  (`.env.production.local` for Production), else the only env file that defines the variable. Never use a
  template such as `.env.example` as a source.
- **Environments**: the ones the user named. If they named none, ask which.
- If the same file would feed production and another environment, ask first: development values often
  should not reach production.

List the names that have a value, without the values:

```bash
sed -nE 's/^(export +)?([A-Za-z_][A-Za-z0-9_]*)=.+$/\2/p' <env file>
```

A variable missing from that list has no value. Ask the user to put it in the env file, not in the chat. If
they already pasted a value in the chat, warn that it is now in the conversation history.

## 2. Set the secrets

```bash
grep -E '^(export +)?(VAR_ONE|VAR_TWO)=' <env file> | gh secret set -f - --env <environment>
```

`grep` keeps only the first line of a value that spans several. For one of those (a private key, for
example), ask the user to save it to its own file and run `gh secret set VAR_ONE --env <environment> < <file>`.

This overwrites secrets that already exist, and GitHub cannot show the old values. When a variable already
exists in a production environment and the user did not ask to update it, ask before overwriting.

## 3. Verify

```bash
gh secret list --env <environment> --json name,updatedAt
```

Each variable must be there with a time from this run.

## 4. Update the templates

If a variable is new, add its **name only**, or an obvious placeholder, to the env templates the repo already
tracks (`.env.example` and the like). Do not create templates or touch local env files.

## 5. Report

The variables set, in which environments and from which file, the templates changed, and that running
services need a new deploy to pick them up.
