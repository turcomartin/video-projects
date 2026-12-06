"""Blend logo-region renders (scene.py --logo-region) into an existing bottle render.

  python patch.py base.mp4 regions_dir frames_out_dir
Each region PNG (RGBA, transparent outside the box) is blended over the base frame
with a 24 px feathered edge. Frames without a region are copied unchanged.
Needs: numpy, pillow, ffmpeg.
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

base, reg, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
W, H, F = 24, 1920, 1080
proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                        stdout=subprocess.PIPE)
n = 0
while True:
    buf = proc.stdout.read(F * H * 3)
    if len(buf) < F * H * 3: break
    img = np.frombuffer(buf, np.uint8).reshape(H, F, 3).astype(np.float32)
    rp = os.path.join(reg, f'f{n:04d}.png'); bp = rp[:-4] + '.box'
    if os.path.exists(bp):
        x0, y0, x1, y1 = map(int, open(bp).read().split())
        new = np.asarray(Image.open(rp).convert('RGB')).astype(np.float32)
        m = Image.new('L', (F, H), 0)
        m.paste(255, (x0 + W, y0 + W, x1 - W, y1 - W))
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(W / 2)), np.float32)[..., None] / 255
        img = img * (1 - m) + new * m
    Image.fromarray(np.clip(img + 0.5, 0, 255).astype(np.uint8)).save(os.path.join(out, f'f{n:04d}.png'))
    n += 1
print(n, 'frames')
