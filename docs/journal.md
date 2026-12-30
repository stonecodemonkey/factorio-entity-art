# Journal

What we tried, what happened and what we learned, including mistakes. It's the raw material for a guide that lets other people do the same.

The work is shared: the user decides and judges the look, and Claude (an AI) does the research, writes the scripts and measures the results. Newest entries go at the bottom.

## 2026-12-30: Rules and safety, before any art

**Did:** collected the game's rules for building pictures in [sprite-rules.md](sprite-rules.md), from Wube's documentation, the game's own files and modders' forum posts. Looked at tools that let an AI drive Blender, in [blender-tools.md](blender-tools.md).

**Decided:** only the official Blender, with scripts we write ourselves. No add-ons or other people's code.

**Learned:** Factorio's view is tilted 45 degrees but its tiles look square. A model therefore has to be 1.414 times deeper than its tiles.

## 2026-12-30: Installing Blender

**Did:** installed Blender 5.3.1 with winget, Windows' built-in installer:

```powershell
winget show --id BlenderFoundation.Blender --exact --version 5.3.1 --source winget
winget install --id BlenderFoundation.Blender --exact --version 5.3.1 --source winget
```

The first command only shows the package, so you can check that it comes from the Blender Foundation and blender.org. Windows asks for administrator permission during the second.

**Checked:** the program is signed by the Blender Foundation. It runs without a window, with internet access and automatic scripts off.

## 2026-12-30: Reading other people's work

**Did:** read parts of four GitHub projects online. Nothing was run or saved, and no code was copied.

| Project | What we read | What it gave us |
|---|---|---|
| Dabemuc's sprite prototype | README and its two main scripts | The overall approach: fixed camera and sun, separate shadow render |
| blender-skills | Ten of its pages | What changed in recent Blender versions; check results by measuring and by looking |
| greenery | README, a note and one Lua file | Little: its settings are inside `.blend` files, which we don't open |
| factorio-modding-skill | Its page on drawing in the game, and a search of its publishing page | Nothing on making building art |

**Learned:** the prototype gets its directions by turning the camera and sun around one finished model. We suspected that clashes with the 1.414 rule.

## 2026-12-30: First renders, and a trap found

**Did:** wrote a check script that renders four simple pictures and measures them. To repeat it, from the project folder:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --factory-startup --disable-autoexec --offline-mode --python-exit-code 1 --python .claude\skills\factorio-sprites\scripts\check_setup.py
```

**Results:**

| Test | Expected | Measured |
|---|---|---|
| 3×3 base, made 1.414 deeper | 192×192 pixels | 192×192 |
| The same base turned to face east | About 272×136: wrong for its tiles | 272×136 |
| Round disc, height to width | 0.71 | 0.71 |
| Shadow of a post 2 units tall, reach to the right | 111 pixels | 112 |
| Shadow colour | Black | Black |

**Learned:** the suspicion was right. **You can't build one model and turn it.** The extra depth turns with it, and the base no longer fits its tiles. The parts have to be laid out again for each direction, while the camera and sun stay still.

**Not shown yet:** these are plain shapes. Nothing has been tested in the game, and nothing says yet whether our art can look good.

## 2026-12-30: Two skills

**Did:** wrote [blender-basics](../.claude/skills/blender-basics/SKILL.md) and [factorio-sprites](../.claude/skills/factorio-sprites/SKILL.md). A skill is a page of instructions that Claude reads when a task needs it. They're plain text, so people can read them too. Each says what has been tested and what hasn't.

**Next:** a plain 3×3 test building with one pipe.

## 2026-12-30: The first building

**Did:** made a plain machine from a script: base, body, cooling ribs, posts, control box, one pipe and a turning fan. To repeat it, from the project folder:

```powershell
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$safe = "--factory-startup", "--disable-autoexec", "--offline-mode"

# Watch it being built in a window (makes no pictures)
& $blender @safe --python scripts\test_building.py -- --watch

# Make the pictures, then the sprites, sheet and Lua (needs Python with Pillow)
& $blender --background @safe --python-exit-code 1 --python scripts\test_building.py
python scripts\make_sheets.py
```

The rendering took 17 seconds here, without using the graphics card.

**Results:** 28 measurements pass. In all four directions the base covers its 192×192 pixels, the pipe ends at the tile edge, and the shadow is black and falls right. Laying the parts out again for each direction works.

**Went wrong first:**

- **The shadow pictures couldn't be trimmed.** Almost invisible pixels were scattered over the whole picture. We now clear them.
- **One check was too strict.** One fan sheet serves all four directions, so its surroundings must match. One pixel differed by 13 of 255 and our limit was 12, which was a guess. The average difference was 0.2, so we now judge mainly by the average.

**Learned:**

- The game draws pipes centred on their tile, although a real pipe would sit higher on screen. Ours is moved south to match.
- The sun shines sideways and leaves the side facing us dark. A weak second light fixes that.

**Not shown yet:** the Lua hasn't been loaded by the game, and we haven't seen the building beside the game's own. It looks clean and plain: no wear, dirt or fine detail.

## 2026-12-30: Making it look worn

**Why:** the user pointed out that the game's machines look weathered, and ours looked like a clean toy.

**Studied first:** five of the game's machines, enlarged. That sheet is outside this folder because it shows Wube's art. They have near-black gaps, bright edges, brown grime over every colour, and rust at joints and rims.

**Did:** wrote four worn materials (paint, steel, dark metal, copper) in `scripts/worn_materials.py`. They use only Blender's own nodes: no downloads, no pictures. Shape, camera and light didn't change. The layers, from the bottom:

1. Patchy base colour
2. Rust streaks down the sides
3. Rust, then bare metal, on outer edges and in chips
4. Dark grime in gaps and near the ground

To repeat it, after the clean version above:

```powershell
& $blender --background @safe --python-exit-code 1 --python scripts\test_building.py -- --look worn
python scripts\make_sheets.py worn
```

While adjusting, add `--quick` to the first line. It makes one test picture in about 3 seconds instead of the whole set in about 28.

**Results** (north picture, brightness from 0 to 255):

| | Clean | Worn | The game's five |
|---|---|---|---|
| Darkest tenth is below | 50 | 35 | 12 to 26 |
| Middle | 85 | 68 | 46 to 73 |
| Average step between neighbouring pixels | 2.5 | 5.3 | 9 to 18 |

**It took three rounds.** The first was too timid. In the second, the body's wide rounded edges stayed perfectly painted, because the edge finder looked too narrowly. The third fixed that.

**Learned:**

- Wear has to be exaggerated. At 192 pixels wide, subtle wear disappears.
- Measuring against the game shows what is still missing: darker gaps and more small detail. Materials alone got about a third of the way on detail, so the rest probably has to come from shape: seams, bolts, pipes.

**Known limits:** the edge wear only shows in full renders (Cycles), so `--watch` still shows the clean look. The rust stripes on the south pipe's end cap look painted on.

## 2026-12-30: Two materials, and a machine with parts

**Why:** the user looked at the game's machines and gave us a rule: every surface is either bare weathered metal or weathered paint, and nothing is glossy apart from soft bright spots where the sun reflects.

**Did:**

- Rebuilt the four materials as two types, paint and bare metal, each in any colour. Paint is dull. Metal is fully metallic, but rough, so it gets a soft highlight. The first worn version was replaced; its picture is kept.
- Added parts to the same building: wall panels with gaps, bolts, a vent, corner strips, deck plates, pipes, hoses, a small tank, and an open pipe end with a flange.

Pictures: [clean](pictures/1-clean.png), [worn](pictures/2-worn.png), [detailed](pictures/3-detailed.png).

To repeat it, with `$blender` and `$safe` as before:

```powershell
& $blender --background @safe --python-exit-code 1 --python scripts\test_building.py -- --look detailed
python scripts\make_sheets.py detailed
```

**Results** (north picture, brightness from 0 to 255; 28 of 28 position and shadow checks pass):

| | Clean | Worn | Detailed | The game's five |
|---|---|---|---|---|
| Darkest tenth is below | 50 | 35 | 30 | 12 to 26 |
| Middle | 85 | 68 | 67 | 46 to 73 |
| Average step between neighbouring pixels | 2.5 | 5.3 | 6.7 | 9 to 18 |

**Went wrong first:**

- **Small parts lost all their paint.** Wear reached as far in from the edge on a small panel as on the big body. Each material now has its own reach.
- **Black specks on the vent.** Two bars of its frame were in exactly the same place.
- **The pipe ended 2 pixels short.** The measurement caught it; it was hard to see. The model was fixed, not the check.

**Learned:**

- Parts did more for the look than another layer of wear would have. Gaps and bolts give wear a place to sit.
- Parts have to be chunky. Bolts are about 4 pixels wide, much bigger than real ones.
- Different parts show in each direction, which makes the four pictures look like one real object.

**Still short of the game:** gaps aren't as dark and there is less fine contrast. Wube improves contrast and edges by hand after rendering ([FFF-146](https://factorio.com/blog/post/fff-146)). A small script could try the same.

## 2026-12-30: The finishing step

**Why:** the user found the wear close to right, but the pictures were still softer and paler than the game's. Wube finishes its renders by hand.

**Did:** wrote `scripts/finish.py`, which does it the same way every time: darken the darks, raise contrast between neighbouring parts, sharpen. It works on finished renders, so it takes seconds:

```powershell
python scripts\make_sheets.py detailed --finish
```

**Results** (north picture):

| | Before | After | The game's five |
|---|---|---|---|
| Darkest tenth is below | 30 | 12 | 12 to 26 |
| Middle | 67 | 58 | 46 to 73 |
| Average step between neighbouring pixels | 6.7 | 12.1 | 9 to 18 |

All 28 checks still pass. Picture: [finished](pictures/4-finished.png).

**Went wrong first:** the darks were too dark (9), so the setting was eased.

**Learned:**

- This small step closed most of the remaining gap, for almost no time.
- Finish the whole render before trimming it. Then the body and the fan get the same treatment and still fit together.
- Blur with transparency taken into account, or the empty background can leak in and draw a line around the building.
- Being inside the game's numbers doesn't make it the same. Beside the game's machines, ours has a hard square base. Theirs have uneven outlines and a speckled dirt edge where they meet the ground.

## 2026-12-30: Standing on the ground

**Why:** beside the game's machines, ours looked like a model on a display stand. The cause was where it meets the ground: a square slab, and a clean, hard edge.

**Did:**

- **Outline:** a new look, `outline`. An uneven deck replaces the slab, with four separate feet on arms and a small step.
- **Dirt edge:** `dirt_edge()` in `scripts/finish.py` puts dark specks around the base that thin out over a few pixels. It uses a picture of the base alone, so no dirt floats around the roof.

```powershell
& $blender --background @safe --python-exit-code 1 --python scripts\test_building.py -- --look outline
python scripts\make_sheets.py outline --finish --dirt
```

**Results:** all 28 checks pass. Picture: [outline](pictures/5-outline.png).

| | Slab | Uneven, with dirt | The game's five |
|---|---|---|---|
| Partly see-through pixels | 2% | 9 to 11% | 9 to 15% |
| How far the bottom edge moves up and down | 0 pixels | 22 to 65 | 15 to 138 |
| How much of its rectangle it fills | 95% | 82 to 85% | 76 to 95% |

**Changed a check:** the base no longer fills its 3x3 tiles exactly, on purpose. For this look, the check is that it stays inside its tiles and comes within 14 pixels of every edge. My first version forgot that height shows as further up on screen, and failed a correct picture.

**Learned:**

- The slab was useful for proving sizes, but bad for looks. Prove the size first, then break up the edge.
- The dirt edge is a small script that works for any building with a picture of its base.

## 2026-12-30: The third skill

**Did:** wrote [mechanical-modelling](../.claude/skills/mechanical-modelling/SKILL.md): the order of work, part sizes that show up at 64 pixels per tile, the two materials, and how to judge the look against the game.

**Learned:** we made the materials before the parts, then had to adjust them again. Next time: plain shape, parts, materials, base, finishing.

**Not shown yet:** the skill comes from one building. A second, different one will show which of its advice holds in general. The part helpers also still sit inside the test building's script, and need a shared file first.

## 2026-12-30: A second building, and a round one

**Why:** the skills came from one box-shaped machine. A round one shows which advice holds in general. It's also harder: tiles are 1.414 times deeper on the ground, but a round drum has to stay round.

**Did:**

- Moved the shared parts, camera, light and rendering into `scripts/kit.py`. The test building was rendered again and compared: 24 pictures, largest difference 1 of 255.
- Built a mixing vat: an open drum with a turning stirrer, two pipes, a ladder, a drain valve, and a motor, cabinet, tank and filters in the corners.

```powershell
& $blender --background @safe --python-exit-code 1 --python scripts\mixing_vat.py
python scripts\make_sheets.py --building mixing-vat --finish --dirt
```

**Results:** 32 of 32 checks pass. Picture: [mixing vat](pictures/6-mixing-vat.png). It needed one quick round and one full render, where the first building took many.

| | Vat | The game's five |
|---|---|---|
| Darkest tenth is below | 14 | 12 to 26 |
| Middle | 59 | 46 to 73 |
| Average step between neighbouring pixels | 13.1 | 9 to 18 |

**Went wrong first:**

- **A pipe joint poked up through the liquid.** Pipes meet a round body at a different distance in each direction. No measurement caught it; looking did.
- **The scum on the liquid looked like camouflage.** It now lies in rings around the stirrer.

**Learned:**

- The spare depth around a round body is useful: the four corners hold the parts that make each side different.
- Place what is fixed to the drum by angle, and what stands on the ground by tile.
- A rectangle cut around a round opening would catch the parts beside it, so the stirrer's layer is cut out as an oval.
- The materials, finishing step and dirt edge worked on the new shape without changes.

## 2026-12-30: Smoother copper, connected corners

**Why:** the user agreed that the vat's copper was too rough, and that its corners looked separate from the drum.

**Did:** gave each material its own grain, so pipes are smooth while plates stay rough. Added a low floor, beams between the corner plates and struts to the drum, and moved the corner parts closer in. All 32 checks still pass. Picture: [the improved vat](pictures/7-vat-connected.png).

## 2026-12-30: Something hot

**Did:** built a furnace with a firebox, a chimney, hot pipes and a coil. The machine is rendered cold. Three more pictures hold only light: the glow, 16 frames of fire, and the light on the ground. The game's own furnaces work this way.

```powershell
& $blender --background @safe --python-exit-code 1 --python scripts\hot_furnace.py
python scripts\make_sheets.py --building hot-furnace --finish --dirt
```

**Results:** 8 of 8 checks pass, three of them new: the glow stays on the machine, the ground light fades before the canvas ends, and the fire loops. Picture: [cold, warming up, hot, and at night](pictures/8-hot-furnace.png).

**Went wrong first:**

- **Hot pipes looked like flat orange stickers.** They now glow unevenly, and less where they curve away.
- **The green status light got into the glow pictures.** It is switched off for them now.
- **The flames were hidden** behind the top of the opening. The camera looks down, so they had to move to the front.

**Learned:**

- With the sun off, Blender renders exactly what the game wants: light on black.
- One model gives all the layers, so they line up by themselves.

**Not shown yet:** the night picture is our own impression, not how the game draws night. The Lua hasn't been loaded by the game.

## 2026-12-30: Welds and a patch plate

**Why:** the user liked the bolted flanges, and asked about welded joints.

**Did:** the rule is to bolt what someone has to open, and weld the rest. On the vat, both pipes, the struts, the drain valve and the tank's feed pipe are now welded on, and the tank has welded seams. A steel patch covers an old hole in the drum. The flanges and the rim stay bolted. Picture: [close-ups, before and after](pictures/9-vat-welds.png).

**Results:** 32 of 32 checks pass. The furnace was rendered again, because it shares the same parts file: 22 pictures, largest difference 1 of 255.

**Went wrong first:**

- **A gap we had never seen.** One pipe started about 0.15 of a tile short of the drum. It was hidden from the camera, and turned up when working out where the weld should go.
- **The welds on the struts looked like eyelets.** They were plain rings, but the bars slope. The bead now follows the line where bar and wall meet.

**Learned:**

- Beads are drawn many times too thick, and are still subtle. At real size the patch plate does most of the work.
- Look at small details enlarged. The eyelets didn't stand out in the normal preview.

## 2026-12-30: The guide

**Why:** the user wanted a repo that other people can read and link to, with pictures.

**Did:** made this folder a git repo, and wrote the guide as its front page, [README.md](../README.md). Renders stay out of the repo, because the scripts make them again.

## 2026-12-30: In the game at last

**Why:** the guide admitted that nothing had been in the game. The user asked for a real test, with pipes and inserters.

**Did:** made a small mod, `test-mod/entity-art-test`, that turns the vat and the furnace into working machines. It uses the Lua from `make_sheets.py` unchanged. First a hidden game ran the checks, then the visible game opened on a scene with our machines at work beside the game's own.

After rendering both buildings as before, copy the art into the mod:

```powershell
python scripts\update_test_mod.py
```

**Results:** 17 of 17 hidden checks pass, counting runs with Space Age and with the base game alone.

| Checked | Result |
|---|---|
| The game loads our Lua and sprites | Yes, at the first try |
| The vat, facing all four ways: water in and oil out through pipes, coal in and stone out by inserters | Works |
| Turning the vat moves its pipe ends, and a pipe beside them stays dry | Yes |
| The furnace: ore from a belt, coal from a chest, plates taken out | Works |
| Both can be placed by hand, block 3x3 tiles, and can be picked up | Yes |

In the game's own pictures the sizes match, and the pipes join without a gap in all four directions.

**Went wrong:**

- **At night the furnace lights up its whole body,** as if it stood in daylight. The game's furnaces light only the fire and a patch of ground. The next entry has the cause.
- The first test layout left some inserters without power, so five checks failed. The layout was wrong, not the machines.

## 2026-12-30: The furnace's light at night

**Went wrong first:** we blamed our own light pictures. They turned out to be black over the furnace's roof, so the light had to come from somewhere else.

**Cause:** the game gives every machine that burns fuel a white light of its own. Its own furnaces switch that off, and our test mod didn't. It's one line in the mod: `light_flicker = { color = { 0, 0, 0 } }`. The art didn't change.

**Results** (how much of its daylight brightness a machine keeps at night, from the game's own pictures):

| | Before | After |
|---|---|---|
| Our furnace's roof | 77% | 30% |
| The game's electric and steel furnaces | 30% | 30% |

A new check makes sure the light stays off: 19 of 19 hidden checks pass.

**Learned:** measure where a fault comes from before changing the art. And test at night: by day this can't be seen.

**Still different:** the game's furnaces throw a brighter patch of light on the ground in front than ours does.

## 2026-12-30: Pictures from the game, without the game's art

**Why:** the user wanted the guide to show our machines in the game, with none of Wube's art in the picture.

**Did:** made a second scene, `test-mod/tests/scenes/photo.lua`. More of a normal picture belongs to the game than we expected: the ground, the caps on open pipes, clouds, power poles and the player. So the scene has its own soil, made from noise by `update_test_mod.py`, and a copy of the vat without caps that needs no power. The scene stops with an error if anything but our six machines is there.

Pictures: [day](pictures/11-in-game-day.png) and [night](pictures/12-in-game-night.png).
