"""Turkish Airlines, card v3 (15 s): original modern cinematic score + SFX.
0-1.2 s boarding pass (flap clatter); 1.2 s cabin ding + dive whoosh; 2 s piano motif + pulse; the pulse builds
per continent (2/4/6/8 s); breath; big hit at 10 s (all routes); 11 s piano motif on the logo.
120 BPM: 1 bar = 2 s, every cue on a downbeat. Run from the repo root:
  python3 projects/turkish-airlines/sound/soundtrack.py
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, ".claude/skills/sound-designer/scripts"))
from soundlib import *  # noqa
from soundlib import _sweep_filter, _pan, _t
from pedalboard import PeakFilter, HighShelfFilter

DUR = 15.0
CUES = dict(space=1.2, eu=2.0, as_=4.0, af=6.0, am=8.0, hit=10.0, logo=11.0)   # = src/theme.ts
HITS = ["hit"]
BARS = [chord("B2", "min"), chord("G2", "maj"), chord("D3", "maj"), chord("A2", "maj")]   # 2-4, 4-6, 6-8, 8-10
def bar_chord(t): return BARS[min(3, max(0, int((t - 2.0) // 2)))]
MOTIF = ["B4", "F#5", "E5", "D5", "B5", "A5", "F#5", "E5"]          # original "take-off" figure, one bar

piano = Track("piano", GM["piano"])
for k, n in enumerate(MOTIF):                                        # Europe: the motif, clear and alone
    piano.add(CUES["eu"] + k * 0.25, 0.3, note(n), 76 + (8 if k in (0, 4) else 0))
t = CUES["as_"]
while t < CUES["hit"] - 0.5:                                         # then 16th arpeggios, louder bar by bar
    c = bar_chord(t); tones = [c[0] + 12, c[1] + 12, c[2] + 12, c[0] + 24]
    i = int(round((t - CUES["as_"]) / 0.25))
    piano.add(t, 0.28, tones[i % 4], 62 + int(4 * (t - 4)))
    if i % 8 == 0: piano.add(t, 0.9, c[2] + 24, 82)
    t += 0.25
for k, n in enumerate(["B4", "F#5", "E5", "D5", "B5", "A5"]):       # logo: the motif once more, slower
    piano.add(CUES["logo"] + 0.05 + k * 0.38, 0.6, note(n), 74 + (10 if k == 4 else 0))
piano.add(CUES["logo"] + 2.35, 1.9, [note("D3"), note("A3"), note("E4"), note("F#4"), note("D5")], 70)

bass = Track("bass", GM["synth_bass"])
t = CUES["eu"]
while t < CUES["hit"] - 0.25:
    bass.add(t, 0.22, bar_chord(t)[0] - 12, 66 + int(6 * (t - 2)))
    t += 0.25 if t >= CUES["af"] else 0.5
bass.add(CUES["hit"], 1.0, note("D1"), 120)

strings = Track("strings", GM["strings"])
for t0 in (4.0, 6.0, 8.0): strings.add(t0, 2.0, [p + 12 for p in bar_chord(t0)], 80)
strings.swell(CUES["as_"], CUES["hit"] - 0.3, 40, 95)
strings.add(CUES["hit"], 1.5, [note("D3"), note("A3"), note("D4"), note("F#4"), note("A4")], 110).swell(CUES["hit"], CUES["logo"], 127, 30)
pad = Track("pad", GM["warm_pad"])
pad.add(CUES["logo"], 4.0, [note("D3"), note("A3"), note("E4")], 60).swell(CUES["logo"], DUR, 70, 0)
brass = Track("brass", GM["brass"])
brass.add(CUES["hit"], 1.1, [note("D3"), note("A3"), note("D4")], 115).swell(CUES["hit"], CUES["hit"] + 1.1, 127, 40)

drums = Track("drums", drums=True)
t = CUES["as_"]
while t < CUES["hit"] - 0.25:
    k = int(round((t - CUES["as_"]) / 0.5))
    drums.hit(t, "kick", 100 if k % 2 == 0 else 80)
    if t >= CUES["af"] and k % 2 == 1: drums.hit(t, "clap", 85)
    if t >= CUES["am"]:
        for s in (0, 0.125, 0.25, 0.375): drums.hit(t + s, "closed_hat", 35 + int(8 * (t - 8)))
    t += 0.5
for k in range(8): drums.hit(CUES["hit"] - 1.5 + k * 0.125, ["low_tom", "mid_tom", "high_tom"][k % 3], 55 + 4 * k)
drums.hit(CUES["hit"], "crash", 125); drums.hit(CUES["hit"], "kick", 127)

music_stems = {tr.name: tr.render(DUR) for tr in (piano, bass, strings, pad, brass, drums)}

# ---- SFX
N = int(DUR * SR); sfx = np.zeros((N, 2), np.float32); rng = np.random.default_rng(3)
# boarding pass: soft slide-in, split-flap clatter (3 cells per flip, every 4 frames), cabin "ding" at the dive
place(sfx, whoosh(0.5, 200, 2500), 0.0, -20)
fl = 6 / 30
while fl < CUES["space"] - 0.05:
    for k in range(3):
        place(sfx, _pan(click(float(rng.uniform(1600, 2600)), 0.03)[:, 0] * 0.9, float(rng.uniform(-0.3, 0.3))), fl + k * 0.012, -12 + float(rng.uniform(-2, 2)))
    fl += 4 / 30
n = int(2.2 * SR); tt = _t(n); f0 = 880.0                       # the ding: a soft two-partial bell tone
ding = (np.sin(2 * np.pi * f0 * tt) + 0.35 * np.sin(2 * np.pi * f0 * 2.01 * tt) + 0.12 * np.sin(2 * np.pi * f0 * 3.0 * tt)) * np.exp(-tt * 2.2) * np.minimum(1, tt / 0.004)
place(sfx, room(_pan(ding * 0.5, 0.0), size=0.6, wet=0.3), CUES["space"], -17)
# soft cabin room tone under the hook, so the start is not dry
n = int(1.4 * SR); rt = np.random.default_rng(7).standard_normal((n, 2)) * np.minimum(1, np.minimum(_t(n) / 0.2, (1.4 - _t(n)) / 0.3))[:, None]
place(sfx, Pedalboard([LowpassFilter(900), HighpassFilter(60)])(rt.T.astype(np.float32), SR).T, 0.0, -30)
place(sfx, whoosh(0.8, 300, 6000), CUES["space"] + 0.1, -12)       # the dive        # pull up to space
place(sfx, impact(1.4, weight=0.45, bright=0.5), CUES["eu"] - 0.1, -20)
for k in ("as_", "af", "am"): place(sfx, impact(0.8, weight=0.2, bright=1.0), CUES[k], -22)   # mark each continent cut     # Istanbul lights up
for c in ("as_", "af", "am"): end_at(sfx, reverse_swell(0.8), CUES[c], -20)
end_at(sfx, riser(1.8), CUES["hit"] - 0.25, -26)
place(sfx, impact(3.0, weight=0.8, bright=2.0), CUES["hit"], 2)
place(sfx, sub_drop(1.6), CUES["hit"], -21)
place(sfx, whoosh(0.6, 400, 5000), CUES["logo"] - 0.6 * 0.55, -18)
place(sfx, shimmer(3.2, root=86, notes=(0, 7, 12, 16)), CUES["logo"] + 2.35, -22)

eq = dict(piano=Pedalboard([HighpassFilter(120), PeakFilter(3000, 2.5, 1.0), HighShelfFilter(8000, 2.0)]),
          bass=Pedalboard([HighpassFilter(35), LowpassFilter(2500)]),
          strings=Pedalboard([HighpassFilter(110), PeakFilter(300, -2, 1.0)]),
          pad=Pedalboard([HighpassFilter(120)]), brass=Pedalboard([HighpassFilter(80)]),
          drums=Pedalboard([HighpassFilter(30), Compressor(-14, 3, 5, 120)]))
level_db = dict(piano=7, bass=0, strings=1, pad=-2, brass=4, drums=3)
MUSIC_DB = float(os.environ.get("MUSIC_DB", 12))
music = np.zeros_like(sfx)
for name, x in music_stems.items():
    y = process(x, eq[name]) * 10 ** ((level_db[name] + MUSIC_DB) / 20); music_stems[name] = y; music += y
tt = np.arange(len(music)) / SR                     # the build: about +1.5 dB per bar, -4 dB at 2 s to 0 dB at 9.7 s
music *= (10 ** (np.interp(tt, [2.0, 9.7, 9.98, 10.0], [-5.5, -3.5, -3.5, 0.5]) / 20))[:, None]
music = room(music, size=0.7, wet=0.2, width=0.3)
music = duck(music, sfx, depth_db=3)
sfx_wet = room(soft_clip(sfx, 8), size=0.5, wet=0.12, width=0.8)
for k in HITS:
    suck_out(music, CUES[k], 0.15, depth_db=14, fade=0.15); suck_out(sfx_wet, CUES[k], 0.15, depth_db=14, fade=0.15)
mix = master(music + sfx_wet, lufs=-14.0, tp=-1.5)   # -1.5: room for the AAC encode
nf = int(0.5 * SR); mix[-nf:] *= np.linspace(1, 0, nf)[:, None]
os.makedirs(os.path.join(HERE, "stems"), exist_ok=True)
for name, x in music_stems.items(): write(os.path.join(HERE, "stems", f"{name}.wav"), x)
write(os.path.join(HERE, "stems", "sfx.wav"), sfx_wet)
write(os.path.join(HERE, "..", "public", "music.wav"), mix)
print("ok")
