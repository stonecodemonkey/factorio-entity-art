# Trains

*Story 2 of [Factorio art from Blender scripts](../README.md)*

![Three wagons rolling round an oval track: a roboport, a gas turbine and a long heavy-haul diesel](pictures/trains/trains.gif)

A building stands still. A wagon has to look right in every direction, stay on its wheels in a curve, and keep the right distance from the next car. This is how we got three of them to do that, and what went wrong on the way.

| Wagon | What it is |
|---|---|
| **Roboport** | A roboport on rails, meant for construction robots |
| **Gas turbine** | Burns rocket fuel to power the roboport |
| **Heavy-haul diesel** | A larger generator on one 17-tile wagon, as an alternative to the turbine |

**This is art, not a finished mod.** In the game the wagons roll and couple, and nothing more: no robots fly and no power flows.

New to this? Read [Your first machines](first-machines.md) first. It covers the set-up, the camera and the weathered look.

## See them in the game

The wagons are a small mod for Factorio 2.1. The pictures are too big for this repo, so the mod is a separate download of about 190 MB.

1. Download `entity-art-trains_0.1.0.zip` from the [trains-1 release](https://github.com/stonecodemonkey/factorio-entity-art/releases/tag/trains-1). Don't unpack it.
2. Close Factorio.
3. Press **Windows + R**, enter `%APPDATA%\Factorio\mods`, and copy the zip into the folder that opens.
4. Start Factorio, and start a new game. The mod is for looking at the art, not for a save you care about.
5. Craft the wagons by hand, from 10 iron plates each. You also need track and a locomotive from the game.

## What matters most

1. **Get the motion right with plain blocks first.** Detail comes last.
2. **Space the directions evenly on the ground, not on the screen.** The game expects it that way.
3. **Make a wagon equally long on the screen in every direction.** Otherwise the gaps between the cars stretch and shrink.
4. **Render the wheels as separate pictures, with the coupling on them.** The game turns them along the rails.
5. **Add up your pictures early.** Hundreds of directions get heavy fast.
6. **Judge it at full speed.** That's how trains are seen.

## 1. From Lego to industrial

Our first two wagons had bright boxes in a row, and looked like a toy set.

![The first roboport and generator wagons, with bright, blocky parts](pictures/trains/1-first-try.jpg)

What helped was to stop inventing and look at real machines. We rebuilt the generator after photos of a power station's gas turbine: one long body that changes shape, with rows of pipes and bolts that have a reason to be there. We copied no maker's design, name or colours. Then the roboport was rebuilt to match, darker and with fewer loose boxes.

![The gas turbine wagon after the rebuild](pictures/trains/3-turbine.jpg)

![The roboport wagon before and after](pictures/trains/2-roboport.jpg)

## 2. The rubber bands

In the game the wagons were right in every direction, but in curves the gaps between them stretched and shrank, as if the train were held together by rubber bands.

We had made the detailed wagons first, so every attempt at a fix meant rendering them again. Plain blocks showed the same fault in minutes:

![Plain blocks in curves: the gaps between the red pairs change, the green pairs stay together](pictures/trains/4-blocks.jpg)

The red blocks use our first rule, the green ones the fix. The game keeps neighbouring wagons about 3 tiles apart on the map, whichever way they point. So the wagon must be equally long on the screen in every direction too. For the tilted camera, that means stretching its length by up to 1.414, depending on where it points. With plain blocks, the gap then changed by 0.13 tiles instead of 0.78.

**From here on we worked in this order: plain shapes, then motion, then detail.**

## 3. The wheels carry the coupling

The game places the wheels itself and turns them along the rails, so they are pictures of their own. Our first ones were too small and had no coupling. In the game's own art the coupling belongs to the wheels: it swivels with them, and always points at the next car. A coupling on the body can't do that.

![Wheels in four directions: the first version on top, and the ones that carry the coupling below](pictures/trains/5-wheels.jpg)

With that, the first two were done:

![The finished roboport and gas turbine wagons in three directions](pictures/trains/6-pair.jpg)

## 4. One long wagon on two pivots

The heavy-haul wagon follows the rail cars that carry transformers: the load hangs low between two sets of wheels. Our first plan was three coupled cars. That ran, but the load slid about on its pivots.

It works as **one** wagon, with a trick. The game puts a wheel picture at two points on the track and turns each along the rails. Here those "wheels" are whole half wagons, 14 tiles apart, and the long load lies on top of both.

The pivots took a second try. At first the load ended in two prongs around a pin, like a tuning fork. A real load rests on its pivot, so now one arm ends in a round cover on top of a cone, with the cone's bars in sight.

![Left: the grey model, whose two prongs rest on nothing. Right: one arm on top of the pivot](pictures/trains/8-pivot.jpg)

The sizes and rules we measured are in [heavy-haul.md](heavy-haul.md).

## 5. Grey first, then detail

The diesel stayed grey until its shape was right, and that paid off, because the first two engines were wrong. This is a V16, which has eight separate cylinder heads on each side. We had drawn them as a few long covers.

![The diesel engine: wrong, right, and finished](pictures/trains/9-engine.jpg)

Fixing that in grey cost a few minutes. After the rust, bolts and pipes were on, it would have cost far more.

![The whole wagon: the first grey model, the right one, and the finished one](pictures/trains/7-diesel.jpg)

**Learned while painting it:** small parts deep between pipes drown in dirt, so they get less of it. Rubber and dark openings must not rust. A machine that someone looks after has less rust than our first buildings.

## 6. Too heavy

The game can't turn a picture by itself, so every direction is a render of its own.

![The heavy-haul wagon in six directions](pictures/trains/10-directions.jpg)

The game's cargo wagon has 128 pictures for half a turn, and its locomotive 256 for a full turn. We made 512 of the diesel, because at low speed its long arms jumped a little from one picture to the next. That came to six times the picture area of the game's locomotive.

Then we watched it at full speed. With 256 directions it was very smooth, and nobody looks at trains in slow motion. Shadows can be stored at half the width and height, with `scale = 1` instead of `0.5`:

![Shadows stored at full size on the left, at half size on the right](pictures/trains/11-shadows.jpg)

We can barely see the difference. Those two changes brought it down to under twice the locomotive's area.

**One thing we never explained:** in one launch the diesel's shadow had whole pieces missing, and before that the full-size shadows appeared late. We suspected our pictures, then the way the game cuts them up, then the speed. A trial with four trains side by side ruled those out, and in the next launches the same files were drawn whole. What we took from it: look at the art in more than one launch before changing it.

## Make them yourself

You need everything from [Your first machines](first-machines.md#try-it), with `$blender` and `$safe` set as described there. A graphics card helps a lot here.

**One picture, to see that it works.** The results are in `out\wagons\raw` and `out\heavy-haul\raw`:

```powershell
& $blender --background @safe --python-exit-code 1 --python scripts\wagons.py -- --wagon generator --angles 45
& $blender --background @safe --python-exit-code 1 --python scripts\heavy_haul.py -- --angles 45 --gpu
```

**All directions, for the game.** Ours took about 26 minutes for the first two wagons and about an hour for the diesel, on an Intel Arc A770. Run one job at a time, in parts of about 32 pictures: longer runs sometimes stopped by themselves. This is the first part of the diesel:

```powershell
& $blender --background @safe --python-exit-code 1 --python scripts\heavy_haul.py -- --layer beam --frames 0:64:2 --gpu
```

Go on with `64:128:2` and so on up to `512`, then do the same for `--layer half` and `--layer shadow`. Pictures that already exist are skipped, so you can run a part again if it stopped. The commands for the other two wagons are at the top of `scripts\wagons.py`.

**Pack them into the mod** in `trains-mod\entity-art-trains`:

```powershell
python scripts\wagon_sprites.py
python scripts\heavy_sprites.py
```

## What we haven't tried

- Ramps: the wagons have no pictures for elevated rails.
- Placing the long wagon by hand, junctions, stations, and trains on a track right beside it.
- The game on a slower computer.

## More

- [wagons.md](wagons.md) and [heavy-haul.md](heavy-haul.md): our working notes, with the numbers
- [The front page](../README.md): the other stories
