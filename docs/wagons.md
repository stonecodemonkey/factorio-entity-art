# The first two wagons: a mobile roboport and a gas turbine

Made on 2026-12-30. The turbine burns rocket fuel and powers the roboport, which is for construction robots only. This is art only, as a demo: in the game they roll, and nothing more. **The user approved both ("looks great, don't change anything"), dark wheels included. The art is finished: don't alter it.** The third wagon has its own page: [heavy-haul.md](heavy-haul.md).

## How they are made

1. `scripts/wagons.py` builds and renders them in Blender. With `--frames` it renders every direction, with the wheels as separate pictures.
2. `scripts/wagon_sheets.py` puts stills together for a look: `out/wagons/coupled.png`.
3. `scripts/wagon_sprites.py` packs the frames for the test mod: 1,024 pictures, about 80 MB.

Rendering took about 26 minutes. Give the graphics card one job of 32 frames at a time.

## What we learned

- **Industrial, not Lego.** The first version looked like toy blocks. Rebuilding the turbine after a photo of a real power station turbine fixed it, and the roboport was then rebuilt to match. Industrial also means not improvised: no look of tape and wire.
- **Plain shapes, then mechanics, then detail** (the user's order). We rendered detailed wagons first and had to do it again when the motion was wrong. Plain blocks show the same faults in a few minutes.
- **A wagon must be equally long on the screen in every direction.** Ours weren't, so the gaps between the cars pulsed in curves, like rubber bands. The game keeps the wheel points of neighbouring wagons 2.93 to 3.00 tiles apart on the map all the way round (logged from `draw_data` in a hidden game). So the depth is stretched by 1.414, as for buildings. With plain blocks the gap then changed by 0.13 tiles instead of 0.78. `aim_wagon` in `scripts/wagons.py` does it: it corrects only the length, not the width.
- **The wheels carry the coupling.** In the game's own art the coupling is part of the wheel picture (256 directions, pointing away from the wagon's middle). It swivels with the wheels and always meets the next car. A coupling on the wagon's body can't.
- **Sizes, measured on the game's wheels:** radius about 0.46 tiles, axles 0.94 apart, drawn about 0.2 tiles below the wheel point.
- **The deck sits high.** At first the wagons were too low, with a gap on diagonals. `MOVE` in `scripts/wagon_sprites.py` sets the height.

## Left to do

- No pictures for ramps (elevated rails).
- A chapter in the guide, with pictures that don't show the game's art.
