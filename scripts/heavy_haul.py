"""The heavy-haul wagon: a diesel generator on a low deck, hung between two half wagons.

    BLENDER --background --factory-startup --disable-autoexec --offline-mode
            --python-exit-code 1 --python scripts/heavy_haul.py -- [--angles 90,45,0] [--gpu]

Everything is worn paint or bare weathered metal. Pictures go to out/heavy-haul/raw. An angle is a heading on the screen, clockwise from north;
"120b25" adds a bend, with the half wagons turned 25 degrees each way.

For the game, render frames instead, into out/heavy-haul/frames, in runs of about 32:

    ... scripts/heavy_haul.py -- --layer beam --frames 0:64:2 --gpu     (or half, or shadow)

FULL frames make a whole turn. A step of 2 gives a coarser set, and the rest can be added later.
Then run scripts/heavy_sprites.py.

How it moves was worked out with plain blocks (docs/heavy-haul.md):
the beam with the diesel is one part, and each half wagon turns about the pin right
above its wheels. The model points along x, with the radiator in front. Sizes are in
tiles, heights above the bottom of the wheels.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit
import wagons
from kit import add, bent_bar, cylinder, option, tube, weld
from wagons import block, hoop, solid, studs, turned

kit.WORN = True
kit.CANVAS = 20
RAW = kit.OUT / "heavy-haul" / "raw"
FRAMES = kit.OUT / "heavy-haul" / "frames"
SHADOW_CANVAS, SHADOW_RIGHT = 22, 1.25      # tiles; heavy_sprites.py uses the same numbers
FULL = 512                  # frames in a whole turn, evenly spaced on the ground, as the game expects

PIN = 7.0                   # from the wagon's middle to each pin
PULL = 0.142                # the game draws the pins this share closer when heading north or south
RAISE = 0.25                # and this many tiles higher than the wagon's middle, when heading east or west
LOW = 0.84                  # top of the low deck
DECK = 1.56                 # top of the half wagons
NECK = 1.62                 # underside of the necks, just clear of the half wagons
BODY, PART = "car_red", "car_part"      # the car's paint, on big and on small parts


def side_shape(name, outline, y0, y1, mat, bevel=0.02):
    """A plate cut to an outline of (x, z) corners, from y0 to y1."""
    return solid(name, [(x, y0, z) for x, z in outline], [(x, y1, z) for x, z in outline], mat, bevel)


def pipe(points, radius, clamps=()):
    """A fat bent pipe, with a clamp ring at some of its points."""
    points = [Vector(p) for p in points]
    bent_bar("pipe", points, radius, "air_pipe")
    for i in clamps:
        along = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        cylinder("clamp", points[i] - along * 0.05, points[i] + along * 0.05, radius + 0.025, "steel", 0.008, 28)


def railing(posts, height, z):
    """Posts at (x, y), joined by a top and a middle rail."""
    for x, y in posts:
        cylinder("post", (x, y, z), (x, y, z + height), 0.030, "car_yellow", 0, 10)
    for a, b in zip(posts, posts[1:]):
        for h in (height, height * 0.52):
            cylinder("rail", (*a, z + h), (*b, z + h), 0.028, "car_yellow", 0, 10)


# --- the heavy-haul car ----------------------------------------------------------

def loft(name, sections, mat, bevel=0.02):
    """A box beam that changes size along x, from (x, half width, bottom, top) sections."""
    bm = bmesh.new()
    rings = [[bm.verts.new((x, y, z)) for y, z in ((-w, a), (w, a), (w, b), (-w, b))] for x, w, a, b in sections]
    for a, b in zip(rings, rings[1:]):
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    return add(name, bm, mat, bevel)


def around_pin(x, count, radius, z, start=0.0):
    return [(x + radius * math.cos(a), radius * math.sin(a), z) for a in (start + i * math.tau / count for i in range(count))]


def beam():
    """The low deck between two deep girders. At each end a swan neck narrows to one arm over the pivot."""
    block("floor", 0, 0, 8.2, 1.56, 0.60, LOW, "gunmetal")
    for side in (-1, 1):
        block("girder", 0, side * 0.84, 8.0, 0.10, 0.44, 0.94, BODY)
        for z in (0.44, 0.94):
            block("girder_flange", 0, side * 0.86, 8.0, 0.18, z - 0.03, z + 0.03, PART, 0.012)
        weld("weld", [(-3.95, side * 0.893, 0.905), (3.95, side * 0.893, 0.905)], radius=0.018)
        for i in range(-5, 6):
            block("rib", i * 0.72, side * 0.90, 0.06, 0.10, 0.47, 0.91, PART, 0.010)
        studs([((i + k) * 0.72, side * 0.91, 0.975) for i in range(-5, 5) for k in (0.25, 0.75)], size=0.028)
        for x in (-3.24, -1.08, 1.08, 3.24):        # lugs that chain a load down
            block("lug", x, side * 0.97, 0.20, 0.05, 0.60, 0.82, "steel", 0.012)
            cylinder("lug_hole", (x, side * 0.990, 0.70), (x, side * 0.998, 0.70), 0.045, "soot", 0, 14)
    # an old repair: a bare plate welded over the girder
    solid("scorch", [(-1.98, 0.891, 0.52), (-1.50, 0.891, 0.50), (-1.48, 0.891, 0.86), (-1.94, 0.891, 0.88)],
          [(-1.98, 0.896, 0.52), (-1.50, 0.896, 0.50), (-1.48, 0.896, 0.86), (-1.94, 0.896, 0.88)], "scorch", 0)
    patch = [(-1.92, 0.57), (-1.56, 0.55), (-1.54, 0.80), (-1.88, 0.83)]
    solid("patch", [(x, 0.89, z) for x, z in patch], [(x, 0.912, z) for x, z in patch], "steel", 0.004)
    weld("weld", [(x, 0.905, z) for x, z in patch], True, 0.018)

    for end in (-1, 1):
        lower = [(3.60, 0.41), (4.05, 0.41), (4.36, 0.52), (4.58, 0.80), (4.70, 1.20), (4.80, 1.48), (4.98, NECK), (5.24, 1.65)]
        upper = [(5.24, 2.02), (4.98, 1.99), (4.62, 1.92), (4.36, 1.68), (4.20, 1.30), (4.04, 1.06), (3.80, 0.97), (3.60, 0.97)]
        web = [(4.06, 0.90), (4.42, 1.44), (4.86, 1.84), (5.24, 1.90)]
        for side in (-1, 1):
            low, high = sorted((side * 0.58, side * 0.80))
            side_shape("neck", [(end * x, z) for x, z in lower + upper], low, high, BODY, 0.025)
            for a, b in zip(upper, upper[1:]):      # a lip along the top edge follows the curve
                low2, high2 = sorted((side * 0.54, side * 0.86))
                side_shape("neck_lip", [(end * a[0], a[1] - 0.02), (end * a[0], a[1] + 0.04), (end * b[0], b[1] + 0.04), (end * b[0], b[1] - 0.02)],
                           low2, high2, PART, 0.008)
            weld("weld", [(end * x, side * 0.803, z - 0.03) for x, z in upper[1:]], radius=0.018)
            block("neck_plate", end * 3.86, side * 0.83, 0.50, 0.06, 0.52, 0.88, PART, 0.012)     # neck bolted to girder
            studs([(end * (3.86 + a), side * 0.865, z) for a in (-0.18, 0, 0.18) for z in (0.60, 0.80)], (0, side, 0), 0.030)
            railing([(end * 4.72, side * 0.72), (end * 5.26, side * 0.72), (end * 5.86, side * 0.52)], 0.52, 1.98)
        side_shape("neck_web", [(end * x, z) for x, z in [(4.10, 0.66), (4.62, 1.00), (4.95, 1.66), (5.24, 1.68)] + web[::-1]], -0.60, 0.60, BODY, 0.015)
        for (xa, za), (xb, zb) in zip(web, web[1:3]):   # rungs up the slope
            for f in (0.20, 0.50, 0.80):
                x, z = xa + (xb - xa) * f - 0.05, za + (zb - za) * f + 0.05
                cylinder("rung", (end * x, -0.55, z), (end * x, 0.55, z), 0.030, "steel", 0, 10)

        # one arm, bolted across the neck, narrowing to a round cover that sits on the pivot
        for x in (5.27, 5.35):
            block("joint_plate", end * x, 0, 0.07, 1.76, 1.62, 2.08, PART, 0.012)
        studs([(end * 5.395, y, z) for y in (-0.80, -0.52, 0.52, 0.80) for z in (1.72, 1.98)], (end, 0, 0), 0.030)
        arm = [(5.36, 0.72, 1.66, 2.02), (6.10, 0.44, 1.80, 2.14), (6.60, 0.31, 1.90, 2.20), (PIN, 0.31, 1.91, 2.21)]
        loft("arm", [(end * x, w, a, b) for x, w, a, b in arm], BODY, 0.015)
        loft("arm_top", [(end * x, w + 0.06, b - 0.01, b + 0.04) for x, w, a, b in arm], PART, 0.010)
        loft("arm_foot", [(end * x, w + 0.06, a - 0.03, a + 0.02) for x, w, a, b in arm], PART, 0.010)
        for side in (-1, 1):
            weld("weld", [(end * x, side * (w + 0.005), b - 0.03) for x, w, a, b in arm[:3]], radius=0.018)
            for f in (0.35, 0.80):                  # ribs on the arm's sides
                (xa, wa, la, ha), (xb, wb, lb, hb) = arm[:2]
                x, w = xa + (xb - xa) * f, wa + (wb - wa) * f
                block("arm_rib", end * x, side * w, 0.05, 0.12, la + (lb - la) * f, ha + (hb - ha) * f, PART, 0.008)
        studs([(end * x, s * w, z) for x, w, z in ((5.60, 0.56, 2.10), (5.95, 0.43, 2.156), (6.30, 0.30, 2.205)) for s in (-1, 1)], size=0.028)
        turned("cover", end * PIN, 0, [(1.88, 0.46), (2.20, 0.46), (2.27, 0.40), (2.27, 0.24), (2.33, 0.22)], PART, 0.012)
        turned("cover_band", end * PIN, 0, [(1.87, 0.49), (1.94, 0.49)], "steel", 0.010)
        turned("pin_head", end * PIN, 0, [(2.32, 0.13), (2.38, 0.11)], "steel", 0.010)
        studs(around_pin(end * PIN, 8, 0.32, 2.285, math.pi / 8), size=0.032)


def half_wagon():
    """One set of wheels with the pivot cone right above it. Its outer end is towards +x."""
    r = 0.42
    for x in (-0.90, 0, 0.90):
        cylinder("axle", (x, -0.60, r), (x, 0.60, r), 0.055, "iron", 0, 14)
        for side in (-1, 1):
            def disc(a, b, radius, mat, bevel=0.006, sides=40):
                cylinder("wheel", (x, side * (0.62 + a), r), (x, side * (0.62 + b), r), radius, mat, bevel, sides)
            disc(-0.08, -0.05, 0.445, "steel")      # flange, tyre, dark dished face, hub
            disc(-0.06, 0.05, r, "steel", 0.010)
            disc(0.03, 0.056, 0.345, "soot")
            disc(0.04, 0.066, 0.27, "gunmetal")
            disc(0.05, 0.12, 0.10, "iron", 0.008, 20)
            block("axle_box", x, side * 0.77, 0.22, 0.13, 0.32, 0.60, "gunmetal", 0.015)
            cylinder("axle_cap", (x, side * 0.83, r), (x, side * 0.865, r), 0.065, "steel", 0.008, 18)
    for side in (-1, 1):
        y = side * 0.77
        block("side_frame", 0, y, 2.36, 0.11, 0.60, 0.72, "gunmetal", 0.015)
        studs([(x, side * 0.83, 0.66) for x in (-1.08, -0.72, -0.18, 0.18, 0.72, 1.08)], (0, side, 0), 0.024)
        for x in (-0.45, 0.45):
            cylinder("spring_core", (x, y, 0.70), (x, y, 1.26), 0.070, "soot", 0, 16)
            for i in range(7):
                cylinder("spring", (x, y, 0.74 + i * 0.072), (x, y, 0.775 + i * 0.072), 0.125, "steel", 0.008, 20)
        for x in (-1.0, 0, 1.0):                    # brackets that carry the sill
            block("bracket", x, side * 0.74, 0.10, 0.24, 1.02, 1.26, PART, 0.012)
    block("cradle", 0, 0, 2.3, 0.90, 0.70, 1.26, "soot", 0.03)

    block("deck", -0.075, 0, 2.75, 1.84, 1.30, DECK, "gunmetal", 0.03)
    for side in (-1, 1):
        block("sill", -0.075, side * 0.90, 2.79, 0.09, 1.20, DECK + 0.02, BODY, 0.015)
        studs([(-1.38 + i * 0.29, side * 0.95, 1.38) for i in range(10)], (0, side, 0), 0.028)
        railing([(0.62, side * 0.84), (1.22, side * 0.84), (1.22, side * 0.46)], 0.50, DECK)
        for x in (0.62, 0.84):                      # a step ladder down each side
            cylinder("ladder", (x, side * 0.98, 0.72), (x, side * 0.98, 1.50), 0.024, "car_yellow", 0, 10)
        for z in (0.76, 0.98, 1.20):
            cylinder("ladder", (0.62, side * 0.98, z), (0.84, side * 0.98, z), 0.024, "car_yellow", 0, 10)
    block("inner_beam", -1.42, 0, 0.10, 1.84, 1.20, DECK + 0.02, PART, 0.015)

    # the pivot: a bolted base, and a cone held up by bars all around, wider than the cover above it
    turned("pivot_base", 0, 0, [(DECK, 0.80), (DECK + 0.06, 0.80)], "steel", 0.012)
    turned("pivot_cone", 0, 0, [(DECK + 0.05, 0.50), (DECK + 0.33, 0.36)], "iron", 0.010)
    for i in range(12):
        a = i * math.tau / 12
        out, wide = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)) * 0.035
        shape = [(0.40, 0.04), (0.74, 0.04), (0.74, 0.11), (0.46, 0.29), (0.34, 0.29)]
        solid("pivot_bar", *([out * d + wide * s + Vector((0, 0, DECK + h)) for d, h in shape] for s in (-1, 1)), "car_yellow", 0.008)
    studs(around_pin(0, 12, 0.70, DECK + 0.08, math.pi / 12), size=0.034)

    block("locker", 0.99, -0.22, 0.28, 0.46, DECK, DECK + 0.28, BODY, 0.02)
    block("locker_lid", 0.99, -0.22, 0.32, 0.50, DECK + 0.27, DECK + 0.31, PART, 0.012)
    cylinder("air_tank", (1.0, 0.06, DECK + 0.16), (1.0, 0.44, DECK + 0.16), 0.14, "gunmetal", 0.04, 24)
    for y in (0.15, 0.35):
        cylinder("strap", (1.0, y - 0.02, DECK + 0.16), (1.0, y + 0.02, DECK + 0.16), 0.155, "steel", 0.005, 24)
    block("end_beam", 1.27, 0, 0.10, 1.84, 1.02, DECK, "gunmetal", 0.02)
    for i in range(5):                              # worn warning stripes
        y = -0.86 + i * 0.36
        solid("stripe", *([(x, y, 1.04), (x, y + 0.16, 1.04), (x, y + 0.32, DECK - 0.02), (x, y + 0.16, DECK - 0.02)] for x in (1.315, 1.325)), "car_yellow", 0)
    block("draw_box", 1.05, 0, 0.60, 0.50, 0.40, 0.80, "gunmetal", 0.03)
    studs([(1.36, y, z) for y in (-0.19, 0.19) for z in (0.48, 0.72)], (1, 0, 0), 0.026)
    for side in (-1, 1):
        bent_bar("brake_hose", [Vector(q) for q in ((1.30, side * 0.36, 1.10), (1.35, side * 0.36, 0.90), (1.34, side * 0.28, 0.66), (1.28, side * 0.20, 0.62))], 0.035, "soot")


def coupling():
    """The bar to the next wagon. It starts at x = 0, so that it can be drawn out to any length."""
    block("coupling", 0.5, 0, 1.0, 0.16, 0.44, 0.60, "steel", 0.012)
    for z in (0.44, 0.60):
        block("coupling_edge", 0.5, 0, 1.0, 0.24, z - 0.02, z + 0.02, "iron", 0.008)


# --- the diesel generator, from the radiator at the front to the open end of the generator at the back ---

SHAFT = 1.76                # height of the crankshaft and the generator's middle
BANK = 26                   # how far each row of cylinders leans out, in degrees
FRAME = LOW + 0.30          # top of the diesel's own frame


def leaning(name, x, along, side, low, high, wide, mat, bevel=0.02):
    """A block on one of the two leaning rows of cylinders. low and high count from the crankshaft."""
    a = math.radians(BANK) * side
    out, up = Vector((0, math.cos(a), -math.sin(a))), Vector((0, math.sin(a), math.cos(a)))
    middle = Vector((0, 0, SHAFT - 0.22))
    ends = [[middle + Vector((e, 0, 0)) + up * h + out * w for h, w in ((low, -wide / 2), (low, wide / 2), (high, wide / 2), (high, -wide / 2))]
            for e in (x - along / 2, x + along / 2)]
    return solid(name, ends[0], ends[1], mat, bevel)


def ring_of(middle, axis, radius, count, start=0.0):
    """Places around a middle, on a circle that faces axis (0 is x, 2 is z)."""
    places = []
    for i in range(count):
        a = start + i * math.tau / count
        u, v = radius * math.cos(a), radius * math.sin(a)
        places.append(Vector(middle) + (Vector((0, u, v)) if axis == 0 else Vector((u, v, 0))))
    return places


def grille(x, wide, side, y, z0, z1):
    """Slats over a dark opening, on a long side of the generator."""
    block("grille_dark", x, side * y, wide, 0.03, z0, z1, "rubber", 0)
    for i in range(5):
        z = z0 + (i + 0.5) * (z1 - z0) / 5
        block("grille_slat", x, side * (y + 0.025), wide, 0.045, z - 0.022, z + 0.022, "slate", 0.006)
    for a in (-1, 1):
        block("grille_edge", x + a * wide / 2, side * (y + 0.02), 0.05, 0.06, z0 - 0.03, z1 + 0.03, "slate_part", 0.008)


def skid():
    for side in (-1, 1):
        y = side * 0.70
        block("skid_web", 0, y, 7.40, 0.07, LOW, FRAME, "gunmetal", 0.01)
        for z in (LOW + 0.025, FRAME - 0.025):
            block("skid_flange", 0, y, 7.44, 0.20, z - 0.025, z + 0.025, "slate_part", 0.01)
        for i in range(13):
            block("skid_rib", -3.6 + i * 0.6, y + side * 0.05, 0.05, 0.09, LOW + 0.04, FRAME - 0.04, "slate_part", 0.006)
        for x in (-3.3, -1.5, 0.3, 2.1):
            cylinder("skid_hole", (x, y + side * 0.034, LOW + 0.15), (x, y + side * 0.040, LOW + 0.15), 0.075, "rubber", 0, 20)
        for end in (-1, 1):                         # lifting eyes
            cylinder("lifting_eye", (end * 3.62, y + side * 0.06, FRAME - 0.06), (end * 3.62, y + side * 0.13, FRAME - 0.06), 0.13, "slate_part", 0.01, 24)
            cylinder("lifting_eye", (end * 3.62, y + side * 0.131, FRAME - 0.06), (end * 3.62, y + side * 0.135, FRAME - 0.06), 0.060, "rubber", 0, 18)
    for x in (-3.68, -2.4, -0.8, 0.9, 2.5, 3.68):
        block("skid_cross", x, 0, 0.12, 1.40, LOW + 0.02, FRAME - 0.02, "gunmetal", 0.012)


def skid_details():
    for side in (-1, 1):
        studs([(-3.45 + i * 0.6, side * 0.75, FRAME + 0.015) for i in range(12)], size=0.026)
        for x in (-3.05, -0.65, 1.15, 3.05):        # clamps that hold the frame down on the car
            block("clamp", x, side * 0.80, 0.18, 0.18, LOW, LOW + 0.10, "steel", 0.015)
            cylinder("clamp_bolt", (x, side * 0.83, LOW + 0.08), (x, side * 0.83, LOW + 0.17), 0.042, "iron", 0.006, 8)


def radiator():
    """Far taller and wider than the rest, with the fan behind a guard on the engine's side."""
    x0, x1, half, z0, z1 = 2.80, 3.62, 0.94, LOW + 0.12, 3.26
    x, high = (x0 + x1) / 2, z1 - z0
    block("core", x, 0, x1 - x0 - 0.08, half * 2 - 0.14, z0 + 0.10, z1 - 0.08, "rubber", 0.02)
    for side in (-1, 1):
        for a in (x0, x1):                          # corner posts, with ladder bars between them
            block("post", a, side * half, 0.09, 0.11, z0, z1, "gunmetal", 0.015)
        for i in range(6):
            block("post_bar", x, side * (half + 0.01), x1 - x0, 0.05, z0 + 0.20 + i * 0.36, z0 + 0.26 + i * 0.36, "gunmetal", 0.008)
    for z in (z0 + 0.06, z0 + high / 2, z1 - 0.06):
        block("frame_bar", x1 + 0.01, 0, 0.09, half * 2, z - 0.06, z + 0.06, "gunmetal", 0.015)
    block("radiator_top", x, 0, x1 - x0 + 0.10, half * 2 + 0.12, z1 - 0.04, z1 + 0.05, "gunmetal", 0.02)
    for y in (-0.45, 0.45):
        turned("filler", x, y, [(z1 + 0.04, 0.09), (z1 + 0.15, 0.09)], "steel")
    for i in range(11):                             # fins at the front
        block("fin", x1 + 0.005, -0.80 + i * 0.16, 0.04, 0.035, z0 + 0.12, z1 - 0.12, "gunmetal", 0.005)
    # the fan
    middle = Vector((2.62, 0, 2.10))
    block("shroud", 2.77, 0, 0.07, half * 2 - 0.10, z0 + 0.06, z1 - 0.06, "rubber", 0.01)
    tube("fan_ring", (2.56, 0, middle.z), (2.76, 0, middle.z), 0.87, 0.82, "gunmetal")
    cylinder("fan_hub", middle - Vector((0.12, 0, 0)), middle + Vector((0.08, 0, 0)), 0.17, "steel", 0.02, 28)
    for i in range(9):
        a = i / 9 * math.tau
        r, s = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
        def corner(far, across, thick):
            return middle + r * far + s * across + Vector((across * 0.45 + thick, 0, 0))
        solid("blade", [corner(0.14, -0.07, 0), corner(0.79, -0.15, 0), corner(0.79, 0.15, 0), corner(0.14, 0.07, 0)],
              [corner(0.14, -0.07, 0.025), corner(0.79, -0.15, 0.025), corner(0.79, 0.15, 0.025), corner(0.14, 0.07, 0.025)], "iron", 0)
    for i in range(-4, 5):                          # its guard
        reach = math.sqrt(0.90 ** 2 - (i * 0.2) ** 2)
        cylinder("guard", (2.46, i * 0.2, middle.z - reach), (2.46, i * 0.2, middle.z + reach), 0.013, "gunmetal", 0, 6)
        cylinder("guard", (2.46, -reach, middle.z + i * 0.2), (2.46, reach, middle.z + i * 0.2), 0.013, "gunmetal", 0, 6)
    for side in (-1, 1):                            # braces down to the frame
        cylinder("brace", (2.78, side * 0.90, 2.95), (2.14, side * 0.72, FRAME), 0.045, "gunmetal", 0, 12)
        block("brace_foot", 2.86, side * 0.74, 1.50, 0.26, FRAME - 0.02, FRAME + 0.10, "gunmetal", 0.02)


def radiator_details():
    x0, x1, half, z0, z1 = 2.80, 3.62, 0.94, LOW + 0.12, 3.26
    x = (x0 + x1) / 2
    for i in range(26):                             # the core's thin fins, seen between the bars
        z = z0 + 0.16 + i * (z1 - z0 - 0.30) / 25
        block("core_fin", x, 0, x1 - x0 - 0.02, half * 2 - 0.10, z - 0.012, z + 0.012, "iron", 0)
    studs([(x + a * 0.40, y, z1 + 0.06) for a in (-1, 1) for y in (-0.88, -0.53, -0.18, 0.18, 0.53, 0.88)] +
          [(x, y, z1 + 0.06) for y in (-0.92, 0.92)], size=0.032)
    block("top_seam", x, 0, 0.05, half * 2 + 0.06, z1 + 0.045, z1 + 0.065, "steel", 0.006)
    for y in (-0.72, 0.72):                         # eyes to lift it by
        hoop("lift_eye", x + 0.22, y, 0.085, 0.045, z1 + 0.05, z1 + 0.11, "steel")
    for y in (-0.45, 0.45):
        turned("filler_foot", x, y, [(z1 + 0.05, 0.14), (z1 + 0.08, 0.14)], "iron")
        block("filler_grip", x, y, 0.20, 0.05, z1 + 0.145, z1 + 0.18, "car_yellow", 0.01)
    for side in (-1, 1):
        for a in (x0, x1):
            studs([(a, side * (half + 0.06), z) for z in (z0 + 0.10, z0 + 0.62, z0 + 1.34, z1 - 0.12)], (0, side, 0), 0.026)
        block("sight_glass", x0 + 0.20, side * (half + 0.03), 0.07, 0.05, z1 - 0.52, z1 - 0.18, "steel", 0.008)
        weld("weld", [(2.80, side * 0.86, 2.99), (2.80, side * 0.94, 2.99)], radius=0.022)
    tube("guard_ring", (2.445, 0, 2.10), (2.475, 0, 2.10), 0.90, 0.865, "car_yellow")


def engine():
    """A V16: two rows of eight heads, each its own block, with the air coolers outside them."""
    x0, x1 = -0.46, 2.16
    mid, long = (x0 + x1) / 2, x1 - x0
    pitch = long / 8
    block("oil_pan", mid, 0, long - 0.20, 0.66, FRAME - 0.06, 1.42, "engine_part", 0.06)
    outline = ((-0.44, 1.38), (0.44, 1.38), (0.54, 1.72), (0.26, 2.02), (-0.26, 2.02), (-0.54, 1.72))
    solid("crankcase", [(x0, y, z) for y, z in outline], [(x1, y, z) for y, z in outline], "engine", 0.03)
    lean = math.radians(BANK)
    for side in (-1, 1):
        def on_head(x, across, high):               # a place on top of a row: across is outwards
            return Vector((x, side * (high * math.sin(lean) + across * math.cos(lean)), SHAFT - 0.22 + high * math.cos(lean) - across * math.sin(lean)))
        leaning("bank", mid, long, side, 0.30, 0.68, 0.44, "engine", 0.02)
        for i in range(8):
            x = x0 + pitch * (i + 0.5)
            leaning("head", x, pitch - 0.06, side, 0.66, 0.84, 0.46, "iron", 0.015)
            leaning("rocker_cover", x, pitch - 0.10, side, 0.84, 0.97, 0.32, "head_cover", 0.035)
            for a in (-0.055, 0.0, 0.055):          # the rods and fuel lines that cross each head
                bent_bar("head_rod", [on_head(x + a, -0.25, 0.86), on_head(x + a, -0.17, 1.05), on_head(x + a * 0.6, 0.02, 1.06), on_head(x + a * 0.6, 0.15, 0.95)], 0.019, "head_rod")
        cylinder("fuel_rail", on_head(x0 + 0.06, -0.24, 0.80), on_head(x1 - 0.06, -0.24, 0.80), 0.035, "steel", 0.006, 14)
        # two long air coolers on the outside, each over four cylinders, bolted along the middle
        for a, b, neck in ((x0 + 0.02, x0 + long / 2 - 0.05, 0.10), (x0 + long / 2 + 0.05, x1 - 0.02, 1.44)):
            shape = [(0.60, 1.76), (0.76, 1.78), (0.98, 2.04), (0.98, 2.14), (0.80, 2.34), (0.60, 2.34)]
            solid("cooler", [(a + 0.02 + 0.16 * abs(z - 2.09) / 0.25, side * y, z) for y, z in shape], [(b - 0.02 - 0.16 * abs(z - 2.09) / 0.25, side * y, z) for y, z in shape], "engine", 0.012)
            block("cooler_seam", (a + b) / 2, side * 0.80, b - a, 0.40, 2.045, 2.095, "engine_part", 0.010)
            studs([(a + 0.08 + k * (b - a - 0.16) / 7, side * 0.985, 2.10) for k in range(8)], size=0.022)
            low, high = ([(neck + sx * l, side * (0.77 + sy * w), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for l, w, z in ((0.36, 0.17, 2.26), (0.22, 0.12, 2.47)))
            solid("cooler_neck", low, high, "engine", 0.012)
            block("cooler_flange", neck, side * 0.77, 0.46, 0.32, 2.45, 2.50, "engine_part", 0.012)
        for x in (x0 + 0.30, x1 - 0.30):
            block("foot", x, side * 0.56, 0.28, 0.28, FRAME, 1.50, "engine_part", 0.02)
        for i in range(4):
            block("side_door", x0 + pitch * (i * 2 + 1), side * 0.50, pitch * 2 - 0.12, 0.10, 1.44, 1.68, "engine_part", 0.015)
        cylinder("water_rail", (x0 + 0.08, side * 0.64, 1.78), (x1 - 0.05, side * 0.64, 1.78), 0.055, "engine_part", 0.02, 18)
    for x in (0.45, 0.69, 0.93, 1.17):              # oil filters on one side, an oil cooler and a starter on the other
        cylinder("oil_filter", (x, -0.72, 1.20), (x, -0.72, 1.62), 0.095, "car_yellow", 0.03, 22)
    cylinder("fuel_filter", (1.98, 0.80, 1.22), (1.98, 0.80, 1.66), 0.105, "air_pipe", 0.02, 24)
    cylinder("oil_cooler", (0.20, 0.68, 1.44), (1.40, 0.68, 1.44), 0.13, "engine_part", 0.03, 26)
    cylinder("starter", (-0.40, 0.66, 1.50), (0.04, 0.66, 1.50), 0.12, "steel", 0.02, 22)
    block("gear_case", x1 + 0.06, 0, 0.16, 1.06, 1.32, 2.26, "engine_part", 0.04)
    cylinder("fan_shaft", (x1 + 0.10, 0, 2.10), (2.56, 0, 2.10), 0.09, "steel", 0.01, 18)
    cylinder("flywheel_housing", (x0 - 0.24, 0, SHAFT), (x0 + 0.02, 0, SHAFT), 0.68, "engine_part", 0.03, 44)


def engine_details():
    x0, x1 = -0.46, 2.16
    long = x1 - x0
    pitch = long / 8
    for side in (-1, 1):
        for a, b, neck in ((x0 + 0.02, x0 + long / 2 - 0.05, 0.10), (x0 + long / 2 + 0.05, x1 - 0.02, 1.44)):
            studs([(neck + p * 0.195, side * (0.77 + q * 0.125), 2.51) for p in (-1, 0, 1) for q in (-1, 1)], size=0.024)
            for f in (0.12, 0.88):                  # ribs over the cooler's upper slope
                x = a + (b - a) * f
                solid("cooler_rib", *([(x + e, side * y, z) for y, z in ((0.80, 2.32), (0.97, 2.13), (0.99, 2.15), (0.82, 2.355))] for e in (-0.02, 0.02)), "engine_part", 0.006)
            weld("weld", [(neck + p * 0.36, side * (0.77 + q * 0.17), 2.345) for p, q in ((-1, 1), (1, 1))], radius=0.016)
        cylinder("cooler_link", (0.78, side * 0.80, 2.10), (0.92, side * 0.80, 2.10), 0.10, "rubber", 0.02, 22)
        for i in range(4):                          # the crankcase doors
            x = x0 + pitch * (i * 2 + 1)
            studs([(x + p * 0.21, side * 0.555, z) for p in (-1, 1) for z in (1.49, 1.63)], (0, side, 0), 0.022)
        # a wiring loom under the coolers, with a drop to every second cylinder
        bent_bar("loom", [Vector((x, side * 0.74, 1.72)) for x in (x0 + 0.02, 0.4, 1.3, x1)], 0.030, "rubber")
        for i in range(4):
            x = x0 + pitch * (i * 2 + 1.2)
            bent_bar("loom_drop", [Vector(q) for q in ((x, side * 0.74, 1.72), (x + 0.05, side * 0.75, 1.62), (x + 0.05, side * 0.66, 1.52))], 0.018, "red" if i == 1 else "rubber")
    for x in (0.45, 0.69, 0.93, 1.17):
        cylinder("oil_filter_head", (x, -0.72, 1.60), (x, -0.72, 1.67), 0.105, "iron", 0.01, 22)
    block("oil_filter_rail", 0.81, -0.70, 0.98, 0.20, 1.66, 1.72, "engine_part", 0.015)
    cylinder("fuel_filter_head", (1.98, 0.80, 1.64), (1.98, 0.80, 1.72), 0.12, "iron", 0.012, 24)
    bent_bar("fuel_hose", [Vector(q) for q in ((1.92, 0.80, 1.70), (1.74, 0.88, 1.80), (1.52, 0.86, 1.66), (1.42, 0.70, 1.62))], 0.028, "rubber")
    for x in (0.34, 0.80, 1.26):
        cylinder("oil_cooler_band", (x - 0.02, 0.68, 1.44), (x + 0.02, 0.68, 1.44), 0.145, "steel", 0.005, 26)
    # a water box between the two coolers, with two fat hoses
    block("water_box", 0.85, 0.90, 0.26, 0.13, 1.60, 1.98, "engine", 0.02)
    studs([(0.85 + p * 0.09, 0.97, z) for p in (-1, 1) for z in (1.65, 1.93)], (0, 1, 0), 0.022)
    for z, far in ((1.88, 0.18), (1.71, 0.34)):
        bent_bar("water_hose", [Vector(q) for q in ((0.76, 0.92, z), (0.62, 0.97, z - 0.02), (far + 0.12, 0.95, 1.46), (far - 0.08, 0.86, 1.30))], 0.050, "rubber")
        cylinder("hose_clamp", (0.70, 0.94, z - 0.005), (0.665, 0.955, z - 0.01), 0.060, "steel", 0.004, 18)
    studs([(x1 + 0.145, y, z) for y in (-0.46, 0.46) for z in (1.42, 1.80, 2.16)], (1, 0, 0), 0.028)
    studs(ring_of((x0 - 0.10, 0, SHAFT), 0, 0.685, 24), (0, 0, 1), 0.020)


def air_and_exhaust():
    """Four filters on a stand, wrapped pipes down the valley to four turbochargers, a bend from each
    into its air cooler, and a wide exhaust elbow on each side."""
    z = 2.86
    block("filter_stand", -0.92, 0, 0.84, 1.84, 2.54, 2.61, "gunmetal", 0.012)
    for side in (-1, 1):
        for x in (-1.24, -0.60):
            block("filter_leg", x, side * 0.84, 0.10, 0.10, FRAME, 2.56, "gunmetal", 0.01)
    for y in (-0.69, -0.23, 0.23, 0.69):
        cylinder("air_filter", (-1.46, y, z), (-0.62, y, z), 0.215, "rubber", 0.015, 36)
        cylinder("filter_lid", (-1.51, y, z), (-1.44, y, z), 0.205, "steel", 0.015, 36)
        cylinder("filter_knob", (-1.54, y, z), (-1.50, y, z), 0.045, "steel", 0.008, 14)
        cylinder("filter_band", (-0.66, y, z), (-0.61, y, z), 0.228, "steel", 0.008, 36)
    for side in (-1, 1):
        pipe([(-0.62, side * 0.69, z), (-0.44, side * 0.64, z), (-0.26, side * 0.44, z - 0.04), (-0.10, side * 0.36, z - 0.06)], 0.130)
        pipe([(-0.62, side * 0.23, z), (-0.30, side * 0.16, z + 0.02), (0.30, side * 0.145, z + 0.02), (0.90, side * 0.145, z), (1.22, side * 0.22, z - 0.08)], 0.135)
        for x, neck in ((0.0, 0.10), (1.34, 1.44)):
            y = side * 0.32
            cylinder("turbo_cold", (x - 0.12, y, 2.76), (x + 0.04, y, 2.76), 0.185, "air_pipe", 0.045, 32)
            cylinder("turbo_hot", (x + 0.12, y, 2.76), (x + 0.27, y, 2.76), 0.165, "burnt", 0.04, 32)
            cylinder("turbo_middle", (x + 0.02, y, 2.76), (x + 0.14, y, 2.76), 0.09, "steel", 0, 18)
            block("turbo_foot", x + 0.08, side * 0.20, 0.24, 0.20, 2.10, 2.64, "engine_part", 0.02)
            bent_bar("cooler_bend", [Vector(q) for q in ((x - 0.04, side * 0.40, 2.86), (x + 0.02, side * 0.58, 2.86), (neck, side * 0.74, 2.74), (neck, side * 0.77, 2.48))], 0.110, "engine")
            cylinder("bend_sleeve", (x + 0.01, side * 0.50, 2.875), (x + 0.04, side * 0.60, 2.855), 0.125, "red", 0.01, 24)
        # exhaust: a wide elbow between the two turbochargers
        bent_bar("exhaust_elbow", [Vector(q) for q in ((0.26, side * 0.34, 2.76), (0.44, side * 0.38, 2.77), (0.62, side * 0.42, 2.88), (0.66, side * 0.43, 3.08))], 0.150, "burnt")
        hoop("exhaust_rim", 0.66, side * 0.43, 0.245, 0.125, 3.06, 3.12, "burnt")
        cylinder("exhaust_hole", (0.66, side * 0.43, 3.04), (0.66, side * 0.43, 3.10), 0.135, "rubber", 0, 24)
        cylinder("exhaust_cross", (0.72, side * 0.36, 2.72), (1.60, side * 0.30, 2.72), 0.085, "burnt", 0.02, 20)
        cylinder("exhaust_manifold", (-0.30, side * 0.11, 2.26), (2.00, side * 0.11, 2.26), 0.10, "burnt", 0.03, 24)
        # water to and from the radiator
        pipe([(2.02, side * 0.24, 2.36), (2.16, side * 0.32, 2.56), (2.34, side * 0.40, 2.78), (2.56, side * 0.44, 2.94), (2.80, side * 0.44, 2.98)], 0.090, (3,))
        pipe([(2.80, side * 0.66, 1.34), (2.46, side * 0.72, 1.34), (2.24, side * 0.68, 1.44), (2.08, side * 0.56, 1.52)], 0.095, (1,))


def air_and_exhaust_details():
    z = 2.86
    for y in (-0.69, -0.23, 0.23, 0.69):
        for x in (-1.26, -0.82):                    # straps, and the spring clips that hold the lid
            cylinder("filter_strap", (x - 0.018, y, z), (x + 0.018, y, z), 0.222, "gunmetal", 0.004, 36)
        for p in ring_of((-1.43, y, z), 0, 0.215, 8, math.pi / 8):
            cylinder("filter_clip", p - Vector((0.05, 0, 0)), p + Vector((0.05, 0, 0)), 0.022, "steel", 0, 8)
        cylinder("filter_mouth", (-0.61, y, z), (-0.55, y, z), 0.160, "red", 0.01, 30)
    studs([(-0.92 + p * 0.38, side * 0.885, 2.62) for p in (-1, 1) for side in (-1, 1)], size=0.028)
    for side in (-1, 1):
        for low, high in ((FRAME + 0.10, 2.46), (2.46, FRAME + 0.10)):      # cross braces on the filter stand
            cylinder("stand_brace", (-1.22, side * 0.87, low), (-0.62, side * 0.87, high), 0.022, "gunmetal", 0, 8)
        # bands around the long pipes
        for a, b in (((-0.02, 0.1475), (0.03, 0.1470)), ((0.56, 0.145), (0.61, 0.145))):
            cylinder("pipe_band", (a[0], side * a[1], z + 0.02), (b[0], side * b[1], z + 0.02), 0.150, "steel", 0.006, 30)
        for x in (0.0, 1.34):
            y = side * 0.32
            for p in ring_of((x + 0.045, y, 2.76), 0, 0.172, 10):
                cylinder("turbo_bolt", p - Vector((0.03, 0, 0)), p + Vector((0.035, 0, 0)), 0.020, "steel", 0, 8)
            cylinder("turbo_band", (x + 0.11, y, 2.76), (x + 0.14, y, 2.76), 0.180, "steel", 0.005, 32)
            bent_bar("oil_line", [Vector(q) for q in ((x + 0.08, side * 0.32, 2.85), (x + 0.10, side * 0.36, 2.99), (x + 0.20, side * 0.50, 2.92), (x + 0.24, side * 0.52, 2.60))], 0.020, "steel")
            for f in (0.15, 0.85):                  # two clamps on each red sleeve
                p = Vector((x + 0.01, side * 0.50, 2.875)).lerp(Vector((x + 0.04, side * 0.60, 2.855)), f)
                along = Vector((0.03, side * 0.10, -0.02)).normalized() * 0.010
                cylinder("sleeve_clamp", p - along, p + along, 0.134, "steel", 0.003, 24)
        studs(ring_of((0.66, side * 0.43, 3.125), 2, 0.190, 8, math.pi / 8), size=0.024)
        kit.weld_circle("weld", (0.62, side * 0.42, 2.90), (0.12, side * 0.03, 1), 0.150, 0.018)


def alternator():
    """The generator itself: a big ribbed body, a box for the power cables on top, an open end with a hub."""
    a, b = -2.92, -0.66
    def section(w, low, high):
        return [(-w * 0.55, low), (w * 0.55, low), (w * 0.92, low + 0.28), (w, SHAFT), (w * 0.92, high - 0.14), (w * 0.72, high), (-w * 0.72, high), (-w * 0.92, high - 0.14), (-w, SHAFT), (-w * 0.92, low + 0.28)]
    wagons.hull("body", section(0.76, 1.10, 2.44), a, b, "slate", 0.05)
    for x in (a + 0.02, a + 0.62, a + 1.20, a + 1.78, b - 0.04):
        wagons.hull("body_rib", section(0.80, 1.07, 2.47), x - 0.035, x + 0.035, "slate_part", 0.012)
    wagons.hull("terminal_box", [(-0.58, 2.36), (0.58, 2.36), (0.84, 2.60), (0.84, 2.92), (-0.84, 2.92), (-0.84, 2.60)], a + 0.24, -1.60, "slate", 0.03)
    block("terminal_lid", (a - 1.36) / 2, 0, abs(a + 0.24 + 1.60) + 0.05, 1.76, 2.91, 2.96, "slate_part", 0.015)
    block("end_box", a + 0.06, 0, 0.34, 1.80, 2.56, 2.98, "slate", 0.03)       # a long box across the end
    block("end_box_lid", a - 0.12, 0, 0.03, 1.68, 2.61, 2.93, "slate_part", 0.01)
    # the open end: a deep bell with curved openings between heavy spokes
    wagons.hull("end_plate", [(-0.72, 1.20), (0.72, 1.20), (0.80, 1.40), (0.80, 2.20), (0.66, 2.46), (-0.66, 2.46), (-0.80, 2.20), (-0.80, 1.40)], a - 0.10, a + 0.02, "slate_part", 0.03)
    studs([(a - 0.12, s * y, h) for s in (-1, 1) for y, h in ((0.70, 1.44), (0.72, 2.12))], (-1, 0, 0), 0.045)
    cylinder("end_rim", (a - 0.22, 0, SHAFT), (a - 0.08, 0, SHAFT), 0.68, "slate", 0.03, 52)
    ring = [(math.cos(math.radians(k * 7.5)), math.sin(math.radians(k * 7.5))) for k in range(48)]
    solid("end_cone", [(a - 0.20, 0.66 * c, SHAFT + 0.66 * s) for c, s in ring],
          [(a - 0.52, 0.32 * c, SHAFT + 0.32 * s) for c, s in ring], "slate", 0.01)
    for i in range(5):
        m = math.radians(90 + 72 * i)
        def rim(f, turn_by, out):                   # f runs from the rim to the hub; the openings lean like fan blades
            radius = 0.60 - 0.30 * f
            angle = m + turn_by + 0.35 * f
            return (a - 0.27 - 0.28 * f - out, radius * math.cos(angle), SHAFT + radius * math.sin(angle))
        shape = [(0, -0.36), (0, 0), (0, 0.36), (0.55, 0.34), (0.95, 0.26), (0.95, -0.22), (0.55, -0.32)]
        solid("end_opening", [rim(f, o, 0.055) for f, o in shape], [rim(f, o, -0.10) for f, o in shape], "rubber", 0)
    cylinder("end_hub", (a - 0.64, 0, SHAFT), (a - 0.44, 0, SHAFT), 0.23, "slate", 0.07, 32)
    for x in (a + 0.30, b - 0.30):
        for side in (-1, 1):
            block("foot", x, side * 0.56, 0.34, 0.30, FRAME, 1.44, "slate_part", 0.02)


def alternator_details():
    a, b = -2.92, -0.66
    low, high = a + 0.24 - 0.025, -1.60 + 0.025      # the lid of the terminal box
    top = [(low + 0.06 + i * (high - low - 0.12) / 4, y) for i in range(5) for y in (-0.82, 0.82)]
    studs([(x, y, 2.97) for x, y in top + [(x, y) for x in (low + 0.06, high - 0.06) for y in (-0.41, 0, 0.41)]], size=0.028)
    block("lid_rib", (low + high) / 2, 0, high - low - 0.24, 0.05, 2.95, 2.985, "slate", 0.008)
    for y in (-0.42, 0.42):                         # grips on the lid
        bent_bar("grip", [Vector(((low + high) / 2 + s, y, z)) for s, z in ((-0.12, 2.95), (-0.10, 3.02), (0.10, 3.02), (0.12, 2.95))], 0.020, "steel")
    studs([(a - 0.14, y, z) for y in (-0.76, -0.38, 0, 0.38, 0.76) for z in (2.66, 2.88)], (-1, 0, 0), 0.026)
    studs([(a + 0.06 + s * 0.11, y, 2.985) for s in (-1, 1) for y in (-0.80, -0.27, 0.27, 0.80)], size=0.026)
    for side in (-1, 1):
        for x in (a + 0.32, a + 0.91):
            grille(x, 0.40, side, 0.755, 1.56, 1.98)
        for x in (a + 0.62, a + 1.20):              # bolts along the body's ribs
            studs([(x, side * 0.785, z) for z in (1.52, 2.02)], (0, side, 0), 0.024)
        hoop("lift_eye", b - 0.22, side * 0.40, 0.095, 0.050, 2.43, 2.50, "steel")
        studs([(x + p * 0.11, side * 0.70, 1.20) for x in (a + 0.30, b - 0.30) for p in (-1, 1)], (0, side, 0), 0.028)
    # the open end
    studs(ring_of((a - 0.225, 0, SHAFT), 0, 0.645, 15, math.radians(90)), (-1, 0, 0), 0.026)
    studs(ring_of((a - 0.64, 0, SHAFT), 0, 0.125, 6), (-1, 0, 0), 0.024)
    cylinder("hub_cap", (a - 0.665, 0, SHAFT), (a - 0.63, 0, SHAFT), 0.065, "steel", 0.008, 20)
    # the thick power cables, from the terminal box down to the frame
    for i, x in enumerate((-2.44, -2.28, -2.12, -1.96)):
        bent_bar("power_cable", [Vector(q) for q in ((x, -0.76, 2.62), (x, -0.91, 2.50), (x + 0.02, -0.93, 1.90), (x + 0.04, -0.90, 1.40), (x + 0.04, -0.78, 1.14))], 0.050, "rubber")
        cylinder("cable_gland", (x, -0.80, 2.60), (x, -0.88, 2.535), 0.068, "steel", 0.006, 18)
    for z in (2.16, 1.52):
        block("cable_clamp", -2.18, -0.94, 0.68, 0.13, z - 0.03, z + 0.03, "iron", 0.012)


def controls():
    """A box on a stand at the side, with a screen and buttons."""
    x, y = -1.60, 0.90
    for a, b in ((-0.34, -0.16), (0.34, 0.16)):     # splayed legs
        solid("control_leg", [(x + a - 0.05, y - 0.10, FRAME - 0.04), (x + a + 0.05, y - 0.10, FRAME - 0.04), (x + a + 0.05, y + 0.04, FRAME - 0.04), (x + a - 0.05, y + 0.04, FRAME - 0.04)],
              [(x + b - 0.07, y - 0.10, 1.66), (x + b + 0.07, y - 0.10, 1.66), (x + b + 0.07, y + 0.04, 1.66), (x + b - 0.07, y + 0.04, 1.66)], "slate_part", 0.012)
    block("control_box", x, y, 0.86, 0.26, 1.62, 2.36, "slate", 0.03)
    block("control_door", x, y + 0.14, 0.76, 0.03, 1.68, 2.30, "slate_part", 0.012)
    block("screen", x + 0.10, y + 0.16, 0.34, 0.02, 1.98, 2.20, "rubber", 0.006)
    for i in range(3):
        cylinder("button", (x - 0.24 + i * 0.16, y + 0.15, 1.82), (x - 0.24 + i * 0.16, y + 0.185, 1.82), 0.038, "air_pipe", 0, 12)
    block("battery_box", 1.90, -0.84, 0.70, 0.22, FRAME - 0.02, 1.48, "slate_part", 0.025)


def controls_details():
    x, y = -1.60, 0.90
    studs([(x + p * 0.34, y + 0.16, z) for p in (-1, 1) for z in (1.73, 2.25)], (0, 1, 0), 0.020)
    block("rain_hood", x, y + 0.05, 0.92, 0.40, 2.355, 2.39, "slate_part", 0.010)
    block("screen_frame", x + 0.10, y + 0.150, 0.40, 0.025, 1.95, 2.23, "steel", 0.006)
    cylinder("stop_button", (x + 0.28, y + 0.15, 1.82), (x + 0.28, y + 0.20, 1.82), 0.055, "red", 0.008, 16)
    for i in range(2):
        cylinder("lamp", (x - 0.24, y + 0.15, 2.02 + i * 0.12), (x - 0.24, y + 0.185, 2.02 + i * 0.12), 0.034, "light", 0.004, 12)
    bent_bar("conduit", [Vector(q) for q in ((x - 0.20, y - 0.02, 2.36), (x - 0.20, y + 0.02, 2.52), (x - 0.22, y - 0.03, 2.68), (x - 0.24, y - 0.14, 2.72))], 0.034, "rubber")
    bent_bar("conduit", [Vector(q) for q in ((x + 0.40, y, 1.84), (x + 0.62, y + 0.04, 1.78), (x + 0.98, y + 0.03, 1.66), (x + 1.16, y - 0.16, 1.70))], 0.036, "rubber")
    block("battery_lid", 1.90, -0.84, 0.74, 0.26, 1.47, 1.51, "gunmetal", 0.012)
    for p in (-0.22, 0.22):
        block("latch", 1.90 + p, -0.965, 0.07, 0.03, 1.38, 1.50, "steel", 0.006)
    for p, colour in ((-0.10, "red"), (0.04, "rubber")):
        bent_bar("battery_cable", [Vector(q) for q in ((1.66 + p, -0.80, 1.50), (1.60 + p, -0.82, 1.62), (1.44 + p, -0.72, 1.60), (1.36 + p, -0.62, 1.50))], 0.026, colour)


def diesel():
    skid(), radiator(), engine(), air_and_exhaust(), alternator(), controls()
    skid_details(), radiator_details(), engine_details(), air_and_exhaust_details(), alternator_details(), controls_details()


# --- putting it together --------------------------------------------------------------------

def new_parts(*makers):
    before = set(bpy.data.objects)
    for make in makers:
        make()
    return [o for o in bpy.data.objects if o not in before]


def render_frames(scene, background, pose, show, everything, ends):
    """Pictures for the game: the beam, the half wagon, or the shadow of the whole wagon."""
    layer = option("--layer", "beam")
    first, last, step = map(int, option("--frames", "").split(":"))
    half = [o for o in everything if o.parent == ends[1][1][1]]         # the back one: its coupling points backwards, as the game wants
    both = half + [o for o in everything if o.parent == ends[0][1][1]]
    show(everything, layer == "shadow")
    if layer != "shadow":
        show(half if layer == "half" else [o for o in everything if o not in both], True)
    else:                                                               # the wagon unseen, but in the way of the sun
        plane = kit.ground_plane()
        plane.is_shadow_catcher = True
        bpy.data.objects["Fill"].hide_render = True
        background.inputs["Strength"].default_value = 0
        scene.cycles.samples, scene.cycles.max_bounces = 16, 0
        bpy.context.view_layer.material_override = bpy.data.materials.new("plain")
        for obj in everything:
            obj.visible_camera = False
        # a bigger picture with its middle further right, because shadows fall that way
        scene.render.resolution_x = scene.render.resolution_y = SHADOW_CANVAS * kit.PX
        scene.camera.data.ortho_scale = SHADOW_CANVAS
        scene.camera.location.x += SHADOW_RIGHT
    camera = scene.camera
    stand, up = camera.location.copy(), Vector((0, math.sqrt(0.5), math.sqrt(0.5)))
    FRAMES.mkdir(parents=True, exist_ok=True)
    for frame in range(first, last, step):
        path = FRAMES / f"{layer}-{frame:03}.png"
        if path.exists():                                               # so that a stopped run can go on
            continue
        ground = frame * math.tau / FULL
        heading = math.degrees(math.atan2(math.sin(ground), math.cos(ground) * math.sqrt(0.5)))
        pose(heading)
        if layer == "half":                                             # the picture's middle is the pin
            bpy.context.view_layer.update()
            pin = ends[1][1][0].location
            camera.location = stand + Vector((pin.x, pin.y, 0))
        else:                                                           # the wagon higher in the picture: the camera lower
            camera.location = stand - up * RAISE * abs(math.sin(math.radians(heading)))
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
    print("RESULT rendered", layer, first, last, step)


def main():
    scene, background = kit.setup()
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.samples = 32
    scene.render.use_persistent_data = True
    if "--gpu" in sys.argv:
        wagons.use_graphics_card(scene)
    RAW.mkdir(parents=True, exist_ok=True)

    middle = wagons.frames_for(new_parts(beam, diesel), "beam")
    ends = []
    for out in (1, -1):
        parts, bar = new_parts(half_wagon), new_parts(coupling)
        ends.append((out, wagons.frames_for(parts + bar, "half"), bar))
    rails = []
    for i in range(-1, 2):
        piece = new_parts(wagons.track)
        for obj in piece:
            obj.location += Vector((i * wagons.SPACING, 0, -0.14))
        rails += piece
    track = wagons.frames_for(rails, "rails")

    def show(parts, on):
        for obj in parts:
            obj.hide_render = not on

    everything = [o for o in bpy.data.objects if o.type == "MESH" and o not in rails]

    def pose(heading, bend=0):
        north = abs(math.cos(math.radians(heading)))
        wagons.aim_wagon(middle, heading)
        middle[1].scale.x *= 1 - PULL * north
        bpy.context.view_layer.update()
        for out, frames, bar in ends:
            wagons.aim_wagon(frames, heading + (0 if out > 0 else 180) + out * bend)
            frames[0].location = middle[1].matrix_world @ Vector((out * PIN, 0, 0))
            for obj in bar:
                obj.location.x, obj.scale.x = 1.2, 0.62 + 1.12 * PIN * PULL * north

    if "--frames" in sys.argv:
        show(rails, False)
        render_frames(scene, background, pose, show, everything, ends)
        return
    for word in option("--angles", "90,48,0,232,120b24").split(","):
        heading, _, bend = word.partition("b")
        heading, bend = float(heading), float(bend or 0)
        pose(heading, bend)
        show(everything, True), show(rails, False)
        scene.render.filepath = str(RAW / f"{word}.png")
        bpy.ops.render.render(write_still=True)
        if not bend:
            wagons.aim(track, heading, math.sqrt(2))
            show(everything, False), show(rails, True)
            scene.render.filepath = str(RAW / f"{word}-track.png")
            bpy.ops.render.render(write_still=True)
    print("RESULT rendered into", RAW)


if __name__ == "__main__":
    main()
