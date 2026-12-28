#!/usr/bin/env python3
"""Real numbers for the profile charts, straight out of his cloned repos."""
import json, os, subprocess, collections
from datetime import datetime
from zoneinfo import ZoneInfo

AUDIT = "/workspace/audit"
EMAIL = "kareem99710@gmail.com"
CAIRO = ZoneInfo("Africa/Cairo")

SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "env", "dist", "build",
             "__pycache__", ".next", "target", "bin", "obj", "vendor", "coverage",
             ".idea", ".vs", "site-packages"}
LANG = {
    ".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".java": "Java", ".php": "PHP",
    ".cs": "C#", ".cpp": "C++", ".cc": "C++", ".c": "C", ".h": "C/C++",
    ".hpp": "C++", ".asm": "Assembly", ".s": "Assembly", ".html": "HTML",
    ".css": "CSS", ".scss": "SCSS", ".sql": "SQL", ".sh": "Shell",
    ".ipynb": "Jupyter", ".dart": "Dart", ".kt": "Kotlin", ".swift": "Swift",
    ".rb": "Ruby", ".go": "Go", ".rs": "Rust", ".vue": "Vue", ".r": "R",
}

months = collections.Counter()
hours = collections.Counter()
weekdays = collections.Counter()
lang_bytes = collections.Counter()
lang_files = collections.Counter()
repos = {}
all_dates = []


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True).stdout


for name in sorted(os.listdir(AUDIT)):
    repo = os.path.join(AUDIT, name)
    if not os.path.isdir(os.path.join(repo, ".git")):
        continue
    out = git(repo, "log", "--no-merges", "--author=" + EMAIL, "--format=%aI")
    stamps = [l.strip() for l in out.splitlines() if l.strip()]
    for s in stamps:
        try:
            dt = datetime.fromisoformat(s).astimezone(CAIRO)
        except ValueError:
            continue
        months["%04d-%02d" % (dt.year, dt.month)] += 1
        hours[dt.hour] += 1
        weekdays[dt.weekday()] += 1
        all_dates.append(s)
    lb = collections.Counter()
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            lang = LANG.get(ext)
            if not lang:
                continue
            try:
                sz = os.path.getsize(os.path.join(root, f))
            except OSError:
                continue
            lb[lang] += sz
            lang_files[lang] += 1
    for k, v in lb.items():
        lang_bytes[k] += v
        lang_files[k] += 1
    repos[name] = dict(commits=len(stamps), languages=dict(lb))

all_dates.sort()
data = dict(
    commits_by_month=dict(sorted(months.items())),
    commits_by_hour={str(h): hours.get(h, 0) for h in range(24)},
    commits_by_weekday={str(d): weekdays.get(d, 0) for d in range(7)},
    language_bytes=dict(lang_bytes.most_common()),
    language_files=dict(lang_files.most_common()),
    repos=repos,
    total_commits=sum(months.values()),
    first_commit=all_dates[0] if all_dates else None,
    last_commit=all_dates[-1] if all_dates else None,
)
os.makedirs("/workspace/kareem-readme/data", exist_ok=True)
json.dump(data, open("/workspace/kareem-readme/data/stats.json", "w"), indent=1)
print(json.dumps({k: v for k, v in data.items()
                  if k not in ("repos", "language_bytes", "language_files")}, indent=1))
print("langs", data["language_bytes"])
print("files", data["language_files"])
print("repos with commits:", sum(1 for r in repos.values() if r["commits"]))
