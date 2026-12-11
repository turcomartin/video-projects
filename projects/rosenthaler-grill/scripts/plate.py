"""Reproject an equirectangular night photo (Poly Haven 'hansaplatz', CC0) into flat 9:16 plates.
Usage: python3 -I scripts/plate.py <equirect.jpg> <out.jpg> <yaw_deg> <pitch_deg> <vfov_deg> [W H]
yaw 0 = image center; positive = right."""
import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
src, out, yaw, pitch, vfov = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6])
W, H = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (1440, 2560)
import os
if src.endswith('.hdr'):
    import cv2
    eq = cv2.imread(src, cv2.IMREAD_ANYDEPTH | cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32)
    HDR = True
else:
    eq = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); HDR = False
EH, EW = eq.shape[:2]
f = (H / 2) / np.tan(np.radians(vfov) / 2)
x, y = np.meshgrid(np.arange(W) - W / 2 + 0.5, np.arange(H) - H / 2 + 0.5)
d = np.stack([x, -y, np.full_like(x, f)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True)
p, w = np.radians(pitch), np.radians(yaw)
Rx = np.array([[1, 0, 0], [0, np.cos(p), np.sin(p)], [0, -np.sin(p), np.cos(p)]])
Ry = np.array([[np.cos(w), 0, np.sin(w)], [0, 1, 0], [-np.sin(w), 0, np.cos(w)]])
d = d @ Rx.T @ Ry.T
lon = np.arctan2(d[..., 0], d[..., 2]); lat = np.arcsin(np.clip(d[..., 1], -1, 1))
u = (lon / (2 * np.pi) + 0.5) * EW - 0.5; v = (0.5 - lat / np.pi) * EH - 0.5
# bilinear
u0 = np.floor(u).astype(int); v0 = np.clip(np.floor(v).astype(int), 0, EH - 2); fu = (u - u0)[..., None]; fv = (v - v0)[..., None]
u1 = (u0 + 1) % EW; u0 %= EW
o = (eq[v0, u0] * (1 - fu) + eq[v0, u1] * fu) * (1 - fv) + (eq[v0 + 1, u0] * (1 - fu) + eq[v0 + 1, u1] * fu) * fv
if HDR:  # exposure (stops, env EXP) + filmic shoulder + sRGB-ish gamma
    o = o * 2 ** float(os.environ.get('EXP', '0'))
    o = o * (1 + o / 16) / (1 + o)          # Reinhard with white point 4
    o = 255 * np.clip(o, 0, 1) ** (1 / 2.2)
Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(out, quality=92)
print('wrote', out)
