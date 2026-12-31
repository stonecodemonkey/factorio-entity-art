# Next: a heavy-haul diesel generator on one long wagon

Started 2026-12-30, with plain blocks in the game to check the mechanics. The model is `scripts/heavy_haul.py`: car and diesel, both in worn paint and bare metal. It is a **diesel** generator, in detail (the user's choice). It is an alternative to the gas turbine wagon, not a replacement.

## The idea (the user's)

Spread the diesel generator over more cars, like the rail cars that carry power station transformers. It takes up three wagon spaces, and so looks like a heavy load.

The user's example photos are in `C:\My\factorio\screenshots`. They are for looking only: copy nothing from them, and no brand names or logos.

- `2.jpg`: a red car carrying a transformer. The best example: the load hangs low between two raised ends, on many small wheels, with walkways and railings.
- `maxresdefault.jpg`, `maxresdefault (1).jpg`: empty cars. They show the swan necks and the low, flat floor clearly.
- The large `.jpeg`: a real diesel generator. Good for detail.
- The drawing: the same layout, simplified, with the parts named.

## One wagon, not three (the user's point)

The first plan was three coupled cars. The user saw that it is really one: a load hung between two pivots. Tested with plain blocks, that is also what suits the game.

| Part | Layer | What it carries |
|---|---|---|
| The beam: dropped deck, a swan neck at each end | body pictures | The whole diesel, with its radiator and control cabinet |
| Two half wagons: one set of wheels each, the pivot pin above it, a short platform, the coupling | wheel pictures, one set for both ends | Something small on the outer end: a tool box, railings, ladders |

Both end wagons look the same, because the game uses one set of wheel pictures for both ends.

Details worth having: fat pipes with red clamps looping over the top, a big round air filter, a control cabinet with louvres, a black radiator, one long steel frame with holes in it. Our look still applies: bare weathered metal or weathered paint, nothing glossy, industrial and not improvised.

## How it works in the game

Worked out with plain blocks, and seen in the game on 2026-12-30.

- The game places a wagon by two points on the track and turns a wheel picture at each, along the rails. Here those points are the pivots, 14 tiles apart (`joint_distance = 14`; the most allowed is 15), and each wheel picture is a **whole end wagon**.
- `connection_distance = 3`, as on an ordinary car, so the gap to the next car is a normal one. Two coupled cars put their joints at the average of their two values. The wagon is 17 tiles long, not three full spaces (21): at 21 the user saw a bare gap with a thin bar across it. The cars behind it stand 4 tiles out of step at a station.
- Wheel pictures are drawn under the bodies, so the necks lie on top on every heading.
- **The pin belongs on the end wagon, not on the neck.** The user's rule: the pivots are line followers, always exactly between the rails. The game does that for the wheel pictures, so the pin is part of them. The first model ended the neck in a fork around the pin; the user saw a tuning fork. Now one arm narrows from the neck and ends in a round cover on top of the pivot. Below it, the cone's bolted base and its bars are wider than the cover, so they stay in sight.
- **The beam must be drawn a different length for each direction.** The game doesn't draw the two points `joint_distance` apart. Measured with coloured dots on straights in many directions, with 8, 10, 12 and 14 tiles between the points (`h` is the direction on the screen, 0 is north):
  - each point lies `joint_distance / 2 x (1 - 0.142 x |cos h|)` from the body's middle: 7 tiles going east, 6 going north;
  - both lie `0.25 x |sin h|` tiles higher than the body's middle.
  Drawn at one length, the beam slid up to a tile on the pins and looked like rubber. With this rule the straight-track error is 0.05 tiles at most.
- **What is left, in curves only:** up to 0.15 tiles along the beam and 0.38 sideways, towards the outside. It depends on the bend, which a picture can't know, so the cone and its base must be wide enough to stay under the cover. Tested with a render at the worst slip: the arm still sits on the cone. Pivots closer together would help a little: 0.26 sideways at 10 tiles.
- The same rule pulls the pins in by up to a tile going north or south, so the next car stands 1.75 tiles from the pin going east and 2.75 going north. **Never make up the difference with the platform:** drawn longer there, it slid back and forth and ran into the next car (the user saw it). The platform is 1.3 tiles long outside the pin in every direction, because the next car comes within 1.38 in tight bends. Only the coupling bar changes length, by `7 x 0.142 x |cos h|`, and its end is hidden under the next car.
- The low deck swings about 1.9 tiles (worked out, not measured) to the inside of the tightest curve, so things built close to the track will be overlapped.
- **The beam needs twice the usual number of directions.** With a normal wagon's 128 pictures in half a turn it twitched (the user saw it). The tips are 7 tiles from the middle, so each change of picture made them jump 4.7 screen pixels at normal zoom. With 256 it is 2.4, less than the end of a normal wagon (about 3); with 512, 1.3. The game's own movement is smooth (0.3). At 256 the user still saw it clearly, at a speed far below a real train's. The game does use all 512: a tick-by-tick recording shows steps of 0.27 degrees against 0.52. **Decided by the user: 256**, which looks good at normal train speed (0.5 tiles a tick).
- The blocks look the same from both ends. A real diesel doesn't, so it needs the full turn: 512 beam pictures and 256 of the end wagon, plus shadows.
- **Each end is half a wagon: one set of wheels, with the pin right above it** (the user's idea). The game then swivels the wheels exactly as on a normal wagon. A whole end wagon had two wheel sets, which stayed stiff in curves, up to 0.15 tiles off the rails. The half wagons are also shorter, so the low deck is 8 tiles long and the load block 7.5.
- **The user approved the motion** of the half wagons ("That is it! Good motion"), before the wagon was made shorter. The wheels, pins and load have not moved since.
- Tested in a hidden game: a plain loop and one with S-bends, both ways, fast, coupled to a locomotive and a cargo wagon.
- **Placing:** with the normal connection distance it snaps to a train like any wagon. Left to check: placing by hand, junctions, ramps, stations, and other trains on a track beside it.
- What we tried first: three coupled cars, with the middle one's joints near the end wagons' middles. It ran, but the pivots slid up to half a tile sideways, because coupled cars must keep a gap or they destroy each other.

## The diesel, part by part

In the order they sit on the frame, so that someone who knows these machines finds everything in its place. The user checks this list before we model; it comes from the photos only.

- Radiator at one end: taller and wider than everything else, dark, with the big fan behind a guard on the engine's side, and braces down to the frame.
- Engine: a V16. Eight separate heads a side, up in the V, each crossed by rods and fine fuel lines. Outside each row, two long angular air coolers with a bolted seam, each fed from a turbocharger through a flared neck and a fat bend. Filters low down.
- Air and exhaust on top: four round air filters side by side on a stand at the back of the engine, a turbocharger behind each, a wide dark exhaust elbow on each side, bright pipes to the radiator with clamps.
- Generator: a big ribbed body bolted straight to the engine, a box for the power cables on top, an open end with a hub.
- Controls: a small box on a stand at the side, with a screen and buttons. (The first version had a cabinet at the end and six cylinders in one row; the user's second photo showed the larger type.)
- One long, deep steel frame under all of it, with ribs, holes and lifting eyes.

At 64 pixels a tile, small hoses and labels vanish. The pipes, the cylinder heads and the radiator have to carry it. Invented colours and shapes: it must not look like any real maker's engine.

## What the first two wagons taught us

- Frames are evenly spaced on the ground, not on the screen (`heading_of` in `scripts/wagons.py`).
- Wheels are separate pictures, because the game turns them along the curve.
- A wagon must be equally long on the screen in every direction, or the train looks held together by rubber bands. Test this with plain blocks in the game before rendering anything.

## First steps

1. The part list: approved by the user.
2. Plain shapes on the loop in the game: done as one wagon, motion approved by the user.
3. Rough grey model of the diesel: approved by the user.
4. The car in a light industrial style: made, and the user approved the pivot. Its paints are `car_red`, `car_part` and `car_yellow` in `scripts/worn_materials.py`, with less rust than our older paints, so that it looks maintained.
5. The diesel in full detail: made. The approved shapes are unchanged; the small parts are in the `..._details` functions. Learned: parts deep between pipes drown in our grime, so the heads get less of it (`GRIMY` in `scripts/worn_materials.py`); drawn pipes shone too much (`DULL`); rubber and dark openings must not rust (`rubber`).
6. A coarse set in the test mod: made on 2026-12-30, replaced by the full set the next morning. 256 beam, 256 shadow and 128 half wagon pictures, 109 MB. See it with `python tools/modkit.py look heavy` in `trains-mod`. In hidden games it stays coupled round two loops, both ways.
7. The full set (512 beam, 512 shadow and 256 half wagon pictures, 218 MB): made on 2026-12-31 and in the trains mod. No bad frames, and the hidden tests pass. The graphics card sometimes stops a long run without a message, so render in runs of 32 and check that nothing is missing. Times on one card: beam 4 s a picture, half wagon 3 s, shadow 8 s.
8. The shadows are stored at half the width and height since 2026-12-31 (the user's decision; `SMALLER` in `scripts/heavy_sprites.py`). The picture area fell from 1,140 to about 610 million pixels and the files from 218 to 206 MB. The whole game's graphics memory fell from 4.9 to 4.6 GB in one launch each, much less than the picture area suggests. But the user saw a clear difference in the game: full-size shadows appeared late and popped into view, half-size ones flow with the train. **The lesson (the user's):** pictures that are too heavy will glitch on most people's computers, and trains run fast, so fine detail is lost anyway. (The popping may have been the fault under 9 instead.) There are no pictures for ramps yet.
9. **Open: shadows with missing pieces.** In one launch whole rectangles of the shadow were not drawn (2026-12-31). The files are whole. The next launch, with four trains side by side, drew the same files whole at every speed, cut 4 by 4, 2 by 2 or not at all. Texture streaming was off in both. Then the normal scene again, with nothing changed: whole. So the fault comes and goes between launches with the same files (1 bad in 3), which points to the game or the graphics driver loading them, not to our art. Not proven, and the count is small. The late, popping full-size shadows may have been the same fault. Hidden games draw nothing, so only the visible game shows it.
10. Since 2026-12-31 (the user's wish; "very smooth"): 256 directions of the beam, as the game's locomotive has, instead of 512. The shadow has to match: the game refuses to load layers with different direction counts. 114 MB, about 320 million pixels. It stays coupled at the locomotive's top speed, 1.2 tiles a tick, in the hidden tests. The memory figure in the game's log hardly moves between sets (4.6 to 4.9 GB, up and down), so don't judge by it. To go back to 512, change `LAYERS` in `scripts/heavy_sprites.py`; all rendered frames are kept in `out`.

How the pictures are lined up: everything is one model on one ground, so the beam, the shadow and the half wagon all get the same shift, 0.20 tiles down. The beam and its shadow are drawn `0.25 x |sin h|` higher, by lowering the camera. The shadow belongs to the beam's picture and shows the wagon straight, so in a bend it doesn't follow the half wagons.
4. The car in a light industrial style, so that the diesel stays the centrepiece.
5. The diesel in full detail, one part at a time, with the user judging each.
