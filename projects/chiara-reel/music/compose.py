"""Original TikTok-style pop beat for the reel. Pure numpy synthesis, no samples.
Run: python3 music/compose.py  ->  public/music.wav
Grid: 120 BPM, one beat = 0.5 s = 15 frames at 30 fps."""
import numpy as np, wave, os

SR = 44100
DUR = 18.0
N = int(SR * DUR)
BEAT = 0.5
t_all = np.arange(N) / SR
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)

def hz(m): return 440 * 2 ** ((m - 69) / 12)

def place(sig, start, pan=0.0, gain=1.0):
    i = int(start * SR); j = min(N, i + len(sig))
    if i >= N: return
    s = sig[: j - i] * gain
    L[i:j] += s * np.sqrt((1 - pan) / 2); R[i:j] += s * np.sqrt((1 + pan) / 2)

def env(n, a, r):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e

def lowpass(x, cutoff):
    # one-pole, cutoff can be array
    c = np.broadcast_to(np.asarray(cutoff, float), x.shape)
    a = 1 - np.exp(-2 * np.pi * c / SR); y = np.zeros_like(x); s = 0.0
    for k in range(len(x)): s += a[k] * (x[k] - s); y[k] = s
    return y

def saw(f, n, detune=0.0):
    t = np.arange(n) / SR; ph = (f * (1 + detune)) * t
    return 2 * (ph - np.floor(ph + 0.5))

def pad(notes, start, length, a=1.2, r=1.5, bright=900):
    n = int(length * SR); x = np.zeros(n)
    for m in notes:
        for d in (-0.004, 0.0, 0.005): x += saw(hz(m), n, d)
    x = lowpass(x / (len(notes) * 3), bright) * env(n, a, r)
    place(x, start, -0.3, 0.55); place(x, start + 0.012, 0.3, 0.55)

def sub_boom(start, f0=55, length=2.5, gain=1.0):
    n = int(length * SR); t = np.arange(n) / SR
    f = f0 + 60 * np.exp(-t * 18); ph = 2 * np.pi * np.cumsum(f) / SR
    place(np.sin(ph) * np.exp(-t * 1.6), start, 0, gain)

def kick(start, gain=0.8):
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 48 + 110 * np.exp(-t * 35); ph = 2 * np.pi * np.cumsum(f) / SR
    place(np.sin(ph) * np.exp(-t * 9), start, 0, gain)

def tick(start, gain=0.12, pan=0.2):
    n = int(0.06 * SR); x = rng.standard_normal(n)
    x = x - lowpass(x, 6000)  # high-pass
    place(x * np.exp(-np.arange(n) / SR * 70), start, pan, gain)

def pluck(m, start, gain=0.22, pan=0.0):
    n = int(0.6 * SR); t = np.arange(n) / SR
    x = (saw(hz(m), n) + 0.5 * np.sin(2 * np.pi * hz(m + 12) * t))
    x = lowpass(x, 300 + 4000 * np.exp(-t * 12)) * np.exp(-t * 6)
    place(x, start, pan, gain)

def riser(start, end, gain=0.25):
    n = int((end - start) * SR); t = np.linspace(0, 1, n)
    x = rng.standard_normal(n); x = lowpass(x, 200 + 7000 * t ** 2)
    place(x * t ** 2.5, start, 0, gain)

def shimmer(notes, start, length=4.0, gain=0.08):
    n = int(length * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m in notes: x += np.sin(2 * np.pi * hz(m) * t)
    place(x * env(n, 0.02, length * 0.9) * np.exp(-t * 0.6), start, 0, gain)

# Cuts (seconds). Keep in step with CUTS in src/theme.ts.
CUTS = [2, 3, 4, 5, 5.5, 6, 7, 8, 9, 9.5, 10, 11, 12, 13, 14, 15]
END = 15.0

def clap(start, gain=0.22):
    n = int(0.18 * SR); x = rng.standard_normal(n); x = x - lowpass(x, 1200)
    e = np.exp(-np.arange(n) / SR * 28)
    for d in (0, 0.012, 0.024): place(x * e, start + d, 0, gain / 2)

def bass(m, start, length, gain=0.32):
    n = int(length * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * hz(m) * t) + 0.3 * saw(hz(m), n)
    place(lowpass(x, 500) * env(n, 0.005, 0.08), start, 0, gain)

def whoosh(at, gain=0.16):
    # rises into the cut, short tail after it
    n1, n2 = int(0.22 * SR), int(0.12 * SR); x = rng.standard_normal(n1 + n2)
    c = np.concatenate([np.linspace(400, 6000, n1), np.linspace(6000, 1500, n2)])
    e = np.concatenate([np.linspace(0, 1, n1) ** 2, np.linspace(1, 0, n2)])
    place(lowpass(x, c) * e, at - 0.22, 0.3 if int(at * 2) % 2 else -0.3, gain)

# C major pop: C, G, Am, F
prog = [[60, 64, 67], [59, 62, 67], [57, 60, 64], [57, 60, 65]]
roots = [36, 43, 45, 41]

# 0 s: hook hit
sub_boom(0.0, 55, 1.6, 0.7); shimmer([72, 79, 84], 0.0, 2.0, 0.06)
for k in range(8): pluck(prog[0][k % 3] + 12, k * 0.25, 0.12, -0.3 if k % 2 else 0.3)
for b in range(4): kick(b * BEAT, 0.45)
# 2 - 15 s: full groove, one chord per bar (2 s)
for bar in range(7):
    st = 2.0 + bar * 2.0; i = bar % 4; ch = prog[i]
    pad(ch, st, 2.0, a=0.02, r=0.3, bright=2000)
    for b in range(4):
        tb = st + b * BEAT
        if tb >= END: break
        kick(tb, 0.75); tick(tb + 0.25, 0.12, 0.25)
        if b % 2: clap(tb)
        bass(roots[i], tb, 0.22); bass(roots[i] + 12, tb + 0.25, 0.18, 0.2)
        for k in range(2): pluck(ch[(b * 2 + k) % 3] + 12, tb + k * 0.25, 0.12, -0.4 if k else 0.4)
for c in CUTS[:-1]: whoosh(c)
riser(13.8, 14.95, 0.18)
# 15 s: end card, soft groove and final chord
sub_boom(END, 55, 2.5, 0.7); shimmer([72, 79, 84, 88], END, 3.0, 0.08)
pad([48, 60, 64, 67, 74], END, 3.0, a=0.02, r=2.4, bright=1600)
for b in range(6): kick(END + b * BEAT, 0.4); tick(END + b * BEAT + 0.25, 0.08)

# Reverb: FFT convolution with decaying noise
ir_n = int(2.2 * SR); ti = np.arange(ir_n) / SR
def reverb(x, seed):
    ir = np.random.default_rng(seed).standard_normal(ir_n) * np.exp(-ti * 3.0); ir[0] = 0
    size = 1 << int(np.ceil(np.log2(len(x) + ir_n)))
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]
wl, wr = reverb(L, 1), reverb(R, 2)
L = L + 0.018 * wl; R = R + 0.018 * wr

# Master: fade out, soft clip, normalize
fade = np.ones(N); fn = int(1.2 * SR); fade[-fn:] = np.linspace(1, 0, fn)
mix = np.stack([L, R], 1) * fade[:, None]
mix = np.tanh(mix * 1.4); mix /= np.max(np.abs(mix)) / 0.89
out = os.path.join(os.path.dirname(__file__), '..', 'public', 'music.wav')
os.makedirs(os.path.dirname(out), exist_ok=True)
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote', os.path.abspath(out))
