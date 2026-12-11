#!/usr/bin/env python3
"""Check the critique inputs before you start the critic agents.

  python3 check_inputs.py critique/brief.md critique/audio.txt critique/audio.png critique/stills critique/cuts

Each path must exist and must not be empty:
- a file: more than 0 bytes; a text file (.md .txt .json): at least 20 characters that are not space,
  and no error output (a Python traceback, an argparse usage error);
  an image: it opens and is larger than 16 x 16 px;
- a folder: at least one file, and every file in it passes the file check.
A script that fails leaves an empty file or its error text. In the Turkish Airlines round 3,
analyze_audio.py got a wrong flag (--out; the flag is --png). The audio report held only the usage
error, and the sound critic had no report.
"""
import os
import sys

TEXT = (".md", ".txt", ".json", ".csv")
IMG = (".png", ".jpg", ".jpeg", ".webp")
ERRORS = ("Traceback (most recent call last)", "error: unrecognized arguments", "\nusage: ", "command not found")


def check_file(p):
    size = os.path.getsize(p)
    if size == 0:
        return "empty (0 bytes)"
    if p.lower().endswith(TEXT):
        t = open(p, encoding="utf-8", errors="replace").read()
        if len("".join(t.split())) < 20:
            return f"almost empty text ({len(t.strip())} characters)"
        for mark in ERRORS:
            if mark in "\n" + t:
                return f"holds an error, not a report ({mark.strip()!r})"
    if p.lower().endswith(IMG):
        try:
            from PIL import Image
            with Image.open(p) as im:
                im.load()
                if im.width <= 16 or im.height <= 16:
                    return f"image too small ({im.width} x {im.height})"
        except ImportError:
            pass
        except Exception as e:  # truncated or not an image
            return f"image does not open ({e.__class__.__name__})"
    return None


def main(paths):
    if not paths:
        print(__doc__)
        return 2
    fails, n = [], 0
    for p in paths:
        if not os.path.exists(p):
            fails.append(f"{p}: missing")
            continue
        if os.path.isdir(p):
            files = [os.path.join(d, f) for d, _, fs in os.walk(p) for f in fs if not f.startswith(".")]
            if not files:
                fails.append(f"{p}/: no files")
            for f in sorted(files):
                n += 1
                err = check_file(f)
                if err:
                    fails.append(f"{f}: {err}")
        else:
            n += 1
            err = check_file(p)
            if err:
                fails.append(f"{p}: {err}")
    for f in fails:
        print("FAIL", f)
    print(f"{n} file(s) checked")
    print("FAIL: fix the inputs before you start the critics" if fails else "PASS")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
