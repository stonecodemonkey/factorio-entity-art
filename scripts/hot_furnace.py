"""Build a hot test piece: a furnace with a fire, a chimney and pipes that glow.

Render the pictures into out/hot-furnace/raw/, from the project folder:
    BLENDER --background --factory-startup --disable-autoexec --offline-mode
            --python-exit-code 1 --python scripts/hot_furnace.py

Then run:  python scripts/make_sheets.py --building hot-furnace --finish --dirt

Like the game's furnaces it faces one way only. The machine itself is rendered
cold. Glow, fire and light on the ground are separate pictures of light alone.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit
from kit import (add, bent_bar, bolts, box, cylinder, flame, frustum, glow_lamp, hose, plate,
                 spot, tube)

kit.WORN = True
UP = Vector((0, 0, 1))
BASE_H = 0.10
BODY_TOP = 1.05
OPEN_W, OPEN_LOW, OPEN_HIGH = 0.92, 0.20, 0.72      # the firebox opening
FRONT = 0.60                                        # tile position of the front wall


def at(x, y, z=0.0):
    return spot(0, x, y, z)


def base(_):
    plate("base", 0, [(-1.40, -0.95), (-1.05, -1.00), (-0.98, -1.30), (0.70, -1.30), (0.78, -1.40), (1.36, -1.40),
                      (1.42, -1.30), (1.42, 0.62), (1.34, 0.72), (1.34, 1.24), (1.22, 1.34), (0.80, 1.34),
                      (0.72, 1.18), (0.50, 1.18), (0.44, 1.38), (-0.44, 1.38), (-0.50, 1.18), (-0.70, 1.18),
                      (-0.78, 1.32), (-1.32, 1.32), (-1.42, 1.22), (-1.42, 0.60), (-1.46, 0.52), (-1.46, -0.88)],
          0, BASE_H, "dark")
    bolts("base_bolts", 0, [(x, y, BASE_H + 0.01) for x, y in (
        (-0.36, 1.30), (0.36, 1.30), (-1.24, 1.24), (-0.86, 1.24), (0.88, 1.26), (1.24, 1.20), (1.34, 0.50),
        (1.34, -0.40), (1.28, -1.32), (0.84, -1.32), (-0.90, -1.22), (-1.38, 0.44))])
    box("hearth", 0, 0, 0.92, 0.86, 0.40, BASE_H - 0.02, BASE_H + 0.04, "steel", 0.015)


def body(_):
    """Walls around a real hollow, so that light can come out of it."""
    box("back", 0, 0, -0.42, 1.80, 0.96, 0.08, BODY_TOP, "oxide", 0.05)
    for s in (-1, 1):
        box("pillar", 0, s * 0.68, 0.30, 0.44, 0.60, 0.08, BODY_TOP, "oxide", 0.05)
        box("panel", 0, s * 0.69, FRONT + 0.012, 0.30, 0.03, 0.22, 0.92, "oxide_part", 0.012)
        bolts("panel_bolts", 0, [(s * 0.69 + a, FRONT + 0.03, z) for a in (-0.10, 0.10) for z in (0.29, 0.85)], (0, 1))
    box("lintel", 0, 0, 0.32, 0.96, 0.58, OPEN_HIGH, BODY_TOP + 0.02, "oxide", 0.04)
    box("firebox_floor", 0, 0, 0.32, 0.96, 0.56, 0.08, OPEN_LOW, "soot", 0)
    box("firebox_back", 0, 0, 0.075, 0.95, 0.03, OPEN_LOW - 0.02, OPEN_HIGH + 0.02, "soot", 0)
    for s in (-1, 1):                               # frame around the opening
        box("frame", 0, s * 0.50, FRONT + 0.03, 0.10, 0.07, 0.17, 0.75, "steel", 0.015)
    for z in (0.12, OPEN_HIGH):
        box("frame", 0, 0, FRONT + 0.035, 1.14, 0.08, z, z + 0.09, "steel", 0.015)
    bolts("frame_bolts", 0, [(x, FRONT + 0.08, z) for x in (-0.46, -0.16, 0.16, 0.46) for z in (0.165, 0.765)], (0, 1), 0.028)
    for x in (-0.24, 0, 0.24):
        cylinder("bar", at(x, FRONT + 0.02, 0.18), at(x, FRONT + 0.02, 0.74), 0.026, "steel", 0, 12)
    for x in (-0.84, 0.84):                         # strips over the roof edge
        box("strip", 0, x, -0.15, 0.10, 1.46, BODY_TOP - 0.02, BODY_TOP + 0.035, "steel", 0.015)
        bolts("strip_bolts", 0, [(x, y, BODY_TOP + 0.045) for y in (-0.75, -0.45, -0.15, 0.15, 0.45)])


def chimney(_):
    frustum("hood", at(0, -0.20), (1.46, 1.36), at(0, -0.34), (0.74, 0.74), BODY_TOP - 0.02, 1.36, "oxide_part", 0.03)
    foot = at(0, -0.34)
    tube("chimney", foot + UP * 1.30, foot + UP * 1.86, 0.27, 0.20, "steel")
    for z in (1.34, 1.56, 1.79):
        tube("chimney_band", foot + UP * z, foot + UP * (z + 0.07), 0.31, 0.25, "steel")
    cylinder("chimney_heat", foot + UP * 1.60, foot + UP * 1.66, 0.21, "coals", 0, 32)


def coals(_):
    rng = random.Random(4)
    for name, mat, count, x0, x1, y0, y1, z in (("coals", "coals", 60, -0.42, 0.42, 0.12, 0.54, 0.22),
                                                 ("coal_heap", "soot", 46, -1.26, -0.90, 0.86, 1.14, 0.40)):
        bm = bmesh.new()
        for _i in range(count):
            place = at(rng.uniform(x0, x1), rng.uniform(y0, y1), z + rng.uniform(0, 0.05))
            size = Vector([rng.uniform(0.045, 0.085) for _ in range(3)])
            turned = Matrix.Rotation(rng.uniform(0, 3), 3, Vector((rng.random(), rng.random(), 1)).normalized())
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1, matrix=Matrix.LocRotScale(place, turned, size))
        add(name, bm, mat, 0)


def coal_bin(_):
    for x, y, w, d in ((-1.08, 0.80, 0.46, 0.04), (-1.08, 1.20, 0.46, 0.04), (-1.29, 1.00, 0.05, 0.40), (-0.87, 1.00, 0.05, 0.40)):
        box("bin", 0, x, y, w, d, 0.08, 0.46, "steel", 0.012)
    box("bin_fill", 0, -1.08, 1.00, 0.40, 0.38, 0.08, 0.38, "soot", 0)


def hot_pipes(_):
    """Left: three pipes from the furnace into a long one. Right: a coil around a core."""
    for y in (-0.62, -0.24, 0.14):
        bent_bar("hot_pipe", [at(-0.86, y, 0.80), at(-1.08, y, 0.79), at(-1.21, y, 0.64), at(-1.22, y, 0.26)], 0.075, "hot_metal")
        tube("hot_collar", at(-0.95, y, 0.80), at(-0.89, y, 0.80), 0.125, 0.06, "steel")
    cylinder("hot_main", at(-1.22, -0.84, 0.25), at(-1.22, 0.42, 0.25), 0.115, "hot_metal", 0.02, 32)
    for y in (-0.86, 0.40):
        cylinder("hot_cap", at(-1.22, y - 0.02, 0.25), at(-1.22, y + 0.05, 0.25), 0.15, "steel", 0.015, 32)
    foot = at(1.18, 0.12)
    cylinder("core", foot + UP * 0.08, foot + UP * 0.98, 0.15, "steel", 0.03, 32)
    cylinder("core_cap", foot + UP * 0.96, foot + UP * 1.03, 0.19, "steel", 0.015, 32)
    winds, points = 4, []
    for i in range(winds * 10 + 1):
        a = i / 10 * math.tau + math.pi
        points.append(foot + Vector((0.20 * math.cos(a), 0.20 * math.sin(a), 0.22 + 0.62 * i / (winds * 10))))
    points = [at(0.86, 0.12, 0.22)] + points + [at(0.86, 0.12, 0.86)]
    bent_bar("coil", points, 0.048, "hot_metal")


def extras(_):
    for x in (0.92, 1.22):
        foot = at(x, -1.12)
        cylinder("bottle", foot + UP * 0.06, foot + UP * 0.70, 0.14, "ochre", 0.05, 28)
        cylinder("bottle_cap", foot + UP * 0.68, foot + UP * 0.77, 0.055, "steel", 0.01, 16)
    box("cabinet", 0, 1.06, 0.98, 0.38, 0.28, 0.06, 0.58, "steel")
    box("door", 0, 1.06, 1.125, 0.28, 0.03, 0.14, 0.50, "panel", 0.01)
    box("light", 0, 0.98, 0.98, 0.10, 0.09, 0.56, 0.62, "light", 0.015)
    hose("cable", 0, [(0.90, 0.92, 0.45), (0.80, 0.84, 0.46), (0.76, 0.72, 0.42), (0.76, 0.58, 0.44)], 0.035, "plate")


def fire(_):
    flame("flames", at(0, 0.565, OPEN_LOW), 0.90, 0.60)
    glow_lamp("glow_firebox", at(0, 0.46, 0.42), 14, 0.10)
    glow_lamp("glow_chimney", at(0, -0.34, 1.76), 1.2, 0.05)


def steps(turns):
    return [(label, lambda make=make: make(turns)) for label, make in (
        ("base", base), ("body", body), ("hood and chimney", chimney), ("coals", coals), ("coal bin", coal_bin),
        ("hot pipes", hot_pipes), ("bottles and cabinet", extras), ("fire", fire))]


kit.run(kit.Building(
    name="hot-furnace", out=kit.OUT / "hot-furnace", steps=steps,
    directions=("north",), fire_frames=16,
    base_parts=("base",), base_height=BASE_H))
