# Status

Last updated 2026-12-31.

## Where we are

Blender 5.3.1 is installed (2026-12-30, winget, signed by the Blender Foundation): `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`. Three skills exist, and three 3×3 buildings are modelled and rendered: a test building with a fan, a round mixing vat and a hot furnace. The vat and the furnace work in the game.

Options for our scripts, from `blender --help`: `--background --factory-startup --disable-autoexec --offline-mode --python-exit-code 1 --python <script>`. Keep `--python` last: Blender handles its options in order.

- What we did and learned, step by step: [journal.md](journal.md). Add to it after each piece of work; the guide for others will be built from it.
- Our skills: [blender-basics](../.claude/skills/blender-basics/SKILL.md), [factorio-sprites](../.claude/skills/factorio-sprites/SKILL.md) and [mechanical-modelling](../.claude/skills/mechanical-modelling/SKILL.md).
- The camera, scale, depth and shadow setup is measured and matches the rules (`check_setup.py` in factorio-sprites).
- The test building: `scripts/test_building.py` (add `-- --watch` to see it built in a window), then `scripts/make_sheets.py`. Results are in `out/test-building`; look at `preview.png` first. All 28 measurements pass.
- The test building has three looks: `--look clean`, `worn` and `detailed` (panels, bolts, vent, hoses, small tank). Materials are in `scripts/worn_materials.py`: weathered paint and bare metal, made only from Blender's own nodes. See `out/test-building-detailed/before-after.png`. `make_sheets.py detailed --finish` adds the finishing step (`scripts/finish.py`), into `out/test-building-detailed-finished`.
- The newest look is `--look outline`: the detailed one on an uneven deck with feet. `make_sheets.py outline --finish --dirt` adds the speckled dirt edge. Results are in `out/test-building-outline-finished`. The user saw it and moved on to the third skill, without comments on it.
- **Second building: a round mixing vat**, `scripts/mixing_vat.py`, with a stirrer and two pipes. Shared parts are now in `scripts/kit.py`. Results are in `out/mixing-vat-finished`, and all 32 measurements pass. The user asked for smoother copper and better connected corners, then for welds and a patch plate; all are done, and the user likes the welds (`docs/pictures/9-vat-welds.png`). The test building's pictures still have the older copper.
- **Hot test piece: a furnace**, `scripts/hot_furnace.py`, with glow, fire and ground light as separate layers. Results are in `out/hot-furnace-finished`: `preview.png` and `preview-fire.gif`. It works in the game, and is as dark as the game's own furnaces at night. Its light on the ground is weaker than theirs.
- **Two train wagons are finished and approved: don't alter them.** A mobile roboport and the gas turbine that powers it. How they are made and what we learned: [wagons.md](wagons.md). See them with `python tools/modkit.py look train` in `trains-mod`.
- **The heavy-haul diesel wagon** is rendered in full and runs in `trains-mod`: 17 tiles long, an alternative to the turbine and not instead of it. See it with `look heavy`. Everything about it: [heavy-haul.md](heavy-haul.md).
- **The wagons have their own mod** in `trains-mod`, with the same kit as `test-mod`: 10 hidden checks pass. Its pictures (188 MB) are only on the user's computer, not in git. They go out as the zip that `python tools/modkit.py package` makes in `trains-mod/dist`.
- **The test mod** is in `test-mod`. In that folder, `python tools/modkit.py test` runs the hidden checks (11 pass), and `look factory` opens Factorio on the scene; `look photo` takes pictures for the guide, with none of the game's art in view (the user's wish, 2026-12-30). `tools` is a copy of the user's mod kit and isn't in git. The game's pictures are in `C:\My\factorio\game-reference\in-game-1` and `in-game-2`.
- **[README.md](../README.md) starts with the Blender ideas and tools** (the user, 2026-12-31: that is what the repo is about; the machines and trains only show the tools at work). Materials get the most room, because they make the theme. Then for each story a short text, one picture and links. A new idea is a new page and a new entry. The guide for story 1 is [first-machines.md](first-machines.md). Links to `docs/pictures` and to the front page's "See it in the game" are in use elsewhere: don't move or rename those. Each story gets its own mod and its own release on GitHub, named after the story (`machines-1`, `trains-1`), so the Releases page shows them all. Everything stays in one repo (the user, 2026-12-31), because the stories share the scripts. An example would get its own repo only if it became a real mod that people play with. The repo is public: https://github.com/stonecodemonkey/factorio-entity-art
- **Two pages explain the ideas**, linked from the front page: [blender-basics.md](blender-basics.md) (Blender in plain words, with screenshots) and [materials.md](materials.md) (materials and themes). The user approved both (2026-12-31). Nobody has clicked through the exercise at the end of the first page yet. To make the pictures again: `scripts/blender_tour.py` (opens a window) and `scripts/material_tour.py` (background), then `scripts/blender_pictures.py` adds the names.
- The rules for building pictures are written down: [sprite-rules.md](sprite-rules.md).
- Skills and MCP servers for Blender were looked at: [blender-tools.md](blender-tools.md).

## Decided by the user

- The goal is to learn and then share (2026-12-30). The user was asked about the art process for Factorio modding, is new to it, and wants to help others. Once the basics work, we must be able to explain how we did it so that other people can reproduce it.
- Keep a journal, then read the repos, then write the two skills (2026-12-30). All three are done.
- In-game test, with pipes and inserters (2026-12-30). The user asked for it after the guide was published. Earlier, the test building looked too clean beside the game's worn machines, and the user asked where worn materials fit in.
- The look (the user, 2026-12-30): every surface is either bare weathered metal or weathered paint. Nothing is glossy, apart from slightly bright spots where the sun reflects.
- The detailed look (the user, 2026-12-30): the wear is close, nothing looks out of place, teal is fine for now. The finished version isn't judged yet.
- Order (2026-12-30): the second, round building first. When the user is happy with the mechanical modelling, hot entities (heating towers, heat pipes, furnaces). The guide comes after.
- The user is happy with the vat and the hot furnace (2026-12-30): an excellent starting point for the person who asked how to begin.
- The wagons (2026-12-30): construction robots only, and a gas turbine burning rocket fuel instead of a diesel. We make only the art, as a demo; the user wants to challenge the subreddit to build the mod.
- Safe is the only option: the official Blender only, other repos read but never run, no Docker. The details are in [CLAUDE.md](../CLAUDE.md).

## Proposed, waiting for the user's yes

1. Possible small improvements: a brighter patch of light in front of the furnace, and the test building's older copper.
2. Have someone else follow the guide, and fix what stops them.
3. **The train story is written:** [trains.md](trains.md), with 11 pictures and an animation made by `scripts/train_pictures.py`. All of it is our own art. Published on 2026-12-31. The pages tell our story and experience: no questions or requests to the community in them (the user, 2026-12-31).
4. **The vat and furnace mod is published** as the release `machines-1` (2026-12-31): 11 hidden checks pass with Space Age, 9 with the base game, and the zip loads by itself. If the machines change, make `machines-2` and change the links in the front page and the first guide.
5. **The wagon mod is published** as the release `trains-1` (2026-12-31). If the wagons change, make a new zip and a new release, `trains-2`, and change the links in the front page and the train story. The user's challenge to build a real mod from the art belongs in a post, not on these pages.
5. Clearing old test pictures from the disk. `scripts/train_pictures.py` reads `out/wagons` and `out/heavy-haul`, so keep those.

**So a new session begins by asking whether anyone has tried the guide, then (2).**

## How to tell the test building is right

Measured by Claude:
- Its base fills 3×3 tiles: 192×192 pixels on the ground.
- A circle on top keeps a height to width ratio of about 0.71.
- The shadow is black, in its own file, and falls almost straight right.
- In all four directions, the pipe end is where the Lua says the connection is.
- The light comes from the same side in all four.

Then beside an assembling machine in the game: does it sit on its tiles, join a pipe, and look as if it belongs? The user judges the last one.

## What to expect

- Mechanical shapes made by script should come out correct, but plain at first. Looking like Wube's work will take rounds, with the user's eye as the judge.
- Organic buildings, like Gleba's, are much harder to make this way.

## Not settled

- The exact sun angle and colour settings. We have one modder's values and a rough check, nothing official.
- Which way to turn the sun by the modder's 5 degrees. Ours is at 0 for now.
- The weak second light and the sky light in the test building are our own guess.
- How dark the game draws shadows.
- Whether AI 3D model makers (Meshy, Tripo, Rodin, Hunyuan3D) are worth using: quality, cost, licences, safety. Not researched.
- What the mod portal says about AI-made art. Not researched.
- Which real building to make, and for which mod.
