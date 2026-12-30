# Tools that let an AI drive Blender

Researched 2026-12-30. None of these tools has been installed or tried. Star counts are from GitHub that day.

Current Blender: 5.3.1 (winget `BlenderFoundation.Blender`), free. Installed 2026-12-30.

## Two ways to work

- **Live:** an MCP server talks to an open Blender window. You watch and can adjust things by hand.
- **Background:** Claude writes a script and runs Blender with no window. It's repeatable, and it needs no add-on or MCP server.

Making sprites is mostly background work: every direction and frame has to render the same way each time. Live helps while shaping the model.

## General tools

| | Blender Lab MCP server | MCP for Blender | blender-skills |
|---|---|---|---|
| Kind | MCP, live | MCP, live | Skills and scripts, mainly background |
| Made by | Blender's own lab | Community, 42,598 stars | Community, 8,439 stars, started 2026-10-14 |
| Needs | Blender 5.1+ | Blender 3.0+ | Blender 5.2 or 5.3, Python 3.9+ |
| Good for | Reading and scripting a scene, Blender's manual | The same, plus free assets and AI-made models (some paid) | Teaching Claude modelling, rendering and checking |
| Licence | Not checked | GPL-3.0 | MIT |
| Usage data | Not found | Sends an anonymous record unless `DISABLE_TELEMETRY=true` | Nothing in its README |
| Link | blender.org/lab/mcp-server | github.com/ahujasid/mcp-for-blender | github.com/EL4CTEO/blender-skills |

- Blender's site blocks automated reading, so the Blender Lab column comes from Anthropic's announcement and other people's guides.
- In the Claude desktop app, the Blender Lab server is a connector. In Claude Code it's added by hand from its source.
- The two MCP servers use the same port (9876). Install one, not both.
- They run whatever Python the AI writes, with the user's full access to the computer. Save work first.

## For Factorio

| | What it is | State |
|---|---|---|
| Dabemuc/poc-factorio-sprite-rendering-from-blender | A Blender 5.2 rig and script: 45-degree camera, separate shadow, 1, 4 or 8 directions, sprite sheet and Lua at 64 pixels per tile | Prototype from one day (2026-10-14), 0 stars, **no licence** |
| akissan/greenery | A mod with a Blender template scene | 2021, 1 star, **no licence** |
| montmorill/factorio-modding-skill | A Claude skill for Factorio 2.1 mods, with tests in the real game. Its README doesn't mention making art | 2026-12-28, 0 stars, licence unclear |

No licence means we may read them, but not copy their code or files.

Checked in the prototype's code against [sprite-rules.md](sprite-rules.md):
- Camera, scale and separate shadow agree with ours.
- It makes directions by turning the camera and sun around one finished model. With the 1.414 depth rule, that breaks the fit to the tiles ([journal.md](journal.md)).
- Its sun points right and well toward the viewer, so shadows fall to the bottom right. The game's fall almost straight right.
- No sign in its Factorio path of the 1.414 depth rule, so a model built 1 unit per tile would look too short.

No tool was found that uses AI to make Factorio building art from start to finish.

## What we decided

The official Blender alone, with our own background scripts and skills. None of the tools above get installed; they are reading material only. The safety rules are in [CLAUDE.md](../CLAUDE.md).
