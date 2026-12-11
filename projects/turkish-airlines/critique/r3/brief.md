# Critique brief: Turkish Airlines spec ad, final render v4

## Director's card (word for word)

# Director's card

The user writes or approves every line. Claude may suggest options, but never fills a line alone.
`check_director_card.py` blocks the shot list, the previz and every critique until this card passes.

## Idea
<!-- One sentence: "This film is about ..." Not a product feature. A human truth or a tension. -->
IDEA: From Istanbul, one airline connects every continent: a boarding pass from IST dives onto the globe, and Europe, Asia, Africa and the Americas light up one by one with named hero cities (real Turkish Airlines destinations).

## Feeling
<!-- What the viewer must FEEL at the end. 1-3 words. Example: "desire", "calm confidence". -->
FEELING: Excitement (energy, the world is open).

## Image
<!-- The one image the viewer remembers tomorrow. Concrete: what is in frame, how it is lit. -->
IMAGE: A stylized bright globe (white land, light grey-blue sea) with a few bold red routes from Istanbul, each with its city name; at 10 s all 15 hero routes flare at once.

## Sound
<!-- The sound idea in one line: what we hear at the key moment. Example: "silence, then one metal click". -->
SOUND: Modern cinematic. Split-flap clatter on the boarding pass, the cabin 'ding' at the dive (1.2 s), then a piano motif and a pulse that builds; the pulse stops for a breath, then one big hit at 10 s; the piano motif plays once more on the logo.

## Arc
<!-- How the feeling changes over time, 3-5 beats with seconds. Example: "0-3 s curious, 3-8 s tension, 8 s release". -->
ARC: 15 s. 0-1.2 s red background, a white boarding pass slides up (real color logo, FROM: IST Istanbul, PASSENGER: YOU, TO: a split-flap field flipping the hero city codes); 1.2-2 s the camera dives into IST, which becomes the red Istanbul dot on the globe (hook); 2-4 s Europe (London, Paris, Rome), 4-6 s Asia (Dubai, Tokyo, Singapore, Sydney), 6-8 s Africa (Cairo, Lagos, Nairobi, Cape Town), 8-10 s Americas (New York, Mexico City, Los Angeles, Sao Paulo); 10 s all routes + big hit ('TO THE WORLD' answers the boarding pass); 11-15 s logo.

## Mood words
<!-- For each key shot. Example: "box: warm, secret". -->
MOOD: globe: clean white + red, confident, modern; end: red background, white logo.

## Never
<!-- Things the user does not want to see or hear. Write "none" only if the user said so. -->
NEVER: No crashes or turbulence. No fake people or faces. No stock-music cliche. No altered logo (use it exactly as in the media kit). No dark planet. No random routes (real destinations only, in a clear order). No crowd of lines (3-4 named routes per continent). Not longer than 15 s.

## Approval
<!-- The user's own words that approve this card, with the date. Claude does not write "yes" for the user. -->
APPROVED_BY_USER: "Yes, I approve" (2026-12-10, card v3.1: boarding pass intro); IDEA line corrected to match: "Yes, correct it" (2026-12-11, after critique round 1)

## Format
Instagram Reel / TikTok / Shorts, 1080 x 1920, 30 fps, 15.0 s, with sound. Safe zone (9:16): x 60-960, y 220-1500.

## Story
A boarding pass on red asks "from Istanbul to... where?" (the TO field flips through city codes). The camera dives into IST, which becomes the Istanbul dot on a bright stylized globe. Real Turkish Airlines routes light up continent by continent, 3-4 named cities each. At 10 s all routes flare on a big hit: "TO THE WORLD". Red end card with the white logo and "Widen Your World".

## Shot list
| Time | Shot | Sound |
| --- | --- | --- |
| 0-1.2 s | Boarding pass slides up on red: real color logo, FROM IST Istanbul, PASSENGER YOU, CLASS ANY, TO: split-flap field flipping LHR, CDG, FCO, DXB, HND... | Split-flap clatter |
| 1.2-2 s | Camera dives into the IST dot (card scales up, blurs, fades) onto the globe close over Istanbul; "FROM ISTANBUL" | Cabin "ding" at 1.2 s, whoosh |
| 2-4 s | Europe: London, Paris, Rome | Piano motif alone + bass pulse |
| 4-6 s | Asia: Dubai, Tokyo, Singapore, Sydney | + kick, strings, arpeggios |
| 6-8 s | Africa: Cairo, Lagos, Nairobi, Cape Town | + claps, faster bass |
| 8-10 s | Americas: New York, Mexico City, Los Angeles, Sao Paulo | + hats, toms, riser, breath |
| 10-11 s | All 15 routes flare, white flash, pull back: "TO THE WORLD" | Big hit at 10.0 s |
| 11-15 s | Red end card: white logo (one-color version of the official logo), "Widen Your World", turkishairlines.com, slow push-in | Piano motif again, D major chord, shimmer |

## Limits
- Free/open assets only: three-globe (MIT) in headless Chromium (software WebGL), world-atlas country shapes (Natural Earth, 1:50m), the official logo PNGs and one landscape A350 photo (1080x720) given by the user; Montserrat font (OFL).
- CPU only. Globe render: about 2 s per frame at full size.
- Music: original score as code with General MIDI samples (FluidR3_GM) through FluidSynth; SFX synthesized in numpy. No recorded foley.
- Route data: Wikipedia "List of Turkish Airlines destinations"; airport coordinates from the airportsdata package.

## User feedback so far (word for word, in order)
1. On previz v1 (dark night globe, 20 s): "Sound: 0/10 not inspiring. Story: 0. All the planet dark: doesn't make sense. Routes: they are random, they should not be"
2. On previz v2 (bright globe, 244 routes, 20 s): "I feel like something is missing at the beginning. Also, too many lines. And too long"
3. On previz v3 (A350 photo intro): "The intro is terrible for a portrait format" and "Think of previous airline commercials and what the intro usually looks" and "Propose something that will look professional and is within the reach of our resources"
4. The user has not yet given a first reaction to the final render.

- (after final v3) "Yes, re-render" (fix route knots, Sydney, Africa camera)
- (after final v4) "Yes" (to a new critique round)

## The user's real question
Is this good enough to run as a paid social ad today? If not, what blocks it?
