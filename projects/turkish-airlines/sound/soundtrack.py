"""Turkish Airlines "Continent by continent" (card v2): original modern cinematic score.
Piano motif + pulse that builds per continent; breath; big hit at 14.0 s (full network); motif again on the logo.
120 BPM: 1 beat = 0.5 s, all cues on beats. Run from the repo root:
  python3 projects/turkish-airlines/sound/soundtrack.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude/skills/sound-designer/scripts"))
from soundlib import *  # noqa
from pedalboard import PeakFilter, HighShelfFilter

DUR = 20.0
B = 0.5
CUES = dict(eu=2.0, as_=5.0, af=8.0, am=11.0, hit=14.0, logo=15.0)   # = src/theme.ts
HITS = ["hit"]

# Key: B minor -> D major at the hit. One chord per 2 s bar from 2 s: Bm G D A | Bm G
BARS = [chord("B2", "min"), chord("G2", "maj"), chord("D3", "maj"), chord("A2", "maj"), chord("B2", "min"), chord("G2", "maj")]
def bar_chord(t): return BARS[min(len(BARS) - 1, int((t - 2.0) // 2))] if t >= 2 else chord("B2", "min")

# ---- piano motif (8ths). Shape: up a fifth, step down, leap up: a "take-off" figure.
MOTIF = ["B4", "F#5", "E5", "D5", "B5", "A5", "F#5", "E5"]   # one 2 s bar
piano = Track("piano", GM["piano"])
for k, n in enumerate(MOTIF):                                   # hook 0-2 s: motif alone
    piano.add(0.02 + k * 0.25, 0.3, note(n), 72 + (8 if k in (0, 4) else 0))
# continents: arpeggios of the bar chord, motif top note every bar, louder bar by bar
t = 2.0
while t < CUES["hit"] - 0.5:
    c = bar_chord(t); tones = [c[0] + 12, c[1] + 12, c[2] + 12, c[0] + 24]
    i = int((t - 2.0) / 0.25)
    piano.add(t, 0.28, tones[i % 4], 62 + int(3 * (t - 2)))
    if i % 8 == 0: piano.add(t, 0.9, c[2] + 24, 80)            # top note on each bar
    t += 0.25
# logo: the motif once more, slower, then D major add9 held
for k, n in enumerate(["B4", "F#5", "E5", "D5", "B5", "A5"]):
    piano.add(CUES["logo"] + 0.05 + k * 0.42, 0.6, note(n), 74 + (10 if k == 4 else 0))
piano.add(CUES["logo"] + 2.6, 2.4, [note("D3"), note("A3"), note("E4"), note("F#4"), note("D5")], 70)

# ---- pulse: synth bass 8ths from Europe, more energy each continent
bass = Track("bass", GM["synth_bass"])
t = CUES["eu"]
while t < CUES["hit"] - 0.25:
    r = bar_chord(t)[0] - 12
    bass.add(t, 0.22, r, 70 + int(4 * (t - 2)))
    t += 0.25 if t >= CUES["af"] else 0.5
bass.add(CUES["hit"], 1.2, note("D1"), 120)

# ---- strings pad: from Asia, swell to the hit, D major on the hit
strings = Track("strings", GM["strings"])
t = 4.0
while t < CUES["hit"]:
    strings.add(t, 2.0, [p + 12 for p in bar_chord(t)], 80); t += 2.0
strings.swell(CUES["as_"], CUES["hit"] - 0.3, 40, 95)
strings.add(CUES["hit"], 1.8, [note("D3"), note("A3"), note("D4"), note("F#4"), note("A4")], 110).swell(CUES["hit"], CUES["logo"], 127, 30)
pad = Track("pad", GM["warm_pad"])
pad.add(CUES["logo"], 5.0, [note("D3"), note("A3"), note("E4")], 60).swell(CUES["logo"], DUR, 70, 0)

brass = Track("brass", GM["brass"])
brass.add(CUES["hit"], 1.2, [note("D3"), note("A3"), note("D4")], 115).swell(CUES["hit"], CUES["hit"] + 1.2, 127, 40)

# ---- drums: kick from Asia, claps from Africa, toms + 16th hats on the Americas
drums = Track("drums", drums=True)
t = CUES["as_"]
while t < CUES["hit"] - 0.25:
    k = int(round((t - CUES["as_"]) / B))
    drums.hit(t, "kick", 100 if k % 2 == 0 else 80)
    if t >= CUES["af"] and k % 2 == 1: drums.hit(t, "clap", 85)
    if t >= CUES["am"]:
        for s in (0, 0.125, 0.25, 0.375): drums.hit(t + s, "closed_hat", 35 + int(8 * (t - 11)))
    t += B
for k in range(8): drums.hit(CUES["hit"] - 1.5 + k * 0.125, ["low_tom", "mid_tom", "high_tom"][k % 3], 55 + 4 * k)
drums.hit(CUES["hit"], "crash", 125); drums.hit(CUES["hit"], "kick", 127)

music_stems = {tr.name: tr.render(DUR) for tr in (piano, bass, strings, pad, brass, drums)}

# ---- SFX
sfx = np.zeros((int(DUR * SR), 2), np.float32)
place(sfx, impact(1.5, weight=0.5, bright=0.5), 0.0, -12)                  # Istanbul pulse (hook)
for c in ("as_", "af", "am"):                                              # each continent: a swell into it
    end_at(sfx, reverse_swell(0.9), CUES[c], -20)
end_at(sfx, riser(2.4), CUES["hit"] - 0.25, -26)
place(sfx, impact(3.0, weight=0.8, bright=1.3), CUES["hit"], 2)
place(sfx, sub_drop(1.8), CUES["hit"], -15)
place(sfx, whoosh(0.7, 400, 5000), CUES["logo"] - 0.7 * 0.55, -18)
place(sfx, shimmer(4.0, root=86, notes=(0, 7, 12, 16)), CUES["logo"] + 2.6, -18)

# ---- mix
eq = dict(piano=Pedalboard([HighpassFilter(120), PeakFilter(3000, 2.5, 1.0), HighShelfFilter(8000, 2.0)]),
          bass=Pedalboard([HighpassFilter(35), LowpassFilter(2500)]),
          strings=Pedalboard([HighpassFilter(110), PeakFilter(300, -2, 1.0)]),
          pad=Pedalboard([HighpassFilter(120)]), brass=Pedalboard([HighpassFilter(80)]),
          drums=Pedalboard([HighpassFilter(30), Compressor(-14, 3, 5, 120)]))
level_db = dict(piano=7, bass=0, strings=1, pad=-2, brass=0, drums=3)
MUSIC_DB = float(os.environ.get("MUSIC_DB", 12))
music = np.zeros_like(sfx)
for name, x in music_stems.items():
    y = process(x, eq[name]) * 10 ** ((level_db[name] + MUSIC_DB) / 20); music_stems[name] = y; music += y
music = room(music, size=0.7, wet=0.2, width=0.7)
music = duck(music, sfx, depth_db=3)
sfx_wet = room(soft_clip(sfx, 8), size=0.5, wet=0.12)
for k in HITS:
    suck_out(music, CUES[k], 0.25, depth_db=18, fade=0.3); suck_out(sfx_wet, CUES[k], 0.25, depth_db=14, fade=0.3)
mix = master(music + sfx_wet, lufs=-14.0, tp=-1.5)   # -1.5: room for the AAC encode
nf = int(0.5 * SR); mix[-nf:] *= np.linspace(1, 0, nf)[:, None]
os.makedirs(os.path.join(HERE, "stems"), exist_ok=True)
for name, x in music_stems.items(): write(os.path.join(HERE, "stems", f"{name}.wav"), x)
write(os.path.join(HERE, "stems", "sfx.wav"), sfx_wet)
write(os.path.join(HERE, "..", "public", "music.wav"), mix)
print("ok")
