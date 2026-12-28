#!/usr/bin/env python3
"""Inventory of every technology that appears in his own code, across all clones."""
import json, os, re, subprocess, collections

AUDIT = "/workspace/audit"
ME = "kareem99710@gmail.com"
SKIP = {".git", "node_modules", "venv", ".venv", "env", "dist", "build", "__pycache__",
        ".next", "target", "bin", "obj", "vendor", "coverage", "site-packages",
        "Build", "TemplateData", "Libraries", "StreamingAssets", "packages"}
# a fork's upstream work is not his; these repos are duplicates or other people's projects
FOREIGN = {"omnyaayman_HelathCare-Fraud-Detection", "KareemH-1_FrontEndOpenSourceFork"}

out = {}


def read(path):
    try:
        return open(path, encoding="utf-8", errors="ignore").read()
    except OSError:
        return ""


def mine_in(repo, rel):
    """Did he touch this path? any commit by him that adds or changes it."""
    r = subprocess.run(["git", "-C", repo, "log", "--author=" + ME, "--oneline", "--", rel],
                       capture_output=True, text=True).stdout.strip()
    return bool(r)


for name in sorted(os.listdir(AUDIT)):
    repo = os.path.join(AUDIT, name)
    if not os.path.isdir(os.path.join(repo, ".git")) or name in FOREIGN:
        continue
    found = collections.Counter()
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
        rel_root = os.path.relpath(root, repo)
        for f in files:
            low = f.lower()
            p = os.path.join(root, f)
            if low == "package.json":
                try:
                    j = json.loads(read(p))
                except Exception:
                    continue
                for sec in ("dependencies", "devDependencies", "peerDependencies"):
                    for dep in (j.get(sec) or {}):
                        found["npm:" + dep] += 1
            elif low in ("requirements.txt", "requirements-dev.txt"):
                for line in read(p).splitlines():
                    m = re.match(r"^([A-Za-z0-9_.\-]+)", line.strip())
                    if m and not line.strip().startswith("#"):
                        found["pip:" + m.group(1).lower()] += 1
            elif low == "composer.json":
                try:
                    j = json.loads(read(p))
                except Exception:
                    continue
                for dep in (j.get("require") or {}):
                    found["composer:" + dep] += 1
            elif low.endswith(".csproj"):
                for m in re.finditer(r'PackageReference Include="([^"]+)"', read(p)):
                    found["nuget:" + m.group(1)] += 1
            elif low == "dockerfile" or low.startswith("dockerfile"):
                found["tool:docker"] += 1
            elif low.startswith("docker-compose") or low == "compose.yml":
                found["tool:docker-compose"] += 1
            elif low.endswith(".ipynb"):
                found["tool:jupyter"] += 1
            elif low == "netlify.toml":
                found["tool:netlify"] += 1
            elif low == "vercel.json":
                found["tool:vercel"] += 1
    # python imports, when no requirements file exists
    imports = collections.Counter()
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
        for f in files:
            if f.endswith(".py"):
                for m in re.finditer(r"^\s*(?:from|import)\s+([A-Za-z0-9_]+)",
                                     read(os.path.join(root, f)), re.M):
                    imports[m.group(1)] += 1
    if imports:
        found["pyimports"] = dict(imports.most_common(40))
    out[name] = dict(found)

json.dump(out, open("/workspace/kareem-readme/data/inventory.json", "w"), indent=1)

agg = collections.Counter()
for name, d in out.items():
    for k, v in d.items():
        if k == "pyimports":
            continue
        agg[k] += 1
print("=== packages/manifests seen, by repo count ===")
for k, v in agg.most_common(120):
    print("%-46s %d" % (k, v))
print()
print("=== python imports (top, per repo) ===")
imp = collections.Counter()
for name, d in out.items():
    for k, v in (d.get("pyimports") or {}).items():
        imp[k] += 1
print(", ".join("%s(%d)" % (k, v) for k, v in imp.most_common(40)))
