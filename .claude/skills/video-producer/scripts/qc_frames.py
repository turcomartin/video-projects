"""Measure exposure and color of frames, a frame folder or a video, so a grade decision rests on numbers.

Usage:
  python3 qc_frames.py <file.png|folder|video.mp4> [...] [--every N] [--neutral x0,y0,x1,y1] [--json]

Per sample it prints:
  clip%   pixels with any channel >= 250, as a percent of the bright area (luma > 120)
  white%  pixels with ALL channels >= 250 (lost detail), percent of the measured area. A high clip% with
          a low white% is saturated color (candy red, blue), not overexposure.
  crush%  pixels with luma <= 4, percent of the frame (black areas on purpose are fine: say so)
  p1/p50/p99  luma percentiles (0-255)
  sat     mean saturation (HSV S, 0-1) of pixels that are not near black or white
  cast    mean (R-G, B-G) of the --neutral box (a white or grey object). 0,0 = neutral.
A PNG with alpha (a still on a transparent background) is measured on its opaque pixels only.
Targets are in SKILL.md (section 7). Needs numpy and Pillow; ffmpeg for videos.
"""
import argparse, glob, json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image


def stats(path, neutral=None):
    im = Image.open(path)
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    if im.mode in ('RGBA', 'LA') or 'transparency' in im.info:
        keep = np.asarray(im.convert('RGBA'))[..., 3] > 250   # only the object, not the empty background
        a = a[keep][None] if keep.any() else a
    y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    bright = y > 120
    clip = a.max(-1) >= 250
    white = a.min(-1) >= 250
    mx, mn = a.max(-1), a.min(-1)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    mid = (y > 15) & (y < 240)
    out = {
        'file': os.path.basename(path),
        'clip%': round(100 * float((clip & bright).sum()) / max(int(bright.sum()), 1), 1),   # within the bright area: never over 100
        'white%': round(100 * float(white.mean()), 1),
        'crush%': round(100 * float((y <= 4).mean()), 1),
        'p1': int(np.percentile(y, 1)), 'p50': int(np.percentile(y, 50)), 'p99': int(np.percentile(y, 99)),
        'sat': round(float(s[mid].mean()) if mid.any() else 0.0, 3),
    }
    if neutral:
        x0, y0, x1, y1 = neutral
        h, w = y.shape
        r = a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].reshape(-1, 3).mean(0)
        out['cast'] = (round(float(r[0] - r[1]), 1), round(float(r[2] - r[1]), 1))
    return out


def frames_of(src, every, tmp):
    if os.path.isdir(src):
        return sorted(glob.glob(os.path.join(src, '*.png')))[::every]
    if src.lower().endswith(('.mp4', '.mov', '.webm', '.mkv')):
        d = tempfile.mkdtemp(dir=tmp)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src, '-vf', f"select='not(mod(n\\,{every}))'",
                        '-vsync', 'vfr', os.path.join(d, 'f%04d.png')], check=True)
        fs = sorted(glob.glob(os.path.join(d, '*.png')))
        named = []
        for k, f in enumerate(fs):  # rename to the real frame number of the video
            g = os.path.join(d, f'frame{k * every:05d}.png'); os.rename(f, g); named.append(g)
        return named
    return [src]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src', nargs='+')
    ap.add_argument('--every', type=int, default=15, help='sample every N frames (folders and videos)')
    ap.add_argument('--neutral', help='x0,y0,x1,y1 as 0-1 fractions: a region that should be white or grey')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    nb = tuple(float(v) for v in a.neutral.split(',')) if a.neutral else None
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for src in a.src:
            for f in frames_of(src, a.every, tmp):
                rows.append(stats(f, nb) | {'src': os.path.basename(src.rstrip('/'))})
    if a.json:
        print(json.dumps(rows, indent=1)); return
    for r in rows:
        cast = f"  cast {r['cast']}" if 'cast' in r else ''
        print(f"{r['src']:>14} {r['file']:>10}  clip {r['clip%']:5.1f}%  white {r['white%']:4.1f}%  crush {r['crush%']:5.1f}%  "
              f"p1/p50/p99 {r['p1']:3d}/{r['p50']:3d}/{r['p99']:3d}  sat {r['sat']:.2f}{cast}")


if __name__ == '__main__':
    sys.exit(main())
