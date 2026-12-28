#!/usr/bin/env python3
"""Language split by real bytes at HEAD, across his repos (deduped by repo content)."""
import json, os, collections, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "tools" else HERE
AUDIT = os.environ.get("PROFILE_AUDIT", "/tmp/repos")
OUTDIR = os.path.join(ROOT, "data")
os.makedirs(OUTDIR, exist_ok=True)
SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "env", "dist", "build",
             "__pycache__", ".next", "target", "bin", "obj", "vendor", "coverage",
             ".idea", ".vs", "site-packages", "packages", "assets", "images",
             "img", "fonts", "media", "static", "public", "migrations", "dataset",
             "datasets", "models", "output", "logs", "Build", "TemplateData",
             "Libraries", "StreamingAssets"}
LANG = {
    ".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".java": "Java", ".php": "PHP",
    ".cs": "C#", ".cpp": "C++", ".cc": "C++", ".c": "C", ".h": "C/C++",
    ".hpp": "C++", ".asm": "Assembly", ".s": "Assembly", ".html": "HTML",
    ".css": "CSS", ".scss": "SCSS", ".sql": "SQL", ".sh": "Shell",
    ".ipynb": "Jupyter", ".dart": "Dart", ".kt": "Kotlin", ".swift": "Swift",
    ".rb": "Ruby", ".go": "Go", ".rs": "Rust", ".vue": "Vue", ".r": "R",
}
MAX_BYTES = 3 * 1024 * 1024

# the same project cloned twice (fork + upstream) must count once
DEDUPE = {"omnyaayman_HelathCare-Fraud-Detection", "KareemH-1_internship-job-portal",
          "KareemH-1_FrontEndOpenSourceFork", "KareemH-1_Portifolio-tutorial"}

lang_bytes, lang_files, per_repo = collections.Counter(), collections.Counter(), {}
t0 = time.time()

for name in sorted(os.listdir(AUDIT)):
    repo = os.path.join(AUDIT, name)
    if not os.path.isdir(os.path.join(repo, ".git")) or name in DEDUPE:
        continue
    lb, lf = collections.Counter(), collections.Counter()
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for f in files:
            low = f.lower()
            if (".min." in low or low.endswith(".framework.js") or low.endswith(".loader.js")
                    or low.endswith(".wasm") or low.startswith(("jquery", "bootstrap",
                    "popper", "lodash", "d3.", "three."))):
                continue
            lang = LANG.get(os.path.splitext(f)[1].lower())
            if not lang:
                continue
            p = os.path.join(root, f)
            try:
                sz = os.path.getsize(p)
            except OSError:
                continue
            if sz > MAX_BYTES:
                continue
            lb[lang] += sz
            lf[lang] += 1
    for k, v in lb.items():
        lang_bytes[k] += v
        lang_files[k] += 1
    per_repo[name] = dict(bytes=sum(lb.values()), languages=dict(lb.most_common(4)))
    print("%-50s %8d  %.1fs" % (name, sum(lb.values()), time.time() - t0), flush=True)

data = dict(language_bytes=dict(lang_bytes.most_common()),
            language_files=dict(lang_files.most_common()),
            total_bytes=sum(lang_bytes.values()),
            repos=per_repo)
json.dump(data, open(os.path.join(OUTDIR, "langs.json"), "w"), indent=1)
print("total bytes", data["total_bytes"])
for k, v in data["language_bytes"].items():
    print("%-12s %9d  %5.1f%%" % (k, v, 100.0 * v / data["total_bytes"]))
