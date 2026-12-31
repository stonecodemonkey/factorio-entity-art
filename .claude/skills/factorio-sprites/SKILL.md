---
name: factorio-sprites
description: Turn a Blender model into Factorio 2.1 building pictures. Covers camera, sun, 64 pixels per tile, the 1.414 depth rule, separate shadow, four directions, animation frames, sprite sheets, shift and Lua. Use when setting up, rendering or checking art for a Factorio entity.
---

# Factorio sprites

Use the `blender-basics` skill for running Blender. The rules and their sources are in `docs/sprite-rules.md`; this is how we carry them out.

**State, 2026-12-30:** everything here has been tried on a plain test building and measured from its pictures. The mixing vat and the hot furnace also work in the game, with the Lua from `make_sheets.py` unchanged (`test-mod`).

Working examples: `scripts/test_building.py` builds and renders (`--watch` shows it in a window), and `scripts/make_sheets.py` makes the sprites, sheet, Lua and checks.

## Check the setup first

`scripts/check_setup.py` in this skill renders a plate, a disc and a post into `out/check/` and measures them. It takes a few seconds. Run it on a new computer, after a Blender update, or after changing the camera or sun. It must end with `all checks passed`. Its `setup()` is the reference for the settings below.

## Coordinates

The game counts y downward (south). Blender counts it upward (north). A tile position from the Lua becomes:

```python
DEPTH = 2 ** 0.5
blender_x = game_x
blender_y = -game_y * DEPTH
```

- Ground is `z = 0`, and the middle of the footprint is at the origin.
- Something at height `h` appears `0.707 * h` tiles higher on screen. See the pipe rule below.
- **Pipes:** the game draws a pipe centred on its tile, about 0.86 of a tile thick, joints included. A real pipe sits higher. Move ours south by its centre height (`blender_y -= height`), and the two cancel on screen.
- Stretch **positions and straight lengths** north to south by 1.414. Keep round things round, and fill the spare depth with other parts.

## Camera, sun and canvas

| Setting | Value |
|---|---|
| Camera | `ORTHO`, turned `(45°, 0, 0)`, south of the model and above it, aimed at the origin |
| `sensor_fit` | `HORIZONTAL` |
| `ortho_scale` | Canvas width in tiles |
| Resolution | Canvas tiles × 64, at 100% |
| Sun | Turned `(0, -39.3°, 0)`: light goes right and down, so the shadow falls straight right |
| Colour | `Standard` |
| Background | `film_transparent = True` |

- With only that sun, the side facing the camera gets no direct light. We add a weak second sun from the camera (1.2 against 4.0) that casts no shadow, and a dim sky (0.4). Our own choice, not the game's.
- Use an even number of pixels each way, so the origin is exactly in the middle.
- Leave room above for height and on the right for the shadow. A shadow is `0.82 × height` tiles long.
- The sun angle is one modder's value. They also turn it 5 degrees; we haven't settled which way, so ours is 0.

## Body and shadow

Render twice, with the same camera and canvas.

| | Body | Shadow |
|---|---|---|
| Model | Visible | `visible_camera = False`: unseen, but still casts a shadow |
| Ground plane | Hidden from render | Shown, with `is_shadow_catcher = True` |
| Lua | Normal layer | `draw_as_shadow = true` |

The shadow must come out pure black with transparency. Render it with the main sun only: turn off the second sun and the sky. A few almost invisible pixels remain far from the shadow (up to 8 of 255). Clear them before trimming, or nothing gets trimmed.

## Four directions

**Don't turn the finished model, or the camera and sun around it.** The depth stretch would turn too: a 3×3 base facing east measured 272×136 pixels, not 192×192.

Instead, turn the **tile layout**, then build the model again for each direction, with the camera and sun fixed:

```python
def turn(x, y, quarter_turns):      # game coordinates, clockwise: north, east, south, west
    for _ in range(quarter_turns):
        x, y = -y, x
    return x, y
```

A pipe connection at `(0, -1)` facing north goes to `(1, 0)`, `(0, 1)`, then `(-1, 0)`. The square base stays the same; the parts move around on it.

Never mirror or rotate a finished picture: its light would come from the wrong side.

## Frames and sprite sheets

- Frames go left to right, then down. All frames of a layer have the same size.
- For a loop, the frame after the last must equal the first, so leave that repeat out. A wheel with 8 equal teeth only has to turn one eighth.
- Animate only the moving parts, as a layer over a still body. The still layers use `repeat_count`.
- For a part inside an opening, render the whole building with it and cut out a rectangle around the opening. The housing then hides and shades it correctly. If the surroundings look the same in every direction, one sheet serves all four.
- Cut the empty edges with **one** box that fits every frame, or the picture will jitter.
- An image file can be up to 8192 pixels wide.

## Trains and other large vehicles

Plan the weight before the detail. Our 17-tile wagon's shadows popped in late or lost pieces in some launches; the cause is still open, so check shadows in the visible game, in more than one launch.

- Start with plain blocks and a coarse set, and look at it at normal train speed (0.5 tiles a tick or more), not in slow motion.
- Pack shadows at half the width and height, with `scale = 1` instead of `0.5`.
- Add up the pixels (width x height x directions, all layers) and compare with the game's locomotive: about 180 million on flat track.
- Spend detail on big shapes and colours that show at speed. Fine detail is lost.

## Position and Lua

After cutting the empty edges, in pixels counted right and down:

Keep every cut-out an even number of pixels wide and high, so its middle is a whole pixel.

```
shift = (middle of the cut-out − middle of the full render) / 64
```

```lua
{
  layers = {
    { filename = "__my-mod__/graphics/entity/thing/thing-north.png",
      width = 200, height = 220, scale = 0.5, shift = {0, -0.2} },
    { filename = "__my-mod__/graphics/entity/thing/thing-north-shadow.png",
      width = 260, height = 150, scale = 0.5, shift = {0.6, 0.1}, draw_as_shadow = true },
  }
}
```

The numbers are examples: the script that makes the sheet should write the real ones. Body and shadow each have their own size and shift. Check property names in `doc-html/prototype-api.json`.

## Finishing and the ground

- `scripts/finish.py` darkens the darks, raises contrast and sharpens. Use it on whole renders, before trimming, on the body and moving parts alike, never on shadows.
- `dirt_edge()` scatters specks around the base. It needs a render of the base parts alone.
- Avoid a plain square slab. Give the base an uneven outline, inside its tiles; the pipe still ends exactly at the tile edge.

## Hot things: glow, fire and light

Render the machine **cold**. Everything hot is a separate picture of light on black, which the game adds on top (`blend_mode = "additive"`). Black adds nothing, so these files need no transparency.

| Picture | How to render it | Lua |
|---|---|---|
| Body | Normal light, heat at 0, lamps and flames off | Normal layer |
| Glow | Sun, second sun and sky off, heat at 1 | `draw_as_glow`, additive |
| Fire | All light off, only the flames; the machine stays in, black, so bars cover the flames | `draw_as_glow`, additive, `frame_count` |
| Ground light | Heat at 1, a pale ground, the machine cut out with `is_holdout` | `draw_as_light`, additive |

- The three go in `working_visualisations`, with `fadeout = true, effect = "flicker"`, as in the game's steel furnace.
- A machine that burns fuel also gets a white light from the game, which shows its whole body at night. Switch it off as the game's furnaces do: `light_flicker = { color = { 0, 0, 0 } }` in its `energy_source`. *(checked in the game)*
- Something that heats up slowly, like a heating tower, uses `heat_picture` in its `heat_buffer` for the glow. *(not tried yet)*
- Turn status lights off for these pictures. They aren't heat, and they're in the body already.
- Fire loops if its pattern moves around a circle, not along a line.
- The game plays 60 frames a second. Our 16 frames of fire use `animation_speed = 0.33`.
- Don't use the finishing step on light pictures.

`render_hot()` in `scripts/kit.py` does this when a building sets `fire_frames`. Example: `scripts/hot_furnace.py`.

## Before showing the user

- [ ] The base fills its tiles (64 pixels per tile each way), or stays just inside them if its outline is uneven.
- [ ] Nothing touches the edge of the canvas.
- [ ] The shadow is black, in its own file, and falls right.
- [ ] In every direction, each pipe end is where the Lua says.
- [ ] The light comes from the same side in every direction.
- [ ] Hot: the glow stays on the machine, the ground light fades out before the canvas ends, and the fire loops.
- [ ] No game art is in the model, the sprite or this folder.

Say which of these were measured and which weren't. Then the user judges the look.
