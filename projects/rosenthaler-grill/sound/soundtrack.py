"""Rosenthaler Grill reel — original 120 BPM Berlin techno with subtle Turkish fusion (Hijaz, saz-like pluck, darbuka) (score as code).
Drums synthesized in numpy (punchier than GM drums), bass/chords/pad via FluidSynth (FluidR3_GM, MIT).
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

def rim(length=0.06):
    t = np.arange(int(length * SR)) / SR
    x = np.sin(2 * np.pi * 1700 * t) * 0.6 + sosfilt(butter(2, [1500, 5000], 'band', fs=SR, output='sos'), rng.standard_normal(len(t))) * 0.5
    return x * np.exp(-t * 90) * 0.5

def doum(length=0.35):
    """Darbuka low stroke: pitched membrane (220 -> 105 Hz) + soft slap."""
    t = np.arange(int(length * SR)) / SR
    f = 105 + 115 * np.exp(-t * 40)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    x += sosfilt(butter(2, [300, 2000], 'band', fs=SR, output='sos'), rng.standard_normal(len(t))) * np.exp(-t * 120) * 0.3
    return x * 0.7

def tek(length=0.12, f0=1250):
    """Darbuka rim stroke: bright ring + crack."""
    t = np.arange(int(length * SR)) / SR
    x = np.sin(2 * np.pi * f0 * t) * np.exp(-t * 45) * 0.5
    x += sosfilt(butter(2, [2000, 7000], 'band', fs=SR, output='sos'), rng.standard_normal(len(t))) * np.exp(-t * 90) * 0.6
    return x * 0.6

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
    if k % 2 == 0: place(drums, st(rim(), -0.3), t + 3 * B / 4, -12)
# darbuka, maqsum rhythm (D T . T D . T .) in 8ths, with ghost 'ka' 16ths; 2-13 s, softer under the claim
MAQSUM = [(0, "D"), (1, "T"), (3, "T"), (4, "D"), (6, "T")]
for bi in range(int(2.0 / (4 * B)), int(13.0 / (4 * B)) + 1):
    t0 = bi * 4 * B
    for e8, stroke in MAQSUM:
        t = t0 + e8 * B / 2
        if not (2.0 <= t < 12.75) or 9.5 <= t < 10.0: continue
        g = -9 if not (8.5 <= t < 10.0) else -14
        place(drums, st(doum() if stroke == "D" else tek(), 0.15 if stroke == "D" else -0.15), t, g)
    for e16 in (3, 7, 11, 15):                        # ghost 'ka' on the last 16th of each beat
        t = t0 + e16 * B / 4
        if 2.0 <= t < 12.75 and not 9.5 <= t < 10.0:
            place(drums, st(tek(0.06, 1500) * 0.5, 0.3), t, -19)
# snare-roll build into the drop (1.0 -> 1.8)
for i in range(13):
    place(drums, clap(0.12), 1.0 + i * 0.0625, -24 + i * 1.2)
drums_intro_lp = Pedalboard([LowpassFilter(400)])
nI = int(2.0 * SR); drums[:nI] = process(drums[:nI], drums_intro_lp)
for c in (4.5, 6.5, 8.5):   # a 16th-note gap in the drums before each food cut: the hit lands in space
    i0, i1 = int((c - 0.2) * SR), int(c * SR) - 1
    ramp = np.linspace(1, 0, int(0.02 * SR))[:, None]
    drums[i0:i0 + len(ramp)] *= ramp; drums[i0 + len(ramp):i1] = 0

# ---------- harmony: A Hijaz (A Bb C# D E F G) on a dark techno base. A5 - A5 - Bb - Gm.
# Turkish colour is subtle: one short saz-like riff (call and answer), darbuka-style hand drums.
# Warm end: Bbmaj7 -> A (the Hijaz home chord, major third = warmth).
bar = 4 * B
prog = [("A2", "power"), ("A2", "power"), ("Bb2", "maj"), ("G2", "min")]
root_at = lambda t: note(prog[int(t // bar) % 4][0]) - 12           # bass register (A1 = 33)

bass = Track("bass", GM["synth_bass"])                # rolling bass: off-beat 8th + 16th pickup
for k in range(int(2.0 / B), int(13.0 / B)):
    t = k * B; r = root_at(t)
    if round(t + B / 2, 2) not in (4.25, 6.25, 8.25):   # space before the food cuts
        bass.add(t + B / 2, B * 0.3, r, 104)
        bass.add(t + 3 * B / 4, B * 0.18, r + (12 if k % 4 == 3 else 0), 84)
for t, r in ((13.0, "Bb1"), (14.0, "A1")):
    bass.add(t, 1.0, note(r), 92)

chords = Track("chords", GM["epiano"])                # dark stabs on the off-beats, 3-3-2 shape
for i in range(int(2.0 / bar), int(13.0 / bar) + 1):
    t0 = i * bar
    root, kind = prog[i % 4]
    ch = chord(root.replace("2", "3"), kind)
    for off in (0.5, 2.0, 3.5):
        t = t0 + off * B
        if 2.0 <= t < 13.0 and not (9.5 <= t < 10.0):
            chords.add(t, 0.16, ch, 80)

# saz-like riff: shamisen (bright pluck) + nylon guitar (body). A short grace note before
# the long notes imitates the slide of a saz. Call (bar 1) and answer (bar 2), then rest.
SAZ, GTR = 106, 24
saz, gtr = Track("saz", SAZ), Track("gtr", GTR)
call   = [(0.0, "A4", 0.5), (0.5, "Bb4", 0.25), (0.75, "C#5", 0.75, "D5"), (1.5, "Bb4", 0.25), (1.75, "A4", 0.75)]
answer = [(0.0, "E5", 0.5, "F5"), (0.5, "D5", 0.25), (0.75, "C#5", 0.25), (1.0, "Bb4", 0.5), (1.5, "A4", 1.0, "Bb4")]
def riff(t0, phrase, vel=96, octave=0):
    for ev in phrase:
        t, n, d = t0 + ev[0], note(ev[1]) + octave, ev[2]
        if len(ev) > 3:                                # grace: upper neighbour, 1/32 before
            for tr in (saz, gtr): tr.add(t - 0.06, 0.06, note(ev[3]) + octave, vel - 20)
        for tr in (saz, gtr): tr.add(t, d * 0.95, n, vel + int(rng.integers(-6, 6)))
riff(2.0, call); riff(4.0, answer)                    # döner
riff(6.5, call, 90)                                   # pizza (adana keeps space: just the groove)
riff(10.5, answer, 84, -12)                           # reviews: an octave down, softer
saz.add(14.0, 1.0, note("A4"), 80); gtr.add(14.0, 1.0, note("A3"), 70)   # one last note under "Willkommen"

stab = Track("stab", GM["synth_strings"])             # dark low hits: sign, drop, claim words, reviews
for t in (0.5, 2.0, 8.5, 9.0, 10.0):
    big = t in (0.5, 2.0, 10.0)
    stab.add(t, 0.35 if big else 0.2, [note("A1"), note("E2"), note("A2")] + ([note("A3"), note("C#4"), note("E4")] if big else []), 112 if big else 92)

pad = Track("pad", GM["warm_pad"])                    # dark bed under everything
for i in range(int(13.0 / bar) + 1):
    t = i * bar
    if t >= 13.0: break
    root, kind = prog[i % 4]
    pad.add(t, min(bar, 13.0 - t) + 0.05, chord(root.replace("2", "3"), kind)[:3], 50)
pad.add(13.0, 1.0, chord("Bb2", "maj7"), 86).add(14.0, 1.0, chord("A2", "add9"), 90)
pad.swell(0, 2.0, 40, 65).swell(2.0, 12.9, 60, 60).swell(13.0, 13.6, 80, 110).swell(14.4, 15.0, 110, 20)

keys = Track("keys", GM["epiano"])                    # the warm welcome: two soft chords
keys.add(13.0, 1.0, chord("Bb3", "maj7"), 96).add(14.0, 1.0, chord("A3", "add9"), 92)

music_stems = {tr.name: tr.render(DUR) for tr in (bass, chords, saz, gtr, stab, pad, keys)}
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
place(sfx, impact(1.5, weight=0.25, bright=1.1), CUES["welcome"], -7)

# ---------- mix
eq = dict(
    bass=Pedalboard([HighpassFilter(35), LowpassFilter(2500), Compressor(-18, 4, 3, 80)]),
    saz=Pedalboard([HighpassFilter(250), PeakFilter(2800, 3, 1.0), LowpassFilter(9000)]),
    gtr=Pedalboard([HighpassFilter(150), LowpassFilter(5000)]),
    chords=Pedalboard([HighpassFilter(220), LowpassFilter(3200), PeakFilter(1200, 2, 1.0)]),
    stab=Pedalboard([HighpassFilter(45), LowpassFilter(5000), PeakFilter(1500, 3, 1.0)]),
    pad=Pedalboard([HighpassFilter(150), HighShelfFilter(6000, -3)]),
    keys=Pedalboard([HighpassFilter(150), PeakFilter(2500, 2, 1.0)]),
    drums=Pedalboard([HighpassFilter(28), Compressor(-12, 3, 3, 100)]),
)
level_db = dict(bass=2, chords=-1, saz=8, gtr=0, stab=0, pad=-1, keys=8, drums=-12)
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
