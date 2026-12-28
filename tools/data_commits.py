#!/usr/bin/env python3
"""Commit history for the profile charts: months, hours, weekdays, per repo."""
import json, os, subprocess, collections, time
from datetime import datetime
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "tools" else HERE
AUDIT = os.environ.get("PROFILE_AUDIT", "/tmp/repos")
OUTDIR = os.path.join(ROOT, "data")
os.makedirs(OUTDIR, exist_ok=True)
EMAIL = "kareem99710@gmail.com"
CAIRO = ZoneInfo("Africa/Cairo")

months, hours, weekdays, repos = collections.Counter(), collections.Counter(), collections.Counter(), {}
all_dates = []
SEEN = set()
t0 = time.time()

for name in sorted(os.listdir(AUDIT)):
    repo = os.path.join(AUDIT, name)
    if not os.path.isdir(os.path.join(repo, ".git")):
        continue
    out = subprocess.run(["git", "-C", repo, "log", "--all", "--no-merges", "--author=" + EMAIL,
                          "--format=%H|%aI"], capture_output=True, text=True).stdout
    stamps = [l.strip() for l in out.splitlines() if l.strip()]
    seen_here = set()
    for line in stamps:
        sha, _, iso = line.partition("|")
        seen_here.add(sha)
        if sha in SEEN:
            continue
        SEEN.add(sha)
        try:
            dt = datetime.fromisoformat(iso).astimezone(CAIRO)
        except ValueError:
            continue
        months["%04d-%02d" % (dt.year, dt.month)] += 1
        hours[dt.hour] += 1
        weekdays[dt.weekday()] += 1
        all_dates.append(iso)
    repos[name] = len(seen_here)
    print("%-50s %4d  %.0fs" % (name, len(stamps), time.time() - t0), flush=True)

all_dates.sort()
data = dict(commits_by_month=dict(sorted(months.items())),
            commits_by_hour={str(h): hours.get(h, 0) for h in range(24)},
            commits_by_weekday={str(d): weekdays.get(d, 0) for d in range(7)},
            repos=repos, total_commits=sum(months.values()),
            first_commit=all_dates[0] if all_dates else None,
            last_commit=all_dates[-1] if all_dates else None)
os.makedirs("/workspace/kareem-readme/data", exist_ok=True)
json.dump(data, open(os.path.join(OUTDIR, "commits.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in data.items() if k != "repos"}, indent=1))
