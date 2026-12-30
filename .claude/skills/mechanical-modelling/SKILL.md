---
name: mechanical-modelling
description: Design and model a machine that looks like it belongs in Factorio. Covers planning the shape, chunky parts and their sizes, weathered paint and bare metal materials, wear, the uneven base, and judging the look against the game. Use when making or improving a building model or its materials.
---

# Mechanical modelling and materials

How to get from a plain box to a worn Factorio machine. Use `blender-basics` for running Blender, and `factorio-sprites` for the camera, directions, sheets, the finishing step and the dirt edge.

**State, 2026-12-30:** learned from three 3×3 buildings: a box-shaped one with a fan, a round mixing vat, and a hot furnace. The user judged the first one's wear "close" and saw nothing out of place, and asked for smoother copper and better connected corners on the vat. They are happy with the vat and the furnace and with the vat's welds. The vat and the furnace have been seen in the game, where their sizes and pipes fit. Organic shapes haven't been tried.

The shared parts are in `scripts/kit.py` and the materials in `scripts/worn_materials.py`. The worked examples are `scripts/test_building.py` (box-shaped) and `scripts/mixing_vat.py` (round, and the one to copy from) and `scripts/hot_furnace.py` (hot). Pictures of each stage are in `docs/pictures`.

## The look

The user's rule: **every surface is weathered paint or bare weathered metal. Nothing is glossy**, apart from soft bright spots where the sun reflects.

From five of the game's machines:

- Gaps are nearly black, and edges are bright.
- Brown grime lies over every colour. Rust gathers at joints and rims.
- Surfaces are busy: pipes, bolts, seams, brackets.
- Outlines are uneven, with a speckled dirt edge on the ground.

## Order of work

Show the user a before and after at each stage, and keep a copy of each picture they judge.

1. **Plain shape.** Prove size, pipe position, shadow and directions with a simple slab and boxes. A square slab is good for measuring and bad for looks.
2. **Parts.** They do more for the look than extra wear, because grime and rust need gaps and bolts to gather around.
3. **Materials and wear.**
4. **Uneven base.**
5. **Finishing and dirt edge**, from `factorio-sprites`. It takes seconds and closed most of the remaining gap to the game.

We did materials before parts, and had to adjust them again afterwards.

## Plan the shape

- Start with one large body and one feature that says what the machine does. Ours is the fan.
- The camera sees the top and the south side. Put the best parts there.
- Every side faces south in one of the four directions, so give each its own detail: a vent, pipes, a tank, a control box.
- Keep a pipe facing north visible: the body mustn't be so tall or deep that it hides it.
- Spare depth from the 1.414 rule needs filling. Roof plates and strips do that.
- One small part in a second colour helps. Ours is the yellow tank.

## Parts and sizes

One tile is 64 pixels, so real proportions vanish. Make parts chunky. These sizes worked, in tiles:

| Part | Size | On screen |
|---|---|---|
| Bolt head | 0.034 radius, 0.05 tall | about 4 pixels wide |
| Gap between panels | 0.06 | about 4 pixels |
| Wall panel | 0.045 thick | |
| Hose or thin pipe | 0.045 to 0.07 radius | 6 to 9 pixels wide |
| Corner strip | about 0.12 wide | about 8 pixels |
| Vent slat | 0.05 high, 0.07 apart | |
| Softened edge | 0.012 on small parts, 0.06 on the body | |
| Fluid pipe | 0.34 radius, flange 0.42 | to match the game's pipes |

- **Panels:** separate raised plates with gaps, bolted at the corners. The gaps go dark by themselves.
- **Vents:** a black sheet, slats in front, a frame around them.
- **Openings** need a rim, and something dark inside. A flat cap looks painted on.
- **Pipes and hoses** start and end in something: a collar, a clamp, the body.
- **Uneven base:** a deck that follows what stands on it, with cut corners, separate feet, and parts reaching out to different distances. Keep it inside the tiles.

Two parts must never have a face in exactly the same place. That gave black specks on our vent frame.

## Round bodies

- **Keep it round.** It then doesn't fill the depth of its tiles, so put things in the four corners: a motor, a cabinet, a tank, filters. Each on its own plate, which also gives an uneven outline.
- **Two ways to place things.** What is fixed to the round body goes by angle and distance (`around()`). What stands on the ground goes by tile (`spot()`). Mix them up, and parts float or sink when the building turns.
- **Pipes meet the body at a different distance in each direction**, because tiles are deeper than wide and pipes are drawn a little south. Look inside open tops for pipes poking through.
- **Tie the corners to the body**, or they look like separate machines: a low floor under everything, beams from plate to plate, struts up to the body.
- Divide the wall into a number of plates that divides by 4, such as 12. All four sides then match.
- Keep things beside an open top lower than its rim, or well away from it, so they can't throw a shadow into it. That way one moving layer can serve all four directions.
- A round opening needs its moving layer cut out as an oval (`"round": True`).

## Bolted or welded

- **Bolt what someone has to open:** flanges, lids, access panels. **Weld what never comes apart:** a pipe into a tank, a strut to a wall, a tank's own seams, a repair.
- **Make the bead far too big.** Ours is 0.022 to 0.034 in radius, or 3 to 4 pixels wide. A real one would vanish.
- A bead is lumpy, dark and rusty (`weld` material). Beside bare copper it reads as a row of dots.
- **The bead follows the line where the two parts really meet.** A plain ring floats beside a sloping bar like an eyelet. Run the bar a little into the wall too: a square-cut end stops short on one side.
- **A patch plate shows more than any bead.** Give it an odd outline, bare steel on a painted wall, a burnt band around it (`scorch`) and a bead on its edge. One per machine is enough.
- In the kit: `weld` (any line), `weld_circle` (a bar straight into a surface), `weld_bar_to_drum`, `weld_pipe_to_drum`, `wall_patch`.
- Judge welds enlarged. At real size only the patch plate and the pipe joints show.

## Hot parts

- Make a real hollow for a firebox, with coals inside and bars in front. Light then comes out of it by itself.
- The camera looks down at 45 degrees, so the top of an opening hides what is deep inside. Put flames close to the front.
- Hot metal goes from dull red through orange to yellow. Make it uneven, and cooler where it curves away. Without that, pipes look like flat orange stickers.
- When cold, hot metal is dark bare metal, so the paint and metal rule still holds.
- How to render the glow is in `factorio-sprites`.

## Materials

All made from Blender's own nodes: no downloads, no licences, and anyone can repeat them. In `worn_materials.py` a material is one line: paint or metal, a colour, a darker patch colour, and how far wear reaches in from an edge.

| | Weathered paint | Bare weathered metal |
|---|---|---|
| Metallic | 0, except in chips | 1, except under rust and grime |
| Roughness | about 0.88 | about 0.55 |
| Bright spots | None | Soft and wide |

Don't use values in between for metallic: our first steel, at 0.5, looked a bit like stone.

Layers, from the bottom:

1. **Patchy colour**, large patches and small ones.
2. **Rust streaks** down upright sides. Strong on paint, weak on metal.
3. **Chips:** rust first, then bare metal inside it. Mostly on outer edges, found with the Bevel node.
4. **Grime** in corners and near the ground, found with the Ambient Occlusion node. Use it twice: wide (0.6) for grime, narrow (0.10) for near-black gaps.

- **Wear reach must suit the part.** About 0.22 on a large body with wide edges, 0.05 on small panels. Too much, and small parts lose all their paint.
- **Exaggerate.** At this size subtle wear disappears.
- The Bevel node only works in Cycles, so edge wear doesn't show in the `--watch` window.
- **Grain:** plates are speckled and dented, but drawn pipes are smooth, so they shade evenly from light to dark. `GRAIN` sets it for each material; copper is 0.25.
- Liquid is dull too. Its scum lies in rings around the stirrer; plain patches looked like camouflage.
- A lamp still glows. Keep it small and dim, as if behind dirty glass.

## Judging it

Measure one of our pictures against the game's. In our five machines, on a scale of 0 to 255:

| | The game | Our building |
|---|---|---|
| Darkest tenth is below | 12 to 26 | 11 |
| Middle brightness | 46 to 73 | 63 |
| Average step between neighbouring pixels | 9 to 18 | 13 |
| Partly see-through pixels | 9 to 15% | 9 to 11% |
| How much of its rectangle it fills | 76 to 95% | 82 to 85% |

Ours is the `outline` look, finished, with dirt; the first three are from its north picture. The numbers show what is missing, not whether it's good. So also:

1. Look at it enlarged, and at real size.
2. Put it beside the game's machines. That sheet goes in `C:\My\factorio\game-reference`, never in this folder.
3. Ask the user what looks wrong. They decide.

While adjusting, use `--quick north`: one picture in about 3 seconds.

## Starting a new building

1. Copy the shape of `scripts/mixing_vat.py`: sizes at the top, one function per part, a list of steps, and a `Building` at the end.
2. Take parts from `scripts/kit.py`: `box`, `cylinder`, `tube`, `ring`, `plate`, `hose`, `bent_bar`, `bolts`, `side_panels`, `pipe_end`, and for round bodies `around`, `curved_plate`, `bolts_around`. Welds are listed under Bolted or welded.
3. Render with `--quick` for each of the four directions, and look at all four.
4. Then the full set, and `python scripts/make_sheets.py --building NAME --finish --dirt`.

After changing `kit.py` or a material, render an older building again and compare it with its earlier pictures.

Not in the kit yet: buildings that aren't 3×3, more than one moving part, and a moving part that doesn't turn around the middle.
