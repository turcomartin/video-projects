"""Turkish Airlines "The world is closer": sound design as code (no music, per the Director's card).
0-5 s soft air. 5.0 s soft pulse (Istanbul lights up). 5-15 s engines build. 15.0 s hard cut to silence.
15.5 s one soft chime (the hit), tail to 20 s.
Run from the repo root: python3 projects/turkish-airlines/sound/soundtrack.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude/skills/sound-designer/scripts"))
from soundlib import *  # noqa
from soundlib import _sweep_filter, _pan, _t

DUR = 20.0
CUES = dict(ist=5.0, cut=15.0, chime=15.5)     # same numbers as src/theme.ts
HITS = ["chime"]
N = int(DUR * SR); t = _t(N)
rng = np.random.default_rng(7)

def noise(n):  # band-limited (under 11 kHz: no intersample spikes)
    return signal.sosfilt(signal.butter(4, 11000, "lowpass", fs=SR, output="sos"), rng.standard_normal(n))

def seg(t0, t1):
    return int(t0 * SR), int(t1 * SR)

# ---- air (0-7 s): soft wind, slow swells
air = np.zeros((N, 2), np.float32)
i0, i1 = seg(0, 7.5); n = i1 - i0; tt = _t(n)
for ch, ph in ((0, 0.0), (1, 1.7)):
    w = _sweep_filter(noise(n), 350, 900, "bandpass", q=0.8)
    env = (0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * tt + ph)) * np.minimum(1, tt / 0.12) * np.clip((7.5 - tt) / 2.5, 0, 1)
    air[i0:i1, ch] = w * env * 0.35
# low space tone under the air
air[i0:i1] += _pan(np.sin(2 * np.pi * 55 * tt) * 0.05 * np.minimum(1, tt / 0.5) * np.clip((7.5 - tt) / 2.5, 0, 1), 0)

# ---- engines (5-15 s): rumble + roar + turbine whine, all on one build curve
eng = np.zeros((N, 2), np.float32)
i0, i1 = seg(CUES["ist"], CUES["cut"]); n = i1 - i0; u = _t(n) / (CUES["cut"] - CUES["ist"])
build = (0.12 + 0.88 * u ** 1.8) * np.minimum(1, _t(n) / 0.4)
rumble = signal.sosfilt(signal.butter(2, 140, "lowpass", fs=SR, output="sos"), noise(n)) * 2.2
roarL = _sweep_filter(noise(n), 400, 2400, "bandpass", q=0.6)
roarR = _sweep_filter(noise(n), 420, 2500, "bandpass", q=0.6)
f = 700 * (3.2) ** u                                   # whine rises 700 -> 2240 Hz
ph = 2 * np.pi * np.cumsum(f * (1 + 0.003 * np.sin(2 * np.pi * 5.5 * _t(n)))) / SR
whine = (np.sin(ph) + 0.35 * np.sin(1.5 * ph) + 0.15 * np.sin(2 * ph)) * 0.06 * (0.3 + 0.7 * u)
eng[i0:i1, 0] = (rumble + roarL * 0.9 + whine) * build
eng[i0:i1, 1] = (rumble + roarR * 0.9 + whine) * build
nf = int(0.004 * SR); eng[i1 - nf:i1] *= np.linspace(1, 0, nf)[:, None]   # hard cut, 4 ms (no click)
eng[i1:] = 0

# ---- pulse at 5.0 s: Istanbul lights up
sfx = np.zeros((N, 2), np.float32)
place(sfx, impact(1.6, weight=0.5, bright=0.4), CUES["ist"], -14)

# ---- the chime at 15.5 s: one soft bell (E5), inharmonic partials, long tail
n = int(4.4 * SR); tt = _t(n); f0 = 659.25
bell = sum(a * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt * d) for r, a, d in
           [(0.5, 0.35, 0.9), (1.0, 1.0, 1.2), (2.0, 0.35, 2.0), (2.76, 0.22, 3.2), (4.07, 0.10, 5.0), (5.4, 0.05, 7.0)])
bell *= np.minimum(1, tt / 0.003) * np.clip((4.4 - tt) / 0.8, 0, 1)
chime = room(_pan(bell * 0.75, 0.0), size=0.85, wet=0.35, damp=0.4)
place(sfx, chime, CUES["chime"])

# ---- mix
air = process(air, Pedalboard([HighpassFilter(40)]))
eng = process(eng, Pedalboard([HighpassFilter(30)]))
mix = air * 10 ** (8 / 20) + eng * 10 ** (-1 / 20) + soft_clip(sfx, 3)
ic = int(CUES["cut"] * SR); mix[ic:int(CUES["chime"] * SR)] = 0         # silence 15.0-15.5 s
out = master(mix, lufs=-14.0, tp=-1.0)
ic2 = int(CUES["chime"] * SR); out[ic:ic2] = 0
os.makedirs(os.path.join(HERE, "stems"), exist_ok=True)
for name, x in (("air", air), ("engines", eng), ("sfx", sfx)):
    write(os.path.join(HERE, "stems", name + ".wav"), x)
write(os.path.join(HERE, "..", "public", "music.wav"), out)
print("ok", true_peak_db(out))
