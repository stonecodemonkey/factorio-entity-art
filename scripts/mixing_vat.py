"""Build a round 3x3 mixing vat: an open drum with a turning stirrer and two pipes.

Render the pictures into out/mixing-vat/raw/, from the project folder:
    BLENDER --background --factory-startup --disable-autoexec --offline-mode
            --python-exit-code 1 --python scripts/mixing_vat.py

Add  -- --quick north  for one test picture, or  -- --facing north,east  for some
directions only. With  -- --watch  and without --background, it's built in a window.
Then run:  python scripts/make_sheets.py --building mixing-vat --finish --dirt

What a round body needs:
  - The drum stays round, so it doesn't fill the depth of its tiles. Things standing
    on the ground fill the corners.
  - What is fixed to the drum is placed with around(), by angle and distance.
    What stands on the ground is placed by tile.
"""
import math
import sys
from pathlib import Path

import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit
from kit import (DEPTH, add, around, bent_bar, bolts, bolts_around, box, curved_plate, cylinder,
                 hose, pipe_end, plate, ring, spot, tube, turn, wall_patch, weld, weld_bar_to_drum, weld_circle, weld_pipe_to_drum)

kit.WORN = not kit.WATCH

# Sizes, in tiles
BASE_H = 0.10
DRUM, INSIDE = 1.08, 0.97           # outer and inner radius
WALL = DRUM + 0.035                 # outside of the wall plates
DRUM_TOP, RIM_TOP = 0.92, 1.00
RIM_OUTER, RIM_INNER = 1.17, 0.93
LIQUID = 0.78
ARMS = 3                            # equal arms, so a third of a turn is a full loop
SEGMENTS = 12                       # wall plates; divides by 4, so all sides match
UP = Vector((0, 0, 1))


def stirrer(name):
    """Hub, arms and tilted paddles in one object, turning around the middle."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.17, radius2=0.13, depth=0.20,
                          matrix=Matrix.Translation((0, 0, 0.04)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.07, radius2=0.07, depth=0.06,
                          matrix=Matrix.Translation((0, 0, 0.16)))
    for i in range(ARMS):
        spin = Matrix.Rotation(i * math.tau / ARMS, 4, "Z")
        bmesh.ops.create_cube(bm, size=1, matrix=spin @ Matrix.LocRotScale(
            Vector((0.45, 0, 0.06)), None, Vector((0.72, 0.09, 0.06))))
        for reach in (0.38, 0.72):
            bmesh.ops.create_cube(bm, size=1, matrix=spin @ Matrix.LocRotScale(
                Vector((reach, 0, -0.02)), Matrix.Rotation(math.radians(35), 3, "Z"),
                Vector((0.05, 0.26, 0.16))))
    obj = add(name, bm, "steel", 0.008)
    obj.location.z = LIQUID + 0.04
    return obj


def base(turns):
    """A round deck for the drum, an odd-shaped plate under each thing beside it,
    and a lower floor with beams and struts that ties them together."""
    plate("base", turns, [(-1.16, -0.98), (1.16, -0.98), (1.16, 0.98), (-1.16, 0.98)], 0, 0.045, "plate")
    for s in (-1, 1):
        box("base", turns, s * 1.15, 0, 0.10, 1.70, 0, 0.12, "steel", 0.015)
        box("base", turns, 0, s * 0.97, 1.70, 0.08, 0, 0.075, "steel", 0.015)
    for x in (-1, 1):
        for y in (-1, 1):
            foot = spot(turns, x * 0.86, y * 0.78, 0.10)
            wall = foot.normalized() * (DRUM + 0.02)
            end = Vector((wall.x, wall.y, 0.55))
            cylinder("strut", foot, end + (end - foot) * 0.15, 0.045, "steel", 0, 12)
            weld_bar_to_drum("weld", foot, end, 0.045, WALL)
            weld_circle("weld", foot, UP, 0.055)
    cylinder("base", (0, 0, 0), (0, 0, BASE_H), 1.26, "dark", 0.02, 64)
    plate("base", turns, [(-1.44, 0.66), (-0.62, 0.66), (-0.62, 1.30), (-0.78, 1.42), (-1.32, 1.42), (-1.44, 1.30)], 0, 0.09, "dark")
    plate("base", turns, [(0.70, 0.62), (1.36, 0.62), (1.44, 0.72), (1.44, 1.24), (1.30, 1.36), (0.70, 1.36)], 0, 0.08, "dark")
    plate("base", turns, [(0.72, -1.38), (1.30, -1.38), (1.42, -1.26), (1.42, -0.70), (0.72, -0.70)], 0, 0.09, "dark")
    plate("base", turns, [(-1.34, -1.42), (-0.80, -1.42), (-0.70, -1.32), (-0.70, -0.72), (-1.42, -0.72), (-1.42, -1.34)], 0, 0.08, "dark")
    bolts("base_bolts", turns, [(x, y, 0.10) for x, y in (
        (-1.36, 0.74), (-1.28, 1.34), (-0.80, 1.34), (1.36, 0.80), (1.26, 1.28), (0.78, 1.28),
        (1.34, -0.78), (1.24, -1.30), (0.80, -1.30), (-1.34, -0.80), (-1.30, -1.34), (-0.80, -1.30))])
    bolts_around("deck_bolts", turns, range(15, 360, 30), 1.20, BASE_H + 0.01, outward=False)
    for y in (-1.22, 1.22):                                    # cradles under the pipes
        box("cradle", turns, 0, y, 0.92, 0.13, 0, 0.20, "steel", 0.02)


def drum(turns):
    tube("drum", (0, 0, BASE_H - 0.02), (0, 0, DRUM_TOP), DRUM, INSIDE, "dark")
    cylinder("liquid", (0, 0, LIQUID - 0.2), (0, 0, LIQUID), INSIDE + 0.03, "liquid", 0, 64)
    step = 360 / SEGMENTS
    for i in range(SEGMENTS):
        curved_plate("wall", turns, i * step, step - 5, DRUM - 0.02, DRUM + 0.035, 0.18, 0.88, "mustard")
        curved_plate("rib", turns, (i + 0.5) * step, 3.2, DRUM - 0.02, DRUM + 0.065, 0.10, 0.93, "steel")
    ring("band", DRUM + 0.055, DRUM - 0.02, 0.30, 0.37, "steel", 96)
    wall_patch("patch", turns, 211, 0.60, [(-8, -0.13), (3, -0.15), (9, -0.05), (7, 0.13), (-4, 0.15), (-9, 0.06)], WALL)
    ring("rim", RIM_OUTER, RIM_INNER, DRUM_TOP - 0.02, RIM_TOP, "steel", 96)
    bolts_around("wall_bolts", turns, [i * step + a for i in range(SEGMENTS) for a in (-9, 9)], DRUM + 0.04, 0.80)
    bolts_around("rim_bolts", turns, range(5, 360, 15), (RIM_OUTER + RIM_INNER) / 2, RIM_TOP + 0.01, outward=False)


def ladder(turns):
    """On the right side, fixed to the drum."""
    side = around(turns, 90, 1, 0)
    out = around(turns, 0, 1.24, 0)
    for s in (-0.13, 0.13):
        cylinder("ladder", out + side * s + UP * 0.05, out + side * s + UP * 1.08, 0.03, "steel", 0, 12)
    for i in range(5):
        at = out + UP * (0.22 + 0.18 * i)
        cylinder("rung", at - side * 0.13, at + side * 0.13, 0.024, "steel", 0, 12)


def valve(turns):
    """Drain on the left side: a pipe from the drum to the ground, with a red wheel."""
    def at(radius, z, degrees=180):
        return around(turns, degrees, radius, z)
    bent_bar("drain", [at(1.02, 0.56), at(1.22, 0.56), at(1.33, 0.44), at(1.34, 0.05)], 0.075, "copper")
    cylinder("collar", at(1.08, 0.56), at(1.15, 0.56), 0.13, "steel", 0.01, 24)
    cylinder("collar", at(1.34, 0.02), at(1.34, 0.12), 0.12, "steel", 0.01, 24)
    weld_circle("weld", at(WALL, 0.56), at(1, 0), 0.135)
    middle = at(1.33, 0.70)
    cylinder("stem", at(1.33, 0.46), middle, 0.025, "steel", 0, 12)
    tube("wheel", middle, middle + UP * 0.04, 0.13, 0.095, "red")
    for d in (0, 90):
        spoke = around(turns, d, 0.11, 0.02)
        cylinder("spoke", middle + UP * 0.02 - Vector((*spoke.xy, 0)), middle + UP * 0.02 + Vector((*spoke.xy, 0)),
                 0.018, "red", 0, 8)


def pump(turns):
    """Front left: a motor lying down, with cooling rings, and hoses to the drum and the pipe."""
    a, b = spot(turns, -1.34, 0.97, 0.32), spot(turns, -0.74, 0.97, 0.32)
    along = (b - a).normalized()
    length = (b - a).length
    cylinder("motor", a, b, 0.20, "panel", 0.03, 32)
    for f in (0.22, 0.36, 0.50, 0.64):
        middle = a + along * length * f
        cylinder("fin", middle - along * 0.022, middle + along * 0.022, 0.225, "steel", 0.006, 32)
    cylinder("motor_end", b - along * 0.05, b + along * 0.06, 0.13, "steel", 0.02, 24)
    for x in (-1.22, -0.88):
        box("motor_foot", turns, x, 0.97, 0.10, 0.24, 0.05, 0.18, "steel", 0.015)
    box("motor_box", turns, -1.10, 0.97, 0.20, 0.14, 0.48, 0.60, "steel", 0.02)
    hose("pump_hose", turns, [(-0.72, 0.97, 0.32), (-0.58, 0.98, 0.34), (-0.44, 0.96, 0.36), (-0.28, 0.96, 0.36)], 0.06, "copper")


def cabinet(turns):
    """Front right: control cabinet with a door, a light and a cable to the drum."""
    box("cabinet", turns, 1.08, 0.95, 0.44, 0.30, 0.06, 0.64, "steel")
    box("door", turns, 1.08, 0.95 + 0.155, 0.34, 0.03, 0.14, 0.56, "panel", 0.01)
    box("door", turns, 1.08 + 0.225, 0.95, 0.03, 0.22, 0.14, 0.56, "panel", 0.01)
    box("light", turns, 0.98, 0.95, 0.10, 0.09, 0.62, 0.68, "light", 0.015)
    box("lid", turns, 1.14, 0.95, 0.14, 0.18, 0.62, 0.67, "plate", 0.012)
    hose("cable", turns, [(0.92, 0.98, 0.52), (0.82, 0.94, 0.54), (0.74, 0.84, 0.46), (0.70, 0.66, 0.50)], 0.04, "plate")


def tank(turns):
    """Back right: a small upright tank feeding the drum."""
    foot = spot(turns, 1.05, -0.98, 0)
    cylinder("tank", foot + UP * 0.12, foot + UP * 0.86, 0.25, "panel", 0.09, 40)
    weld_circle("weld", foot + UP * 0.44, UP, 0.252, 0.022)
    for degrees in (-60, 150):          # one seam below the middle, one above
        side = around(turns, degrees, 0.252, 0)
        low, high = (0.12, 0.44) if degrees < 0 else (0.44, 0.76)
        weld("weld", [foot + side + UP * low, foot + side + UP * high], radius=0.022)
    for z in (0.07, 0.66):
        cylinder("tank_band", foot + UP * z, foot + UP * (z + 0.06), 0.268, "steel", 0.01, 40)
    cylinder("tank_cap", foot + UP * 0.84, foot + UP * 0.93, 0.09, "steel", 0.015, 20)
    end = around(turns, 52, 1.05, 0.70)
    weld_circle("weld", around(turns, 52, WALL, 0.70), around(turns, 52, 1, 0), 0.06)
    bent_bar("feed", [foot + UP * 0.90, foot + UP * 1.00 + (end - foot) * 0.15, foot * 0.5 + end * 0.5 + UP * 0.55,
                      end], 0.05, "copper")


def filters(turns):
    """Back left: two filters standing side by side, joined on top."""
    tops = []
    for x in (-1.18, -0.87):
        foot = spot(turns, x, -1.00, 0)
        cylinder("filter", foot + UP * 0.06, foot + UP * 0.62, 0.135, "ochre", 0.05, 28)
        cylinder("filter_band", foot + UP * 0.44, foot + UP * 0.50, 0.15, "steel", 0.01, 28)
        cylinder("filter_cap", foot + UP * 0.60, foot + UP * 0.68, 0.06, "steel", 0.01, 16)
        tops.append(foot)
    a, b = tops
    bent_bar("filter_pipe", [a + UP * 0.66, a + UP * 0.78 + (b - a) * 0.15, b + UP * 0.78 - (b - a) * 0.15, b + UP * 0.66], 0.045, "copper")
    bent_bar("filter_feed", [b + UP * 0.40, b * 0.85 + UP * 0.42, around(turns, 128, 1.04, 0.45)], 0.05, "copper")


def pipes(turns):
    """One pipe front and back. Each starts in the drum's wall and has its joint outside it.

    How far out that is differs: tiles are deeper than wide, and every pipe is
    drawn a little south. Get it wrong and the joint pokes up through the liquid.
    """
    for tile, name in (((0, -1), "pipe"), ((0, 1), "outlet")):
        x, y = turn(*tile, turns)
        start, joint = (0.80, 1.20) if x else (0.98, 1.10) if y < 0 else (0.45, 0.93)
        pipe_end(turns, tile, start, joint, name)
        weld_pipe_to_drum("weld", turns, tile, WALL)


def steps(turns):
    return [(label, lambda make=make: make(turns)) for label, make in (
        ("base", base), ("drum", drum), ("pipes", pipes), ("ladder", ladder), ("drain valve", valve),
        ("pump", pump), ("control cabinet", cabinet), ("tank", tank), ("filters", filters),
        ("stirrer", lambda _: stirrer("stirrer")))]


kit.run(kit.Building(
    name="mixing-vat",
    out=kit.OUT / "mixing-vat",
    steps=steps,
    moving="stirrer", frames=12, loop=360 / ARMS,
    opening={"radius": RIM_INNER, "height": RIM_TOP, "round": True},
    pipes=[(0, -1, "input", "pipe"), (0, 1, "output", "outlet")],
    base_parts=("base", "cradle"),
    base_height=BASE_H))
