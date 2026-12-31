# Factorio art from Blender scripts

## What this is

[Blender](https://www.blender.org/) is a free program for making 3D pictures. This repo is about using it to make original art for Factorio mods, by script instead of by hand, and without having done 3D modelling before.

Below are the ideas and the tools. The machines and trains further down are examples: each one shows the tools at work, with the mistakes left in.

## The ideas

Blender works a lot like a photo studio.

| In Blender | In plain words | For Factorio |
|---|---|---|
| **Mesh** | The shape of a thing | Simple, chunky parts: boxes, pipes, bolts |
| **Material** | What it seems to be made of | Weathered paint or bare metal |
| **Light** | The sun | Always from the same side |
| **Camera** | Where you look from | From above at 45 degrees, without perspective |
| **Render** | Taking the picture | One for each direction the thing can face |

**New to Blender? Start with [Blender in plain words](docs/blender-basics.md):** each of these ideas, with screenshots.

### Materials make the theme

These two are the same shape, with the same light and the same camera. Only the materials are different.

![The same machine twice: with clean, plain materials, and with worn paint and bare metal](docs/pictures/same-shape.jpg)

A material mostly answers three questions:

1. **What colour is it?** Real surfaces are never one even colour, so ours are patchy.
2. **Is it metal?** Metal takes its look from the light around it. Paint, rubber and rust don't.
3. **Is it rough or smooth?** Smooth surfaces shine, rough ones look dull. Ours are all fairly rough.

Then comes the wear, in layers: rust streaks down the sides, bare metal where edges are chipped, and dirt in the corners.

**What makes things look as if they belong together is having few materials and using them everywhere.** Ours follow one rule: every surface is either weathered paint or bare weathered metal, and nothing is glossy. That's why a mixing vat, a furnace and a train can stand side by side. A different rule would give a different theme, with the same shapes.

**See [Materials and themes](docs/materials.md):** paint and metal side by side, the wear one layer at a time, 18 of our materials, and one machine in three themes.

## The tools

| Step | What does it |
|---|---|
| **1. Build the shape** | A script for each machine, with shared parts in [kit.py](scripts/kit.py): boxes, pipes, bolts, plates, welds |
| **2. Choose the materials** | [worn_materials.py](scripts/worn_materials.py): each material is one line, with paint or metal, its colours, and how far the wear reaches |
| **3. Render** | Blender, run by the script, once for each direction |
| **4. Finish** | [finish.py](scripts/finish.py): deeper darks, more contrast, sharper |
| **5. Make the sprites** | [make_sheets.py](scripts/make_sheets.py): cuts the pictures, packs them, and writes the Lua for the game |

There are no downloaded models or textures, and none of the game's own art.

You need Windows, Blender 5.3 and Python 3, all free. [Set it up and make your first render](docs/first-machines.md#try-it).

You don't have to write Python yourself. We work with an AI, [Claude Code](https://claude.com/claude-code): it writes the scripts and measures, and a person judges the look. [How we work with it](docs/first-machines.md#make-your-own)

## The tools at work

### 1. Your first machines

**Shows:** shapes, materials, wear, shadow and glow. A mixing vat and a furnace go from a plain box to worn machines that work in the game. Start here to try it yourself.

![Our machines in Factorio by day: the vat facing four ways, a cold furnace and a burning one](docs/pictures/11-in-game-day.png)

- **Read:** [the walkthrough](docs/first-machines.md)
- **Try it in the game:** [download the mod](https://github.com/stonecodemonkey/factorio-entity-art/releases/tag/machines-1), about 1.5 MB. Both machines work

### 2. Trains

**Shows:** motion, hundreds of directions, one theme across very different machines, and what happens when pictures get too heavy. A roboport on rails, the gas turbine that powers it, and a 17-tile heavy-haul diesel.

![Three wagons on one track: the long heavy-haul diesel, the gas turbine and the roboport](docs/pictures/trains/all-three.jpg)

- **Read:** [the walkthrough](docs/trains.md)
- **Try it in the game:** [download the mod](https://github.com/stonecodemonkey/factorio-entity-art/releases/tag/trains-1), about 190 MB. The wagons roll and couple, and nothing more

## See it in the game

Each example has its own small mod for Factorio 2.1, and you can use them together. They're for looking at the art, not for a save you care about.

| Example | Where to get it |
|---|---|
| Your first machines | [Download](https://github.com/stonecodemonkey/factorio-entity-art/releases/tag/machines-1), 1.5 MB. [Step by step](docs/first-machines.md#see-it-in-the-game) |
| Trains | [Download](https://github.com/stonecodemonkey/factorio-entity-art/releases/tag/trains-1), about 190 MB. [Step by step](docs/trains.md#see-them-in-the-game) |

## More

- [sprite-rules.md](docs/sprite-rules.md): the rules for Factorio pictures, with sources
- [.claude/skills](.claude/skills): the instructions the AI follows, readable for people too
- [journal.md](docs/journal.md): what we tried on the buildings, in order, with the mistakes
- [blender-tools.md](docs/blender-tools.md): other tools that let an AI use Blender, and why we didn't install any
- [status.md](docs/status.md): where the project stands

## Licence

MIT, for the scripts, the pages and the pictures. Factorio belongs to Wube Software. This project isn't made or approved by them.
