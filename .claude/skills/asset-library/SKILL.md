---
name: asset-library
description: Keep one catalog (ASSETS.md at the repo root) of every reusable asset that a video project makes, such as 3D scenes and models, renderers, Remotion components, scores, data, textures and scripts. Each entry records where the asset is (branch and path), how to run it, its render cost, the best critique score it reached, and its limits. Use it at the start of every project, before the method choice ("what do we have already?"), at delivery (document the new assets), after a critique round (update the scores), and when the user asks what assets we have.
---

# Asset library (document once, reuse every time)

Projects live on many branches. A new session sees only its own branch, so it builds again what an earlier project already made. The catalog `ASSETS.md` (repo root) is the one place that lists what exists, on any branch, with the evidence you need to choose: how much it costs to render and how good it got.

Files next to this file: `scripts/check_assets.py` (checks the catalog and finds new files in a project that have no entry).

## 1. At the start of a project (before the method choice)

1. Read `ASSETS.md`. For each key shot and for the IMAGE line of the Director's card, write down the entries that could do the job.
2. For each candidate, look at `cost`, `score` and `limits`. An asset with a measured score and a known render time is a lower risk than a new build.
3. Get an asset from another branch without a merge:
   ```sh
   git fetch origin <branch>
   git checkout origin/<branch> -- projects/<old>/blender/scene.py   # then copy it into the new project
   ```
   Copy it into the new project. Do not change the old project.
4. Give the result to `video-producer` section 1b (method choice): reuse, adapt or build.

## 2. Entry format

Each asset is one `###` heading with these fields, in this order. All fields are required. Write `unknown` if you do not know a value, never leave a field out.

```md
### <id>            (short, unique, lowercase: project-asset, e.g. tk-globe-routes)
- kind: 3D scene | 3D model | renderer | Remotion component | score | SFX | data | texture | script | font
- where: <branch>:<path>   (path only if the asset is on main)
- what: one sentence: what it makes and what it looks like
- use: the command or the import, with the main parameters
- cost: render time per frame and for a full re-render, with the CPU (e.g. "10 s/frame on 4 cores; 60 frames = 10 min")
- score: best critique score / ceiling score with this method, round and project (or "not critiqued")
- limits: what it cannot do, and the defects the critics found
- license: source and license of every part that is not ours
- used_in: project names
```

Rules:
- **Evidence, not opinion.** `cost` and `score` come from measurements and critique tables in the project README. If you did not measure, write `unknown`.
- **One asset, one entry.** A 3D scene file that makes 3 objects can be one entry. A component that is only useful inside one film is not an asset: do not add it.
- **Reusable means it runs from its `use` line.** If it needs a project-specific edit first, say which edit in `limits`.
- Brand logos and brand photos are not reusable across brands. Do not list them.

## 3. At delivery and after each critique round

1. Add an entry for each new asset, and update `score`, `cost` and `limits` on each asset the project used.
2. Run the check. It must print PASS:
   ```sh
   python3 .claude/skills/asset-library/scripts/check_assets.py              # fields and paths
   python3 .claude/skills/asset-library/scripts/check_assets.py --scan projects/<name>
   ```
   `--scan` lists the files in the project that no entry covers. For each one, add an entry or decide it is not reusable. The scan does not fail; it is a reminder.
3. Commit `ASSETS.md` with the project.

## 4. When you build something new

Build it so the next project can run it: parameters in one config (cities, colors, times), not in the code; one command; a resume rule for long renders. Then add the entry. A new asset without an entry will be built again by the next project.
