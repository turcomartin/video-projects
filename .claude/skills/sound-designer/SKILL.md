---
name: sound-designer
description: Make an original, high-fidelity soundtrack and sound effects with code, mix and master it to delivery loudness, and measure it (loudness, true peak, frequency balance, phone playback, sync of hits to cuts). Use for every video that has sound, at the shot-list stage (not at the end), when the user asks for music, SFX, a sound design or an audio check, and for the sound-designer critique role. Score as code (MIDI through FluidSynth with a General MIDI sound bank), SFX synthesized in numpy, mix with pedalboard, analysis with pyloudnorm and librosa.
---

# Sound designer (score as code, SFX on the cues, measure before you listen)

A film is cut to sound. Plan the sound with the shot list, render a temp track for the previz, and finish it with the picture. You cannot listen. You measure, you look at the spectrogram, and the user listens.

Files next to this skill:
- `scripts/soundlib.py`: score (`Track`, `chord`, `note`, `GM`, `DRUM`), FluidSynth render, SFX (`impact`, `whoosh`, `riser`, `sub_drop`, `reverse_swell`, `click`, `shimmer`), mix (`process`, `room`, `duck`, `suck_out`, `soft_clip`) and `master` (-14 LUFS, -1 dBTP).
- `scripts/analyze_audio.py`: PASS/FAIL report, a JSON file and a PNG (spectrogram, loudness curve, cues, onsets).
- `templates/soundtrack.py`: a full example (20 s, strings, basses, piano motif, horns, drums, timpani, 7 SFX on 5 cues). It runs in about 4 s.

## 1. Setup (cloud container, about 1 min)

```sh
apt-get install -y fluidsynth fluid-soundfont-gm      # FluidR3_GM.sf2, MIT license, 141 MB
pip install pedalboard pyloudnorm soundfile librosa scipy mido matplotlib
```

The sound bank is at `/usr/share/sounds/sf2/FluidR3_GM.sf2`. To use a better one (for example a CC0 orchestral or piano SF2), set `SF2=/path/to/bank.sf2`. Write its license in the README.

## 2. Sound plan (with the shot list, before the previz)

Add 2 columns to the shot list: **Music** and **SFX**. For each cue, write the time and the type:

| Cue type | What it is | How to place it |
| --- | --- | --- |
| Hit | The strongest sync point (an impact on a cut, the logo lands) | `place(impact, t)`. Put a `suck_out` (the breath) 0.15-0.25 s before it. Analyzer: `--hits`. |
| Cut | A cut without a hit | A whoosh with its peak on the cut: `place(whoosh(L), t - 0.55 * L)` |
| Build | Tension into a hit | `end_at(riser, t_hit - 0.25)`, 6-14 dB quieter than the hit |
| Detail | A product sound (a click, a cap, a lid) | `click()` or a short synthesized sound, on the exact frame |
| End | The last image | A sustained chord or a shimmer, then a fade of 0.4 s or more |

Rules:
- **The sound idea comes from the Director's card** (the `SOUND:` line). Every key moment has one clear sound, not five.
- **Silence is a tool, in small doses.** A short dip (0.1-0.2 s) before the hit does more than a louder hit. A longer hole can sound like a mistake (see section 4).
- **The hit is loud by contrast, not by peak.** The -1 dBTP ceiling is the same for the build and the hit. Keep the build under full level.
- Copy the cue times from the shot list (`theme.ts`) into `CUES`. The music follows the picture, never the other way.

## 3. Write the score

Copy the template: `cp .claude/skills/sound-designer/templates/soundtrack.py projects/<name>/sound/`. Then:
1. Set `DUR`, `BPM`, `CUES`, `HITS` and a key. Choose a tempo where the cuts fall on beats when you can (cut times / beat length = whole numbers).
2. One `Track` per instrument (one stem each). Use `GM[...]` programs. Use `swell()` (CC11) for crescendos and fades on strings, brass and pads: it makes sampled instruments sound played, not typed.
3. Use velocity variation (not all notes at 90) and slight timing variation on fast parts (±10 ms).
4. Lead instrument: one short motif, repeated and varied. It must be audible on a phone (above 250 Hz).

## 4. Mix and master

The template does this. The order matters:
1. EQ per stem (high-pass everything that is not bass, 30-150 Hz).
2. Set the stem levels (`level_db`) and the music bus (`MUSIC_DB`). FluidSynth stems come out quiet (about -30 dBFS RMS).
3. One shared room (`room`) for the music, a smaller one for the SFX.
4. `duck` the music under the SFX (3-6 dB). `suck_out` before each hit.
5. `soft_clip` the SFX bus (6-9 dB drive): the impact keeps its weight but loses the sharp peak.
6. `master`: loudness to -14 LUFS, then a look-ahead limiter at 4x sample rate for true peak.

Lessons (each one cost a test round):
- **pedalboard's `Limiter` adds makeup gain** (the threshold comes out at 0 dBFS), so the loudness changes. `soundlib.limit_tp` is used instead.
- **Hard edges make true-peak spikes.** A clip that starts at full level, or a gain that snaps back in 0 ms, makes an intersample peak 4-5 dB over the sample peak. The master then turns everything down. `place()` adds a 2 ms fade-in and `suck_out` a 4 ms release.
- **Full-band noise (up to 24 kHz) also makes intersample peaks.** Band-limit noise in SFX (under about 9-12 kHz).
- **A riser at full level hides the hit.** The analyzer showed -1.8 dB at the hit until the riser went down 6 dB and the breath went up to 0.25 s.
- **A hit made of sub and bass disappears on a phone.** The Turkish Airlines hit passed the hit check (rise 3.1–3.6 dB) in every version, but 91 % of its energy was under 250 Hz. Through a 300 Hz high-pass it was 0.3 dB over the build (v4) and 2.1 dB after a fix (v5). The analyzer now warns about this (`Hit on phone`). It is a WARN, not a FAIL: the 3 dB target comes from one critic. On a WARN, play the 1.5 s before the hit and the hit on a phone speaker, or ask the user to. Put the hit's weight in 300 Hz–4 kHz too: a brighter impact, a brass stab, a crash.
- **A breath is a dip, not a hole.** A 0.3 s silent gap before a hit passed the hit check but sounded abrupt (the analyzer now warns: `Hole before`). Keep the notes running into the hit, overlap the pad across the cut, and lean in: `suck_out(music, t, 0.2, depth_db=7, fade=0.3)` (rise 3.4 dB, smooth). The analyzer compares the hit with the mean of the 0.5 s before it. Ask the user to listen to the 0.5 s around each hit.

## 5. Measure (every render)

```sh
A=.claude/skills/sound-designer/scripts/analyze_audio.py
python3 $A projects/<name>/public/music.wav --hits 10 --cues 0.3,5,15,17.5 \
  --png projects/<name>/critique/audio.png --json projects/<name>/critique/audio.json --stems projects/<name>/sound/stems
python3 $A projects/<name>/out/reel.mp4 --hits 10 --cues ...     # the final video too (after the AAC encode)
```

| Check | Target | When it fails |
| --- | --- | --- |
| Integrated loudness | -14 LUFS ±1 | `master(lufs=...)` |
| True peak | ≤ -1 dBTP | Look for hard edges and full-band noise (section 4) |
| Loudness range | 3-15 LU | Under 3: a wall of sound, add a quiet part or a breath. Over 15: a quiet part is lost on a phone. |
| Stereo correlation, mono drop | > 0.2, < 3 dB | Less width on the pads, no opposite-phase effects |
| Phone loudness drop | < 6 dB | The music lives under 250 Hz. Add a lead or harmonics in 300 Hz-4 kHz. |
| Low end (sub + bass) | ≤ 70 % | High-pass more stems, lower the sub drop |
| Presence + air | ≥ 2 % | The mix is muffled: a high shelf on the lead, a brighter instrument |
| First sound | ≤ 0.5 s | Feeds are scrolled: start on frame 1-15 |
| Each hit | Onset ≤ 1 frame from the cue, rise ≥ 3 dB | Move the clip. More breath, a quieter build, `soft_clip` the SFX. |
| Hit on phone (WARN) | Through a 300 Hz high-pass, the hit is ≥ 3 dB over the loudest 400 ms of the build (2.0–0.5 s before) | The hit lives in the sub. Brighten it: a brighter impact, brass or a crash, and less sub drop. |
| Hole before each hit (WARN) | Under 0.15 s at 18 dB or more below the second before | Not always wrong: listen. If abrupt, keep notes running and use a gentle `suck_out` (section 4). |
| Stem balance | The main music stems near the SFX RMS | `MUSIC_DB`, `level_db`, SFX gains |

Then read the PNG: red lines (hits) must sit on a vertical edge in the spectrogram and a step up in the loudness curve. Look for a breath (a dip) before each hit.

## 6. Deliver

- Render an MP3 (256 kbps) of the mix and send it to the user with SendUserFile **before** the edit render. Say what to listen for (the hit at 10 s, the end chord). **The user is the only one who can hear it.** Ask for their words and put them in the critique brief.
- Commit `soundtrack.py` and `music.wav`. Keep `stems/` gitignored (render them again in 4 s).
- In the README: the sound bank and its license, the cue table, the analyzer table.

## 7. Limits (say them to the user)

- General MIDI samples are good for strings, piano, pads, brass and percussion. They are weak for solo voice, guitar and modern genres (trap, EDM sound design). For those, use a better SF2 or a licensed track.
- There are no recorded foley sounds (real paper, real metal). The synthesized SFX are cinematic, not realistic. For a real product sound, use a CC0 recording (freesound.org CC0 filter, check the license of each file) or ask the user for one.
- Real ears are the final check. The analyzer finds loudness, sync and balance problems. It does not find a bad melody.
