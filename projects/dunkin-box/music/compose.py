"""Original soundtrack for the reel. Pure numpy synthesis, no samples.
Run: python3 music/compose.py  ->  public/music.wav
Grid: 120 BPM, one beat = 0.5 s = 15 frames at 30 fps."""
import numpy as np, wave, os

SR = 44100
DUR = 22.5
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

# Cinematic, warm, major key: C, Am, F, G (MIDI). Times match src/theme.ts (T): box 0-5 s, spins 5-17 s (2 s each), end 17 s.
Cm, Am, F, G = [60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]

# 0 - 1.2 s: lights come up from black: low swell + soft riser
pad([36, 43, 48], 0.0, 3.2, a=1.4, r=1.2, bright=380)
riser(0.0, 1.2, 0.12)
sub_boom(1.2, 48, 1.8, 0.35)
# 1.8 - 3.2 s: lid opens slowly; 2.6 s: warm shimmer as the light comes out
for k in range(5): pluck([67, 72, 76, 79, 84][k], 1.8 + k * 0.2, 0.08, -0.4 + 0.2 * k)
shimmer([72, 76, 79, 84, 88], 2.6, 3.0, 0.07)
pad(Cm, 2.6, 2.6, a=0.6, r=1.0, bright=1100)
riser(3.9, 4.95, 0.22)
# 5 - 17 s: groove, one bar per 2 s = one donut; hit + "ding" on every donut
prog = [Cm, Am, F, G, Am, G]
for bar in range(6):
    st = 5.0 + bar * 2.0; ch = prog[bar]
    sub_boom(st, 52, 0.9, 0.45); shimmer([84, 91], st, 0.9, 0.045)
    pad(ch, st, 2.0, a=0.04, r=0.35, bright=1900)
    for b in range(4):
        tb = st + b * BEAT
        kick(tb, 0.62); tick(tb + 0.25, 0.12, 0.25)
        tick(tb + 0.125, 0.04, -0.3); tick(tb + 0.375, 0.04, -0.3)
    arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 24]
    for k in range(8): pluck(arp[k % 4], st + k * 0.25, 0.11, -0.4 if k % 2 else 0.4)
riser(15.9, 16.95, 0.26)
# 17 s: big hit, logo; 17.4 - 18.5 s: box and text come in
sub_boom(17.0, 48, 3.5, 1.0); shimmer([72, 79, 84, 88], 17.0, 4.5, 0.09)
pad([48, 60, 64, 67, 74], 17.0, 5.5, a=0.02, r=3.8, bright=1600)
pluck(79, 17.4, 0.12, -0.3); pluck(84, 17.9, 0.12, 0.3)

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
