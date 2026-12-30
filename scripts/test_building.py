"""Build a plain 3x3 test building with one pipe and a fan, facing four ways.

Two ways to run it, both from the project folder (BLENDER is blender.exe):

  Render the pictures into out/test-building/raw/ :
    BLENDER --background --factory-startup --disable-autoexec --offline-mode
            --python-exit-code 1 --python scripts/test_building.py

  Watch it being built in a window (renders nothing):
    BLENDER --factory-startup --disable-autoexec --offline-mode
            --python scripts/test_building.py -- --watch

Add  -- --look worn  to the first one for worn materials (worn_materials.py), into
out/test-building-worn/. With --quick north (or another direction)
as well, it only renders one test picture. --facing north,east renders only those,
so two runs can share the work.
Watching always shows the clean look. --look detailed adds panels, bolts, a vent,
hoses and a small tank as well, into out/test-building-detailed/.
--look outline is the detailed one on an uneven deck with separate feet.

Then run scripts/make_sheets.py. Settings follow .claude/skills/factorio-sprites.
"""
import math
import sys
from pathlib import Path

import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit
from kit import (DEPTH, FLANGE_R, PIPE_R, PIPE_Z, add, bolts, box, cylinder, ground, hose, option,
                 pipe_end, plate, ring, side_boxes, side_panels, spot, turn)

LOOK = "clean" if kit.WATCH else option("--look", "clean")
if LOOK not in ("clean", "worn", "detailed", "outline"):
    raise SystemExit(f"Unknown look: {LOOK}")
WORN = kit.WORN = LOOK != "clean"
DETAILED = LOOK in ("detailed", "outline")
OUTLINE = LOOK == "outline"
FAN_BLADES = 4              # equal blades, so a quarter turn is a full loop

# Sizes, in tiles. Heights are above the ground.
BASE_H = 0.10
BODY_W, BODY_D, BODY_TOP = 2.1, 1.8, 0.95
BODY = (BODY_W, BODY_D)
RING_OUTER, RING_INNER, RING_TOP = 0.88, 0.60, 1.12
PIPE_TILE = (0, -1)         # the Lua connection position, facing north


def fan(name):
    """Hub and tilted blades in one object, with its origin on the axle."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.13, radius2=0.10, depth=0.10)
    for i in range(FAN_BLADES):
        spin = Matrix.Rotation(i * math.tau / FAN_BLADES, 4, "Z")
        blade = Matrix.LocRotScale(Vector((0.33, 0, 0)), Matrix.Rotation(math.radians(20), 3, "X"),
                                   Vector((0.46, 0.24, 0.025)))
        bmesh.ops.create_cube(bm, size=1, matrix=spin @ blade)
    obj = add(name, bm, "steel", 0.008)
    obj.location.z = BODY_TOP + 0.09
    return obj


# --- the building ------------------------------------------------------------

def pipe_parts(turns):
    """The pipe runs from inside the body to the edge of the tile.

    The game draws pipes centred on their tile, although a real pipe sits above
    the ground. Moving ours south by its height cancels that on screen.
    """
    px, py = PIPE_TILE
    length = math.hypot(px, py)
    ux, uy = px / length, py / length
    def at(distance):
        gx, gy = ground(*turn(ux * distance, uy * distance, turns))
        return gx, gy - PIPE_Z, PIPE_Z
    edge = length + 0.5
    return [("pipe", lambda: cylinder("pipe", at(0.6), at(edge - 0.02), PIPE_R, "copper")),
            ("pipe flange", lambda: cylinder("pipe_flange", at(edge - 0.12), at(edge), FLANGE_R, "steel"))]


def slab_detail(turns):
    """Separate deck plates with gaps, bolted down on the square slab."""
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            box("deck", turns, x, y, 0.93, 0.95, BASE_H - 0.02, BASE_H + 0.03, "plate", 0.012)
    edge = [-1.42, -0.58, -0.42, 0.42, 0.58, 1.42]
    bolts("deck_bolts", turns, [(x, y, BASE_H + 0.04) for x in edge for y in (-1.42, 1.42)]
          + [(x, y, BASE_H + 0.04) for x in (-1.42, 1.42) for y in edge[1:-1]])


# The uneven deck: corners in tiles, going around. It carries what stands on it and no more.
DECK = [(-0.95, -1.30), (0.55, -1.30), (0.62, -1.18), (1.00, -1.18), (1.12, -0.95), (1.42, -0.80),
        (1.42, -0.08), (1.36, 0.00), (1.36, 1.00), (1.18, 1.14), (0.80, 1.14), (0.72, 1.32),
        (-0.30, 1.32), (-0.38, 1.20), (-0.95, 1.20), (-1.12, 1.08), (-1.30, 1.08), (-1.30, 0.55),
        (-1.42, 0.46), (-1.42, -0.35), (-1.47, -0.42), (-1.47, -0.84), (-1.10, -0.92), (-1.05, -1.20)]


def uneven_base(turns):
    plate("base", turns, DECK, 0.03, BASE_H + 0.02, "dark")
    bolts("deck_bolts", turns, [(x, y, BASE_H + 0.03) for x, y in (
        (-0.85, -1.20), (-0.20, -1.20), (0.45, -1.20), (1.32, -0.70), (1.32, -0.14), (1.28, 0.92),
        (0.62, 1.22), (0.21, 1.22), (-0.20, 1.22), (-0.85, 1.10), (-1.21, 0.98), (-1.32, 0.38))])
    for x, y, tall in ((-1.24, -1.26, 0.36), (1.27, -1.24, 0.30), (1.25, 1.30, 0.34), (-1.25, 1.27, 0.28)):
        up = Vector((0, 0, 1))
        foot = spot(turns, x, y, 0)
        cylinder("foot", foot, foot + up * 0.06, 0.17, "steel", 0.015, 24)
        cylinder("leg", foot + up * 0.05, foot + up * tall, 0.085, "steel", 0.02, 24)
        cylinder("arm", spot(turns, x * 0.72, y * 0.78, 0.09), foot + up * 0.17, 0.06, "dark", 0, 16)
    box("step", turns, 0.22, 1.40, 0.62, 0.13, 0, 0.07, "steel", 0.015)


def add_detail(turns):
    """Everything the detailed look adds to the plain shape."""
    if not OUTLINE:
        slab_detail(turns)

    # Body: panels on three sides, a vent on the fourth, metal strips on the corners
    side_panels(turns, (0, -1), BODY, ((-0.72, 0.52), (0, 0.80), (0.72, 0.52)))
    side_panels(turns, (1, 0), BODY, ((-0.56, 0.50), (0, 0.54), (0.56, 0.50)))
    side_panels(turns, (-1, 0), BODY, ((-0.56, 0.50), (0, 0.54), (0.56, 0.50)))
    side_panels(turns, (0, 1), BODY, ((-0.78, 0.38), (0.78, 0.38)))
    vent = [("vent_hole", 0, 1.06, 0.02, 0.18, 0.86, "void")]
    vent += [("vent_slat", 0, 1.00, 0.055, z, z + 0.05, "steel") for z in (0.30, 0.42, 0.54, 0.66)]
    vent += [("vent_frame", 0, 1.12, 0.08, z, z + 0.08, "steel") for z in (0.17, 0.79)]
    vent += [("vent_frame", c, 0.08, 0.07, 0.24, 0.80, "steel") for c in (-0.52, 0.52)]
    side_boxes(turns, (0, 1), BODY, vent)
    for x in (-1, 1):
        for y in (-1, 1):
            box("corner", turns, x * (BODY_W / 2 - 0.02), y * (BODY_D / 2 - 0.02), 0.13, 0.11,
                BASE_H, BODY_TOP + 0.03, "steel", 0.02)

    # Roof: plates in the spare depth, bolts around the fan housing
    for y in (-0.76, 0.76):
        box("roof_plate", turns, 0, y, 1.70, 0.17, BODY_TOP - 0.02, BODY_TOP + 0.025, "panel", 0.012)
        bolts("roof_bolts", turns, [(x, y, BODY_TOP + 0.035) for x in (-0.76, -0.38, 0, 0.38, 0.76)])
    middle = (RING_OUTER + RING_INNER) / 2
    bolts("ring_bolts", 0, [(middle * math.cos(a), middle * math.sin(a) / DEPTH, RING_TOP + 0.01)
                            for a in (i * math.tau / 12 + 0.13 for i in range(12))])

    # Right side: two bent pipes and a long one held by clamps
    for y in (-0.55, -0.25):
        hose("bent_pipe", turns, [(0.95, y, 0.68), (1.18, y, 0.66), (1.27, y, 0.50), (1.28, y, 0.08)], 0.065, "copper")
        spot_on = spot(turns, 1.28, y, 0)
        cylinder("collar", spot_on + Vector((0, 0, BASE_H)), spot_on + Vector((0, 0, 0.20)), 0.10, "steel", 0.01, 24)
    hose("long_pipe", turns, [(1.26, -0.02, 0.08), (1.26, 0.05, 0.22), (1.26, 0.55, 0.24), (1.26, 0.98, 0.22), (1.26, 1.06, 0.08)], 0.07, "steel")
    for y in (0.25, 0.75):
        box("clamp", turns, 1.26, y, 0.24, 0.07, BASE_H, 0.33, "steel", 0.02)

    # Left side: small tank, control box door and hose
    foot = spot(turns, -1.24, -0.62, 0)
    cylinder("tank", foot + Vector((0, 0, 0.16)), foot + Vector((0, 0, 0.72)), 0.19, "ochre", 0.06, 32)
    for z in (0.12, 0.60):
        cylinder("tank_band", foot + Vector((0, 0, z)), foot + Vector((0, 0, z + 0.06)), 0.21, "steel", 0.01, 32)
    cylinder("tank_cap", foot + Vector((0, 0, 0.70)), foot + Vector((0, 0, 0.80)), 0.07, "steel", 0.01, 16)
    hose("tank_hose", turns, [(-1.24, -0.62, 0.76), (-1.20, -0.55, 0.90), (-1.10, -0.45, 0.86), (-0.98, -0.42, 0.70)], 0.045, "copper")
    hose("control_hose", turns, [(-1.20, 0.35, 0.40), (-1.24, 0.62, 0.38), (-1.20, 0.88, 0.26), (-1.05, 0.98, 0.30), (-0.80, 0.92, 0.45)], 0.05, "plate")


def steps(turns):
    """Every part in building order, as (label, function that makes it)."""
    half_d = BODY_D / 2
    parts = [
        ("base", lambda: uneven_base(turns) if OUTLINE
         else box("base", turns, 0, 0, 3, 3, 0, BASE_H, "dark")),
        ("body", lambda: box("body", turns, 0, 0, BODY_W, BODY_D, BASE_H, BODY_TOP, "paint", 0.06)),
    ]
    for i in range(0 if DETAILED else 5):
        parts.append(("cooling ribs", lambda x=-0.6 + 0.3 * i: box(
            f"rib_{x:.1f}", turns, x, half_d + 0.03, 0.12, 0.10, 0.25, 0.80, "steel", 0.015)))
    for x, y in () if OUTLINE else ((-1.28, -1.28), (1.28, -1.28), (1.28, 1.28), (-1.28, 1.28)):
        def post(x=x, y=y):
            gx, gy = ground(x, y)
            return cylinder("post", (gx, gy, 0.05), (gx, gy, 0.50), 0.13, "steel")
        parts.append(("corner posts", post))
    if DETAILED:
        parts += [("detail", lambda: add_detail(turns)), ("pipe", lambda: pipe_end(turns, PIPE_TILE, 0.6, 1.02))]
    else:
        parts += pipe_parts(turns)
    parts += [
        ("control box", lambda: box("control", turns, -1.18, 0.15, 0.34, 0.60, BASE_H, 0.70, "steel")),
        ("status light", lambda: box("status", turns, -1.18, 0.15, *((0.12, 0.13) if WORN else (0.16, 0.22)),
                                     0.68, 0.75, "light", 0.02)),
        ("fan housing", lambda: ring("ring", RING_OUTER, RING_INNER, BODY_TOP - 0.02, RING_TOP, "steel")),
        ("fan floor", lambda: cylinder("floor", (0, 0, BODY_TOP - 0.05), (0, 0, BODY_TOP + 0.01),
                                       RING_INNER + 0.05, "dark", 0)),
        ("fan", lambda: fan("fan")),
    ]
    return parts


kit.run(kit.Building(
    name="test-building",
    out=kit.OUT / ("test-building" + (f"-{LOOK}" if WORN else "")),
    steps=steps,
    moving="fan", frames=8, loop=360 / FAN_BLADES,
    opening={"radius": RING_INNER, "height": RING_TOP},
    pipes=[(*PIPE_TILE, "input", "pipe")],
    base_parts=("base", "foot", "arm", "step"),
    base_height=BASE_H, square_base=not OUTLINE))
