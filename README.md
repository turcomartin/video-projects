# Video projects

Keynote-style videos made with [Remotion](https://www.remotion.dev/). One folder per video.

Projects came from [turcomartin/mywww](https://github.com/turcomartin/mywww) (the portfolio site).

## Projects

| Project | Format | Length | Status |
| --- | --- | --- | --- |
| [portfolio-reel](projects/portfolio-reel/) | Instagram Reel, 1080 × 1920, 30 fps | 22 s | First cut |
| [dunkin-box](projects/dunkin-box/) | Instagram Reel, 1080 × 1920, 30 fps | 22.5 s | Cinematic cut (end text is a placeholder) |

## Start a new video

The `apple-show-video` skill (`.claude/skills/apple-show-video/`) has the steps, rules, and templates. In Claude Code, type `/apple-show-video` or ask for a "keynote-style reveal video".

```sh
mkdir -p projects/<name> && cd projects/<name>
cp -r ../../.claude/skills/apple-show-video/templates/. .
npm install
npm run studio
```

## Rules

- Rendered videos (`out/`) are not committed. Keep the code, screenshots, fonts, and music.
- Use only music with a clear owner and license, or the original track from `music/compose.py`.
