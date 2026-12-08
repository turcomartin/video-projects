"""VOLEURS heist soundtrack. Pure numpy synthesis, no samples.
Run: python3 music/compose.py  ->  public/music.wav
Grid: 120 BPM, one beat = 0.5 s = 15 frames at 30 fps."""
import numpy as np, wave, os

SR = 44100
DUR = 25.0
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


# Cue times in seconds. Keep in step with src/theme.ts (T) and 3d/scene.py (SHOTS).
GLOVE, HEIST, ALARM, UNCAP, CLICK, TWIST, LIPS, EVID, END = 3.0, 6.5, 8.7, 9.5, 9.97, 12.0, 16.0, 20.5, 22.5

def heartbeat(start, gain=0.55):
    kick(start, gain); kick(start + 0.16, gain * 0.6)

def click(start, gain=0.5):
    n = int(0.03 * SR); x = rng.standard_normal(n); x = x - lowpass(x, 3000)
    place(x * np.exp(-np.arange(n) / SR * 260), start, 0.1, gain)
    n2 = int(0.12 * SR); t = np.arange(n2) / SR
    place(np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 60) * 0.5, start, 0.1, gain)   # metal ring

def hum(start, length, gain=0.03):
    n = int(length * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t) + 0.15 * np.sin(2 * np.pi * 3520 * t)
    place(x * env(n, 0.8, 0.5), start, 0, gain)

def alarm(start, length, gain=0.06):
    n = int(length * SR); t = np.arange(n) / SR
    f = np.where((t * 1.5) % 1 < 0.5, 880, 740)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)); x = lowpass(x, 2500)
    place(x * env(n, 0.02, 0.3), start, 0.2, gain); place(x * env(n, 0.02, 0.3), start + 0.18, -0.2, gain * 0.5)

def bass(m, start, length, gain=0.35):
    n = int(length * SR); t = np.arange(n) / SR
    x = lowpass(saw(hz(m), n) + 0.6 * np.sin(2 * np.pi * hz(m) * t), 260) * env(n, 0.01, 0.25)
    place(x, start, 0, gain)

# D minor, slow and low: Dm, Bb, Gm, A
Dm, Bb, Gm, A_ = [50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 49, 52]

# 0-3 vault: drone, laser hum, slow heartbeat
pad([38, 45], 0.0, 6.6, a=1.0, r=1.0, bright=350); hum(0.0, 9.0)
for b in range(0, 6, 2): heartbeat(b * BEAT + 0.2, 0.45)
# 3-6.5 glove: ticking clock, heartbeat, tension rises
for b in range(6, 13):
    tick(b * BEAT, 0.10, 0.3); tick(b * BEAT + 0.25, 0.05, -0.3)
    if b % 2 == 0: heartbeat(b * BEAT + 0.2, 0.5)
riser(4.6, 6.45, 0.15)
# 6.5 heist: low hit, faster pulse
sub_boom(HEIST, 45, 2.0, 0.7)
for b in range(13, 17): kick(b * BEAT, 0.55); tick(b * BEAT + 0.25, 0.12)
pad(Dm, HEIST, 2.2, a=0.1, r=0.4, bright=700)
# 8.7 alarm, then silence before the click
sub_boom(ALARM, 40, 1.0, 0.8); alarm(ALARM, UNCAP - ALARM + 0.1)
click(CLICK, 0.6)
# 10.5-12: bass comes back, slow and sexy (half-time)
bass(38, 10.5, 1.4, 0.3)
# 12-20.5 twist + lips: groove (half-time kick, snaps, bass, plucks)
sub_boom(TWIST, 45, 2.5, 0.9); shimmer([74, 81, 86], TWIST, 3.0, 0.05)
prog = [Dm, Bb, Gm, A_]
for bar in range(4):
    s = TWIST + bar * 2.0; ch = prog[bar]
    pad(ch, s, 2.0, a=0.1, r=0.5, bright=900)
    bass(ch[0] - 12, s, 0.9); bass(ch[0] - 12, s + 1.25, 0.6, 0.25)
    kick(s, 0.7); kick(s + 1.25, 0.5)
    for b in (0.5, 1.5): tick(s + b, 0.18, 0.15)          # snaps on 2 and 4
    for k in range(4): pluck(ch[k % 3] + 24, s + 0.25 + k * 0.5, 0.07, -0.4 if k % 2 else 0.4)
shimmer([77, 81, 86], LIPS, 4.0, 0.05)
# 20.5 evidence: drop to heartbeat + distant alarm
pad([38, 45, 53], EVID, 2.2, a=0.05, r=0.6, bright=500); alarm(EVID, 1.9, 0.025)
heartbeat(EVID + 0.1, 0.5); heartbeat(EVID + 1.1, 0.4)
riser(21.4, 22.45, 0.18)
# 22.5 end card: final hit, chord, tail
sub_boom(END, 45, 2.5, 0.9); shimmer([74, 81, 86], END, 2.5, 0.07)
pad([38, 50, 53, 57, 62], END, 2.5, a=0.02, r=2.2, bright=1200)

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
mix = np.tanh(mix * 1.4); mix /= np.max(np.abs(mix)) / 0.89; mix *= 10 ** (-4.1 / 20)   # about -14 LUFS
out = os.path.join(os.path.dirname(__file__), '..', 'public', 'music.wav')
os.makedirs(os.path.dirname(out), exist_ok=True)
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote', os.path.abspath(out))
