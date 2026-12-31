# Materials and themes

*The ideas behind [Factorio art from Blender scripts](../README.md). Before this: [Blender in plain words](blender-basics.md)*

![One machine three times: in clean plastic and chrome, in worn paint and steel, and in wood, brass and green enamel](pictures/materials/themes.jpg)

These three have the same shape, the same sun and the same camera. Only the materials are different, and they look as if they come from three different games.

**The shape says what a machine does. The materials say which world it belongs to.**

## Three questions

Every material starts with three questions: what colour is it, is it metal, and how rough is it?

![Eight blocks: paint in the top row and metal in the bottom row, each from mirror smooth to very rough](pictures/materials/basics.jpg)

- **From left to right only the roughness changes.** Smooth surfaces have sharp, bright reflections. Rough ones spread the light out and look dull.
- **Paint keeps its own colour**, however smooth it is.
- **Metal takes its look from what's around it.** The two smooth blocks reflect the sky and the brown ground.

Metal is a yes or no question. Our first steel was set halfway, and it looked a bit like stone.

## Wear, one layer at a time

Nothing on a working machine stays one even colour. We add the wear in layers, each on top of the one before:

![The same machine in five steps: plain colour, patches, rust streaks, chipped edges and dirt](pictures/materials/wear.jpg)

1. **Plain colour.** Clean, and it looks like a toy.
2. **Patches.** Large and small blotches of a darker colour. The surface also gets small dents.
3. **Rust streaks.** They run down the upright sides, as rain would.
4. **Chipped edges.** Paint comes off first where things get bumped. Rust shows, with bare metal inside it.
5. **Dirt.** It collects in corners and near the ground, and pulls everything together.

The script finds the edges and corners by itself, so a new machine gets its wear in the right places without anyone painting it.

What we learned along the way:

- **Overdo it.** At the size of a game sprite, careful wear disappears.
- **Small parts need less.** With the same amount as a big panel, a small part loses all its paint.
- **Not everything is speckled.** Drawn copper pipe is smooth, so it looked wrong until we calmed it down.

## Our materials

![Eighteen blocks, each in a different worn paint or metal, with their names](pictures/materials/board.jpg)

These are 18 of the materials we use. They look different, but they follow one rule:

> **Every surface is weathered paint or bare weathered metal, and nothing is glossy.**

They also share the same rust, the same dirt and the same layers. That's why our vat, our furnace and our trains can stand side by side. Even the rubber is made the same way, as a very dark paint that doesn't rust.

## How a theme holds together

- **Write the rule down in one sentence.** Then every new surface can be checked against it.
- **Use few materials, and use them everywhere.** On each machine one paint covers most of the body. Steel and dark grey do the rest.
- **Keep bright colours small.** A yellow tank or a red handle stands out because the rest is quiet.
- **Share the wear.** The same rust and dirt on every colour ties the colours together.
- **Keep the light the same.** The best materials won't match if the sun moves.

The other two themes at the top have rules too. One is smooth white and orange plastic with a little chrome. The other is dark wood, polished brass and green enamel. We made both only for this page, by giving the same machine a few other materials.

## Where it is in the scripts

In [worn_materials.py](../scripts/worn_materials.py) each material is one line. This is the mustard paint:

```python
"mustard": ("paint", (0.340, 0.185, 0.036), (0.150, 0.074, 0.018), 0.15),
```

It says: paint, its colour, the colour of the darker patches, and how far the wear reaches in from an edge. The colours are amounts of red, green and blue from 0 to 1. A new colour of worn paint is one new line.

The pictures on this page come from [material_tour.py](../scripts/material_tour.py), which also has the two other themes.

**Next:** [make your first machine](first-machines.md#try-it), or see one theme across [three very different wagons](trains.md)
