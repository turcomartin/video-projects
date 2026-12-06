#!/usr/bin/env python3
"""Compare our logo with the PROVIDED reference, pixel by pixel.

  compare_logo.py reference.png ours.png --out diff.png

- Finds the logo in each image (pixels that differ from the corner color).
- Crops both to the logo, scales ours to the reference size.
- Prints: aspect ratio of both, overlap (IoU), number of holes (counters).
- Writes diff.png: white = both, red = only in the reference (we miss it),
  cyan = only in ours (we added it).

Pass: IoU >= 0.90, same hole count, aspect within 2 %.
A crop of a photo (curved surface, angle) never passes: use a flat reference.
Needs: pip install pillow numpy
"""
import argparse
from collections import deque
import numpy as np
from PIL import Image

W = 600  # compare width in px


def logo_mask(path, thr):
    im = np.asarray(Image.open(path).convert('RGB')).astype(float)
    h, w, _ = im.shape
    corners = np.array([im[0, 0], im[0, w - 1], im[h - 1, 0], im[h - 1, w - 1]])
    bg = np.median(corners, axis=0)
    m = np.abs(im - bg).sum(axis=2) > thr
    ys, xs = np.nonzero(m)
    if len(xs) == 0:
        raise SystemExit(f'{path}: no logo found (try a lower --thr).')
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def resize(m, w, h):
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)) > 127


def holes(m):
    """Background regions that do not touch the border = counters."""
    h, w = m.shape
    seen = m.copy()
    n = 0
    for sy in range(h):
        for sx in range(w):
            if seen[sy, sx]:
                continue
            border, size, q = False, 0, deque([(sy, sx)])
            seen[sy, sx] = True
            while q:
                y, x = q.popleft(); size += 1
                if y in (0, h - 1) or x in (0, w - 1):
                    border = True
                for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx]:
                        seen[ny, nx] = True; q.append((ny, nx))
            if not border and size > 6:  # ignore anti-alias specks
                n += 1
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('reference'); ap.add_argument('ours')
    ap.add_argument('--out', default='diff.png'); ap.add_argument('--thr', type=float, default=90)
    a = ap.parse_args()
    r, o = logo_mask(a.reference, a.thr), logo_mask(a.ours, a.thr)
    ar_r, ar_o = r.shape[1] / r.shape[0], o.shape[1] / o.shape[0]
    h = round(W / ar_r)
    r, o = resize(r, W, h), resize(o, W, h)
    iou = (r & o).sum() / max((r | o).sum(), 1)
    hr, ho = holes(r), holes(o)
    img = np.zeros((h, W, 3), np.uint8)
    img[r & o] = (255, 255, 255); img[r & ~o] = (255, 40, 40); img[~r & o] = (0, 220, 255)
    Image.fromarray(img).save(a.out)
    ok_ar = abs(ar_o / ar_r - 1) <= 0.02
    print(f'aspect   ref {ar_r:.3f}  ours {ar_o:.3f}  {"OK" if ok_ar else "FAIL"}')
    print(f'IoU      {iou:.3f}  {"OK" if iou >= 0.90 else "FAIL"}')
    print(f'holes    ref {hr}  ours {ho}  {"OK" if hr == ho else "FAIL (counters filled or broken?)"}')
    print(f'diff     {a.out}  (red = missing, cyan = added)')
    raise SystemExit(0 if ok_ar and iou >= 0.90 and hr == ho else 1)


if __name__ == '__main__':
    main()
