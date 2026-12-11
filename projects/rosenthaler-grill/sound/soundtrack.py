"""Rosenthaler Grill reel — original 120 BPM Berlin electro beat (score as code).
Drums synthesized in numpy (punchier than GM drums), bass/lead/pad via FluidSynth (FluidR3_GM, MIT).
Run from repo root: python3 projects/rosenthaler-grill/sound/soundtrack.py  -> public/music.wav
Cue times = src/theme.ts T (seconds)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude/skills/sound-designer/scripts"))
from soundlib import *  # noqa
from scipy.signal import butter, sosfilt

DUR = 15.0
B = 0.5                      # 120 BPM
CUES = dict(sign=0.5, doner=2.0, adana=4.5, pizza=6.5, fair=8.5, reviews=10.0, welcome=13.0)
HITS = ["sign", "doner", "reviews", "welcome"]
rng = np.random.default_rng(7)

# ---------- numpy drum voices (mono -> stereo)
def st(x, pan=0.0):
    return np.stack([x * (1 - max(pan, 0)), x * (1 + min(pan, 0))], -1).astype(np.float32)

def kick(length=0.45):
    t = np.arange(int(length * SR)) / SR
    f = 48 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 7.5)
    clickn = sosfilt(butter(2, [1500, 6000], 'band', fs=SR, output='sos'), rng.standard_normal(len(t))) * np.exp(-t * 180) * 0.35
    return st(np.tanh(1.6 * (body + clickn)) * 0.9)

def clap(length=0.3):
    t = np.arange(int(length * SR)) / SR
    n = sosfilt(butter(2, [900, 5500], 'band', fs=SR, output='sos'), rng.standard_normal(len(t)))
    env = np.exp(-t * 22)
    for d in (0.0, 0.011, 0.022):  # three slaps
        env += (t >= d) * np.exp(-np.clip(t - d, 0, None) * 160) * 0.8
    return st(n * env * 0.5)

def hat(length=0.07, open_=False):
    length = 0.25 if open_ else length
    t = np.arange(int(length * SR)) / SR
    n = sosfilt(butter(2, [6000, 10500], 'band', fs=SR, output='sos'), rng.standard_normal(len(t)))
    return n * np.exp(-t * (14 if open_ else 70)) * 0.35

def crash(length=1.6):
    t = np.arange(int(length * SR)) / SR
    n = sosfilt(butter(2, [2500, 9500], 'band', fs=SR, output='sos'), rng.standard_normal((len(t), 2)), axis=0)
    return (n * (np.exp(-t * 3.2) * np.minimum(1, t / 0.002))[:, None] * 0.5).astype(np.float32)

def zap(length=0.09, f=120):
    """Neon tube buzz burst (100 Hz mains hum + harmonics, band-limited)."""
    t = np.arange(int(length * SR)) / SR
    x = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 18))
    x = sosfilt(butter(2, [150, 7000], 'band', fs=SR, output='sos'), x) * np.minimum(1, t / 0.004)
    return st(x * np.exp(-t * 12) * 0.3)

drums = np.zeros((int(DUR * SR), 2), np.float32)
nb = int(DUR / B)
for k in range(nb):
    t = k * B
    if t < 2.0:                                  # intro: muffled kick on 1 and 3 (felt, not heard)
        if k % 2 == 0: place(drums, kick(), t, -9)
        continue
    if 12.75 <= t < 13.0 or 9.5 <= t < 10.0: continue   # drum drop = breath before the hit
    place(drums, kick(), t, -1 if t < 13 else -10)
    if k % 2 == 1 and t < 13: place(drums, clap(), t, -5)
    place(drums, st(hat(), 0.25), t + B / 2, -7)            # offbeat hat
    place(drums, st(hat() * 0.6, -0.25), t + B / 4, -14)    # 16th ghost
    place(drums, st(hat() * 0.6, -0.25), t + 3 * B / 4, -14)
    if k % 4 == 3: place(drums, st(hat(open_=True), 0.2), t + B / 2, -10)
# snare-roll build into the drop (1.0 -> 1.8)
for i in range(13):
    place(drums, clap(0.12), 1.0 + i * 0.0625, -24 + i * 1.2)
drums_intro_lp = Pedalboard([LowpassFilter(400)])
nI = int(2.0 * SR); drums[:nI] = process(drums[:nI], drums_intro_lp)
for c in (4.5, 6.5, 8.5):   # a 16th-note gap in the drums before each food cut: the hit lands in space
    i0, i1 = int((c - 0.2) * SR), int(c * SR) - 1
    ramp = np.linspace(1, 0, int(0.02 * SR))[:, None]
    drums[i0:i0 + len(ramp)] *= ramp; drums[i0 + len(ramp):i1] = 0

# ---------- harmony: Am - F - C - G (i VI III VII), warm end on Fmaj7 -> C
bar = 4 * B
prog = ["A2", "F2", "C3", "G2"]
kinds = ["min", "maj", "maj", "maj"]

bass = Track("bass", GM["synth_bass"])
for k in range(int(2.0 / B), int(13.0 / B)):
    t = k * B; root = note(prog[int(t // bar) % 4])
    if round(t + B / 2, 2) not in (4.25, 6.25, 8.25):   # space before the food cuts
        bass.add(t + B / 2, B * 0.42, root, 100)        # offbeat pumping bass
    bass.add(t, B * 0.2, root - 12 + 12, 70)
for t, r in ((13.0, "F2"), (14.0, "C2")):
    bass.add(t, 1.0, note(r), 95)

lead = Track("lead", GM["saw_lead"])
motif = ["E5", "A5", "C6", "B5", "A5", "E5", "G5", "A5"]   # one motif, on 8ths
steps = [0, 1, 2, 3, 5, 6, 7]
for k in range(int((10.0 - 2.0) / (B / 2))):
    t = 2.0 + k * B / 2
    if k % 16 in (4, 12): continue                  # small gaps = groove
    if 8.5 <= t < 10.0 and k % 2: continue          # thinner under the statement
    n = note(motif[k % 8]) + (0 if int(t // bar) % 2 == 0 else -2 if k % 8 == 2 else 0)
    lead.add(t + rng.uniform(-0.006, 0.006), B * 0.35, n, 72 + 14 * (k % 2 == 0))
# reviews 10-13: lead an octave down, softer
for k in range(int(3.0 / (B / 2))):
    t = 10.0 + k * B / 2
    if k % 4 == 3: continue
    lead.add(t, B * 0.3, note(motif[k % 8]) - 12, 62)

stab = Track("stab", GM["brass"])                   # sign hit + statement words
for t in (0.5, 2.0, 8.5, 9.0, 10.0):  # 0.5 = the sign: as big as the drop
    stab.add(t, 0.22 if t != 10.0 else 0.4, chord("A3", "min") + ([69, 76] if t in (0.5, 2.0, 10.0) else []), 112 if t in (0.5, 2.0, 10.0) else 96)

pad = Track("pad", GM["warm_pad"])
for i in range(int(13.0 / bar) + 1):
    t = i * bar
    if t >= 13.0: break
    pad.add(t, min(bar, 13.0 - t) + 0.05, chord(prog[i % 4].replace("2", "3"), kinds[i % 4]), 55)
pad.add(13.0, 1.0, chord("F3", "maj7"), 90).add(14.0, 1.0, chord("C4", "add9"), 95)
pad.swell(0, 2.0, 40, 70).swell(2.0, 12.9, 70, 70).swell(13.0, 13.6, 90, 115).swell(14.4, 15.0, 115, 20)

keys = Track("keys", GM["epiano"])                  # the warm welcome
keys.add(13.0, 1.0, chord("F4", "maj7"), 80).add(14.0, 1.0, chord("C5", "add9"), 85)
for k, n in enumerate(["C5", "E5", "G5", "C6"]):
    keys.add(14.0 + k * 0.125, 0.8, note(n), 60 + 6 * k)

music_stems = {tr.name: tr.render(DUR) for tr in (bass, lead, stab, pad, keys)}
music_stems["drums"] = drums

# ---------- SFX
sfx = np.zeros_like(drums)
for t in (0.1, 0.2, 0.3):                 # neon tube flickers (frames 3, 6, 9)
    place(sfx, zap(), t, -16)
place(sfx, zap(0.4), CUES["sign"], -9)            # tube catches
place(sfx, impact(1.2, weight=0.35, bright=1.3), CUES["sign"], -12)
place(sfx, zap(0.12, 150), 1.0, -20)               # "24h" lights
end_at(sfx, riser(1.0, 300, 7000), CUES["doner"] - 0.15, -28)
for c, g in (("sign", -9), ("doner", -5), ("reviews", -10)):
    place(sfx, crash(), CUES[c], g)
end_at(sfx, riser(0.5, 400, 6000), CUES["reviews"] - 0.08, -24)
place(sfx, impact(2.0, weight=0.5, bright=1.4), CUES["doner"], -4)
for c in ("adana", "pizza", "fair"):
    place(sfx, whoosh(0.5, 400, 6000), CUES[c] - 0.5 * 0.55, -16)
    place(sfx, impact(0.6, weight=0.2, bright=1.5), CUES[c], -6)
    place(sfx, crash(0.9), CUES[c], -12)
for t in (11.0, 12.0):   # quote and 24h land on these beats
    place(sfx, impact(0.5, weight=0.1, bright=1.4), t, -15)
place(sfx, impact(1.5, weight=0.3, bright=1.2), CUES["reviews"], -9)
end_at(sfx, reverse_swell(1.0), CUES["welcome"], -18)
place(sfx, impact(1.5, weight=0.25, bright=0.9), CUES["welcome"], -12)
place(sfx, shimmer(2.0), CUES["welcome"] + 0.5, -18)

# ---------- mix
eq = dict(
    bass=Pedalboard([HighpassFilter(35), LowpassFilter(2500), Compressor(-18, 4, 3, 80)]),
    lead=Pedalboard([HighpassFilter(300), LowpassFilter(7000), PeakFilter(3000, 2.5, 1.0)]),
    stab=Pedalboard([HighpassFilter(200), PeakFilter(1800, 3, 1.0)]),
    pad=Pedalboard([HighpassFilter(150), HighShelfFilter(6000, -3)]),
    keys=Pedalboard([HighpassFilter(150), PeakFilter(2500, 2, 1.0)]),
    drums=Pedalboard([HighpassFilter(28), Compressor(-12, 3, 3, 100)]),
)
level_db = dict(bass=2, lead=2, stab=0, pad=-3, keys=3, drums=-12)
MUSIC_DB = float(os.environ.get("MUSIC_DB", 12))
music = np.zeros_like(sfx)
for name, x in music_stems.items():
    y = process(x, eq[name]) * 10 ** ((level_db[name] + MUSIC_DB) / 20)
    music_stems[name] = y; music += y
# sidechain pump: synths duck under each kick (the Berlin bounce)
kick_env = np.zeros(len(music), np.float32)
for k in range(int(2.0 / B), int(13.0 / B)):
    i = int(k * B * SR); n = int(0.22 * SR)
    kick_env[i:i + n] = np.maximum(kick_env[i:i + n], np.linspace(1, 0, n) ** 1.5)
synth = music - music_stems["drums"]
music = music_stems["drums"] + synth * (1 - 0.45 * kick_env)[:, None]
music = room(music, size=0.45, wet=0.12)
music = duck(music, sfx, depth_db=3)
sfx_wet = room(soft_clip(sfx, 8), size=0.4, wet=0.1)
for k in HITS:
    suck_out(music, CUES[k], 0.18, depth_db=7, fade=0.25)
for c in ("adana", "pizza", "fair"):
    suck_out(music, CUES[c], 0.15, depth_db=8, fade=0.2)
mix = master(music + sfx_wet, lufs=-14.0, tp=-1.5)   # headroom: the AAC encode adds about 0.3 dB
nf = int(0.5 * SR); mix[-nf:] *= np.linspace(1, 0, nf)[:, None]

for name, x in music_stems.items():
    write(os.path.join(HERE, "stems", f"{name}.wav"), x)
write(os.path.join(HERE, "stems", "sfx.wav"), sfx_wet)
out = os.path.join(HERE, "..", "public", "music.wav")
write(out, mix)
print("wrote", os.path.normpath(out))
