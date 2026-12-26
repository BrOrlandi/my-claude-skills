#!/usr/bin/env python3
"""Find the Jira address of a GitHub organization and add a PR as a web link on an issue.

  jira_remote_link.py url --org acme-inc
  jira_remote_link.py add --org acme-inc --key PROJ-123 --pr-url https://github.com/... --title "PR #1: ..."

The address comes from `jira_site` in ~/.config/jira-link/config.json, then $JIRA_URL, then the jira CLI
config. The login comes from $JIRA_EMAIL or the jira CLI config, and the token from $JIRA_API_TOKEN.
"""

import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request


def cli_config(field):
    path = os.environ.get("JIRA_CONFIG_FILE") or os.path.expanduser("~/.config/.jira/.config.yml")
    try:
        with open(path) as f:
            m = re.search(rf"^{field}:[ \t]*(\S+)", f.read(), re.M)
    except OSError:
        return ""
    return m.group(1).strip("\"'") if m else ""


def site(org):
    path = os.path.expanduser("~/.config/jira-link/config.json")
    try:
        with open(path) as f:
            orgs = json.load(f).get("orgs", {})
    except FileNotFoundError:
        orgs = {}
    except ValueError as e:
        sys.exit(f"error: {path} is not valid JSON: {e}")
    entry = next((v for k, v in orgs.items() if k.lower() == org.lower()), {})
    url = (entry.get("jira_site") or os.environ.get("JIRA_URL") or cli_config("server")).rstrip("/")
    if not re.match(r"https?://[^/\s]+", url):
        sys.exit(f"error: no Jira address for {org}. Set jira_site in {path}")
    return url


def add(args):
    base = site(args.org)
    email = os.environ.get("JIRA_EMAIL") or cli_config("login")
    token = os.environ.get("JIRA_API_TOKEN")
    if not email or not token:
        sys.exit("error: JIRA_API_TOKEN or the Jira login is not set")
    body = {
        "globalId": args.pr_url,  # the same PR updates its link instead of adding another
        "object": {
            "url": args.pr_url,
            "title": args.title,
            "icon": {"url16x16": "https://github.com/favicon.ico", "title": "GitHub PR"},
        },
    }
    req = urllib.request.Request(
        f"{base}/rest/api/3/issue/{urllib.parse.quote(args.key)}/remotelink",
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "Authorization": "Basic " + base64.b64encode(f"{email}:{token}".encode()).decode(),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            print(("linked" if r.status == 201 else "updated") + f" {base}/browse/{args.key}")
    except urllib.error.HTTPError as e:
        sys.exit(f"error: Jira answered {e.code} for {args.key}: {e.read(300).decode(errors='replace')}")
    except urllib.error.URLError as e:
        sys.exit(f"error: could not reach {base}: {e.reason}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("url")
    a = sub.add_parser("add")
    for s in (u, a):
        s.add_argument("--org", required=True, help="GitHub organization that owns the repository")
    a.add_argument("--key", required=True)
    a.add_argument("--pr-url", required=True)
    a.add_argument("--title", required=True)
    args = p.parse_args()
    print(site(args.org)) if args.cmd == "url" else add(args)


if __name__ == "__main__":
    main()
