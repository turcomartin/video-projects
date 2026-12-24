# Video projects

Short keynote-style videos made with code, and the [Claude Code](https://claude.com/claude-code) skills that make them. The videos use [Remotion](https://www.remotion.dev/), and [Blender](https://www.blender.org/) for the 3D shots.

You can look at the results below, or open the repo in Claude Code and make your own.

[![Six frames from the portfolio reel: intro, name, statement, phone, desktop screens, end card](projects/portfolio-reel/docs/preview.jpg)](projects/portfolio-reel/)

## Projects

| Project | Format | Length | Status |
| --- | --- | --- | --- |
| [coke-reintro](projects/coke-reintro/) | Instagram Reel, 1080 × 1920, 30 fps, with a 3D bottle | 22 s | [Video](projects/coke-reintro/docs/coke-reintro.mp4). Parody, not affiliated with The Coca-Cola Company |
| [portfolio-reel](projects/portfolio-reel/) | Instagram Reel, 1080 × 1920, 30 fps | 22 s | First cut |

Reusable piece: [card-deal](components/card-deal/), a Remotion animation that deals cards into a grid, visits three of them and stacks them in a pile.

## Skills

They live in `.claude/skills/`. In Claude Code, type the name with a slash, or ask for what you want in your own words.

| Skill | What it helps you do |
| --- | --- |
| `video-producer` | Take a video from the idea to the final edit. Start here |
| `apple-show-video` | Get the keynote look, with a timeline locked to the beat |
| `blender-3d-shot` | Make a realistic 3D shot, and decide what is worth doing in 3D |
| `logo-write-on` | Animate a logo so it writes itself and stays true to the original |
| `sound-designer` | Make the music and the effects with code, then measure them |
| `video-critique` | Get a review from several critic roles, merged into one list of fixes |
| `asset-library` | Keep track of what you can reuse in the next video |

## Start a new video

First read [ASSETS.md](ASSETS.md): the reusable assets from all projects (on any branch), with their render cost and critique score. The `asset-library` skill keeps it up to date.

Start with the `video-producer` skill (`.claude/skills/video-producer/`, type `/video-producer`). First it asks you for a **Director's card** (idea, feeling, image, sound, arc, mood, never) and stops until you approve it (`scripts/check_director_card.py`). Then it plans the sound with the shot list (`sound-designer`), directs the shots, renders each segment separately, measures exposure and color (`scripts/qc_frames.py`), runs critique rounds and composites the final edit. It calls the skills below for the details.

The `apple-show-video` skill (`.claude/skills/apple-show-video/`) has the steps, rules, and templates. In Claude Code, type `/apple-show-video` or ask for a "keynote-style reveal video".

```sh
mkdir -p projects/<name> && cd projects/<name>
cp -r ../../.claude/skills/apple-show-video/templates/. .
npm install
npm run studio
```

## Rules

- Rendered videos (`out/`) are not committed. Keep the code, screenshots, fonts, and music.
- Use only music with a clear owner and license, or an original track from the `sound-designer` skill (or `music/compose.py`).
- Sound stems (`sound/stems/`) are not committed: they render again in seconds.
