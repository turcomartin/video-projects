# Video projects

Keynote-style videos made with [Remotion](https://www.remotion.dev/). One folder per video.

Projects came from [turcomartin/mywww](https://github.com/turcomartin/mywww) (the portfolio site).

## Projects

| Project | Format | Length | Status |
| --- | --- | --- | --- |
| [portfolio-reel](projects/portfolio-reel/) | Instagram Reel, 1080 × 1920, 30 fps | 22 s | First cut |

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
