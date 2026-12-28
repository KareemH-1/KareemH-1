#!/usr/bin/env python3
"""Rebuild the profile art from the repositories, inside GitHub Actions.

Reads only public repositories, so it needs no secret: the default
GITHUB_TOKEN is scoped to the repository the workflow runs in and cannot read
his other repos, and it does not have to, because everything the charts use is
public. Private repos are not in any chart.
"""
import json, os, subprocess, sys, urllib.request

OWNER = os.environ.get("PROFILE_OWNER", "KareemH-1")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT = os.path.join("/tmp", "repos")


def api(path):
    req = urllib.request.Request("https://api.github.com" + path,
                                 headers={"Accept": "application/vnd.github+json",
                                          "User-Agent": "profile-refresh"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    os.makedirs(AUDIT, exist_ok=True)
    repos = []
    page = 1
    while True:
        batch = api("/users/%s/repos?per_page=100&page=%d&type=owner" % (OWNER, page))
        if not batch:
            break
        repos += batch
        page += 1
    print("public repos:", len(repos))
    for r in repos:
        name = r["name"].replace("/", "_")
        dest = os.path.join(AUDIT, "%s_%s" % (OWNER, name))
        if os.path.isdir(os.path.join(dest, ".git")):
            subprocess.run(["git", "-C", dest, "fetch", "--all", "--quiet"], check=False)
            continue
        subprocess.run(["git", "clone", "--quiet", "--no-single-branch",
                        r["clone_url"], dest], check=False)
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "data_commits.py")], check=True)
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "data_langs.py")], check=True)
    for gen in ("charts.py", "build4.py", "mapgen.py"):
        subprocess.run([sys.executable, os.path.join(ROOT, "tools", gen)], check=True)
    print("art rebuilt")


if __name__ == "__main__":
    main()
