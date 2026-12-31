# Blender in plain words

*The ideas behind [Factorio art from Blender scripts](../README.md). Next: [Materials and themes](materials.md)*

We started without knowing Blender. These are the few ideas we needed, in the order they come up. A script does the clicking for us, but these screenshots helped us understand what it does.

Think of a photo studio: you make a **thing**, decide what it's **made of**, set up a **light** and a **camera**, and take the **picture**.

## The window

![Blender's window with four parts named: the model, the buttons for how it is shown, the list of everything in the scene, and the settings](pictures/blender/window.png)

Blender looks like an aeroplane cockpit at first. Four parts are enough to find your way:

1. **Your model.** Turn around it by dragging with the middle mouse button. Zoom with the wheel.
2. **How it is shown:** as lines, as grey shapes, with its materials, or as the finished picture.
3. **Everything in the scene**, as a list. The camera is in it too.
4. **Settings** of the thing you picked. The small icons down the side change which settings you see.

## Shape

![The same machine as bare lines and as solid grey shapes](pictures/blender/shape.png)

On the left is what the computer stores: points joined by lines, with flat faces between them. Blender calls this a **mesh**. On the right are the same shapes filled in.

This machine is a handful of boxes and cylinders. The edges are slightly rounded, because real things have no perfectly sharp edges, and a rounded edge catches the light.

In Factorio a machine three tiles wide is only about 200 pixels across, so big, chunky parts matter more than fine ones.

## Material

![Blender's material settings, with three of them explained: colour, metal and roughness](pictures/blender/material-panel.png)

A material says what the surface seems to be made of. Blender offers many settings. Three do most of the work:

- **Base Color:** what colour is it?
- **Metallic:** is it metal? Use 0 for no and 1 for yes.
- **Roughness:** is it smooth like a mirror (0) or dull like chalk (1)?

Materials decide whether a set of machines looks like one family, so they have [their own page](materials.md).

## Light and camera

![A grey machine on the ground, with the sun and the tilted camera above it](pictures/blender/light-and-camera.png)

**The light** is a sun. It stays in the same place for every machine, so all the shadows fall the same way, to the right.

**The camera** looks down at 45 degrees and has no perspective: things further away don't get smaller. That's what lets a sprite fit anywhere on the map.

For this picture we moved the sun and the camera closer, so that they fit in the window.

When a machine has to face another way, we turn the machine. The sun and the camera stay where they are.

## Render

![The same view through the camera, first in plain grey and then as the finished render](pictures/blender/render.png)

Rendering is taking the picture. Blender works out how the light falls on every surface, and that's when the shape, the materials, the sun and the camera come together.

Both halves show the same machine through the same camera. The right half has its materials and has been rendered.

We take one picture for each direction the machine can face. A building needs four. Our heavy-haul wagon needs 256.

## Nodes

![Coloured groups of small boxes joined by lines, named patchy colour, rust streaks, rust and chips, and dirt](pictures/blender/nodes.png)

A plain material is three settings. A worn one needs a colour that changes from place to place, and Blender builds that from small boxes joined by lines, called **nodes**. Each box does one small job, such as "make blotches" or "find the edges", and passes its result on.

This is our real worn paint, from left to right. You don't need to follow the lines. The names tell the story: patchy colour, then rust streaks, then chips, then dirt. We spread the boxes out and named the groups for this picture. Our script makes them all by itself.

## Try it in five minutes

This needs only Blender, not our scripts.

1. Open Blender and click beside the welcome box to close it. There's a grey cube in the middle.
2. Click the cube.
3. At the top right of the 3D view are four small round buttons. Click the third one, so that materials are shown.
4. In the settings at the lower right, click the icon of a red ball, near the bottom of the column. These are the material settings.
5. Click the colour next to **Base Color** and choose another.
6. Drag **Roughness** to 0, and then to 1.
7. Set **Metallic** to 1 and do step 6 again.

Now you've seen the three settings that every material on the next page starts from.

**Next:** [Materials and themes](materials.md), or [make your first machine](first-machines.md#try-it)
