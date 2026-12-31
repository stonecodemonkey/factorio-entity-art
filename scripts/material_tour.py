"""Render the pictures for the page about materials. Runs in the background, in about a minute.

    BLENDER --background --factory-startup --disable-autoexec --offline-mode
            --python-exit-code 1 --python scripts/material_tour.py [-- --only basics]

Writes into out/material-tour: basics (paint and metal, from smooth to rough), layer-0 to layer-4 (the wear,
one layer at a time), board (our materials) and theme-... (the same machine in other materials).
Then run scripts/blender_pictures.py, which adds the names.
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
if "--" not in sys.argv:
    sys.argv.append("--")
sys.argv += ["--look", "worn"]
import kit

caught = []
kit.run = caught.append             # test_building.py hands over its building here, instead of rendering it
import test_building  # noqa: F401
from worn_materials import KINDS, Graph

OUT = kit.OUT / "material-tour"
EAST = 1
ROUGH = (0.05, 0.3, 0.6, 0.9)
BOARD = (("paint", "mustard", "oxide", "gunmetal", "casting", "old_teal"),
         ("car_red", "car_yellow", "engine", "slate", "red", "rubber"),
         ("steel", "iron", "copper", "air_pipe", "head_rod", "burnt"))


def principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def simple(name, colour, metallic, roughness, glow=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    bsdf = principled(mat)
    for key, value in (("Base Color", (*colour, 1)), ("Metallic", metallic), ("Roughness", roughness),
                       ("Emission Color", (*colour, 1)), ("Emission Strength", glow)):
        bsdf.inputs[key].default_value = value
    return mat


def wood(name):
    """Dark planks: noise stretched along the grain."""
    mat = simple(name, (0.10, 0.04, 0.015), 0, 0.55)
    g = Graph(mat.node_tree)
    where = g.node("ShaderNodeTexCoord").outputs["Object"]
    grain = g.ramp(g.noise(where, 1.0, 5.0, (1.0, 14.0, 14.0)), 0.36, 0.64)
    g.put(g.mix(grain, (0.050, 0.018, 0.007), (0.190, 0.080, 0.030)), principled(mat).inputs["Base Color"])
    return mat


def clear(keep=("soil",)):
    kit.clear_building()
    for mat in list(bpy.data.materials):
        if mat.name not in keep:
            bpy.data.materials.remove(mat)


def sample(x, y, mat):
    """A block with a drum on it: flat sides, edges, a corner to gather dirt, and something round."""
    kit.box("block", 0, x, y, 1.05, 0.72, 0, 0.42, mat, 0.05)
    gx, gy = kit.ground(x, y)
    kit.cylinder("drum", (gx, gy, 0.40), (gx, gy, 0.86), 0.33, mat, 0.04)


def layer(number):
    """Keep only the first layers of wear in every worn material."""
    for mat in bpy.data.materials:
        tree = mat.node_tree
        mixes = [n for n in tree.nodes if n.type == "MIX"]
        if len(mixes) != 6:
            continue                                        # not one of ours
        bsdf = principled(mat)
        colour, wanted = bsdf.inputs["Base Color"], (None, 1, 2, 4, 5)[number]
        if wanted is None:
            plain = tuple(mixes[0].inputs[6].default_value)
            tree.links.remove(colour.links[0])
            colour.default_value = plain
        else:
            tree.links.new(mixes[wanted].outputs[2], colour)
        if number < 3:                                      # no chips or dirt yet, so all metal or all paint
            metal = KINDS[mat.name][0] == "metal"
            for key, value in (("Metallic", float(metal)), ("Roughness", 0.55 if metal else 0.88)):
                tree.links.remove(bsdf.inputs[key].links[0])
                bsdf.inputs[key].default_value = value
        if number == 0:
            tree.links.remove(bsdf.inputs["Normal"].links[0])


THEMES = {
    "space-lab": lambda: [simple("dark", (0.10, 0.11, 0.13), 0, 0.35), simple("paint", (0.78, 0.79, 0.80), 0, 0.22),
                          simple("steel", (0.85, 0.24, 0.03), 0, 0.25), simple("copper", (0.62, 0.65, 0.70), 1, 0.18),
                          simple("light", (0.05, 0.75, 1.0), 0, 0.3, 2.5)],
    "wood-and-brass": lambda: [wood("dark"), simple("paint", (0.030, 0.085, 0.045), 0, 0.45),
                               simple("steel", (0.62, 0.36, 0.10), 1, 0.26), simple("copper", (0.62, 0.25, 0.12), 1, 0.24),
                               simple("light", (1.0, 0.45, 0.08), 0, 0.4, 1.6)],
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    only = kit.option("--only", "")
    scene, background = kit.setup()
    scene.render.engine = "CYCLES"
    scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "CPU", 64, True
    kit.ground_plane()

    def shoot(name, wide, high, middle=0.0, size=130):
        scene.render.resolution_x, scene.render.resolution_y = round(wide * size), round(high * size)
        scene.camera.data.ortho_scale = wide
        scene.camera.location = (0, -20 + middle, 20)
        scene.render.filepath = str(OUT / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print("RESULT", name, flush=True)

    if only in ("", "layers"):
        for number in range(5):
            clear()
            kit.build(caught[0], EAST)
            layer(number)
            shoot(f"layer-{number}", 3.7, 3.9, 0.25)
    if only in ("", "themes"):
        for name, make in THEMES.items():
            clear()
            make()                                          # kit.py takes a material that already exists
            kit.build(caught[0], EAST)
            shoot(f"theme-{name}", 3.7, 3.9, 0.25)
    if only in ("", "board"):
        clear()
        for r, row in enumerate(BOARD):
            for c, mat in enumerate(row):
                sample((c - 2.5) * 1.45, (r - 1) * 1.65, mat)
        shoot("board", 9.0, 5.4, 0.2, 160)
    if only in ("", "basics"):
        clear()
        for r, (metallic, colour) in enumerate(((0, (0.018, 0.120, 0.130)), (1, (0.36, 0.34, 0.31)))):
            for c, rough in enumerate(ROUGH):
                simple(f"basic-{r}-{c}", colour, metallic, rough)
                sample((c - 1.5) * 1.45, (r - 0.5) * 1.65, f"basic-{r}-{c}")
        # metal needs something to mirror: a sky that is bright above and dark at the horizon
        g = Graph(scene.world.node_tree)
        up = g.node("ShaderNodeSeparateXYZ")
        g.put(g.node("ShaderNodeTexCoord").outputs["Generated"], up.inputs[0])
        g.put(g.mix(g.ramp(up.outputs[2], 0.15, 0.75), (0.10, 0.12, 0.15), (1.0, 1.05, 1.1)), background.inputs["Color"])
        background.inputs["Strength"].default_value = 0.8
        shoot("basics", 6.2, 3.8, 0.2, 200)


main()
