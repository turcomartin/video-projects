"""Measure clipped highlights in rendered frames. Usage: python3 scripts/clip_check.py <png> [<png> ...]
Clipped = any channel >= 250. Target for delivery: < 1 % of the bright area, p99 luma <= 240."""
import sys
import numpy as np
from PIL import Image

for f in sys.argv[1:]:
    a = np.asarray(Image.open(f).convert('RGB')).astype(float)
    y = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    bright = y > 120
    clip = a.max(-1) >= 250
    print(f'{f}: clipped {100 * clip.mean():5.2f} % of frame, '
          f'{100 * clip.sum() / max(bright.sum(), 1):5.1f} % of bright area, p99 luma {np.percentile(y, 99):.0f}')
