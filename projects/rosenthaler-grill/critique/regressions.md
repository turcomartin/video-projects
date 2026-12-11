# Regressions — checks to run on every new version

| # | Defect | Where | Fixed in | Check |
| --- | --- | --- | --- | --- |
| 1 | Red notches at the letter joins of the Lobster neon (text stroke on overlapping contours) | sign, f20–60 | v2 | Crop f045 y 280–700: no small red hooks under the letters |
| 2 | Other shop signs ("EROTIK") and a police car readable next to the brand name | sign, 0–2 s | v2 | f000 and f045: band y 1080–1440 is soft; no car at the left edge |
| 3 | Sign starts nearly black (weak first frame) | f000 | v2 | f000: "Rosenthaler Grill" readable |
| 4 | Black band at the bottom of the döner shot | f64–134 | v2 | Bottom 40 px of f064, f110, f134 is not pure black |
| 5 | Empty background frame at the first frame of adana / pizza / fair | f135, f195, f255 | v2 | Food or text is visible on these frames |
| 6 | Reviews almost black (p50 6, crush 40 %) | 10–13 s | v2 | qc_frames: p50 ≥ 18 at f330 |
| 7 | Food backgrounds much darker than the döner shot | 4.5–8.5 s | v2 | qc_frames p50 of f150/f210 within ±10 of f090 |
| 8 | Hit at 10 s buried (rise 1 dB) | audio | v1b | analyze_audio: Hit 10.0 rise ≥ 3 dB |
| 9 | True peak over -1 dBTP after the AAC encode (-0.92) | audio | v3 | analyze_audio on out/reel.mp4: True peak ≤ -1.0 |
| 10 | Ö dots of "DÖNER" touch the C of "ECHTER" (reads "EÇHTER") | fair, f255–300 | v4 | f270: clear gap between the lines |
| 11 | Neon dims at f8 after a lit first frame; end of "Rosenthaler" in the right UI zone | sign, f0–15 | v4 | f008 readable; neon right edge x ≤ 960 |
