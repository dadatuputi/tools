#!/usr/bin/env python3
"""Find, read, label, file and comment on issues through the Gitea-compatible API (Forgejo, Gitea) for the repo in the current directory.

The token comes from one named macOS Keychain item (--token-service, the
service name the project documents) or from $FORGEJO_TOKEN. It is sent only to
the host in the repo's origin remote, never printed and never stored.

  python3 gitea_api_issue.py --token-service S labels
  python3 gitea_api_issue.py --token-service S search "countdown"
  python3 gitea_api_issue.py --token-service S view 42
  python3 gitea_api_issue.py --token-service S create --title T --body-file F --labels kind/bug,prio/soon [--dry-run]
  python3 gitea_api_issue.py --token-service S comment 42 --body-file F [--dry-run]
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request


def remote():
    url = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    m = re.match(r"^(?:https?://|ssh://git@|git@)([^/:]+)[/:](?:\d+/)?([^/]+)/([^/]+?)(?:\.git)?$", url)
    if not m:
        sys.exit(f"origin is not a Gitea-style remote: {url!r}")
    return m.group(1), m.group(2), m.group(3)


def token(service):
    if service:
        t = subprocess.run(["security", "find-generic-password", "-s", service, "-w"],
                           capture_output=True, text=True).stdout.strip()
        if not t:
            sys.exit(f"No Keychain item with service {service!r}.")
        return t
    if os.environ.get("FORGEJO_TOKEN"):
        return os.environ["FORGEJO_TOKEN"]
    sys.exit("Give --token-service (the project's documented Keychain service) or set FORGEJO_TOKEN.")


class SameOrigin(urllib.request.HTTPRedirectHandler):
    """Keep the token across a redirect on the same host (a renamed repository), and nowhere else."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        old, to = urllib.parse.urlsplit(req.full_url), urllib.parse.urlsplit(newurl)
        if new and (old.scheme, old.netloc) == (to.scheme, to.netloc):
            new.add_unredirected_header("Authorization", req.get_header("Authorization"))
        return new


def call(host, path, tok, method="GET", data=None):
    req = urllib.request.Request(
        f"https://{host}/api/v1{path}",
        method=method,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type": "application/json"},
    )
    # Unredirected: urllib would otherwise carry the token to whatever host a redirect names.
    req.add_unredirected_header("Authorization", f"token {tok}")
    with urllib.request.build_opener(SameOrigin).open(req, timeout=20) as r:
        return json.load(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token-service")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("labels")
    s = sub.add_parser("search")
    s.add_argument("query")
    v = sub.add_parser("view")
    v.add_argument("number", type=int)
    c = sub.add_parser("create")
    c.add_argument("--title", required=True)
    c.add_argument("--body-file", required=True)
    c.add_argument("--labels", default="")
    c.add_argument("--dry-run", action="store_true")
    m = sub.add_parser("comment")
    m.add_argument("number", type=int)
    m.add_argument("--body-file", required=True)
    m.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    host, owner, repo = remote()
    tok = token(a.token_service)
    base = f"/repos/{owner}/{repo}"

    if a.cmd == "labels":
        for l in call(host, f"{base}/labels?limit=100", tok):
            print(f"{l['name']:22} {l['description']}")
        return

    if a.cmd == "search":
        q = urllib.parse.quote(a.query)
        for i in call(host, f"{base}/issues?type=issues&state=all&limit=20&q={q}", tok):
            labels = ",".join(l["name"] for l in i["labels"])
            print(f"#{i['number']} [{i['state']}] {i['title']}  ({labels})  {i['html_url']}")
        return

    if a.cmd == "view":
        i = call(host, f"{base}/issues/{a.number}", tok)
        labels = ",".join(l["name"] for l in i["labels"])
        print(f"#{i['number']} [{i['state']}] {i['title']}  ({labels})  {i['html_url']}\n")
        print(i.get("body") or "")
        for cm in call(host, f"{base}/issues/{a.number}/comments", tok):
            print(f"\n--- comment by {cm['user']['login']}, {cm['created_at']}\n{cm['body']}")
        return

    body = open(a.body_file, encoding="utf-8").read()

    if a.cmd == "comment":
        if a.dry_run:
            print(f"DRY RUN: would comment on {host}/{owner}/{repo}#{a.number}\n---\n{body}")
            return
        cm = call(host, f"{base}/issues/{a.number}/comments", tok, "POST", {"body": body})
        print(cm["html_url"])
        return

    wanted = [x.strip() for x in a.labels.split(",") if x.strip()]
    by_name = {l["name"]: l["id"] for l in call(host, f"{base}/labels?limit=100", tok)}
    missing = [x for x in wanted if x not in by_name]
    if missing:
        sys.exit(f"Unknown labels: {missing}. Known: {sorted(by_name)}")
    if a.dry_run:
        print(f"DRY RUN: would file on {host}/{owner}/{repo}")
        print(f"title:  {a.title}\nlabels: {wanted}\n---\n{body}")
        return
    issue = call(host, f"{base}/issues", tok, "POST",
                 {"title": a.title, "body": body, "labels": [by_name[x] for x in wanted]})
    print(issue["html_url"])


if __name__ == "__main__":
    main()
