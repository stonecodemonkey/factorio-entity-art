# Status

Last updated 2026-12-30.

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
- **Two train wagons, first stills (2026-12-30):** a mobile roboport and the gas turbine generator that powers it. `scripts/wagons.py`, then `scripts/wagon_sheets.py`; look at `out/wagons/coupled.png`. The user found the first version too much like Lego and wants it industrial, not improvised. The turbine wagon is rebuilt that way after a photo of a real power station turbine (`out/wagons/turbine.png`); the user likes that one. The roboport wagon is now rebuilt to match (`out/wagons/roboport-before-after.png`, `slant-roboport.png`) and the user likes it too. **Both are now in the game:** every direction is rendered (`wagons.py --frames`, wheels as separate pictures), packed by `scripts/wagon_sprites.py`, and 25 of 25 hidden checks pass. In `test-mod`, `python tools/modkit.py look train` opens a loop with the train on it. They only roll. First look in the game: right on every heading, but too low, with a gap on diagonals, and the space between the cars pulsed in curves ("rubberbands", the user). `LIFT` fixed the height; `LENGTHS` did NOT cure the rubber bands, and the 0.60 measured for it was a bad measure. **How the game joins wagons (logged from `draw_data` in a hidden game):** the wheel points of neighbours stay 2.93 to 3.00 tiles apart on the map all the way round, so a wagon must be equally long on the screen in every direction (depth stretched by 1.414, as for buildings). With plain blocks drawn at those logged places, the space between decks changes by 0.78 with today's rule and by 0.13 with equal length. The user picked equal length (green blocks). `aim_wagon` in `scripts/wagons.py` does it now: only the length is corrected, not the width. **The wheels carry the coupling:** in the game's own art it is part of the wheel picture (256 directions, pointing away from the wagon's middle), so it swivels with them and always meets its neighbour. The game's wheels: radius about 0.46 tiles, axles 0.94 apart, equally long in every direction, drawn about 0.2 tiles below the wheel point. Our detailed wheels were wrong (too small, no coupling) and the coupling must leave the wagon body. **Third version, rendered in full and in the game (2026-12-30):** equal length, detailed bogies with the coupling (`bogie` in `scripts/wagons.py`), the high deck (`MOVE` in `scripts/wagon_sprites.py`), cables looped back into the wagon. 1,024 pictures, 81 MB, about 26 minutes: run the card with one job of 32 frames at a time. 25 of 25 hidden checks pass. `look train` shows it beside a train of the game's own cars; pictures in `C:\My\factorio\game-reference\train-3`. **The user approved it as it is ("looks great, don't change anything"), dark wheels included. The wagon art is finished: don't alter it.** Order of work, from the user: plain shapes, then mechanics, then detail. The plain test is kept in `drafts/block-test`. **No new wagon renders until the blocks are right** (the user's wish: plain, quick tests first). The game's pictures are in `C:\My\factorio\game-reference\train-1` and `train-2`. No pictures for sloped (elevated) track.
- **The test mod** is in `test-mod`. In that folder, `python tools/modkit.py test` runs the hidden checks (20 pass), and `look factory` opens Factorio on the scene; `look photo` takes pictures for the guide, with none of the game's art in view (the user's wish, 2026-12-30). `tools` is a copy of the user's mod kit and isn't in git. The game's pictures are in `C:\My\factorio\game-reference\in-game-1` and `in-game-2`.
- **The guide for other modders is [README.md](../README.md)**, with pictures in `docs/pictures`. The repo is public: https://github.com/stonecodemonkey/factorio-entity-art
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

3. The wagons are finished. Left to do: the challenge text for the subreddit, a journal entry, and pictures without the game's art. The wagon sheets are 81 MB: decide how to share them before committing.

4. **In progress** (the user, 2026-12-30): a detailed diesel generator on one heavy-haul rail car, 17 tiles long, as an alternative to the gas turbine wagon and not instead of it. The blocks work in the game, as one wagon with one set of wheels under each pivot, and the user approved the motion. The user approved the part list. The model is `scripts/heavy_haul.py` (pictures in `out/heavy-haul`). The user approved the grey diesel. The car is done in a light industrial style, and the user approved its pivot. The diesel is done in full detail. The full set of pictures is in the test mod since 2026-12-31 (206 MB, shadows at half size) and passes the hidden tests. The user saw both shadow sizes in the game and keeps the half size: it flows with the train, the full size popped in late. The wagon pictures and the test mod's part of the wagons aren't in git yet (287 MB of pictures): decide how to share them. All thoughts are in [heavy-haul.md](heavy-haul.md).

**So a new session begins with the wagons (3), and by asking whether anyone has tried the guide, then (2).**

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
