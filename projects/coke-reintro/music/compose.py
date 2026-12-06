"""Original soundtrack for the satire reel (re-introducing a cola). Pure numpy synthesis, no samples.
Run: python3 music/compose.py  ->  public/music.wav
Grid: 120 BPM, one beat = 0.5 s = 15 frames at 30 fps."""
import numpy as np, wave, os

SR = 44100
DUR = 22.0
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

# Chords (A minor: Am, F, C, G) as MIDI notes
Am, F, C, G = [57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]

# 0 - 2.5 s: drone
pad([45, 52], 0.0, 3.0, a=2.0, r=1.0, bright=400)
# 2.5 s: soft hit + name reveal
sub_boom(2.5, length=2.0, gain=0.6); shimmer([69, 76, 81], 2.5, 3.5, 0.05)
pad(Am, 2.5, 2.0, a=0.3, r=0.8); pad(F, 4.5, 1.7, a=0.3, r=0.6)
# 6 - 9 s: pulse + riser into silence
for b in range(12, 18): kick(b * BEAT, 0.5); tick(b * BEAT + 0.25)
pad(C, 6.0, 2.6, a=0.2, r=0.5, bright=1400)
riser(6.6, 8.8, 0.3)
# 9 s: BIG hit (hero phone)
sub_boom(9.0, 50, 3.0, 1.0); shimmer([69, 76, 81, 88], 9.0, 4.0, 0.09)
# 9 - 19 s: full groove
prog = [Am, F, C, G, Am]
for bar in range(5):
    s = 9.0 + bar * 2.0; ch = prog[bar]
    pad(ch, s, 2.0, a=0.05, r=0.4, bright=1800)
    for b in range(4):
        kick(s + b * BEAT, 0.75); tick(s + b * BEAT + 0.25, 0.14, 0.25)
        tick(s + b * BEAT + 0.125, 0.05, -0.3); tick(s + b * BEAT + 0.375, 0.05, -0.3)
    arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 24]
    for k in range(8): pluck(arp[k % 4], s + k * 0.25, 0.16, -0.4 if k % 2 else 0.4)
# 15 - 17.5 s: crane up to the cap, riser; 17.5 s: hit + fizz on the top view
riser(15.2, 16.45, 0.26)
sub_boom(16.5, 60, 1.5, 0.55); shimmer([76, 81, 88], 16.5, 1.5, 0.06)
def ting(start, gain):
    # small bell: inharmonic partials, fast attack, long ring
    n = int(2.5 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for ratio, amp, dec in ((1.0, 1.0, 1.6), (2.76, 0.5, 2.6), (5.4, 0.25, 4.0), (8.9, 0.12, 6.0)):
        x += amp * np.sin(2 * np.pi * hz(93) * ratio * t) * np.exp(-t * dec)
    place(x * env(n, 0.002, 0.3), start, 0.2, gain); place(x * env(n, 0.002, 0.3), start + 0.015, -0.2, gain * 0.8)
ting(16.5, 0.16)
def fizz(start, length, gain):
    n = int(length * SR); x = rng.standard_normal(n); x = x - lowpass(x, 3500)
    crackle = (rng.random(n) < 0.002) * rng.standard_normal(n) * 4
    e = np.exp(-np.arange(n) / SR * 1.8) * env(n, 0.01, 0.4)
    place((x * 0.5 + crackle) * e, start, 0.15, gain); place((x * 0.5 + crackle) * e, start + 0.01, -0.15, gain)
fizz(16.55, 1.8, 0.07)
# 19 s: final chord, tail
sub_boom(19.0, 55, 3.0, 0.8); shimmer([69, 76, 81], 19.0, 3.0, 0.07)
pad([45, 57, 60, 64, 71], 19.0, 3.0, a=0.02, r=2.6, bright=1600)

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
