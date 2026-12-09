"""Original soundtrack: score as code, rendered with FluidSynth (FluidR3_GM, MIT), SFX
synthesized, mixed with pedalboard, mastered to -14 LUFS / -1 dBTP.

Copy to projects/<name>/sound/soundtrack.py, then edit CUES, the score and the SFX.
Run from the repo root:  python3 projects/<name>/sound/soundtrack.py
Writes: public/music.wav (master) and sound/stems/*.wav (for a remix and for review).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude/skills/sound-designer/scripts"))
from soundlib import *  # noqa

# ---- 1. Cues: copy these from the shot list / theme.ts (seconds). The music follows the picture.
DUR = 20.0
BPM = 96
B = 60 / BPM                       # one beat in seconds
CUES = dict(open=0.3, cut1=5.0, hit=10.0, cut2=15.0, end=17.5)
HITS = ["hit"]                     # strong sync points; the others are soft cues
# Check: analyze_audio.py public/music.wav --hits 10 --cues 0.3,5,15,17.5

# ---- 2. Score (one Track = one stem). Key: D minor. Progression: Dm - Bb - F - C
prog = [chord("D3", "min"), chord("Bb2", "maj"), chord("F3", "maj"), chord("C3", "sus2")]
bar = 4 * B

strings = Track("strings", GM["slow_strings"])
for i in range(int(DUR / bar)):
    strings.add(i * bar, bar + 0.1, prog[i % 4], vel=70)
# Leave room for the hit: the build stays under full level. The hit is loud by contrast,
# not by peak (the -1 dBTP ceiling is the same for both).
strings.swell(0.0, CUES["cut1"], 20, 80).swell(CUES["cut1"], CUES["hit"] - 0.05, 60, 95)
strings.swell(CUES["hit"], CUES["hit"] + 0.4, 115, 85).swell(CUES["end"], DUR, 90, 10)

basses = Track("basses", GM["contrabass"])
for i in range(int(DUR / bar)):
    basses.add(i * bar, bar, prog[i % 4][0] - 12, vel=80)

piano = Track("piano", GM["piano"])
motif = [note(n) for n in ("D5", "F5", "A5", "G5", "F5", "E5", "D5", "A4")]
for k, p in enumerate(motif * 2):
    t = CUES["open"] + k * B
    if t < CUES["hit"] - B:
        piano.add(t, B * 0.9, p, vel=60 + 10 * (k % 2))

horns = Track("horns", GM["french_horn"])
horns.add(CUES["hit"], 2 * bar, chord("D3", "power"), vel=100).swell(CUES["hit"], CUES["hit"] + 2 * bar, 127, 60)

drums = Track("drums", drums=True)
for k in range(int((CUES["cut2"] - CUES["hit"]) / B)):
    t = CUES["hit"] + k * B
    drums.hit(t, "kick", 110 if k % 4 == 0 else 85)
    if k % 2 == 1:
        drums.hit(t, "snare", 70)
drums.hit(CUES["hit"], "crash", 120)

timp = Track("timpani", GM["timpani"])
for k in range(8):  # roll into the hit
    timp.add(CUES["hit"] - 1.0 + k * 0.125, 0.12, note("D2"), 50 + 9 * k)

music_stems = {tr.name: tr.render(DUR) for tr in (strings, basses, piano, horns, drums, timp)}

# ---- 3. SFX (each on a cue)
sfx = np.zeros((int(DUR * SR), 2), np.float32)
# A whoosh peaks ON the cut (peak at 55 % of its length). A riser ends 0.25 s BEFORE a hit (the breath).
place(sfx, whoosh(0.7), CUES["cut1"] - 0.7 * 0.55, -16)
end_at(sfx, riser(3.0), CUES["hit"] - 0.25, -20)   # quieter than the hit: contrast
place(sfx, impact(3.0, weight=0.6), CUES["hit"], -2)   # less sub = less limiter pumping
place(sfx, sub_drop(2.0), CUES["hit"], -16)
end_at(sfx, reverse_swell(1.2), CUES["cut2"], -18)
place(sfx, whoosh(0.6, 500, 6000, (0.6, -0.6)), CUES["cut2"] - 0.6 * 0.55, -18)
place(sfx, shimmer(3.0), CUES["end"], -14)

# ---- 4. Mix: EQ per stem, one shared room, the music ducks under the SFX
eq = dict(
    strings=Pedalboard([HighpassFilter(120), PeakFilter(300, -2, 1.0), HighShelfFilter(8000, 2.0)]),
    basses=Pedalboard([HighpassFilter(35), LowpassFilter(4000)]),
    piano=Pedalboard([HighpassFilter(150), PeakFilter(3000, 2, 1.0)]),
    horns=Pedalboard([HighpassFilter(80), PeakFilter(500, -2, 1.0)]),
    drums=Pedalboard([HighpassFilter(30), Compressor(-14, 3, 5, 120)]),
    timpani=Pedalboard([HighpassFilter(40)]),
)
# Start from these and set them by ear AND by the stem table of analyze_audio.py --stems:
# the lead (here the piano) should be within about 6 LU of the loudest music stem.
level_db = dict(strings=0, basses=0, piano=12, horns=-2, drums=2, timpani=0)
# FluidSynth stems come out quiet (about -30 dBFS RMS). MUSIC_DB lifts all music stems so the
# music leads and the SFX are accents. Check with --stems: the loudest music stems near the SFX RMS.
MUSIC_DB = float(os.environ.get("MUSIC_DB", 12))
music = np.zeros_like(sfx)
for name, x in music_stems.items():
    y = process(x, eq[name]) * 10 ** ((level_db[name] + MUSIC_DB) / 20)
    music_stems[name] = y
    music += y
music = room(music, size=0.75, wet=0.22)
music = duck(music, sfx, depth_db=4)
sfx_wet = room(soft_clip(sfx, 9), size=0.5, wet=0.12)   # clip the peaks, keep the punch
for k in HITS:  # the breath before each hit
    suck_out(music, CUES[k], 0.25); suck_out(sfx_wet, CUES[k], 0.25)
mix = master(music + sfx_wet, lufs=-14.0, tp=-1.0)

# fade the last 0.4 s so the end is clean
nf = int(0.4 * SR); mix[-nf:] *= np.linspace(1, 0, nf)[:, None]

for name, x in music_stems.items():
    write(os.path.join(HERE, "stems", f"{name}.wav"), x)
write(os.path.join(HERE, "stems", "sfx.wav"), sfx_wet)
out = os.path.join(HERE, "..", "public", "music.wav")
write(out, mix)
print("wrote", os.path.normpath(out), "cues:", ",".join(str(v) for v in CUES.values()))
