# Changelog

What changed in this collection of Claude Code skills, commands, hooks and statusline, written
for whoever installs them: what a skill now does differently, not how it was implemented.

Entries are grouped by the day the work landed, newest first. The collection carries **no version
number and no tags** — you install whatever `main` has, with `./install.sh`
(see [Install](README.md#install-by-prompt)).

History starts here: earlier work is in the git log, not in this file.

## 2026-12-26

### Added

- **`/done` — check that nothing was left behind before closing a session.** It goes back over the
  conversation and the real state of the repositories (uncommitted files, unpushed commits, PR, checks)
  and lists what the agent can finish now, what depends on you and what can wait, or says in capitals
  that everything is finished. What can wait goes to GitHub issues, Jira or wherever you say that
  project keeps its tasks, saved per repository in an uncommitted `.personal/done.json`. It also runs in
  Codex and Antigravity: see the [README](README.md#where-done-registers-tasks). It also follows the work through commit, push and PR: it warns when
  a PR was never opened, reads its unresolved comments and says which are worth fixing, and offers to merge
  when the repository is yours. A PR that only waits for review does not keep the session open.

### Changed

- **`/pr` is much shorter and puts the target repo's rules first.** Every PR now lists, in a table, each
  environment variable and each feature flag it adds, removes or modifies, plus deploy order, risk and what
  was not tested. It no longer offers a changelog update or opens the browser.
- **`/pr` requests default reviewers per repository, not per organization.** `pr/config.json` has a new
  format and the old one is ignored: see
  [pr/references/config-format.md](pr/references/config-format.md).
- **`jira` finds the project by itself**, from the branch, recent PR titles or your `jira-link` config, and
  asks only when that fails. Your choice is saved per repository in the clone's `.git/config`, never in a
  committed file. `jira/config.json` is no longer used: you can delete it.
- **`jira-link` moves issues only if you list your status names** in `statuses`, in its
  [config](jira-link/references/config-format.md). It moves an issue to done only when the whole task is
  complete, and stays silent in organizations that are not mapped. It also finds the key in the branch name.
- **`autonomous-mode` shows its open questions in the final report**, instead of waiting for you to ask for a
  review. It also verifies the work before calling it done, and follows the project's rules on what may be
  committed or pushed without asking.
- **`/commit` accepts `perf`, `build`, `ci` and `revert`**, and follows the repo's own list of types when it
  has one.

### Fixed

- **`jira-link` no longer fails when the PR title has quotes**, and running it again updates the link on the
  issue instead of adding another one.

### Removed

- **`/pr-review` left the collection.** Claude Code already ships `/code-review`, which can post its findings
  on a PR with `--comment`, and [agentic-reviewer](https://github.com/BrOrlandi/agentic-reviewer) reviews a
  PR and follows it until approval. Delete the old link from `~/.claude/skills/`, `~/.agents/skills/` or
  `~/.codex/skills/`.
- **`/security-review` left the collection.** It hid the Claude Code command of the same name, which reviews
  everything your branch changes. Delete the old link to get the built-in one back. For an audit of the whole
  project, just ask Claude for it.
- **RTK is no longer suggested by the install guide or the hooks documentation.** If you use its hook,
  nothing changes: it was never installed from here.

## 2026-12-23

### Removed

- **The statusline no longer shows the caveman badge.** The reset-times row now ends at the weekly
  reset, and the `caveman` key in `statusline/config.json` does nothing: you can delete it.
- **`/refactor-code`, `/refactor-components` and `/todo-resolver` left the collection.** Claude does
  this work well from a plain request. If you installed them, delete their links from
  `~/.claude/skills/`, `~/.agents/skills/` or `~/.codex/skills/`.

### Changed

- **`/commit` now leaves out every AI attribution line**, including the `Co-Authored-By` trailer
  Claude Code adds by default.
- **`jira` keeps the last used project in `jira/config.json`**, like the other skills, instead of
  `jira/.config.json`. Rename yours to keep the setting.
- **`release` no longer offers a changelog update after every PR.** It still offers one after a
  user-facing feature in a repo that has a release convention.
- **`/pr-comments` runs from start to finish without asking for confirmation.** Invoking it authorizes
  the commits, pushes, replies and resolved threads; it only asks about business rules the code does
  not settle, and only after publishing the rest. `full-auto` still repeats after each new review, now
  for at most 5 rounds.
- **`pr-screenshots` now runs on its own right after a PR with a visible frontend change**, and no longer
  asks you to approve the list, the captions and each image: it checks the images itself before
  publishing.

### Fixed

- **`jira` works without PyYAML.** The activity report and the mention script failed on a Python that
  did not have it installed. The report also no longer breaks when a period has many issues.
- **`jira` no longer suggests `jira issue move --no-input`**, a flag that command does not have, and
  its quick example for creating an issue now goes through approval and the duplicate check.
- **`release` no longer misses commits made on the day of the last entry**, and a git error is reported
  instead of being shown as "nothing to release".
- **`/pr-comments` no longer reports "all clear" when GitHub could not be read** or when the review bot
  skipped the commit. It also reads PRs with more than 100 threads, and declined comments no longer
  restart the `full-auto` loop.
- **`pr-screenshots` no longer stashes or reverts your working tree.** Temporary code changes happen in a
  throwaway worktree. Labels with backslashes no longer break the PR update.
- **`/sync-env-to-github` keeps secret values out of the shell history and the conversation.** They go
  straight from the env file to `gh`. It also finds the repo's environments and env files instead of
  assuming one project's layout.

## 2026-12-16

### Removed

- **`slack` left the collection.** It became a personal skill tuned to its owner's own tone and
  workflow, so it no longer ships here. If you installed it, `./uninstall.sh` (or deleting the
  `~/.claude/skills/slack` link) cleans it up.

### Added

- **`/ask` — make Claude ask before acting.** Invoke it (optionally with a task) and Claude asks you
  its open questions through the AskUserQuestion picker, with options to choose from, then carries on
  with your answers. Explicit only: it never triggers on its own.

## 2026-12-09

### Changed

- **`slack` now watches for the answer after sending.** When a message asks something or expects a
  reaction, the skill starts `watch-reply.sh` in the background, checking after 1, 2, 3, 5, 8 and 13
  minutes (about half an hour). As soon as someone answers, the session brings the reply back without
  being asked and suggests the next step, such as running what was just approved; it still waits for
  your go-ahead before acting. Set `WATCH_SCHEDULE` to change the intervals.

## 2026-11-18

### Removed

- **`/pr-review-loop` moved to its own repository, [agentic-reviewer](https://github.com/BrOrlandi/agentic-reviewer).**
  It is now a Claude Code plugin: the same review loop, plus a real-time Slack listener that opens one review
  session per PR, a triage that skips notifications, a deploy checklist mode, and rules learned from each
  repository's feedback. Install it with `/plugin marketplace add BrOrlandi/agentic-reviewer`, then remove the
  old symlink with `./uninstall.sh` and `./install.sh` again (or delete `~/.claude/skills/pr-review-loop`).

### Added

- **README: skills with their own repository** — a table linking the bigger skills that live in a dedicated repo.

## 2026-11-17

### Added

- **`/pr-review-loop` — review a PR and follow it until it can be approved.** It reviews someone else's PR
  against the repository's own rules (`CLAUDE.md`, `AGENTS.md` and the docs they point to) and the
  project's memory, and posts one review with inline comments. Then it waits in the background. When the
  author pushes, replies or reacts, it runs another round: it checks each finding in the new code, answers
  the replies (accepting a valid reason, pushing back once on one that does not hold), reviews the new
  code, and resolves the threads it opened. It approves the PR once every finding is fixed or validly
  answered and CI is green. After approving it keeps watching: new commits get a delta review (each fix still in place, no
  large change to what was approved, nothing new broken) before it approves again. It never requests
  changes, pushes or merges. While CI is still running on a reviewed PR, it leaves one comment saying the
  approval waits on CI, and edits that same comment with the result (approved with a link, CI failed, or
  new commits being reviewed).
- **`/pr-review-loop slack` starts a loop for every PR sent to you on Slack.** Every 5 minutes it searches
  Slack with your own `slackcli` login for GitHub PR links in your DMs, and in group DMs and channels where
  you are mentioned, and runs the review loop on each new one. It skips your own PRs, closed ones and PRs
  you already approved. It never picks up the same message twice. After 5 rounds (`max-rounds=N`)
  or 24 hours without activity it hands the PR back to you. The wait only runs while the Claude Code
  session is open.

## 2026-11-10

### Changed

- **`/pr` follows the repository's PR template exactly.** Before drafting, the skill finds the
  template and any PR command or convention doc the repo ships (`.github/pull_request_template.md`,
  `.github/PULL_REQUEST_TEMPLATE/`, `docs/`, files like `.ai/commands/**/pr-create*.md` or
  `.ai/context/pr-conventions.mdc`) and reads them from the PR's base branch, which may be
  `staging` or `develop` rather than the default branch. The body keeps every heading in order,
  replaces every `REPLACE_ME` placeholder, keeps every checklist with pre-checked boxes still
  checked, and drops a section only when the template says to. The skill's own sections
  (Environment Variables, ticket link, stack note) go after the template's. A self-check compares
  the body with the template before the PR is created or edited. The skill's default
  Context/How to Test format is now used only in repos without a template.
- **`/pr` environment variable audit covers more cases.** Untracked files, `env.X` config objects
  and CI `secrets.X`/`vars.X` references are scanned too, any change to how a variable is set
  counts (including a value changed only in an env template or deploy file), and updating a PR
  rebuilds the Environment Variables section from the whole branch.

## 2026-11-03

### Changed

- **`/pr` now reports environment variable changes.** Before opening or updating a PR, the skill
  checks the branch for variables that were added, removed, or are consumed differently (renamed,
  new default, now required, new format, build time vs runtime). New ones are documented where
  the project already documents its variables (`.env.example`, README, config schema), or in a
  new `.env.example` when there is no such place, and that doc change ships in the same PR. The
  PR body gets an **Environment Variables** section listing each change and the deploy action it
  needs, such as setting a variable before the merge or deleting one after.

## 2026-10-23

### Added

- **`/gh-follow` watches your pull requests.** Name one or more PRs (URL, `owner/repo#N` or a
  number), or pass `--mine` for every open PR you authored, and Claude reports each new comment,
  review, approval, change request, CI result and merge conflict as it happens, plus a `READY`
  alert when a PR is approved, green and mergeable. With `--auto-merge` it merges the PR as soon
  as someone approves (`--merge-method` picks squash, merge or rebase). `--once` just tells you
  what changed since the last check. With the `cli/gh-webhook` extension installed, repos you
  are admin of get live events through `gh webhook forward` and are only polled every 5
  minutes as a safety net. Every other repo is polled every 60 s. State is saved per PR, so a
  restarted watch reports what happened while it was off. The agent is only woken up when
  there is news.

## 2026-10-15

### Added

- **The 5-hour arrow gets the catch-up hint too.** When the `current:` arrow turns red it is now
  followed by `ideal 30% · pause 30m`, the same pair the weekly arrow already showed: where the
  5-hour bar would be by now at an even pace, and how long a full stop takes to get back on it
  (each point over `ideal` is 3 minutes). Under or on pace nothing changes. Follows the `pace`
  config key.

## 2026-10-09

### Changed

- **The pace arrows stay yellow in a tighter band.** `→` now means the projection lands within
  2.5% of the allowance (97.5–102.5%) instead of 5% (95–105%), so the arrows turn green or red
  sooner. With 40% of the week gone, yellow now covers 39–41% used instead of 38–42%. Applies to
  both the `current:` and the weekly arrow, and the weekly `ideal` / `pause` hint appears as soon
  as the arrow turns red.

## 2026-10-07

### Added

- **The weekly pace arrow now tells you how to get back on track.** When `pace: ↑` turns red, it
  is followed by `ideal 30% · pause 1d2h`: `ideal` is where the weekly bar would be by now if
  usage were spread evenly across the week, and `pause` is how long a full stop takes for the
  clock to catch up with what you already spent (each point over `ideal` is about 1h41m). Under
  or on pace nothing changes. Follows the existing `pace` config key.

## 2026-09-24

### Changed

- **`commit` stops asking permission to learn your branching convention.** The check that spots a
  repo where work lands straight on the default branch used to run after the commit and then ask
  whether it could write the convention down. It now runs *before* the confirmation guard: in a repo
  whose recent history is overwhelmingly your own direct commits, the rule is recorded and the
  commit proceeds with no prompt at all, where before you answered two. Nothing else changed about
  when it fires — the repo still needs at least 10 commits sampled, 70% of them direct and 5 of
  those yours, and a repo that merges PRs still keeps the confirmation guard. The write is reported
  in the completion summary and left uncommitted, so a tracked file never changes behind your back.
- **The PR check no longer misreads an unpushed commit.** Commits that have not reached GitHub
  answer `422 No commit found`, which is now treated as "not from a PR" rather than left undefined.

## 2026-09-21

### Added

- **The rate-limit bars now show the time that passed unspent.** Next to the dots you already
  burned (`●`), the `current:` and `weekly:` bars fill the gap up to how far the window has
  elapsed with a dim `◍`. So `●●●●●◍◍◍◍◍○○○○○○○○○○ 25%` reads as "a quarter of the
  allowance gone, half the week elapsed" — the slack you built up is visible at a glance instead
  of only implied by the pace arrow. When usage runs ahead of the clock there is no gap and the
  bar looks as it always did. Follows the existing `pace` config key, so turning the arrows off
  turns the shading off too.

### Fixed

- **The statusline's effort level follows the session again.** It read the saved default out of
  `~/.claude/settings.json`, so it kept printing the same level no matter what you switched the
  session to. It now reads the live value Claude Code sends, and only falls back to `settings.json`
  on CLI versions that don't send it.

### Changed

- **The reset times line up with the bars above them.** Line 3 pads each reset out to the column
  of the usage segment it belongs to, so the weekly reset sits directly under `weekly:` instead
  of wherever the 5-hour reset happened to end.
- **Every bar in the statusline is twice as detailed.** The context bar, `current:` and `weekly:`
  all went from ten segments to twenty, so each one is 5% instead of 10% and small movements
  actually show up. Both lines are about 10 to 20 characters wider as a result.
- **The `commit` skill learns whether your repo uses feature branches.** It used to ask for
  confirmation before every commit on `main` or `master`, forever. Now, in a repo where work lands
  straight on the default branch, it reads the last 30 commits there, and if most of them are
  direct commits and several are yours, it offers once to write that convention into the repo's
  `CLAUDE.md` (or `AGENTS.md`) — after which it commits to the default branch without asking again.
  Nothing is written without your explicit yes, and it tells you the file is tracked, so the rule
  reaches whoever else works in the repo. Repos that merge PRs are detected as such and keep the
  confirmation guard; a "no" keeps the guard too. The skill leaves that documentation edit
  uncommitted and offers to commit it on its own, never folded into the commit you asked for.
- **`commit` no longer suggests splitting tests away from the code they cover.** Its multi-commit
  guidance used to list "feature implementation separate from tests" as a good split, which
  contradicted the rule against commits that leave the repo in a broken state. Tests now ship in the
  same commit as the code they cover; splits stay reserved for a refactor apart from the behavior
  change that follows it, unrelated packages in a monorepo, and generated or lockfile updates.

## 2026-09-04

### Changed

- **Statusline: a pace arrow for the current session too.** The 5-hour `current:` bar now ends with
  a bare arrow — green `↓`, yellow `→`, red `↑` — projecting where the session lands at the burn
  rate so far, the same reading the weekly `pace:` arrow gives for the week. No label, just the
  arrow. It shows up 15 minutes into a window, once there is enough elapsed time for the projection
  to mean anything, and the `pace` key in `statusline/config.json` turns both arrows off together.

## 2026-09-02

### Added

- **A sound for the end of a turn.** `hooks/sounds/stop-marimba-muted.wav` on the `Stop` hook — a
  260 ms damped marimba tap that plays when Claude finishes responding, so you can look away during
  a long task and hear when it lands. It is deliberately quieter and much shorter than the
  notification bell, because `Stop` fires on every turn, including a one-line answer. Wiring is in
  [`hooks/README.md`](hooks/README.md#sounds); if you already run the caffeinate hooks, the sound
  joins the `Stop` array they are in rather than replacing it.

### Changed

- **The install prompt now asks about each sound separately.** It plays the bell, the turn-end tap
  and the compaction beep one at a time and takes a yes or no on each, instead of treating the
  sounds as one block you either take or skip. Only the ones you pick get linked and wired, and it
  tells you which single entry to delete to turn one off later.

## 2026-09-01

### Added

- **Hooks are part of the collection now.** A new `hooks/` folder ships the scripts, the sounds they
  play and the exact `settings.json` blocks that turn them on: a notification bell when Claude needs
  you, the Imperial March right before a context compaction, last-prompt capture that feeds the
  statusline, and — on macOS only — a caffeinate guard that keeps the Mac awake while Claude is
  working and releases it the moment the turn ends. `./install.sh` links the scripts into
  `~/.claude/hooks/`; wiring them up stays your call. RTK's command-rewrite hook is documented there
  too, without vendoring a copy that would go stale.
- **Install by prompt.** The README now carries a copy-paste prompt: hand it to Claude Code (or
  Codex) and it runs an interactive install from `INSTALL_CLAUDE.md` — listing every skill with what
  it does before asking which ones you want, playing the notification sound so you can hear it
  before deciding, previewing the statusline with your own data, and skipping the macOS-only pieces
  when you are not on a Mac. It never touches `~/.claude/settings.json` without showing you the
  block first, and anything already installed gets diffed against GitHub so you can choose what to
  update. A second prompt handles just the update pass.
- **The statusline is configurable.** `statusline/config.json` (gitignored, template in
  `config.example.json`) turns individual rows off — project, branch, model, effort, context bar,
  rate-limit bars, pace arrow, reset times, caveman badge, last prompt. Leave it out and you get
  everything, as before.

### Changed

- The sounds moved from `sounds/` to `hooks/sounds/`, so it is obvious what plays them. They still
  land in `~/.claude/sounds/` with the same names — re-run `./install.sh` after pulling and the old
  symlinks are replaced.
- **`pr-comments` skill** — replies to reviewers are no longer walls of text. An inline thread
  reply is now capped at 1 to 3 sentences that state the outcome only ("fixed, here", "declined,
  this rule says so"), with no headings, lists or rehashing of what the reviewer just wrote. The
  reasoning that used to bloat those replies moves to a single PR-level comment per round, itself
  kept to one line per item. When a reviewer comes back on a thread you already answered, the skill
  now spots that follow-up and lifts the cap so the doubt can be settled properly.

## 2026-08-21

### Changed

- **`release` skill** — a repository that keeps no version number at all is now a complete
  convention rather than a gap: `bump.policy: "none"` says so, and the change collector reports
  "no version to bump" instead of proposing one it cannot apply. It also warns when the commits it
  found are dated the same day as the changelog entry it anchored on, since those are usually
  already described there.

## 2026-08-20

### Added

- **`release` skill** — works out how a repository releases and writes that down, then runs it.
  The first run in a repo reads the stack (web app, mobile app, desktop binary, library, or a
  monorepo with several apps), settles the convention with you, and records it in
  `.claude/release.json` plus a section in that repo's `CLAUDE.md` — so a later session that never
  triggers the skill still bumps the right file and tags correctly. From then on it writes the
  changelog entries from the commits since the last release, bumps the version, tags, and handles
  the publish channels the repo actually has. Everything past the version number is optional: a
  repo that only wants a version, or only a local changelog, stops there and is never asked again.

### Changed

- **`pr`** — a branch cut from another branch that is still under review now opens against that
  parent instead of the trunk, so the diff no longer repeats the parent's commits. `stack` and
  `no-stack` force either path.
- **`pr`** — after opening a PR it offers to update the changelog, but only in repositories that
  have a release convention recorded. Repos without one are left alone.
