"""Build per-frame glow + mask PNGs (1080x1920 RGBA) from the cap silhouette renders.
Usage: python scripts_glow.py <mask_dir> <out_dir> <first> <last>"""
import sys, subprocess, numpy as np
src, out, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
W, H = 1080, 1920
def read_alpha(p):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-vf', f'scale={W}:{H}:flags=bicubic', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 4)[..., 3].astype(np.float32) / 255
def blur(x, r):
    for _ in range(3):  # 3 box passes ~ gaussian
        for ax in (0, 1):
            c = np.cumsum(np.pad(x, [(r + 1, r) if i == ax else (0, 0) for i in range(2)], mode='edge'), axis=ax)
            x = (np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return x
def write(p, rgba):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-i', '-', p], input=rgba.tobytes(), check=True)
for f in range(a, b + 1):
    m = read_alpha(f'{src}/f{f:04d}.png')
    rim = np.clip(blur(m, 3) * 2.2 - m * 2.2, 0, 1)            # thin line hugging the crimps, outside
    bloom = np.clip(blur(m, 22) * 1.6 - m * 1.2, 0, 1)         # soft glow outside the contour
    g = np.clip(rim + bloom * 0.8, 0, 1) * (1 - m)  # strictly outside the cap
    col = np.stack([np.full_like(g, 1.0), 0.93 * np.ones_like(g) - bloom * 0.35, 0.88 * np.ones_like(g) - bloom * 0.6], -1)
    write(f'{out}/g{f:04d}.png', (np.dstack([col, g]) * 255).astype(np.uint8))
    write(f'{out}/m{f:04d}.png', (np.dstack([np.ones((H, W, 3)), m]) * 255).astype(np.uint8))
    if f == a:
        ys, xs = np.nonzero(m > 0.5); k = np.argmin(xs + ys)
        print('center', xs.mean().round(), ys.mean().round(), 'radius', ((xs.max() - xs.min()) / 2).round(), 'upper-left rim', xs[k], ys[k])
