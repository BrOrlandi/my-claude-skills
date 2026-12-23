#!/usr/bin/env python3
"""Read the open review feedback of a GitHub PR, or wait for new feedback after a push.

    pr_threads.py fetch <owner/repo> <pr>
        JSON with every unresolved thread, review summary and conversation comment.

    pr_threads.py poll <owner/repo> <pr> --head <sha> --since <ISO time> [--timeout 900]
        Wait for feedback on the pushed commit. Prints one line and exits:
          NEW_COMMENTS:<n>   someone else wrote after --since (exit 0)
          ALL_CLEAR <why>    the review bots finished on --head and wrote nothing new (exit 0)
          REVIEW_FAILED <why> a review bot ended without a review (exit 0)
          QUIET              time ran out with nothing new and no bot result (exit 0)
          ERROR <why>        GitHub could not be read, so the state is unknown (exit 1)

Set REVIEW_BOTS (a regex over check names) to wait for bots other than the defaults.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime

REVIEW_BOTS = os.environ.get("REVIEW_BOTS", r"coderabbit|copilot|cursor bugbot|greptile|claude.*review")
MAX_ERRORS = 5

THREADS = """
query($owner: String!, $repo: String!, $pr: Int!, $endCursor: String) {
  repository(owner: $owner, name: $repo) { pullRequest(number: $pr) {
    reviewThreads(first: 50, after: $endCursor) {
      pageInfo { hasNextPage endCursor }
      nodes {
        id isResolved isOutdated path line originalLine
        comments(first: 100) { nodes { databaseId body createdAt url author { __typename login } } }
      } } } } }"""

REVIEWS = """
query($owner: String!, $repo: String!, $pr: Int!, $endCursor: String) {
  repository(owner: $owner, name: $repo) { pullRequest(number: $pr) {
    reviews(first: 100, after: $endCursor) {
      pageInfo { hasNextPage endCursor }
      nodes { state body submittedAt url author { __typename login } } } } } }"""

COMMENTS = """
query($owner: String!, $repo: String!, $pr: Int!, $endCursor: String) {
  repository(owner: $owner, name: $repo) { pullRequest(number: $pr) {
    comments(first: 100, after: $endCursor) {
      pageInfo { hasNextPage endCursor }
      nodes { body createdAt url isMinimized author { __typename login } } } } } }"""

CHECKS = """
query($owner: String!, $repo: String!, $head: GitObjectID!, $endCursor: String) {
  repository(owner: $owner, name: $repo) { object(oid: $head) { ... on Commit { statusCheckRollup {
    contexts(first: 100, after: $endCursor) {
      pageInfo { hasNextPage endCursor }
      nodes {
        __typename
        ... on StatusContext { context state description }
        ... on CheckRun { name status conclusion }
      } } } } } } }"""


class GitHubError(RuntimeError):
    pass


def gh(*args: str) -> str:
    try:
        out = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired as exc:
        raise GitHubError("gh timed out") from exc
    if out.returncode != 0:
        raise GitHubError(" ".join(out.stderr.split()) or f"gh exited with {out.returncode}")
    return out.stdout


def query(text: str, path: list[str], **variables) -> list[dict]:
    """Every node of a paginated connection. Raises instead of returning a partial list."""
    args = ["api", "graphql", "--paginate", "--slurp", "-f", f"query={text}"]
    for key, value in variables.items():
        args += ["-F" if isinstance(value, int) else "-f", f"{key}={value}"]
    nodes: list[dict] = []
    for page in json.loads(gh(*args)):
        if page.get("errors"):
            raise GitHubError(page["errors"][0].get("message", "GraphQL error"))
        node = page["data"]["repository"]
        for step in path:
            node = (node or {}).get(step)
        if node is None:
            if path[0] == "pullRequest":
                raise GitHubError("pull request not readable")
            return nodes  # a commit without any check
        nodes += node["nodes"]
    return nodes


def when(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def login(node: dict) -> str:
    return (node.get("author") or {}).get("login") or "ghost"


def is_bot(node: dict) -> bool:
    return (node.get("author") or {}).get("__typename") == "Bot"


def feedback(repo: str, pr: int) -> tuple[list[dict], list[dict], list[dict]]:
    owner, name = repo.split("/", 1)
    v = {"owner": owner, "repo": name, "pr": pr}
    threads = query(THREADS, ["pullRequest", "reviewThreads"], **v)
    reviews = query(REVIEWS, ["pullRequest", "reviews"], **v)
    comments = query(COMMENTS, ["pullRequest", "comments"], **v)
    return ([t for t in threads if not t["isResolved"] and t["comments"]["nodes"]],
            [r for r in reviews if (r["body"] or "").strip() and r["submittedAt"]],
            [c for c in comments if not c["isMinimized"]])


def count_new(repo: str, pr: int, me: str, since: datetime) -> int:
    """Threads and human messages somebody else wrote after `since`.

    A thread we answered and left open does not count until its reviewer writes again, so declined
    comments cannot restart the loop. Bot summaries are status messages, not requests.
    """
    threads, reviews, comments = feedback(repo, pr)
    new = 0
    for thread in threads:
        last = thread["comments"]["nodes"][-1]
        new += login(last) != me and when(last["createdAt"]) > since
    new += sum(login(r) != me and not is_bot(r) and when(r["submittedAt"]) > since for r in reviews)
    new += sum(login(c) != me and not is_bot(c) and when(c["createdAt"]) > since for c in comments)
    return new


def bot_state(repo: str, head: str) -> tuple[str, str]:
    """("none" | "pending" | "done" | "failed", description) of the review bots on one commit."""
    owner, name = repo.split("/", 1)
    seen = []
    for c in query(CHECKS, ["object", "statusCheckRollup", "contexts"], owner=owner, repo=name, head=head):
        label = c.get("context") or c.get("name") or ""
        if not re.search(REVIEW_BOTS, label, re.I):
            continue
        if c["__typename"] == "StatusContext":
            state = {"SUCCESS": "done", "PENDING": "pending", "EXPECTED": "pending"}.get(c["state"], "failed")
            detail = c.get("description") or c["state"]
        else:
            if c["status"] != "COMPLETED":
                state = "pending"
            else:
                state = "done" if c["conclusion"] in ("SUCCESS", "NEUTRAL") else "failed"
            detail = c.get("conclusion") or c["status"]
        # CodeRabbit reports "success" even when it did not review
        if state == "done" and re.search(r"rate.?limit|skipped|paused|limit (exceeded|reached)", detail, re.I):
            state = "failed"
        seen.append((state, f"{label}: {detail}"))
    if not seen:
        return "none", ""
    for wanted in ("pending", "failed", "done"):
        hits = [text for state, text in seen if state == wanted]
        if hits:
            return wanted, "; ".join(hits)
    return "none", ""


def poll(args: argparse.Namespace) -> int:
    deadline = time.monotonic() + args.timeout
    since, errors, me, settled = when(args.since), 0, None, False
    while True:
        try:
            me = me or gh("api", "user", "--jq", ".login").strip()
            # Read the bots first: comments posted before they finished are then always counted.
            state, detail = bot_state(args.repo, args.head)
            new = count_new(args.repo, args.pr, me, since)
            errors = 0
        except (GitHubError, ValueError, KeyError, TypeError) as exc:
            errors += 1
            if errors >= MAX_ERRORS or time.monotonic() >= deadline:
                print(f"ERROR {exc}")
                return 1
            time.sleep(args.interval)
            continue
        finished = state in ("done", "failed")
        # Once the bots finish, look twice: comments can land just after the check does.
        if finished and settled or new and state != "pending":
            if new:
                print(f"NEW_COMMENTS:{new}")
            else:
                print(f"{'ALL_CLEAR' if state == 'done' else 'REVIEW_FAILED'} {detail}")
            return 0
        settled = finished
        if time.monotonic() >= deadline:
            print(f"NEW_COMMENTS:{new}" if new else "QUIET")
            return 0
        time.sleep(args.interval)


def fetch(args: argparse.Namespace) -> int:
    try:
        me = gh("api", "user", "--jq", ".login").strip()
        threads, reviews, comments = feedback(args.repo, args.pr)
    except GitHubError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 1
    print(json.dumps({
        "me": me,
        "threads": [{
            "id": t["id"], "path": t["path"], "line": t["line"] or t["originalLine"],
            "outdated": t["isOutdated"],
            "answered": login(t["comments"]["nodes"][-1]) == me and len(t["comments"]["nodes"]) > 1,
            "reply_to": t["comments"]["nodes"][0]["databaseId"],
            "comments": [{"author": login(c), "bot": is_bot(c), "at": c["createdAt"], "body": c["body"]}
                         for c in t["comments"]["nodes"]],
        } for t in threads],
        "reviews": [{"author": login(r), "bot": is_bot(r), "state": r["state"], "at": r["submittedAt"],
                     "body": r["body"], "url": r["url"]} for r in reviews],
        "comments": [{"author": login(c), "bot": is_bot(c), "at": c["createdAt"], "body": c["body"],
                      "url": c["url"]} for c in comments],
    }, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, run in (("fetch", fetch), ("poll", poll)):
        p = sub.add_parser(name)
        p.add_argument("repo", help="owner/repo")
        p.add_argument("pr", type=int)
        p.set_defaults(run=run)
        if name == "poll":
            p.add_argument("--head", required=True, help="full SHA of the pushed commit")
            p.add_argument("--since", required=True, help="ISO time taken right before the push")
            p.add_argument("--timeout", type=int, default=900)
            p.add_argument("--interval", type=int, default=30)
    args = ap.parse_args()
    return args.run(args)


if __name__ == "__main__":
    raise SystemExit(main())
