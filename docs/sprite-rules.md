# Factorio's rules for building pictures

Researched 2026-12-30 against Factorio 2.1.28. Each rule says where it comes from:

- **[Wube]**: the game's own documentation, or a Friday Facts post.
- **[Measured]**: read or measured from the game's data and pictures on this computer.
- **[Modder]**: advice from the forum. It worked for its author, but isn't official.

## The short version

1. Look down from the south at 45 degrees, with an orthographic camera (no perspective).
2. Make the model 1.414 times deeper (north to south) than its tiles. Don't stretch the picture.
3. Render 64 pixels per tile, and use `scale = 0.5`.
4. Render the shadow as a separate black picture. It falls to the right.
5. Render every direction separately, so the light always comes from the same side.
6. Put the pipe ends exactly where the data says the connections are.

## 1. Camera

- The view is a projection at 45 degrees. **[Wube]** [FFF-133](https://factorio.com/blog/post/fff-133)
- Use an orthographic camera, tilted 45 degrees. **[Modder]** [Blender setup](https://forums.factorio.com/viewtopic.php?t=114275), [train rig](https://forums.factorio.com/viewtopic.php?p=525580)
- Not every picture follows it exactly. One modder estimates 53 degrees for some entities, and others say models are adjusted to look right. **[Modder]** [thread](https://forums.factorio.com/viewtopic.php?p=473921)

## 2. The tile problem: 1 by 1.414

The grid on screen is square, but the camera is tilted. A square on the ground therefore looks squashed to 0.707 of its depth. To fill a square tile on screen, the ground under it has to be 1 wide and 1.414 deep (the square root of 2). **[Wube]** FFF-133

So a model that fills its tiles needs this footprint:

| Building | Width | Depth |
|---|---|---|
| 1×1 | 1 | 1.41 |
| 2×2 | 2 | 2.83 |
| 3×3 | 3 | 4.24 |
| 5×5 | 5 | 7.07 |

Height is squashed as well: something 1 unit tall rises 0.707 of a tile on screen.

**Round things are the catch.** A round tank made 1.414 times deeper is no longer round. Wube keeps it round and fills the spare depth with other parts. The storage tank's lid measures about 515 by 373 pixels when enlarged, a ratio of 0.72, close to the 0.707 of a true circle seen at 45 degrees. The pipes at its corners fill out the 3×3 square. **[Measured]**

Things that turn freely have the same problem. A cargo wagon is about 6.8 tiles long facing east and 6.3 facing north, height included. **[Measured]** Wube called the grid choice "probably a mistake" they have to live with. **[Wube]** FFF-133

## 3. Size and scale

- `scale = 1` means 32 pixels per tile at normal zoom. **[Wube]** `SpriteParameters::shift`
- Current art has twice that detail: 64 pixels per tile with `scale = 0.5`. About 94% of the pictures in the building types checked use it (2,998 of 3,193, shadows not counted). **[Measured]**
- A 3×3 building covers 192×192 pixels of ground. Its picture may be larger or smaller: assembling machine 1's base is 198×184, and the chemical plant's is 204×292. **[Measured]**
- One frame can be up to 4096×4096 pixels, and an image file up to 8192 wide. **[Wube]** `SpriteSource`, `AnimationParameters`. The 2000-pixel limit in old guides is out of date: the game ships sheets of 4096×8192.

## 4. Position: `shift`

- The middle of the picture goes on the middle of the entity. `shift` then moves it, in tiles: positive is right and down. **[Wube]**
- In the game's code, `util.by_pixel(x, y)` divides by 32 and `util.by_pixel_hr(x, y)` by 64. For 64-pixel art, use the second. **[Measured]** `core/lualib/util.lua`
- If the camera points at the middle of the footprint on the ground, the uncropped render needs no shift. After cropping the empty edges:

      shift = (middle of the crop - middle of the full render) / 64

## 5. Tiles and boxes

- An odd number of tiles centres on the middle of a tile. An even number centres on the line between two. **[Wube]** `EntityPrototype::tile_width`
- `tile_width` and `tile_height` come from the collision box, rounded up, unless set. **[Wube]** Getting this wrong puts a building half a tile off its pipes.
- `selection_box`: the area you can point at. For a building it should match its tiles, so 3×3 is `{{-1.5, -1.5}, {1.5, 1.5}}`. **[Wube]**
- `collision_box`: the area that blocks. Keep it inside the tiles so the player can walk between buildings. **[Wube]** The documentation suggests a gap of 0.1; the game's 3×3 machines leave 0.3 on each side, and a steel chest 0.15. **[Measured]**
- `drawing_box_vertical_extension`: extra height for tall buildings, so menus show all of them. A medium pole has 2.3. **[Wube, Measured]**

The picture doesn't affect any of these boxes. A building can look right and still block the wrong tiles.

## 6. Light and shadow

- The shadow is a separate picture, marked `draw_as_shadow = true`. **[Wube]** The two checked are pure black with transparency. **[Measured]**
- It falls almost straight to the right. The four electric poles' shadows are within about 4 degrees of level. **[Measured]** An older guide says bottom right; the game's pictures don't show that.
- One modder matched the game with a sun 39.3 degrees from straight overhead, turned 5 degrees. **[Modder]** [Blender setup](https://forums.factorio.com/viewtopic.php?t=114275) The poles' shadow lengths roughly agree. **[Measured]**
- The same modder used Blender's "Standard" colour setting, not "Filmic", and a hidden brown ground to tint the bottom of the building. **[Modder]**

## 7. Directions

- A building can have a picture for each of north, east, south and west. If only one is given, it's used for all. **[Wube]** `Animation4Way`, `Sprite4Way`
- Don't rotate or mirror a finished picture: the light and shadow would come from the wrong side. Keep the sun and camera still, and render each direction again. Wube renders each rotation separately for this reason. **[Wube]** [FFF-411](https://factorio.com/blog/post/fff-411)
- Don't turn a finished model that was made 1.414 deeper, either: its extra depth turns with it. A 3×3 base turned east came out 272×136 pixels instead of 192×192. Lay the parts out again for each direction. **[Measured]**, in our own Blender test
- Vehicles and turrets use many directions: 128 pictures for a cargo wagon's half turn, 256 for a locomotive's full turn. **[Measured]**
- Very large vehicle pictures can show up late. Our 17-tile wagon had 512 shadow pictures of 1186x1148: they popped into view behind the moving train, on an i9 with an Intel Arc A770. Stored at half the width and height (`scale = 1` instead of `0.5`), they followed it smoothly. **[Measured]**, by eye, in one game each way. The cause is open: in a later launch whole rectangles of the half-size shadow were missing, and in the next launch the same files were drawn whole. So half size may not be what cured it.
- So for trains, plan the size first: judge at normal train speed, not in slow motion; store shadows at half size from the start; and spend detail on what shows at speed. A weaker computer than the one you test on has less room.

## 8. Animation

- Frames sit in a grid, read left to right and then down. `frame_count` is how many, `line_length` how many per row. **[Wube]**
- Speed 1 is 60 frames a second. **[Wube]**
- Layers played together need the same number of frames. A still layer uses `repeat_count` to match. **[Wube]**
- Examples: assembling machine 1 has 64 frames, the chemical plant 24, the foundry 128. **[Measured]**

Animate only the parts that move, as a small layer over a still base. That keeps the files small.

## 9. The layers of a typical building

| Layer | How it's marked | Example |
|---|---|---|
| Body, still | none | `assembling-machine-1-base.png` |
| Moving parts | `frame_count` | `assembling-machine-1-anim.png` |
| Shadow | `draw_as_shadow` | `assembling-machine-1-shadow.png` |
| Lights | `draw_as_glow` or `draw_as_light` | `assembling-machine-1-status-light.png` |
| Recipe-coloured parts | a working visualisation with `apply_recipe_tint` | chemical plant liquid and foam |
| Frozen (Space Age, Aquilo) | `frozen_patch` | `assembling-machine-1-frozen.png` |
| Pipe ends | `pipe_picture`, `pipe_covers` in the fluid box | assembling machine 2 |

**Hot things** are a normal cold picture with glowing layers on top. **[Measured]**, from the game's data:

| Entity | How it glows |
|---|---|
| Furnaces | While working: an animated fire (`draw_as_glow`), and light on the ground (`draw_as_light`, `blend_mode = "additive"`). The steel and electric furnaces add a glow picture as well |
| Heating tower | The same kind of fire, plus `heat_picture` in its heat buffer. `minimum_glow_temperature` is 50, the maximum temperature 1000 |
| Heat pipe | A second set of pictures, `heat_glow_sprites`, one for each shape. It starts to glow at 350 of 1000 |

A machine that burns fuel also gets a white flickering light unless its `energy_source` sets `light_flicker` to a black colour. All the game's furnaces and boilers that burn fuel do. Without it, our furnace kept 77% of its daylight brightness at night; with it 30%, the same as the game's. **[Measured]**

Most buildings draw on the layer named `object`; the full list is `RenderLayer` in the documentation. **[Wube]** The entity's centre has to be near the middle of its collision box, or the drawing order goes wrong. **[Wube]** `EntityPrototype::collision_box`

## 10. Pipes

- A connection's `position` is inside the building, on its edge tile, with a `direction` pointing out. Assembling machine 2's input is at `{0, -1}` facing north, in a 3×3 building. **[Measured]**
- The game turns and flips connections with the building. **[Wube]** The art for each direction must match. `mirrored_pipe_picture` allows a different picture when flipped.
- `pipe_covers` are the caps drawn when nothing is connected. **[Wube]**

## 11. Icons

- The usual icon is 64×64. **[Measured]**
- Most of the game's icon files are 120×64, because they also hold smaller copies side by side: 64, 32, 16 and 8. **[Measured]** A plain 64×64 file is simpler to start with, and the game ships a few of those too.

## 12. How Wube works

Model in Blender, render in layers, improve contrast and edges by hand in Photoshop, automate with After Effects, then a Python script builds the sprite sheets and the matching Lua. **[Wube]** [FFF-146](https://factorio.com/blog/post/fff-146), from 2016.
