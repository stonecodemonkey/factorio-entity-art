# Factorio art from Blender scripts

## What this is

We're learning to make original art for Factorio mods, without having done 3D modelling before. This is where we share how it goes, so that others can learn along with us.

The method: describe a machine in a script, let [Blender](https://www.blender.org/) render it, and let a second script cut the sprites and write the Lua. There is no hand modelling, no downloaded models or textures, and none of the game's own art.

Each thing we explore becomes a story, with the mistakes left in. New ones are added as we go.

## The stories

### 1. Your first machines

A round mixing vat and a hot furnace, from a plain box to worn machines that work in the game. **Start here if you're new:** it covers the set-up, the camera, the size, the shadow and the weathered look.

![Our machines in Factorio by day: the vat facing four ways, a cold furnace and a burning one](docs/pictures/11-in-game-day.png)

- **Read:** [the walkthrough](docs/first-machines.md)
- **Try it in the game:** the mod is in this repo, in `test-mod/entity-art-test`

### 2. Trains

A roboport on rails, the gas turbine that powers it, and a 17-tile heavy-haul diesel generator. It's about motion as much as looks: hundreds of directions, wheels that follow the track, and pictures that can get too heavy for the game.

![Three wagons on one track: the long heavy-haul diesel, the gas turbine and the roboport](docs/pictures/trains/all-three.jpg)

- **Read:** [the walkthrough](docs/trains.md)
- **Try it in the game:** [download the mod](https://github.com/stonecodemonkey/factorio-entity-art/releases/tag/trains-1), about 190 MB. The wagons roll and couple, and nothing more

## See it in the game

Each story has its own small mod for Factorio 2.1, and you can use them together. They're for looking at the art, not for a save you care about.

| Story | Where to get it |
|---|---|
| Your first machines | In this repo: copy `test-mod/entity-art-test` into your mods folder. [Step by step](docs/first-machines.md#see-it-in-the-game) |
| Trains | A [separate download](https://github.com/stonecodemonkey/factorio-entity-art/releases/tag/trains-1), because its pictures are too big for this repo. [Step by step](docs/trains.md#see-them-in-the-game) |

## Make your own

You need Windows, Blender 5.3 and Python 3, all free. You don't need a graphics card or Factorio for the first story. [Set it up and make your first render](docs/first-machines.md#try-it).

You don't have to write Python yourself. We work with an AI, [Claude Code](https://claude.com/claude-code): it writes the scripts and measures, and a person judges the look. [How we work with it](docs/first-machines.md#make-your-own)

These pages go with every story:

- [sprite-rules.md](docs/sprite-rules.md): the rules for Factorio pictures, with sources
- [.claude/skills](.claude/skills): the instructions the AI follows, readable for people too
- [journal.md](docs/journal.md): what we tried on the buildings, in order, with the mistakes
- [blender-tools.md](docs/blender-tools.md): other tools that let an AI use Blender, and why we didn't install any
- [status.md](docs/status.md): where the project stands

## Licence

MIT, for the scripts, the pages and the pictures. Factorio belongs to Wube Software. This project isn't made or approved by them.
