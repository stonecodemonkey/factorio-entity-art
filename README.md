# Factorio building art from Blender scripts

**How do you make building art for a Factorio mod when you've never done 3D modelling?** This is one way that got us surprisingly far: describe the machine in a script, let Blender render it, and let a second script cut the sprites and write the Lua.

| ![A round mixing vat with a turning stirrer](docs/pictures/mixing-vat.gif) | ![A furnace with fire and glowing pipes](docs/pictures/hot-furnace.gif) |
|---|---|
| Mixing vat: four directions, moving stirrer | Furnace: fire, glow and light on the ground |

All of it is made by the scripts in this repo. There is no hand modelling, no downloaded textures or models, and none of the game's own art.

**Tested in Factorio 2.1:** the vat and the furnace work as real machines. The vat takes water and gives oil through pipes, facing all four ways, and inserters load and empty both. Beside the game's own machines the sizes match, and the pipes join without a gap. What we haven't tried: buildings that aren't 3×3, and use in a real mod.

![Our machines in Factorio by day: the vat facing four ways, a cold furnace and a burning one](docs/pictures/11-in-game-day.png)

This picture was taken in the game. The soil is ours too, so that nothing in it is Wube's art.

## Try it

You need Windows, [Blender](https://www.blender.org/download/) 5.3 and [Python 3](https://www.python.org/downloads/). We used Blender 5.3.1 and Python 3.13. You don't need a graphics card, or Factorio.

1. Install Blender, from its website or with Windows' own installer:

   ```powershell
   winget install --id BlenderFoundation.Blender --exact --source winget
   ```

2. Install Pillow, which Python uses for pictures:

   ```powershell
   python -m pip install pillow
   ```

3. Get this repo, with **Code > Download ZIP** or with Git, and open PowerShell in its folder.

4. Tell PowerShell where Blender is. Do this again in each new window:

   ```powershell
   $blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
   $safe = "--factory-startup", "--disable-autoexec", "--offline-mode"
   ```

5. Watch a simple machine being built, part by part. This makes no pictures:

   ```powershell
   & $blender @safe --python scripts\test_building.py -- --watch
   ```

6. Render the mixing vat. It took about a minute on our computer:

   ```powershell
   & $blender --background @safe --python-exit-code 1 --python scripts\mixing_vat.py
   ```

7. Turn the renders into sprites:

   ```powershell
   python scripts\make_sheets.py --building mixing-vat --finish --dirt
   ```

   It should end with `RESULT all checks passed`. Look in `out\mixing-vat-finished`: `preview.png` shows all four directions, and the sprites and `mixing-vat.lua` are beside it.

For the furnace, use `hot_furnace.py` and `--building hot-furnace`.

## See it in the game

The folder `test-mod/entity-art-test` is a small mod with both machines, for Factorio 2.1. It's for looking at the art, not for a save you care about.

1. Close Factorio.
2. Press **Windows + R**, enter `%APPDATA%\Factorio\mods`, and copy the `entity-art-test` folder into the folder that opens.
3. Start Factorio, and start a new game.
4. Craft a **Mixing vat (art test)** or a **Hot furnace (art test)** by hand, from 10 iron plates each.
5. The vat needs power, water and coal. The furnace needs ore and coal, like a stone furnace.

To test your own changes, run `make_sheets.py` for both buildings and then `python scripts\update_test_mod.py`, and copy the folder again. To remove the mod, delete its folder.

## The five things that matter most

These are the traps for a beginner. The full list, with sources, is in [sprite-rules.md](docs/sprite-rules.md).

1. **Look down at 45 degrees, without perspective.** In Blender that's an orthographic camera.
2. **Make the model 1.414 times deeper than its tiles.** The tilted camera squashes depth, and this cancels it. A 3×3 building stands on 3 × 4.24.
3. **Don't build one model and turn it.** The extra depth turns with it, and it no longer fits its tiles. Keep the camera and sun still, and lay the parts out again for each direction.
4. **Render the shadow as its own black picture.** It falls to the right.
5. **Render 64 pixels per tile,** and use `scale = 0.5` in the Lua.

## From plain box to worn machine

The first four pictures are the same machine. This is the order we'd use next time; we made the materials before the parts, and had to adjust them again.

### 1. Plain shape

Get the size, pipes and shadow right first. It will look like a clean toy.

![A plain, clean machine facing four ways](docs/pictures/1-clean.png)

### 2. Parts

Panels with gaps, bolts, a vent, hoses, a tank. They did more for the look than extra wear, because dirt and rust need somewhere to gather. Make parts chunky: a bolt is about 4 pixels wide, far bigger than a real one.

### 3. Weathered materials

Every surface is either weathered paint or bare weathered metal, and nothing is glossy. Blender makes the patches, rust, chips and grime by calculation. Exaggerate them, because subtle wear disappears at this size.

![The same machine with parts and worn materials](docs/pictures/3-detailed.png)

### 4. Finishing

Darken the gaps, raise the contrast and sharpen. A script does it in seconds, and it closed most of the gap that was left to the game's look.

![The same machine, darker and sharper](docs/pictures/4-finished.png)

### 5. Standing on the ground

Replace the square slab with an uneven base, and add a speckled dirt edge.

![The same machine on an uneven base with a dirt edge](docs/pictures/5-outline.png)

### 6. Then something harder

The round vat reused the same parts and materials. It took far fewer rounds than the first machine.

![The mixing vat facing four ways](docs/pictures/10-vat-finished.png)

Bolt what someone has to open, and weld what never comes apart. A welded patch plate shows more than any weld:

![Welds and a patch plate, close up, before and after](docs/pictures/9-vat-welds.png)

A hot machine is a normal cold picture with separate layers of light on top: glow, fire, and light on the ground.

![The furnace cold, warming up, hot, and at night](docs/pictures/8-hot-furnace.png)

The night picture above is our own impression. This is how the game draws it, with only the bottom right furnace burning:

![The same machines in Factorio at night, with one furnace glowing](docs/pictures/12-in-game-night.png)

**One trap in the game:** a machine that burns fuel gets a white light of its own, which shows its whole body at night. The game's furnaces switch it off, with `light_flicker = { color = { 0, 0, 0 } }` in the `energy_source`. Our test mod does the same.

## Make your own

Copy `scripts/mixing_vat.py` and change it. It has the sizes at the top, one function for each part, and a list of steps at the end. Boxes, pipes, bolts, plates and welds come from `scripts/kit.py`. Add `-- --quick north` to the Blender command for a single test picture in a few seconds.

You don't have to write Python yourself. This is how we worked, with [Claude Code](https://claude.com/claude-code) opened in this folder:

- Ask for one change at a time, in your own words: "the copper is too rough", "the corners look like separate machines".
- Ask for a before and after picture each time.
- Let the AI measure what can be measured. Judge the look yourself, beside the game's machines.

The AI reads the instructions in [.claude/skills](.claude/skills), which are plain pages that people can read too:

- [blender-basics](.claude/skills/blender-basics/SKILL.md): running Blender from scripts, safely
- [factorio-sprites](.claude/skills/factorio-sprites/SKILL.md): camera, light, directions, sheets and Lua
- [mechanical-modelling](.claude/skills/mechanical-modelling/SKILL.md): shapes, part sizes, wear, welds and hot parts

[CLAUDE.md](CLAUDE.md) holds our own rules for the AI, with paths from our computer. Change it to suit yours.

## More

- [journal.md](docs/journal.md): everything we tried, in order, with the mistakes
- [blender-tools.md](docs/blender-tools.md): other tools that let an AI use Blender, and why we didn't install any
- [wagons.md](docs/wagons.md) and [heavy-haul.md](docs/heavy-haul.md): notes on three train wagons. Their scripts are here; their pictures are too big for this repo and aren't available yet
- [status.md](docs/status.md): where the project stands

Organic buildings, like those on Gleba, would be much harder to make this way. We haven't tried.

MIT licence, for the scripts, the pages and the pictures. Factorio belongs to Wube Software. This project isn't made or approved by them.
