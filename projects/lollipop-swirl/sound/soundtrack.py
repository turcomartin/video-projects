"""Lollipop swirl soundtrack (8 s): a music-box waltz that speeds up, a breath, then one bright pop.
Score as code (FluidSynth, FluidR3_GM, MIT), SFX synthesized, master -14 LUFS / -1 dBTP.

Run from anywhere:  python3 projects/lollipop-swirl/sound/soundtrack.py
Check: analyze_audio.py public/music.wav --hits 6.0 --cues 0.1,6.0
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude/skills/sound-designer/scripts"))
from soundlib import *  # noqa

# ---- 1. Cues (seconds), same as src/theme.ts
DUR = 8.0
BPM = 120; B = 60 / BPM; BAR = 3 * B            # 3/4 waltz, one bar = 1.5 s, the cut (6 s) = bar 5
CUES = dict(pop_in=0.1, cut=6.0)
HITS = ["cut"]

# ---- 2. Score. Key: C major. Hypnotic: the same arpeggio shape, every bar. C - Am - F - G, then C.
prog = [chord("C4", "maj"), chord("A3", "min"), chord("F3", "maj", 1), chord("G3", "sus4")]
mbox = Track("musicbox", 10)
for i, ch in enumerate(prog):
    lo, mid, hi = ch[0] + 12, ch[1] + 12, ch[2] + 12
    shape = [lo, mid, hi, lo + 12, hi, mid]
    t0 = i * BAR
    if i < 2:                                       # 8ths: calm
        for k, p in enumerate(shape):
            t = t0 + 0.25 + k * B / 2
            if t < t0 + BAR: mbox.add(t, 0.6, p, vel=78 + 10 * (k == 0) - 4 * (k % 2))
    else:                                           # 16ths: the pull gets faster
        steps = 12                                  # no gap: the notes run up into the pop
        for k in range(steps):
            p = (shape + [hi + 12, lo + 24])[k % 8] if i == 3 else shape[k % 6]
            mbox.add(t0 + k * B / 4, 0.4, p, vel=72 + int(12 * k / steps) - 3 * (k % 2) - (18 if i == 3 and k >= 8 else 0))
mbox.add(CUES["cut"] + 0.03, 1.9, [note("C6"), note("E6"), note("G6")], vel=96)   # resolution on the pop
mbox.add(CUES["cut"] + 0.55, 1.4, note("C7"), vel=70)

pad = Track("pad", GM["halo_pad"])
for i, ch in enumerate(prog):
    pad.add(i * BAR, BAR + (0.35 if i == 3 else 0.05), ch, vel=70)   # the last chord overlaps the cut
pad.add(CUES["cut"], DUR - CUES["cut"], chord("C4", "add9"), vel=80)
pad.swell(0, 3.0, 40, 70).swell(3.0, CUES["cut"], 70, 85).swell(CUES["cut"], DUR, 85, 20)

bass = Track("bass", GM["harp"])                    # soft harp roots, not a bass drop (card: no harsh sounds)
for i, ch in enumerate(prog):
    bass.add(i * BAR, BAR, ch[0] - 12, vel=70)
bass.add(CUES["cut"], 2.0, note("C3"), vel=80)

music_stems = {tr.name: tr.render(DUR) for tr in (mbox, pad, bass)}


# ---- 3. SFX
def pop(f0=1100, f1=320, length=0.09, bright=1.0):
    """A candy pop: a fast falling sine plus a short band-limited click."""
    n = int(length * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 60)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45)
    nz = signal.sosfilt(signal.butter(2, [1500, 7000], "bandpass", fs=SR, output="sos"), np.random.default_rng(3).standard_normal(n))
    x = body + 0.35 * bright * nz * np.exp(-t * 400)
    return np.stack([x, x], 1).astype(np.float32) / np.abs(x).max()


sfx = np.zeros((int(DUR * SR), 2), np.float32)
place(sfx, pop(900, 300, 0.08, 0.6), CUES["pop_in"], -12)          # the hook: soft
end_at(sfx, reverse_swell(1.4), CUES["cut"] - 0.02, -24)           # build flows into the pop
place(sfx, pop(1500, 420, 0.12, 1.0), CUES["cut"], -1)            # THE bright pop
place(sfx, shimmer(2.0, root=88), CUES["cut"] + 0.02, -15)

# ---- 4. Mix
eq = dict(
    musicbox=Pedalboard([HighpassFilter(250), HighShelfFilter(6000, 1.5)]),
    pad=Pedalboard([HighpassFilter(150), PeakFilter(400, -2, 1.0)]),
    bass=Pedalboard([HighpassFilter(60), LowpassFilter(3000)]),
)
level_db = dict(musicbox=1, pad=8, bass=4)
MUSIC_DB = float(os.environ.get("MUSIC_DB", 12))
music = np.zeros_like(sfx)
for name, x in music_stems.items():
    y = process(x, eq[name]) * 10 ** ((level_db[name] + MUSIC_DB) / 20)
    music_stems[name] = y; music += y
music = room(music, size=0.8, wet=0.28)
music = duck(music, sfx, depth_db=3)
sfx_wet = room(soft_clip(sfx, 3), size=0.5, wet=0.15)
for k in HITS:
    # a short, soft dip (not silence): the pop still stands out, the flow stays
    suck_out(music, CUES[k], 0.2, depth_db=7, fade=0.3)
mix = master(music + sfx_wet, lufs=-14.0, tp=-1.0)
nf = int(0.6 * SR); mix[-nf:] *= np.linspace(1, 0, nf)[:, None]

for name, x in music_stems.items():
    write(os.path.join(HERE, "stems", f"{name}.wav"), x)
write(os.path.join(HERE, "stems", "sfx.wav"), sfx_wet)
out = os.path.join(HERE, "..", "public", "music.wav")
write(out, mix)
print("wrote", os.path.normpath(out))
