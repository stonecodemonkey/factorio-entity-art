---
name: blender-basics
description: Run Blender 5.3 from scripts, in the background and safely, and check the result. Use before writing or running any Blender Python script in this project, or when one fails or gives an empty or odd picture.
---

# Blender basics

Blender can be driven by a Python script with no window open. The same script gives the same model every time, so other people can repeat our work.

Lines marked *(checked)* were tried on Blender 5.3.1 on 2026-12-30. The others come from documentation or from reading other people's work: test them before relying on them.

## Running a script

PowerShell, from the project folder:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --factory-startup --disable-autoexec --offline-mode --python-exit-code 1 --python scripts\NAME.py -- --our-option value
```

| Option | Why |
|---|---|
| `--background` | No window |
| `--factory-startup` | Ignores personal settings, so it runs the same for everyone |
| `--disable-autoexec` | Scripts hidden inside `.blend` files don't run |
| `--offline-mode` | No internet |
| `--python-exit-code 1` | A Python error counts as a failure. Without it, Blender can fail and still report success |

- Blender handles options in order, so `--python` comes after the others.
- Everything after a lone `--` is for our script. Read it with `sys.argv[sys.argv.index("--") + 1:]`.
- An uncaught error returns the code given above. `raise SystemExit(1)` returns 1. *(checked)*
- Each run starts fresh. Anything the next run needs must be saved to a file.

These options limit Blender, not Python: a script can still reach any of the user's files. So keep scripts short, write only inside this project, and tell the user what a script does before its first run.

## Shape of a script

1. A note at the top: what it does, what it writes, and how to run it.
2. Sizes and settings as named values, near the top.
3. Start empty: `bpy.ops.wm.read_factory_settings(use_empty=True)`. Otherwise the default cube, lamp and camera are in the picture.
4. Build, render, measure.
5. Print clear result lines, and exit with an error if a check fails.

Find paths from the script's own place, `Path(__file__).resolve()`, not from the current folder. Create output folders before rendering.

## What changed in recent versions

Most tutorials online are for older versions. *(all checked)*

| Older guides say | Blender 5.3 |
|---|---|
| `material.use_nodes = True`, the same for a world | Not needed: new ones already have their nodes |
| `mesh.use_auto_smooth` | Gone. Use `bpy.ops.object.shade_smooth_by_angle(angle=...)` |
| Set `image_settings.file_format` | Set `image_settings.media_type = "IMAGE"` first |

Find a material's main node by type, not by name, since names can be translated:

```python
bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = (0.4, 0.4, 0.4, 1)   # linear, not the sRGB value from a colour picker
```

If a name isn't found, ask Blender instead of guessing: `print(dir(thing))` or `print(thing.bl_rna.properties.keys())`.

## Building shapes

- Prefer making meshes from data (`mesh.from_pydata`, `bmesh`) to `bpy.ops` commands. The commands depend on what is selected.
- Real edges are never perfectly sharp. A small `BEVEL` modifier with `limit_method = "ANGLE"`, then `WEIGHTED_NORMAL`, makes edges catch the light. *(both run in 5.3.1; the look isn't judged yet)*
- Two faces in exactly the same place flicker or show blotches. Overlap parts slightly, or leave a gap.
- If a face looks black or missing, its corners may be listed in the wrong order, so it faces inward.
- To animate or turn a part, put its origin on the axis it turns around.

## Checking the result

A run that ends without an error only shows that the script finished. Then:

1. **Measure** what has a right answer: size, position, whether the picture is empty, transparency, frame count.
2. **Look** at the picture, at its real size and enlarged.
3. **The user judges** whether it looks right.

Start small: few samples, one direction, one frame. Render everything only once that is right.

| Problem | Look at |
|---|---|
| Empty picture | Camera set as `scene.camera`? Pointing at the model? Object linked to the scene? |
| Background isn't transparent | `render.film_transparent = True` and colour mode `RGBA` |
| Colours look washed out | `scene.view_settings.view_transform = "Standard"`; new files use another setting |
| Speckles | More samples, or denoising. Denoising can smear small details |
| Works in the window, not in a script | A `bpy.ops` command that needs a selection or a window |
