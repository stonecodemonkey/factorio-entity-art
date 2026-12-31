"""Two train wagons: a mobile roboport, and the gas turbine generator that powers it.

    BLENDER --background --factory-startup --disable-autoexec --offline-mode
            --python-exit-code 1 --python scripts/wagons.py -- --wagon roboport --angles 0,45,90

--wagon is roboport or generator. Angles are headings on the screen, in degrees
clockwise from north. For each one it renders the wagon, its shadow and a piece of
track into out/wagons/raw/. Then run scripts/wagon_sheets.py.

For the game, render every frame instead, into out/wagons/frames/:

    ... scripts/wagons.py -- --wagon generator --frames 0:256 --layer body --gpu
    ... scripts/wagons.py -- --wagon generator --frames 0:256 --layer shadow

--wagon can also be wheels: one set of wheels alone, because the game places those
itself and turns them along the curve. --gpu uses the graphics card if Blender finds one;
run only one of those at a time, in runs of about 32 frames: it crashed otherwise here.
Then run scripts/wagon_sprites.py.

Unlike a building, a wagon is one finished model that really turns. The model points
along x, so x is its length, y its width and z its height, all in tiles.
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit
from kit import add, bent_bar, cylinder, option, tube, weld

kit.WORN = True
kit.CANVAS = 10
RAW = kit.OUT / "wagons" / "raw"
FRAMES = kit.OUT / "wagons" / "frames"
# How many pictures the game gets, and how much of a full turn they cover. The roboport
# wagon looks the same from both ends, so half a turn is enough for it.
COUNTS = {"roboport": (128, 180), "generator": (256, 360), "wheels": (256, 360)}

SPACING = 7                 # tiles between the middles of coupled wagons, as in the game
JOINT = 2.0                 # the wheel sets sit this far from the middle, as in the game
DECK = 0.74                 # top of the floor
HALF = 0.92                 # half the width of the floor
END = 3.18                  # half the length of the floor
UP = Vector((0, 0, 1))


# --- shapes, in the wagon's own directions --------------------------------------

def block(name, x, y, w, d, z0, z1, mat, bevel=0.02):
    """A box around (x, y): w along the wagon, d across it."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.LocRotScale(
        Vector((x, y, (z0 + z1) / 2)), None, Vector((w, d, z1 - z0))))
    return add(name, bm, mat, bevel)


def solid(name, low, high, mat, bevel=0.02):
    """A solid between two outlines with the same number of corners."""
    bm = bmesh.new()
    a, b = ([bm.verts.new(p) for p in side] for side in (low, high))
    bm.faces.new(a)
    bm.faces.new(b)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return add(name, bm, mat, bevel)


def hull(name, profile, x0, x1, mat, bevel=0.03):
    """A shape seen from the wagon's end, as (y, z) corners, drawn out along it."""
    return solid(name, [(x0, y, z) for y, z in profile], [(x1, y, z) for y, z in profile], mat, bevel)


def studs(points, normal=UP, size=0.034):
    bm = bmesh.new()
    for p in points:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=size, radius2=size * 0.8, depth=0.05,
                              matrix=Matrix.LocRotScale(Vector(p), Vector(normal).to_track_quat("Z", "Y"), None))
    return add("bolts", bm, "steel", 0)


def hoop(name, x, y, outer, inner, z0, z1, mat):
    return tube(name, (x, y, z0), (x, y, z1), outer, inner, mat)


def side_plate(x, w, z0, z1, side, face, mat="panel"):
    """A raised, bolted plate on a long side. face is how far out that side is."""
    block("panel", x, side * (face + 0.012), w, 0.05, z0, z1, mat, 0.012)
    studs([(x + a * (w / 2 - 0.06), side * (face + 0.045), z) for a in (-1, 1) for z in (z0 + 0.06, z1 - 0.06)], (0, side, 0))


def louvre(x, w, z0, z1, side, face, frame="steel"):
    """A dark opening with slats in front and a frame around it."""
    y = side * face
    block("void", x, y, w, 0.03, z0, z1, "void", 0)
    count = round((z1 - z0) / 0.085)
    for i in range(count):
        z = z0 + (i + 0.5) * (z1 - z0) / count
        block("slat", x, y + side * 0.03, w, 0.05, z - 0.02, z + 0.02, "steel", 0.006)
    for at, wide, low, high in ((x, w + 0.12, z1, z1 + 0.06), (x, w + 0.12, z0 - 0.06, z0),
                                (x - w / 2 - 0.03, 0.06, z0, z1), (x + w / 2 + 0.03, 0.06, z0, z1)):
        block("frame", at, y + side * 0.03, wide, 0.075, low, high, frame, 0.01)


def cable(points, radius=0.055, mat="soot"):
    bent_bar("cable", [Vector(p) for p in points], radius, mat)


# --- what both wagons share ---------------------------------------------------------

def bogie(middle=0.0, out=-1):
    """Four wheels in a swivelling frame, with the coupling. out is the end of the wagon it is at: 1 front, -1 back.

    The coupling sits here and not on the wagon, as in the game's own art: the game turns
    this part along the track, so the coupling always points at the next wagon.
    Sizes measured on the game's wheels: radius 0.46, axles 0.94 apart.
    """
    def at(x):
        return middle - out * x                         # x counts from the coupling's end inwards

    r = 0.46
    for side in (-1, 1):
        y = side * 0.62
        for x in (-0.47, 0.47):
            def disc(a, b, radius, mat, bevel=0.006, sides=40):
                cylinder("wheel", (at(x), y + side * a, r), (at(x), y + side * b, r), radius, mat, bevel, sides)
            disc(-0.08, -0.05, 0.49, "steel")           # flange, tyre, dark dished face, hub
            disc(-0.06, 0.05, r, "steel", 0.010)
            disc(0.03, 0.056, 0.385, "soot")
            disc(0.04, 0.066, 0.30, "gunmetal")
            disc(0.05, 0.12, 0.10, "iron", 0.008, 20)
            block("axle_box", at(x), y + side * 0.15, 0.20, 0.13, 0.36, 0.60, "gunmetal", 0.015)
            cylinder("axle_cap", (at(x), y + side * 0.21, r), (at(x), y + side * 0.245, r), 0.065, "steel", 0.008, 18)
        yf = y + side * 0.15                            # side frame: a top bar and a dropped middle that holds the spring
        block("side_frame", at(0), yf, 1.30, 0.10, 0.58, 0.68, "gunmetal", 0.014)
        block("side_frame", at(0), yf, 0.44, 0.12, 0.22, 0.30, "gunmetal", 0.014)
        for x in (-1, 1):
            cylinder("side_link", (at(x * 0.36), yf, 0.60), (at(x * 0.20), yf, 0.26), 0.040, "gunmetal", 0.006, 10)
        cylinder("spring_core", (at(0), yf, 0.29), (at(0), yf, 0.59), 0.060, "soot", 0, 16)
        for i in range(5):
            z = 0.315 + i * 0.056
            cylinder("spring", (at(0), yf, z), (at(0), yf, z + 0.028), 0.105, "steel", 0.008, 20)
        studs([(at(x), yf + side * 0.055, 0.63) for x in (-0.58, -0.25, 0.25, 0.58)], (0, side, 0), 0.022)
    for x in (-0.47, 0.47):
        cylinder("axle", (at(x), -0.60, r), (at(x), 0.60, r), 0.055, "iron", 0, 14)
    block("bolster", at(0), 0, 0.36, 1.16, 0.42, 0.56, "gunmetal", 0.015)
    cylinder("pivot", (at(0), 0, 0.55), (at(0), 0, 0.68), 0.17, "iron", 0.012, 28)
    cylinder("pivot", (at(0), 0, 0.66), (at(0), 0, 0.72), 0.08, "steel", 0.010, 18)
    for y in (-0.20, 0.20):                             # the frame that pulls, out to the coupling
        block("draw_frame", at(-0.56), y, 0.86, 0.10, 0.38, 0.52, "gunmetal", 0.012)
    block("draw_frame", at(-0.98), 0, 0.12, 0.56, 0.36, 0.54, "iron", 0.014)
    studs([(at(-1.045), y, 0.45) for y in (-0.21, 0.21)], (out, 0, 0), 0.026)
    block("coupling", at(-1.20), 0, 0.36, 0.11, 0.40, 0.51, "steel", 0.012)
    block("coupling", at(-1.42), 0, 0.12, 0.28, 0.36, 0.55, "steel", 0.020)     # two hooked hands that grip each other
    block("coupling", at(-1.56), -out * 0.10, 0.24, 0.09, 0.36, 0.55, "steel", 0.020)
    block("coupling", at(-1.64), -out * 0.05, 0.08, 0.16, 0.37, 0.54, "steel", 0.018)


def wheels():
    """Both bogies, where they stand on a straight track."""
    for out in (-1, 1):
        bogie(out * JOINT, out)


def floor():
    """Main beams, a floor with plates, ends with buffers, and boxes underneath."""
    block("beam", 0, 0, END * 2, 1.05, 0.44, 0.62, "soot")
    block("floor", 0, 0, END * 2, HALF * 2, 0.62, DECK, "plate", 0.02)
    for side in (-1, 1):
        block("sill", 0, side * (HALF - 0.03), END * 2 + 0.04, 0.10, 0.57, DECK + 0.03, "steel", 0.015)
        studs([(x * 0.42, side * (HALF + 0.03), 0.67) for x in range(-7, 8)], (0, side, 0), 0.030)
        block("under_box", -0.42 * side, side * 0.62, 0.72, 0.44, 0.16, 0.52, "dark", 0.03)
        louvre(-0.42 * side, 0.44, 0.25, 0.43, side, 0.84)
        cylinder("air_tank", (0.18 * side, side * 0.64, 0.34), (0.92 * side, side * 0.64, 0.34), 0.17, "oxide_part", 0.05, 24)
        for x in (0.36, 0.74):
            cylinder("strap", (x * side - 0.025, side * 0.64, 0.34), (x * side + 0.025, side * 0.64, 0.34), 0.19, "steel", 0.005, 24)
    for end in (-1, 1):
        block("end_beam", end * (END + 0.04), 0, 0.16, HALF * 2 + 0.04, 0.44, DECK + 0.05, "gunmetal", 0.025)
        studs([(end * (END + 0.14), y, 0.60) for y in (-0.86, -0.62, 0.62, 0.86)], (end, 0, 0))
        for y in (-0.72, 0.72):                      # buffers
            cylinder("buffer", (end * (END + 0.08), y * 0.55, 0.56), (end * (END + 0.22), y * 0.55, 0.56), 0.07, "steel", 0.01, 16)


def power_sockets():
    """A heavy socket at each end, on the wagon's right as you look out of that end, with its cable."""
    for end in (-1, 1):
        y = end * 0.72
        block("socket", end * (END - 0.10), y, 0.26, 0.34, DECK, DECK + 0.30, "gunmetal", 0.02)
        cylinder("socket", (end * (END + 0.02), y, DECK + 0.16), (end * (END + 0.10), y, DECK + 0.16), 0.11, "steel", 0.01, 20)
        block("plug", end * (END + 0.13), y * 0.80, 0.07, 0.26, 0.50, 0.63, "iron", 0.012)
        for i in (-1, 1):                            # two cables looping back into the end beam
            cable([(end * (END + 0.08), y + i * 0.05, DECK + 0.16), (end * (END + 0.21), y * 0.97 + i * 0.05, DECK + 0.07),
                   (end * (END + 0.24), y * 0.88 + i * 0.05, DECK - 0.06), (end * (END + 0.15), y * 0.80 + i * 0.05, 0.57)],
                  0.040, "copper" if i > 0 else "soot")


# --- the roboport wagon -----------------------------------------------------------------

ROOF = 1.60                 # top of the hangar
RING = 0.86                 # outside of the launch ring


def turned(name, x, y, outline, mat, bevel=0.008, sides=64, hollow=0):
    """A round upright shape from an outline of (height, radius) points. hollow is the radius of a hole through it."""
    if hollow:
        outline = [*outline, (outline[-1][0], hollow), (outline[0][0], hollow)]
    bm = bmesh.new()
    rings = [[bm.verts.new((x + r * math.cos(a * math.tau / sides), y + r * math.sin(a * math.tau / sides), z))
              for a in range(sides)] for z, r in outline]
    for a, b in zip(rings, rings[1:] + rings[:1] if hollow else rings[1:]):
        for i in range(sides):
            bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
    if not hollow:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])
    return add(name, bm, mat, bevel)


def polar(degrees, r, z, x=0.0, y=0.0):
    return Vector((x + r * math.cos(math.radians(degrees)), y + r * math.sin(math.radians(degrees)), z))


def hangar():
    """The long armoured housing where the robots are kept and repaired."""
    hull("hangar", shell(0.82, DECK + 0.05, ROOF, 0.20), -1.98, 1.98, "gunmetal", 0.018)
    for x in (-1.95, -1.36, -0.92, 0.92, 1.36, 1.95):
        hull("rib", shell(0.86, DECK + 0.10, ROOF + 0.035, 0.21), x - 0.032, x + 0.032, "iron", 0.006)
    for side in (-1, 1):
        # Roller doors, one tall pair in the middle and one at each end
        for x, w in ((-0.44, 0.66), (0.44, 0.66), (-1.655, 0.46), (1.655, 0.46)):
            y = side * 0.825
            block("door", x, y, w, 0.03, DECK + 0.16, 1.32, "old_teal", 0.004)
            for i in range(6):
                block("door_slat", x, y + side * 0.018, w, 0.03, DECK + 0.19 + i * 0.07, DECK + 0.225 + i * 0.07, "old_teal", 0.005)
            for z0, z1 in ((1.31, 1.38), (DECK + 0.11, DECK + 0.165)):
                block("door_frame", x, y + side * 0.015, w + 0.10, 0.075, z0, z1, "iron", 0.008)
            for a in (-1, 1):
                block("door_frame", x + a * (w / 2 + 0.025), y + side * 0.015, 0.05, 0.075, DECK + 0.14, 1.34, "iron", 0.006)
        block("door_post", 0, side * 0.85, 0.12, 0.08, DECK + 0.10, 1.40, "iron", 0.010)
        for x in (-1.14, 1.14):
            louvre(x, 0.24, 1.00, 1.30, side, 0.82, "iron")


def launch_ring():
    """The star of the wagon: a thick cast ring in the roof, with blades that open like a camera's."""
    top = ROOF + 0.34
    turned("ring_foot", 0, 0, [(ROOF - 0.02, RING + 0.03), (ROOF + 0.05, RING + 0.03)], "iron", hollow=0.70)
    turned("launch_ring", 0, 0, [(ROOF + 0.04, RING - 0.03), (ROOF + 0.12, RING - 0.04), (ROOF + 0.22, RING - 0.09), (top - 0.07, RING - 0.10)], "casting", hollow=0.66)
    hoop("ring_flange", 0, 0, RING - 0.04, 0.615, top - 0.09, top - 0.02, "casting")
    hoop("ring_lip", 0, 0, 0.665, 0.60, top - 0.03, top + 0.035, "steel")
    studs([polar(i * 360 / 28, 0.745, top - 0.01) for i in range(28)], size=0.024)
    studs([polar(i * 360 / 36, RING + 0.005, ROOF + 0.06) for i in range(36)], size=0.020)
    # Covers and lifting eyes around the outside, as on the turbine
    for degrees in range(0, 360, 30):
        out = polar(degrees, 1, 0)
        foot = polar(degrees, RING - 0.065, ROOF + 0.175)
        normal = (out + UP * 0.55).normalized()
        cylinder("ring_hatch", foot - normal * 0.03, foot + normal * 0.022, 0.062, "iron", 0.005, 20)
        cylinder("ring_hatch", foot, foot + normal * 0.034, 0.042, "soot", 0.004, 16)
    # Inside: a dark shaft, a lift with a landing mark, and lamps to steer by
    cylinder("void", (0, 0, ROOF + 0.02), (0, 0, ROOF + 0.05), 0.72, "void", 0, 48)
    turned("lift", 0, 0, [(ROOF + 0.05, 0.40), (ROOF + 0.11, 0.40)], "iron", 0.012, 40)
    hoop("lift_mark", 0, 0, 0.30, 0.235, ROOF + 0.10, ROOF + 0.118, "ochre")
    for w, d in ((0.26, 0.055), (0.055, 0.26)):
        block("lift_mark", 0, 0, w, d, ROOF + 0.10, ROOF + 0.118, "ochre", 0)
    for i in range(8):                                   # overlapping blades, half open
        z = top - 0.105 + 0.004 * (i % 2)
        a = i * 45
        corners = [polar(a, 0.66, 0), polar(a + 22, 0.66, 0), polar(a + 45, 0.66, 0), polar(a + 58, 0.50, 0), polar(a + 40, 0.445, 0), polar(a + 14, 0.47, 0)]
        solid("blade", [(p.x, p.y, z + 0.004 * k) for k, p in enumerate(corners)], [(p.x, p.y, z + 0.028 + 0.004 * k) for k, p in enumerate(corners)], "steel", 0.004)
        studs([polar(a + 24, 0.565, z + 0.045)], size=0.022)
    for degrees in (45, 135, 225, 315):
        foot = polar(degrees, 0.70, top - 0.02)
        block("light", foot.x, foot.y, 0.065, 0.065, top - 0.02, top + 0.03, "light", 0.010)
    # Rams on the roof that drive the blades
    for x in (-1, 1):
        for y in (-0.36, 0.36):
            cylinder("ram", (x * 1.30, y, ROOF + 0.10), (x * 1.02, y, ROOF + 0.10), 0.060, "gunmetal", 0.008, 18)
            cylinder("ram_rod", (x * 1.04, y, ROOF + 0.10), (x * 0.78, y, ROOF + 0.10), 0.030, "steel", 0, 12)
            block("ram_foot", x * 1.28, y, 0.09, 0.16, ROOF, ROOF + 0.13, "iron", 0.008)
        cylinder("oil_pipe", (x * 1.25, -0.36, ROOF + 0.15), (x * 1.25, 0.36, ROOF + 0.15), 0.026, "copper", 0, 12)


def charging_masts():
    """Tall ribbed insulators with a rounded ring on top, where the robots charge."""
    for end in (-1, 1):
        x = end * 1.66
        block("mast_base", x, 0, 0.44, 1.18, ROOF - 0.01, ROOF + 0.09, "iron", 0.012)
        block("transformer", x, 0, 0.34, 0.44, ROOF + 0.08, ROOF + 0.34, "gunmetal", 0.012)
        for i in range(7):                               # cooling fins
            block("fin", x, -0.195 + i * 0.065, 0.42, 0.024, ROOF + 0.10, ROOF + 0.31, "iron", 0.004)
        for y in (-0.44, 0.44):
            cylinder("mast", (x, y, ROOF + 0.08), (x, y, ROOF + 0.70), 0.090, "insulator", 0, 24)
            for i in range(5):
                z = ROOF + 0.12 + i * 0.100
                turned("mast_rib", x, y, [(z, 0.150), (z + 0.022, 0.158), (z + 0.062, 0.095)], "insulator", 0, 28)
            cylinder("mast_cap", (x, y, ROOF + 0.64), (x, y, ROOF + 0.73), 0.105, "steel", 0.010, 20)
            bent_bar("mast_ring", [polar(a, 0.150, ROOF + 0.70, x, y) for a in range(0, 361, 30)], 0.026, "steel")
            for a in (0, 90, 180, 270):
                cylinder("mast_spoke", polar(a, 0.03, ROOF + 0.70, x, y), polar(a, 0.15, ROOF + 0.70, x, y), 0.014, "steel", 0, 8)
            cable([(x, y * 0.72, ROOF + 0.12), (x, y * 0.55, ROOF + 0.24), (x, y * 0.40, ROOF + 0.34)], 0.026, "copper")
        cylinder("busbar", (x, -0.44, ROOF + 0.70), (x, 0.44, ROOF + 0.70), 0.024, "copper", 0, 12)


def magazines():
    """At each end, a low strongroom for robots and building materials, with heavy lids."""
    top = 1.34
    for end in (-1, 1):
        x0, x1 = sorted((end * 1.98, end * 3.02))
        middle = (x0 + x1) / 2
        hull("magazine", shell(0.80, DECK + 0.05, top, 0.14), x0, x1, "gunmetal", 0.018)
        for x in (end * 2.05, middle, end * 2.99):
            hull("rib", shell(0.835, DECK + 0.10, top + 0.03, 0.15), x - 0.026, x + 0.026, "iron", 0.006)
        for a in (-1, 1):
            x = middle + a * 0.245
            block("lid", x, 0, 0.35, 1.06, top - 0.01, top + 0.055, "old_teal" if a == end else "iron", 0.012)
            studs([(x + b * 0.135, y * 0.235, top + 0.06) for b in (-1, 1) for y in (-2, -1, 0, 1, 2)], size=0.020)
            for y in (-0.30, 0.30):                      # hinges and a bar to lift it by
                cylinder("hinge", (x - 0.07, end * 0.545, top + 0.04), (x + 0.07, end * 0.545, top + 0.04), 0.035, "steel", 0, 12)
            cylinder("lid_bar", (x - 0.09, -end * 0.36, top + 0.10), (x + 0.09, -end * 0.36, top + 0.10), 0.020, "steel", 0, 10)
            for b in (-0.08, 0.08):
                cylinder("lid_bar", (x + b, -end * 0.36, top + 0.04), (x + b, -end * 0.36, top + 0.10), 0.018, "steel", 0, 8)
        for side in (-1, 1):
            side_plate(middle + 0.245, 0.34, DECK + 0.14, 1.14, side, 0.80, "gunmetal")
            louvre(middle - 0.245, 0.26, DECK + 0.20, 1.08, side, 0.80, "iron")
        # An aerial on opposite corners
        x, y = end * 2.92, -end * 0.60
        cylinder("aerial", (x, y, top), (x, y, top + 0.10), 0.060, "iron", 0.008, 16)
        cylinder("aerial", (x, y, top), (x, y, top + 0.66), 0.024, "steel", 0, 10)
        for z, w in ((top + 0.40, 0.15), (top + 0.52, 0.11), (top + 0.62, 0.07)):
            cylinder("aerial", (x, y - w, z), (x, y + w, z), 0.016, "steel", 0, 8)


def hangar_pipes():
    """Power for the masts, and oil for the rams, along the girders."""
    for side in (-1, 1):
        for i in (0, 1):
            y = side * (0.86 + i * 0.07)
            cylinder("conduit", (-END + 0.2, y, DECK + 0.19), (END - 0.2, y, DECK + 0.19), 0.028, "soot", 0, 10)
        x = side * 1.14
        cable([(-side * 1.9, side * 0.90, DECK + 0.26), (0, side * 0.90, DECK + 0.26), (x - side * 0.16, side * 0.90, DECK + 0.26)], 0.032, "copper")
        cable([(x - side * 0.17, side * 0.90, DECK + 0.26), (x, side * 0.90, DECK + 0.30), (x + side * 0.02, side * 0.90, 1.30),
               (x + side * 0.02, side * 0.74, ROOF - 0.03), (side * 1.24, side * 0.42, ROOF + 0.06)], 0.032, "copper")
        for x in (-0.92, 0, 0.92):
            block("clamp", x, side * 0.88, 0.07, 0.10, DECK + 0.14, DECK + 0.30, "iron", 0.008)


def roboport():
    floor(), power_sockets(), girders(), hangar(), launch_ring(), charging_masts(), magazines(), hangar_pipes()


# --- the generator wagon --------------------------------------------------------------------

AXIS = DECK + 0.76           # height of the turbine's shaft


def drum(name, x0, r0, x1, r1, mat, bevel=0.01, sides=56):
    """A round casing around the shaft, r0 wide at x0 and r1 at x1."""
    rows = [[(x, r * math.cos(a * math.tau / sides), AXIS + r * math.sin(a * math.tau / sides)) for a in range(sides)]
            for x, r in ((x0, r0), (x1, r1))]
    return solid(name, *rows, mat, bevel)


def flange(x, r, thick=0.10, count=28):
    """Two casings bolted together: a pair of heavy rings with the bolts right through."""
    for a in (-1, 1):
        drum("flange", x + a * thick / 4 - thick / 5, r, x + a * thick / 4 + thick / 5, r, "iron", 0.006)
    for i in range(count // 2 + 1):
        a = i * math.tau / count
        y, z = (r - 0.035) * math.cos(a), AXIS + (r - 0.035) * math.sin(a)
        cylinder("bolt", (x - thick * 0.75, y, z), (x + thick * 0.75, y, z), 0.024, "steel", 0, 6)


def shell(half, low, high, cut):
    """The outline of a housing seen from its end: upright sides and sloping shoulders."""
    return [(-half, low), (half, low), (half, high - cut), (half - cut, high), (-half + cut, high), (-half, high - cut)]


def girders():
    """Deep side girders with stiffeners, and a machine bed between them that leaves no empty floor."""
    for side in (-1, 1):
        y = side * (HALF - 0.02)
        block("web", 0, y - side * 0.05, END * 2, 0.06, 0.50, DECK + 0.12, "gunmetal", 0.008)
        for z0, z1 in ((0.48, 0.545), (DECK + 0.10, DECK + 0.165)):
            block("girder", 0, y, END * 2 + 0.02, 0.17, z0, z1, "iron", 0.010)
        for i in range(-9, 10):
            block("stiffener", i * 0.34, y - side * 0.005, 0.035, 0.11, 0.54, DECK + 0.11, "iron", 0.006)
    block("bed", 0.02, 0, END * 2 - 0.30, 1.52, DECK, DECK + 0.13, "soot", 0.01)


def generator_house():
    """At the front: the generator, and the air intake that feeds the turbine's mouth."""
    x0, x1 = 1.80, 3.02
    hull("house", shell(0.82, DECK + 0.05, 2.02, 0.28), x0, x1, "gunmetal", 0.018)
    for x in (1.83, 2.33, 2.50, 2.67, 2.84, 2.99):       # ribs all the way over it
        hull("rib", shell(0.855, DECK + 0.10, 2.055, 0.29), x - 0.026, x + 0.026, "iron", 0.006)
    for side in (-1, 1):
        louvre(2.08, 0.34, 1.00, 1.62, side, 0.82, "iron")
        for x in (2.415, 2.585, 2.755, 2.915):           # cooling slots between the ribs
            for z in (1.06, 1.20, 1.34, 1.48):
                block("void", x, side * 0.82, 0.09, 0.014, z, z + 0.07, "void", 0)
    block("intake", 2.08, 0, 0.44, 1.10, 2.00, 2.13, "iron", 0.012)
    block("void", 2.08, 0, 0.32, 0.98, 2.11, 2.136, "void", 0)
    for i in range(11):
        block("slat", 2.08, -0.45 + i * 0.09, 0.34, 0.030, 2.12, 2.165, "steel", 0.005)
    # Terminals: three insulators, joined to the socket at the end
    block("terminal_base", 2.66, 0, 0.44, 0.70, 2.02, 2.09, "iron", 0.012)
    for y in (-0.22, 0, 0.22):
        cylinder("insulator", (2.66, y, 2.08), (2.66, y, 2.25), 0.045, "oxide_part", 0.005, 16)
        for z in (2.12, 2.17, 2.22):
            cylinder("insulator", (2.66, y, z), (2.66, y, z + 0.022), 0.078, "oxide_part", 0.004, 16)
        cable([(2.66, y, 2.25), (2.90, y + 0.04, 2.24), (3.09, y * 0.5 + 0.34, 1.84), (3.10, 0.66 + y * 0.3, DECK + 0.26)], 0.036, "soot")


def lathe(name, outline, mat, bevel=0.006, sides=64):
    """A round casing around the shaft from an outline of (x, radius) points."""
    bm = bmesh.new()
    rings = [[bm.verts.new((x, r * math.cos(a * math.tau / sides), AXIS + r * math.sin(a * math.tau / sides)))
              for a in range(sides)] for x, r in outline]
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    return add(name, bm, mat, bevel)


def outward(degrees):
    """Away from the shaft: 0 is the wagon's left side, 90 is up."""
    return Vector((0, math.cos(math.radians(degrees)), math.sin(math.radians(degrees))))


def teeth(x, r, count, size, mat="steel"):
    """Small blocks around a ring: clamps, or the ends of adjustable blades."""
    bm = bmesh.new()
    for i in range(count):
        out = outward(i * 360 / count)
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.LocRotScale(
            Vector((x, 0, AXIS)) + out * r, out.to_track_quat("Z", "X"), Vector(size)))
    return add("teeth", bm, mat, 0.004)


# The main casing, from the burners back to the exhaust: wide, a waist, and wide again
WAIST = [(0.12, 0.735), (0.06, 0.73), (-0.08, 0.68), (-0.24, 0.615), (-0.40, 0.585), (-0.56, 0.60), (-0.72, 0.655), (-0.86, 0.705), (-0.94, 0.715)]


def casing_radius(x):
    for (x0, r0), (x1, r1) in zip(WAIST, WAIST[1:]):
        if x1 <= x <= x0:
            return r0 + (r1 - r0) * (x - x0) / (x1 - x0)
    return WAIST[-1][1]


def hatch(x, degrees, size):
    """A dark round cover on the casing, bolted all around."""
    slope = (casing_radius(x + 0.03) - casing_radius(x - 0.03)) / 0.06
    normal = (outward(degrees) - Vector((slope, 0, 0))).normalized()
    foot = Vector((x, 0, AXIS)) + outward(degrees) * casing_radius(x)
    cylinder("hatch_seat", foot - normal * 0.05, foot + normal * 0.020, size + 0.022, "iron", 0.005, 28)
    cylinder("hatch", foot, foot + normal * 0.034, size, "soot", 0.005, 28)
    a = normal.orthogonal().normalized()
    b = normal.cross(a)
    studs([foot + normal * 0.038 + (a * math.cos(i * math.tau / 10) + b * math.sin(i * math.tau / 10)) * size * 0.76 for i in range(10)],
          normal, 0.017)


def lifting_eye(x, degrees, r):
    out, middle = outward(degrees), Vector((x, 0, AXIS))
    across = Vector((0, -out.z, out.y)) * 0.10
    foot = middle + out * r
    cable([foot - across, foot - across * 0.8 + out * 0.10, foot + across * 0.8 + out * 0.10, foot + across], 0.030, "casting")


def burners():
    """A ring of burner cans, each with thin pipes sweeping forward to the fuel and air rings."""
    for degrees in range(-24, 205, 24):
        out = outward(degrees)
        along = (Vector((0.80, 0, 0)) + out * 0.60).normalized()
        foot = Vector((0.10, 0, AXIS)) + out * 0.600
        for start, end, r, mat in ((-0.04, 0.10, 0.128, "casting"), (0.08, 0.125, 0.152, "steel"), (0.12, 0.21, 0.118, "steel"),
                                   (0.205, 0.245, 0.140, "steel"), (0.24, 0.30, 0.085, "iron")):
            cylinder("burner", foot + along * start, foot + along * end, r, mat, 0.005, 24)
        side = along.cross(out).normalized()
        up = side.cross(along)
        studs([foot + along * 0.25 + (side * math.cos(i * math.tau / 8) + up * math.sin(i * math.tau / 8)) * 0.115 for i in range(8)], along, 0.017)
        tip = foot + along * 0.28
        for i, spread in enumerate((-1, 0, 1)):
            goal = outward(degrees + 7 * spread)
            x = 0.74 + 0.10 * i
            cable([tip + side * 0.045 * spread, tip + along * 0.10 + side * 0.06 * spread,
                   Vector((0.58 + 0.06 * i, 0, AXIS)) + goal * (0.80 - 0.02 * i), Vector((x, 0, AXIS)) + goal * 0.71], 0.019, "steel")
    for x, r in ((0.74, 0.044), (0.84, 0.036), (0.94, 0.044)):   # the rings they end in
        bent_bar("ring_pipe", [Vector((x, 0, AXIS)) + outward(a) * 0.70 for a in range(-40, 221, 13)], r, "steel")
    for degrees in (-30, 30, 90, 150, 210):              # brackets that hold the rings
        out = outward(degrees)
        middle = Vector((0.84, 0, AXIS))
        cylinder("bracket", middle + out * 0.50, middle + out * 0.67, 0.035, "iron", 0.004, 10)


def turbine():
    """The star of the wagon, front to back: mouth, compressor, burners, waisted casing, exhaust frame."""
    lathe("mouth", [(1.79, 0.765), (1.70, 0.775), (1.66, 0.72), (1.58, 0.655), (1.48, 0.61), (1.38, 0.585)], "casting")
    lathe("mouth_rim", [(1.77, 0.80), (1.69, 0.80)], "steel", 0.012)
    lathe("compressor", [(1.40, 0.555), (1.00, 0.525), (0.30, 0.50)], "iron")
    for i, x in enumerate((1.35, 1.25, 1.15, 1.05)):     # rings that set the angle of the blades
        r = 0.605 - i * 0.012
        lathe("blade_ring", [(x + 0.026, r), (x - 0.026, r)], "casting")
        teeth(x, r + 0.012, 30, (0.055, 0.030, 0.045))
    for degrees in (12, 60, 120, 168):
        hatch_foot = Vector((0.52, 0, AXIS)) + outward(degrees) * 0.50
        cylinder("port", hatch_foot, hatch_foot + outward(degrees) * 0.10, 0.075, "iron", 0.006, 20)
    lathe("casing", WAIST, "casting")
    burners()
    for degrees in range(12, 169, 26):
        hatch(-0.24, degrees, 0.082)
        hatch(-0.60, degrees + (13 if degrees < 160 else -13), 0.068)
    for degrees in (38, 90, 142):
        lifting_eye(-0.80, degrees + 8, 0.69)
    # The two thick flanges, the ring between them, and the frame at the exhaust
    flange(-0.98, 0.79, 0.11, 40)
    lathe("frame", [(-1.03, 0.725), (-1.18, 0.735)], "casting")
    flange(-1.22, 0.785, 0.09, 40)
    lathe("frame", [(-1.26, 0.74), (-1.52, 0.755)], "casting")
    for degrees in (20, 55, 90, 125, 160):
        out = outward(degrees)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.LocRotScale(
            Vector((-1.39, 0, AXIS)) + out * 0.765, out.to_track_quat("Z", "X"), Vector((0.19, 0.27, 0.05))))
        add("cover", bm, "iron", 0.010)
    # Both halves of the casing are bolted together along the sides
    for side in (-1, 1):
        inner = [(x, side * (r - 0.05)) for x, r in WAIST]
        outer = [(x, side * (r + 0.075)) for x, r in reversed(WAIST)]
        solid("joint", [(x, y, AXIS - 0.045) for x, y in inner + outer], [(x, y, AXIS + 0.045) for x, y in inner + outer], "casting", 0.006)
        studs([(x, side * (casing_radius(x) + 0.045), AXIS + 0.065) for x in [0.06 - i * 0.082 for i in range(12)]], size=0.022)


def supports():
    """Heavy side plates at the front, with the pins the turbine hangs on, and saddles behind."""
    for side in (-1, 1):
        def plate_at(y):
            return [(1.72, y, DECK + 0.10), (1.72, y, DECK + 0.46), (1.62, y, AXIS + 0.06), (1.46, y, AXIS + 0.06), (1.36, y, DECK + 0.46), (1.22, y, DECK + 0.10)]
        solid("support", plate_at(side * 0.74), plate_at(side * 0.88), "gunmetal", 0.010)
        cylinder("pin", (1.54, side * 0.62, AXIS - 0.06), (1.54, side * 0.93, AXIS - 0.06), 0.095, "steel", 0.010, 28)
        for x in (1.30, 1.64):
            block("support_rib", x, side * 0.895, 0.045, 0.06, DECK + 0.12, DECK + 0.44, "iron", 0.006)
        block("support_foot", 1.47, side * 0.84, 0.66, 0.22, DECK + 0.10, DECK + 0.17, "iron", 0.010)
        studs([(1.20 + i * 0.09, side * 0.92, DECK + 0.18) for i in range(7)], size=0.022)
        block("saddle", -1.10, side * 0.60, 0.34, 0.40, DECK + 0.10, DECK + 0.40, "gunmetal", 0.012)


def exhaust():
    """The duct behind the turbine, turning the hot gas upward into one massive stack."""
    middle, x, y = -1.87, 0.34, 0.80
    def outline(w, d, z):
        return [(middle + a * w, b * d, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    solid("duct", outline(x, y, DECK + 0.05), outline(x, y, 1.70), "gunmetal", 0.015)
    solid("duct_neck", outline(x, y, 1.70), outline(0.31, 0.62, 1.98), "hot_metal", 0.012)
    for z in (DECK + 0.38, DECK + 0.66, 1.70):           # stiffening bands
        solid("duct_band", outline(x + 0.045, y + 0.045, z - 0.03), outline(x + 0.045, y + 0.045, z + 0.03), "iron", 0.006)
    for side in (-1, 1):
        for a in (-0.22, 0, 0.22):
            block("duct_rib", middle + a, side * (y + 0.02), 0.035, 0.06, DECK + 0.12, 1.70, "iron", 0.005)
    for a in (-1, 1):                                    # four walls, so that the stack is hollow
        block("stack", middle + a * 0.285, 0, 0.055, 1.24, 1.96, 2.50, "hot_metal", 0.008)
        block("stack", middle, a * 0.595, 0.62, 0.055, 1.96, 2.50, "hot_metal", 0.008)
        for z in (1.98, 2.22, 2.46):
            block("stack_band", middle + a * 0.315, 0, 0.06, 1.36, z, z + 0.055, "iron", 0.006)
            block("stack_band", middle, a * 0.63, 0.69, 0.06, z, z + 0.055, "iron", 0.006)
    block("void", middle, 0, 0.56, 1.16, 1.97, 2.06, "void", 0)
    for b in (-0.39, -0.13, 0.13, 0.39):
        block("baffle", middle, b, 0.54, 0.06, 2.06, 2.44, "soot", 0.006)


def fuel_tank():
    """At the back: the rocket fuel tank, held down by saddles, under a guard frame."""
    x0, x1, z, r = -3.06, -2.24, DECK + 0.62, 0.58
    cylinder("fuel_tank", (x0, 0, z), (x1, 0, z), r, "gunmetal", 0.10, 56)
    for x in (x0 + 0.16, x1 - 0.13):
        cylinder("tank_band", (x - 0.035, 0, z), (x + 0.035, 0, z), r + 0.025, "iron", 0.006, 56)
        block("saddle", x, 0, 0.12, 1.44, DECK, DECK + 0.40, "iron", 0.012)
    cylinder("tank_stripe", (x0 + 0.24, 0, z), (x0 + 0.35, 0, z), r + 0.008, "ochre", 0, 56)      # the one warning colour
    cylinder("manhole", (x1 - 0.38, 0, z + r - 0.04), (x1 - 0.38, 0, z + r + 0.07), 0.17, "iron", 0.008, 28)
    studs([(x1 - 0.38 + 0.13 * math.cos(a * math.tau / 10), 0.13 * math.sin(a * math.tau / 10), z + r + 0.08) for a in range(10)], size=0.018)
    cylinder("vent", (x0 + 0.30, 0.26, z + r - 0.10), (x0 + 0.30, 0.26, z + r + 0.16), 0.045, "steel", 0.006, 14)


def pipework():
    """What a turbine needs, in straight runs with clamps, low down so the turbine stays in view."""
    for side in (-1, 1):
        for i, (r, mat) in enumerate(((0.045, "iron"), (0.036, "copper"))):
            y, z = side * (0.72 + i * 0.07), DECK + 0.27 - i * 0.05
            cylinder("oil_pipe", (-1.50, y, z), (1.24, y, z), r, mat, 0, 16)
        for x in (-0.60, 0.05, 0.70):
            block("clamp", x, side * 0.76, 0.07, 0.20, DECK + 0.12, DECK + 0.31, "iron", 0.008)
        # Fuel from the tank, past the exhaust, up to the rings around the burners
        cable([(-2.26, side * 0.50, DECK + 0.30), (-2.30, side * 0.84, DECK + 0.26), (-2.10, side * 0.90, DECK + 0.24), (-1.5, side * 0.90, DECK + 0.24)], 0.038, "copper")
        cable([(-1.5, side * 0.90, DECK + 0.24), (0.40, side * 0.90, DECK + 0.24), (0.72, side * 0.88, DECK + 0.34), (0.84, side * 0.74, AXIS - 0.30)], 0.038, "copper")
        for i in (0, 1):                                 # power, in conduits on the girder
            cylinder("conduit", (-END + 0.2, side * (0.85 + i * 0.075), DECK + 0.19), (END - 0.2, side * (0.85 + i * 0.075), DECK + 0.19), 0.028, "soot", 0, 10)
    for side, x in ((1, -0.30), (-1, 0.36)):             # valves
        cylinder("valve", (x, side * 0.90, DECK + 0.24), (x, side * 0.90, DECK + 0.42), 0.030, "steel", 0, 10)
        hoop("valve_wheel", x, side * 0.90, 0.095, 0.068, DECK + 0.42, DECK + 0.45, "red")
        block("valve_wheel", x, side * 0.90, 0.15, 0.025, DECK + 0.425, DECK + 0.445, "red", 0)
        block("valve_wheel", x, side * 0.90, 0.025, 0.15, DECK + 0.425, DECK + 0.445, "red", 0)


def generator():
    floor(), power_sockets(), girders(), generator_house(), turbine(), supports(), exhaust(), fuel_tank(), pipework()


# --- track, for the demo pictures only -------------------------------------------------------

def track():
    ties = 9
    for i in range(ties):
        x = (i + 0.5) / ties * SPACING - SPACING / 2
        block("track_tie", x, 0, 0.34, 2.1, 0, 0.05, "oxide_part", 0.02)
        studs([(x + a * 0.09, b * 0.62 + c * 0.13, 0.06) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], size=0.024)
    for y in (-0.62, 0.62):
        block("track_rail", 0, y, SPACING, 0.17, 0.04, 0.08, "steel", 0)
        block("track_rail", 0, y, SPACING, 0.08, 0.08, 0.14, "steel", 0.01)


# --- turning and rendering --------------------------------------------------------------------

def aim_wagon(frames, heading):
    """Aim a wagon, and make it equally long on the screen in every direction.

    The game keeps the wheels of coupled wagons 3 tiles apart on its flat map. The tilted
    camera would shorten a wagon that faces north, and the train would seem to hang together
    with rubber bands. Only the length is corrected; width and height stay as they look.
    """
    aim(frames, heading, 1)
    turned_by = frames[1].rotation_euler.z
    frames[1].scale.x = 1 / math.hypot(math.cos(turned_by), math.sin(turned_by) * math.sqrt(0.5))


def aim(frames, heading, stretch):
    """Turn a model so that it lies along a heading on the screen (0 is north, 90 east).

    The tilted camera squashes the ground, so a wagon that looks turned 45 degrees
    has to be turned further than that on the ground.
    """
    outer, inner = frames
    squash = math.sqrt(0.5) * stretch
    outer.scale = (1, stretch, 1)
    inner.rotation_euler.z = math.atan2(math.cos(math.radians(heading)) / squash, math.sin(math.radians(heading)))


def frames_for(parts, name):
    outer, inner = (bpy.data.objects.new(f"{name}_{n}", None) for n in ("stretch", "turn"))
    for obj in (outer, inner):
        bpy.context.scene.collection.objects.link(obj)
    inner.parent = outer
    for obj in parts:
        obj.parent = inner
    return outer, inner


def heading_of(which, frame):
    """The heading on the screen of one of the game's frames, in degrees.

    The game expects frames evenly spaced on the ground, not on the screen
    (measured on its own cargo wagon: frame 32 of 128 leans 55 degrees, not 45).
    """
    count, turn = COUNTS[which]
    ground = math.radians(frame * turn / count)
    return math.degrees(math.atan2(math.sin(ground), math.cos(ground) * math.sqrt(0.5)))


def use_graphics_card(scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "HIP", "ONEAPI", "CUDA"):
        try:
            prefs.compute_device_type = kind
        except TypeError:                               # not in this Blender
            continue
        prefs.get_devices()
        cards = [d for d in prefs.devices if d.type == kind]
        if cards:
            for device in prefs.devices:
                device.use = device in cards
            scene.cycles.device = "GPU"
            print("RESULT using", cards[0].name)
            return
    print("RESULT no graphics card found, using the processor")


def main():
    which = option("--wagon", "roboport")
    scene, background = kit.setup()
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.samples = kit.SAMPLES
    scene.render.use_persistent_data = True             # keep what stays the same between pictures
    if "--gpu" in sys.argv:
        use_graphics_card(scene)
    plane = kit.ground_plane()
    plane.is_shadow_catcher = True
    plane.hide_render = True
    fill = bpy.data.objects["Fill"]

    def new_parts(make):
        before = set(bpy.data.objects)
        make()
        return [o for o in bpy.data.objects if o not in before]

    def shoot(folder, name):
        scene.render.filepath = str(folder / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    def show(parts, on):
        for obj in parts:
            obj.hide_render = not on

    def shoot_shadow(folder, name, parts):              # the wagon unseen, but in the way
        for obj in parts:
            obj.visible_camera = False
        plane.hide_render, fill.hide_render = False, True
        background.inputs["Strength"].default_value = 0
        shoot(folder, name)
        for obj in parts:
            obj.visible_camera = True
        plane.hide_render, fill.hide_render = True, False
        background.inputs["Strength"].default_value = 0.4

    if which == "wheels":
        body, under = new_parts(bogie), []
    else:
        body = new_parts({"roboport": roboport, "generator": generator}[which])
        under = new_parts(wheels)
    wagon_frames = frames_for(body + under, "wagon")

    if "--frames" in sys.argv:                          # for the game: the wheels apart
        first, last = map(int, option("--frames", "").split(":"))
        layer = option("--layer", "body")
        FRAMES.mkdir(parents=True, exist_ok=True)
        if layer == "shadow":                           # needs no worn surfaces and no bounced light
            scene.cycles.samples, scene.cycles.max_bounces = 16, 0
            bpy.context.view_layer.material_override = bpy.data.materials.new("plain")
        else:
            show(under, False)
        for frame in range(first, last):
            heading = heading_of(which, frame)
            aim_wagon(wagon_frames, heading)
            name = f"{which}-{frame:03}-{layer}"
            if layer == "shadow":
                shoot_shadow(FRAMES, name, body + under)
            else:
                shoot(FRAMES, name)
        print("RESULT rendered into", FRAMES)
        return

    RAW.mkdir(parents=True, exist_ok=True)
    rails = new_parts(track)
    rail_frames = frames_for(rails, "rails")
    for angle in [float(a) for a in option("--angles", "90").split(",")]:
        aim_wagon(wagon_frames, angle)
        aim(rail_frames, angle, math.sqrt(2))           # track fills its tiles exactly
        show(rails, False)
        shoot(RAW, f"{which}-{angle:g}-body")
        if "--track" in sys.argv:
            show(rails, True), show(body + under, False)
            shoot(RAW, f"track-{angle:g}")
            show(rails, False), show(body + under, True)
        shoot_shadow(RAW, f"{which}-{angle:g}-shadow", body + under)
    print("RESULT rendered into", RAW)


if __name__ == "__main__":
    main()
