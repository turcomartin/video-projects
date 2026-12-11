#!/usr/bin/env python3
"""Check the asset catalog (ASSETS.md) and find project files that have no entry.

  python3 check_assets.py                         # fields and paths, prints PASS or FAIL
  python3 check_assets.py --scan projects/<name>  # also list project files no entry covers
  python3 check_assets.py --fetch                 # git fetch the branches the entries name first
"""
import argparse
import os
import re
import subprocess
import sys

FIELDS = ["kind", "where", "what", "use", "cost", "score", "limits", "license", "used_in"]
SKIP_DIRS = {"node_modules", "frames", "out", "docs", "critique", "dist", "stems", "masks", ".git"}
SKIP_EXT = (".woff2", ".woff", ".ttf", ".otf", ".txt", ".mp4", ".webm", ".mov", ".wav")  # fonts, renders
SKIP_FILES = {"package.json", "package-lock.json", "tsconfig.json", "index.ts", "Root.tsx",
              ".gitignore", "README.md", "music.wav"}


def repo_root():
    out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return out.stdout.strip() or os.getcwd()


def parse(text):
    entries, cur = [], None
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("### "):
            cur = {"id": line[4:].strip(), "line": n, "fields": {}}
            entries.append(cur)
        elif line.startswith("## "):
            cur = None
        elif cur is not None:
            m = re.match(r"^- (\w+):\s*(.*)$", line)
            if m:
                cur["fields"][m.group(1)] = m.group(2).strip()
    return entries


def split_where(where):
    where = where.strip("` ")
    if ":" in where and not where.startswith("/"):
        b, p = where.split(":", 1)
        return b.strip(), p.strip().strip("`")
    return None, where


def git_has(root, branch, path):
    for ref in (f"origin/{branch}", branch):
        r = subprocess.run(["git", "-C", root, "cat-file", "-e", f"{ref}:{path.rstrip('/')}"],
                           capture_output=True)
        if r.returncode == 0:
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", default=None)
    ap.add_argument("--scan", action="append", default=[])
    ap.add_argument("--fetch", action="store_true")
    a = ap.parse_args()

    root = repo_root()
    cat = a.catalog or os.path.join(root, "ASSETS.md")
    if not os.path.exists(cat):
        print(f"FAIL: no catalog at {cat}")
        return 1
    entries = parse(open(cat, encoding="utf-8").read())
    fails, warns, ids = [], [], set()

    if a.fetch:
        for b in sorted({split_where(e["fields"].get("where", ""))[0] for e in entries} - {None}):
            subprocess.run(["git", "-C", root, "fetch", "-q", "origin", b], capture_output=True)

    covered = []
    for e in entries:
        tag = f"{e['id']} (line {e['line']})"
        if e["id"] in ids:
            fails.append(f"{tag}: duplicate id")
        ids.add(e["id"])
        for f in FIELDS:
            if not e["fields"].get(f):
                fails.append(f"{tag}: missing field '{f}' (write 'unknown' if you do not know)")
        branch, path = split_where(e["fields"].get("where", ""))
        if not path:
            continue
        for p in [x.strip() for x in path.split(",")]:
            if branch is None:
                covered.append(p.rstrip("/"))
                if not os.path.exists(os.path.join(root, p)):
                    fails.append(f"{tag}: path not found on this branch: {p}")
            elif os.path.exists(os.path.join(root, p)):
                covered.append(p.rstrip("/"))
            elif not git_has(root, branch, p):
                warns.append(f"{tag}: cannot see {branch}:{p} (run with --fetch, or the branch is gone)")

    for proj in a.scan:
        proj = os.path.relpath(os.path.abspath(proj), root)
        missing = []
        for d, dirs, files in os.walk(os.path.join(root, proj)):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
            for f in files:
                if f in SKIP_FILES or f.startswith("DIRECTOR") or f.endswith(SKIP_EXT):
                    continue
                rel = os.path.relpath(os.path.join(d, f), root)
                if not any(rel == c or rel.startswith(c + "/") for c in covered):
                    missing.append(rel)
        groups = {}
        for m in missing:
            groups.setdefault(os.path.dirname(m), []).append(m)
        print(f"\nScan {proj}: {len(missing)} file(s) with no entry. Add an entry, or decide each is not reusable:")
        for g in sorted(groups):
            if len(groups[g]) > 5:   # a frame or mask sequence: show the folder once
                print(f"   {g}/ ({len(groups[g])} files)")
            else:
                for m in sorted(groups[g]):
                    print("  ", m)

    print(f"\n{len(entries)} entries in {os.path.relpath(cat, root)}")
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    print("FAIL" if fails else "PASS")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
