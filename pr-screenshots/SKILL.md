---
name: pr-screenshots
description: Capture screenshots or a GIF of the UI a pull request changes, highlight the changed component, and add them to the PR description. Use right after opening or updating a PR with a visible frontend change, or when the user asks to "add screenshots to my PR", "document this feature visually" or "record a GIF of this flow". Skip PRs with no visual change.
argument-hint: "[screenshot|gif] [local] [mobile] [url]"
---

# PR Screenshots

Show a reviewer what changed on screen. Images go, uncompressed, to an orphan branch called `pr-assets`
in the same repo, and a `## Screenshots` section goes into the PR description.

**Invoking this skill authorizes the whole run**: choosing the captures, uploading them and updating the
PR description. Do not stop to approve the list, the captions or each image. Ask only when you cannot
reach the screen (a login, missing data) or cannot tell what changed.

Because nobody reviews the images before they are published, you do: see **Check every image**.

## Arguments

- `gif`: record a flow. Default: still screenshots.
- `local`: do not upload. Save to `~/Downloads/` and leave placeholders in the PR for the user to paste into.
- `mobile`: also capture at 390×844. `only mobile` skips desktop. Default: desktop only.
- A URL: where the feature is running.

## 1. Choose the captures

```bash
gh pr view --json number,title,url,headRefOid,isCrossRepository
gh pr diff <number>
```

No PR for this branch: say so and stop. No visible change in the diff: say so and stop.

From the request, the conversation and the diff, list the few screens that show the change, usually 1 to 4.
Include a before/after pair when the change is only clear by comparison. For each one, set:

- **label**: what the reader sees, such as `Login with inline errors`;
- **selector** of the changed element, for the spotlight;
- **caption**: one sentence for a non-technical reader, in the PR's language, with `<b>` on key terms.
  Skip the caption and the spotlight when the whole screen is the change.

## 2. Get the feature on screen

Use the browser the user's instructions prescribe. Without any, use the browser tool available in the
session. Work in your own tab, and close it at the end, also on errors.

Look for a place already running this PR's code, in this order: the URL given, the PR's preview deployment,
a dev server that is already up, a dev server you start (where the user's instructions allow it).

A browser on another machine does not see your `localhost`. Bind the dev server to all interfaces and open
it by this machine's LAN or VPN address.

### States and data that do not show up on their own

Try the options in order, and stop at the first that works:

1. Reach the state through the UI, as a user would.
2. Change it only in the page: stub `fetch`, set the state, or edit the DOM from the browser.
3. Change the source, **only in a throwaway worktree**, never in the user's checkout:

   ```bash
   WT="$(mktemp -d)/pr-shots"
   git worktree add --detach "$WT" <headRefOid>
   # edit and run the dev server from "$WT", on a free port
   git worktree remove --force "$WT"     # at the end, also on errors
   ```

Never stash, check out or clean files in the user's checkout. Simulated data must look real and must not
suggest behavior the PR does not have. Say in the report which captures used it.

## 3. Capture

Desktop is 1920×1080. For mobile, use the browser's device emulation at 390×844 and add ` – Mobile` to the
label. Wait for the page to settle: data loaded, no spinner, no animation halfway.

For the spotlight, evaluate the contents of `~/.claude/skills/pr-screenshots/scripts/spotlight.js` in the
page and call:

```javascript
spotlight({ selector: '.login-form', annotationText: 'New <b>inline errors</b>', position: 'auto' })
```

It returns `error` when nothing matches, and `warning` when several elements do: use a narrower selector.
Before the next capture, remove it:
`document.querySelectorAll('[data-spotlight]').forEach(el => el.remove())`.

Save each image in a temporary folder, or in `~/Downloads/pr-<number>-<label-slug>.png` in `local` mode.

**GIF**: use the browser tool's recorder if it has one. Otherwise save one numbered screenshot per step
and join them:

```bash
ffmpeg -framerate 1 -i step-%02d.png -vf "scale=1280:-1,split[a][b];[a]palettegen[p];[b][p]paletteuse" flow.gif
```

### Check every image

Open each file and look at it before going on. Retake it if the change is not visible, the caption covers
it, the page was still loading, or an error or dev overlay shows.

Never publish an image with credentials, tokens, or real customer or personal data. Use test data or hide
the fields in the page. In a public repo, internal names and URLs count too.

## 4. Publish

```bash
A=~/.claude/skills/pr-screenshots/scripts/pr_assets.py
python3 "$A" <file>                     # uploads one image, prints {"url": ...}; creates the branch if needed
python3 "$A" --update-pr <number> --entry "<label>" "<url>" --entry "<label 2>" "<url 2>"
```

`--update-pr` replaces the whole `## Screenshots` section, or adds it at the end. To keep images that are
already there, pass them again as entries.

In `local` mode, upload nothing and run
`python3 "$A" --update-pr <number> --pending --label "<label>" --label "<label 2>"`.
Then list which file goes in which placeholder.

`pr-assets` shares no history with the main branch. Never merge it.

## 5. Report

The PR link, the labels captured, which ones used simulated data, and anything you could not capture and why.
