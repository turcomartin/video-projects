"""Making-of film: temp track (previz). 90 s, 120 BPM (1 beat = 0.5 s = 15 frames).
Score as code (FluidSynth, FluidR3_GM, MIT), SFX synthesized, master -14 LUFS / -1 dBTP.
Run from the repo root:  python3 projects/making-of-series/sound/soundtrack.py
Cue times must match src/theme.ts (T, LAND, TICKS).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude/skills/sound-designer/scripts"))
from soundlib import *  # noqa

DUR = 90.0
BPM = 120
B = 60 / BPM
BAR = 4 * B
CH = [5 + 10 * i for i in range(7)]          # chapter starts
PROOF, END = 75.0, 85.0
WORDS = [0.3, 1.0, 1.5, 2.0, 3.0]            # open: role words, then "I had one prompt."
LAND = [c + 7 for c in CH]                    # proof number lands in each chapter
TICKS = [13, 33, 33.5, 43, 53, 53.5, 73]      # a skill joins the list
CUTS = CH[1:] + [END]
HITS = [5.0, PROOF]
# Check: analyze_audio.py public/music.wav --hits 5,75 --cues 15,25,35,45,55,65,85

# ---- score. Bright, steady: Cmaj7 - Am7 - Fmaj7 - G (one chord per bar)
prog = [chord("C3", "maj7"), chord("A2", "min7"), chord("F2", "maj7"), chord("G2", "maj")]
nb = int(DUR / BAR)

pad = Track("pad", GM["poly_pad"])
for i in range(nb):
    pad.add(i * BAR, BAR + 0.15, [n + 12 for n in prog[i % 4]], vel=64)
pad.swell(0, 5, 60, 100).swell(5, 74.8, 70, 80).swell(75, 85, 100, 95).swell(85, DUR, 95, 0)

bass = Track("bass", GM["synth_bass"])
for i in range(int((DUR - 5) / B)):
    t = 5 + i * B
    if t >= END + 2 * B:
        break
    if t < 35 and i % 2:               # half notes before ch4, then every beat
        continue
    bass.add(t, B * 0.9, prog[int(t / BAR) % 4][0] - 12, vel=92 if i % 4 == 0 else 78)
bass.add(END, 4.5, note("C2"), vel=90)

piano = Track("piano", GM["piano"])
motif = [note(n) for n in ("E5", "G5", "C6", "B5", "G5", "A5", "E5", "D5")]
starts = [0.3] + CH + [PROOF, PROOF + 4]
for s in starts:
    for k, p in enumerate(motif * (2 if s < 5 else 1)):
        t = s + k * B
        if s < 5 and t > 4.8:
            break
        piano.add(t, B * 0.85, p + (12 if s >= PROOF else 0), vel=62 + 8 * (k % 2))
piano.add(END, 4.5, [note("C5"), note("E5"), note("G5"), note("B5")], vel=70)

strings = Track("strings", GM["strings"])
for i in range(int(45 / BAR), int(END / BAR)):
    strings.add(i * BAR, BAR + 0.1, prog[i % 4], vel=70)
strings.add(END, 5, chord("C3", "maj7"), vel=72)
strings.swell(45, 74.8, 50, 90).swell(75, 85, 110, 95).swell(85, DUR, 95, 0)

brass = Track("brass", GM["brass"])
brass.add(5.0, 2 * B, chord("C4", "maj"), vel=105)
brass.add(PROOF, 2 * B, chord("C4", "maj"), vel=110)
brass.add(PROOF + 4 * BAR / 2, 2 * B, chord("G3", "maj"), vel=100)

drums = Track("drums", drums=True)
t = 5.0
while t < END:
    k = round((t - 5) / B)
    drums.hit(t, "kick", 108 if k % 4 == 0 else 84)
    if t >= 15:
        drums.hit(t + B / 2, "closed_hat", 58)
    if t >= 55 and k % 2 == 1:
        drums.hit(t, "clap", 80)
    if t >= 55:
        drums.hit(t + B / 4, "closed_hat", 40)
    t += B
for h in HITS + [END]:
    drums.hit(h, "crash", 118)

music_stems = {tr.name: tr.render(DUR) for tr in (pad, bass, piano, strings, brass, drums)}

# ---- SFX
sfx = np.zeros((int(DUR * SR), 2), np.float32)
for w in WORDS:
    place(sfx, click(2600), w, -17)
end_at(sfx, riser(2.2), 5.0 - 0.2, -20)
place(sfx, impact(2.5, weight=0.5, bright=1.4), 5.0, -3)
for c in CUTS:
    place(sfx, whoosh(0.6, 400, 5000), c - 0.6 * 0.55, -18)
for l in LAND:
    place(sfx, impact(1.2, weight=0.25, bright=1.6), l, -13)
for tk in TICKS:
    place(sfx, click(3400, 0.05), tk, -12)
end_at(sfx, riser(2.25), PROOF - 0.25, -20)
place(sfx, impact(3.0, weight=0.5, bright=1.5), PROOF, -2)
place(sfx, sub_drop(1.5), PROOF, -18)
for k in range(8):                                  # 8 tiles land in the proof mosaic
    place(sfx, click(1800 + 150 * k, 0.05), 79 + k * B, -16)
place(sfx, shimmer(4.5), END, -14)

# ---- mix
eq = dict(
    pad=Pedalboard([HighpassFilter(150), HighShelfFilter(7000, 1.5)]),
    bass=Pedalboard([HighpassFilter(35), LowpassFilter(3000)]),
    piano=Pedalboard([HighpassFilter(180), PeakFilter(3000, 2.5, 1.0)]),
    strings=Pedalboard([HighpassFilter(130), PeakFilter(300, -2, 1.0)]),
    brass=Pedalboard([HighpassFilter(100), PeakFilter(1500, 2, 1.0)]),
    drums=Pedalboard([HighpassFilter(45), Compressor(-14, 3, 5, 120)]),
)
level_db = dict(pad=-2, bass=-4, piano=10, strings=-1, brass=0, drums=1)
MUSIC_DB = float(os.environ.get("MUSIC_DB", 12))
music = np.zeros_like(sfx)
for name, x in music_stems.items():
    y = process(x, eq[name]) * 10 ** ((level_db[name] + MUSIC_DB) / 20)
    music_stems[name] = y
    music += y
music = room(music, size=0.7, wet=0.2)
music = duck(music, sfx, depth_db=4)
sfx_wet = room(soft_clip(sfx, 8), size=0.5, wet=0.12)
for h in HITS:  # a dip, not a hole
    suck_out(music, h, 0.2, depth_db=7, fade=0.3)
mix = master(music + sfx_wet, lufs=-14.0, tp=-1.0)
nf = int(0.5 * SR); mix[-nf:] *= np.linspace(1, 0, nf)[:, None]

for name, x in music_stems.items():
    write(os.path.join(HERE, "stems", f"{name}.wav"), x)
write(os.path.join(HERE, "stems", "sfx.wav"), sfx_wet)
out = os.path.join(HERE, "..", "public", "music.wav")
write(out, mix)
print("wrote", os.path.normpath(out))
