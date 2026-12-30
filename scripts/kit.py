"""Shared parts for our buildings: shapes, materials, camera, light and rendering.

Each building has its own script (test_building.py, mixing_vat.py) that says which
parts it has, and hands a Building to run(). Settings follow the factorio-sprites
skill. Sizes are in tiles, heights are above the ground.
"""
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

from worn_materials import KINDS, fire, hot, liquid, set_control, worn


def option(name, default):
    """The word after an option on the command line."""
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


WATCH = "--watch" in sys.argv
WORN = False                # a building sets kit.WORN = True for worn materials
OUT = Path(__file__).resolve().parent.parent / "out"

PX = 64                     # pixels per tile
CANVAS = 6                  # canvas width and height, in tiles
DEPTH = math.sqrt(2)        # ground depth of one tile
SUN_TILT = 39.3
SAMPLES = 64
DIRECTIONS = ["north", "east", "south", "west"]
PIPE_R, FLANGE_R = 0.34, 0.42
PIPE_Z = FLANGE_R           # the flange rests on the ground

COLOURS = {                 # linear colour, metallic, roughness
    "steel": ((0.30, 0.30, 0.29), 0.6, 0.50),
    "dark": ((0.05, 0.05, 0.055), 0.3, 0.60),
    "paint": ((0.05, 0.22, 0.24), 0.0, 0.55),
    "copper": ((0.45, 0.19, 0.09), 0.6, 0.45),
    "void": ((0.004, 0.003, 0.003), 0.0, 1.0),
}


# --- small helpers -----------------------------------------------------------

def turn(x, y, turns):
    """Turn a position clockwise in game coordinates (y points south)."""
    for _ in range(turns):
        x, y = -y, x
    return x, y


def ground(x, y):
    """Game tile position -> Blender ground position."""
    return x, -y * DEPTH


def material(name):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    if name == "fire":
        return fire(name)
    if name in ("hot_metal", "coals"):
        return hot(name)
    if WORN and name in KINDS:
        return worn(name)
    if name == "liquid":
        return liquid(name)
    mat = bpy.data.materials.new(name)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if name == "light" and WORN:          # behind dirty glass
        bsdf.inputs["Base Color"].default_value = (0.02, 0.12, 0.02, 1)
        bsdf.inputs["Roughness"].default_value = 0.7
        bsdf.inputs["Emission Color"].default_value = (0.12, 0.62, 0.10, 1)
        bsdf.inputs["Emission Strength"].default_value = 0.2
    elif name == "light":
        bsdf.inputs["Base Color"].default_value = (0.02, 0.3, 0.03, 1)
        bsdf.inputs["Emission Color"].default_value = (0.1, 1, 0.15, 1)
        bsdf.inputs["Emission Strength"].default_value = 1.0
    elif name == "soil":
        bsdf.inputs["Base Color"].default_value = (0.16, 0.10, 0.06, 1)
        bsdf.inputs["Roughness"].default_value = 1
    else:
        kind, colour = KINDS[name][:2] if name in KINDS else ("paint", None)
        colour, metallic, roughness = COLOURS.get(name) or (colour, 0.6 * (kind == "metal"), 0.55)
        bsdf.inputs["Base Color"].default_value = (*colour, 1)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat


def add(name, bm, mat, bevel=0.03):
    """Turn a bmesh into an object with softened edges."""
    mesh = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for face in bm.faces:
        face.smooth = True
    for edge in bm.edges:
        edge.smooth = edge.is_manifold and edge.calc_face_angle() < math.radians(30)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(material(mat))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if bevel:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, 2, "ANGLE"
        mod.harden_normals = True
    return obj


def box(name, turns, x, y, w, d, z0, z1, mat, bevel=0.03):
    """A box given in tiles for the north-facing building, then turned."""
    gx, gy = ground(*turn(x, y, turns))
    if turns % 2:
        w, d = d, w
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.LocRotScale(
        Vector((gx, gy, (z0 + z1) / 2)), None, Vector((w, d * DEPTH, z1 - z0))))
    return add(name, bm, mat, bevel)


def cylinder(name, start, end, radius, mat, bevel=0.02, sides=48):
    """A round bar between two Blender positions. Round parts stay round."""
    start, end = Vector(start), Vector(end)
    along = end - start
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=radius, radius2=radius,
                          depth=along.length, matrix=Matrix.LocRotScale(
                              (start + end) / 2, along.to_track_quat("Z", "Y"), None))
    return add(name, bm, mat, bevel)


def ring(name, outer, inner, z0, z1, mat, sides=64):
    bm = bmesh.new()
    loops = []
    for radius, z in ((outer, z0), (outer, z1), (inner, z1), (inner, z0)):
        loops.append([bm.verts.new((radius * math.cos(i * math.tau / sides),
                                    radius * math.sin(i * math.tau / sides), z))
                      for i in range(sides)])
    for a, b in zip(loops, loops[1:] + loops[:1]):
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((a[i], a[j], b[j], b[i]))
    return add(name, bm, mat, 0.02)


# --- parts --------------------------------------------------------------------

def spot(turns, x, y, z):
    """Tile position of the north-facing building -> Blender position."""
    return Vector((*ground(*turn(x, y, turns)), z))


def bolts(name, turns, points, facing=None, radius=0.034):
    """Many bolt heads in one object. facing is a tile direction, or None for up."""
    normal = Vector((0, 0, 1))
    if facing:
        x, y = turn(*facing, turns)
        normal = Vector((x, -y, 0))
    bm = bmesh.new()
    for point in points:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=radius, radius2=radius * 0.8,
                              depth=0.05, matrix=Matrix.LocRotScale(
                                  spot(turns, *point), normal.to_track_quat("Z", "Y"), None))
    return add(name, bm, "steel", 0)


def bent_bar(name, points, radius, mat):
    """A smooth bent pipe through the given Blender positions."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", radius, 4
    line = curve.splines.new("BEZIER")
    line.bezier_points.add(len(points) - 1)
    for handle, point in zip(line.bezier_points, points):
        handle.co = point
        handle.handle_left_type = handle.handle_right_type = "AUTO"
    temporary = bpy.data.objects.new(name, curve)
    bm = bmesh.new()
    mesh = bpy.data.meshes.new_from_object(temporary)
    bm.from_mesh(mesh)
    bpy.data.objects.remove(temporary)
    bpy.data.curves.remove(curve)
    bpy.data.meshes.remove(mesh)
    return add(name, bm, mat, 0)


def hose(name, turns, points, radius, mat):
    """A bent pipe through tile positions of the north-facing building."""
    return bent_bar(name, [spot(turns, *p) for p in points], radius, mat)


def side_boxes(turns, facing, size, boxes):
    """Boxes on one side of a box-shaped body of the given (width, depth): (name, along, width, thickness, z0, z1, material)."""
    dx, dy = facing
    out = size[1] / 2 if dy else size[0] / 2
    for name, along, width, thick, z0, z1, mat in boxes:
        x, y = dx * (out + thick / 2 - 0.01) - dy * along, dy * (out + thick / 2 - 0.01) + dx * along
        w, d = (width, thick) if dy else (thick, width)
        box(name, turns, x, y, w, d, z0, z1, mat, 0.012)


def side_panels(turns, facing, size, panels):
    """Raised plates with gaps between them, bolted at the corners."""
    dx, dy = facing
    out = (size[1] if dy else size[0]) / 2 + 0.035
    side_boxes(turns, facing, size, [("panel", c, w, 0.045, 0.17, 0.89, "panel") for c, w in panels])
    points = []
    for c, w in panels:
        for along in (c - w / 2 + 0.06, c + w / 2 - 0.06):
            for z in (0.24, 0.82):
                points.append((dx * out - dy * along, dy * out + dx * along, z))
    bolts("panel_bolts", turns, points, facing)


def tube(name, start, end, outer, inner, mat):
    """A round bar with a hole through it."""
    obj = ring(name, outer, inner, 0, (Vector(end) - Vector(start)).length, mat)
    obj.location = start
    obj.rotation_euler = (Vector(end) - Vector(start)).to_track_quat("Z", "Y").to_euler()
    return obj


def pipe_end(turns, tile, start, joint, name="pipe"):
    """A fluid pipe from start to the tile edge, with a flange, a joint and an open end.

    tile is its Lua connection position. start and joint are distances in tiles.
    The game draws pipes centred on their tile, although a real pipe sits above
    the ground. Moving ours south by its height cancels that on screen.
    """
    length = math.hypot(*tile)
    dx, dy = tile[0] / length, tile[1] / length
    def at(distance):
        return spot(turns, dx * distance, dy * distance, PIPE_Z) - Vector((0, PIPE_Z, 0))
    edge = length + 0.5
    cylinder(name, at(start), at(edge - 0.14), PIPE_R, "copper")
    tube(f"{name}_collar", at(edge - 0.20), at(edge - 0.01), PIPE_R - 0.01, 0.25, "steel")
    cylinder(f"{name}_hole", at(edge - 0.13), at(edge - 0.08), 0.26, "void", 0)
    tube(f"{name}_flange", at(edge - 0.11), at(edge), FLANGE_R, PIPE_R - 0.03, "steel")
    tube(f"{name}_joint", at(joint), at(joint + 0.06), PIPE_R + 0.05, PIPE_R - 0.03, "steel")


def plate(name, turns, corners, z0, z1, mat, bevel=0.02):
    """A flat plate of any outline. corners are tile positions, going around."""
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new(spot(turns, x, y, z0)) for x, y in corners])
    lifted = bmesh.ops.extrude_face_region(bm, geom=[face])["geom"]
    bmesh.ops.translate(bm, vec=(0, 0, z1 - z0),
                        verts=[v for v in lifted if isinstance(v, bmesh.types.BMVert)])
    return add(name, bm, mat, bevel)


def frustum(name, low, low_size, high, high_size, z0, z1, mat, bevel=0.02):
    """A block that narrows upward. Positions are Blender's, sizes (width, depth) too."""
    bm = bmesh.new()
    rings = []
    for middle, (w, d), z in ((low, low_size, z0), (high, high_size, z1)):
        rings.append([bm.verts.new((middle.x + sx * w / 2, middle.y + sy * d / 2, z))
                      for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for side in rings:
        bm.faces.new(side)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    return add(name, bm, mat, bevel)


def flame(name, foot, width, height):
    """An upright sheet for the fire material. foot is the middle of its lower edge."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(v) for v in ((-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, 1), (-0.5, 0, 1))])
    obj = add(name, bm, "fire", 0)
    obj.location, obj.scale = foot, (width, 1, height)
    return obj


def glow_lamp(name, place, power, size):
    """Orange light from a fire. The name must start with "glow". Off unless heated."""
    data = bpy.data.lights.new(name, "POINT")
    data.energy, data.color, data.shadow_soft_size = power, (1, 0.30, 0.05), size
    data["power"] = power
    obj = bpy.data.objects.new(name, data)
    obj.location, obj.hide_render = place, True
    bpy.context.scene.collection.objects.link(obj)
    return obj


# --- welds: for joints that never come apart. Bolt what someone has to open. ---

def weld(name, points, closed=False, radius=0.028):
    """A lumpy bead along Blender positions. Far wider than a real one, to be seen."""
    points = [Vector(p) for p in points]
    if closed:
        points.append(points[0])
    path, step = [points[0]], 0.011
    for a, b in zip(points, points[1:]):
        count = max(1, round((b - a).length / step))
        path += [a.lerp(b, i / count) for i in range(1, count + 1)]
    if closed:
        path.pop()
    bm = bmesh.new()
    rings, side, travelled = [], None, 0.0
    for i, place in enumerate(path):
        after = path[(i + 1) % len(path)] if closed or i + 1 < len(path) else place
        before = path[i - 1] if closed or i else place
        along = (after - before).normalized()
        side = (side - along * side.dot(along)).normalized() if side else along.orthogonal().normalized()
        up = along.cross(side)
        travelled += (place - before).length
        r = radius * (0.80 + 0.35 * abs(math.sin(math.pi * travelled / 0.05)))
        rings.append([bm.verts.new(place + (side * math.cos(k * math.tau / 8) + up * math.sin(k * math.tau / 8)) * r)
                      for k in range(8)])
    for a, b in zip(rings, rings[1:]):
        for k in range(8):
            bm.faces.new((a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]))
    if closed:              # the last ring may be twisted against the first: join nearest corners
        a, b = rings[-1], rings[0]
        shift = min(range(8), key=lambda s: sum((a[k].co - b[(k + s) % 8].co).length for k in range(8)))
        for k in range(8):
            bm.faces.new((a[k], a[(k + 1) % 8], b[(k + 1 + shift) % 8], b[(k + shift) % 8]))
    else:
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])
    return add(name, bm, "weld", 0)


def weld_circle(name, middle, normal, radius, bead=0.024):
    """A bead around a bar where it meets a surface facing normal."""
    a = Vector(normal).orthogonal().normalized()
    b = Vector(normal).normalized().cross(a)
    return weld(name, [Vector(middle) + (a * math.cos(i * math.tau / 24) + b * math.sin(i * math.tau / 24)) * radius
                       for i in range(24)], True, bead)


def weld_bar_to_drum(name, start, end, radius, drum, bead=0.024):
    """The bead where a sloping bar, coming from start, enters a round wall."""
    along = (Vector(end) - Vector(start)).normalized()
    side = along.orthogonal().normalized()
    up = along.cross(side)
    points = []
    for i in range(24):
        p = Vector(start) + (side * math.cos(i * math.tau / 24) + up * math.sin(i * math.tau / 24)) * radius
        a = along.x ** 2 + along.y ** 2             # how far along until it is drum away from the middle
        b = p.x * along.x + p.y * along.y
        c = p.x ** 2 + p.y ** 2 - drum ** 2
        points.append(p + along * ((-b - math.sqrt(b * b - a * c)) / a))
    return weld(name, points, True, bead)


def weld_pipe_to_drum(name, turns, tile, drum):
    """The bead where a fluid pipe enters a round wall of the given radius."""
    x, y = turn(*tile, turns)
    points = []
    for i in range(48):
        across = PIPE_R * math.cos(i * math.tau / 48)
        z = PIPE_Z + PIPE_R * math.sin(i * math.tau / 48)
        if x:
            north = across - PIPE_Z             # pipes are drawn a little south
            points.append(Vector((x * math.sqrt(drum ** 2 - north ** 2), north, z)))
        else:
            points.append(Vector((across, -y * math.sqrt(drum ** 2 - across ** 2), z)))
    return weld(name, points, True, 0.034)


# --- round bodies ------------------------------------------------------------

def around(turns, degrees, radius, z):
    """A position on a round body: 0 is east, 90 north, 180 west, 270 south.

    Use this for what is fixed to something round, and tile positions for what
    stands on the ground. Round things ignore the 1.414 rule; the ground doesn't.
    """
    angle = math.radians(degrees) - turns * math.pi / 2
    return Vector((radius * math.cos(angle), radius * math.sin(angle), z))


def curved_plate(name, turns, degrees, width, inner, outer, z0, z1, mat, bevel=0.012):
    """A plate bent around a round body. degrees is its middle, width its angle."""
    bm = bmesh.new()
    count = max(3, round(width / 4))
    angles = [degrees - width / 2 + width * i / count for i in range(count + 1)]
    rows = [[bm.verts.new(around(turns, a, r, z)) for a in angles]
            for r, z in ((outer, z0), (outer, z1), (inner, z1), (inner, z0))]
    for a, b in zip(rows, rows[1:] + rows[:1]):
        for i in range(count):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    for i in (0, -1):
        bm.faces.new([row[i] for row in rows])
    return add(name, bm, mat, bevel)


def wall_patch(name, turns, degrees, z, outline, drum):
    """An odd piece of steel welded over a hole in a round wall.

    outline is a list of (sideways in degrees, up) from the middle, going around.
    """
    def sheet(part, grow, low, high, mat):
        bm = bmesh.new()
        rows = [[bm.verts.new(around(turns, degrees + a * grow, drum + r, z + up * grow)) for a, up in outline]
                for r in (low, high)]
        for row in rows:
            bm.faces.new(row)
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            bm.faces.new((rows[0][i], rows[0][j], rows[1][j], rows[1][i]))
        add(part, bm, mat, 0)
    sheet(f"{name}_scorch", 1.36, -0.03, 0.010, "scorch")
    sheet(name, 1.0, -0.03, 0.030, "steel")
    weld(f"{name}_weld", [around(turns, degrees + a, drum + 0.018, z + up) for a, up in outline], True, 0.024)


def bolts_around(name, turns, angles, radius, z, outward=True, size=0.034):
    """Bolt heads on a round body, pointing outward or up."""
    bm = bmesh.new()
    for degrees in angles:
        normal = around(turns, degrees, 1, 0) if outward else Vector((0, 0, 1))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=size, radius2=size * 0.8, depth=0.05,
                              matrix=Matrix.LocRotScale(around(turns, degrees, radius, z),
                                                        normal.to_track_quat("Z", "Y"), None))
    return add(name, bm, "steel", 0)


def clear_building():
    for obj in list(bpy.data.objects):
        if obj.type == "MESH" and not obj.name.startswith("ground"):
            bpy.data.meshes.remove(obj.data)       # removes the object too
        elif obj.name.startswith("glow"):
            bpy.data.lights.remove(obj.data)


# --- a building ---------------------------------------------------------------

@dataclass
class Building:
    name: str               # used for file names
    out: Path               # where the pictures go
    steps: object           # function: quarter turns -> list of (label, function that makes it)
    base_parts: tuple       # parts that stand on the ground, for measuring
    base_height: float
    square_base: bool = False
    directions: tuple = tuple(DIRECTIONS)
    pipes: tuple = ()       # (tile x, tile y, "input" or "output", part name)
    moving: str = None      # name of a part that turns; it becomes its own layer
    frames: int = 1
    loop: float = 0         # how far it turns in one loop, in degrees
    opening: dict = None    # radius and height of the round opening it turns in
    fire_frames: int = 0    # above 0, glow, fire and ground light are rendered as well


def build(building, turns):
    clear_building()
    for _, make in building.steps(turns):
        make()


# --- camera, light, ground ---------------------------------------------------

def sun(name, rotation, energy, shadow):
    data = bpy.data.lights.new(name, "SUN")
    data.energy, data.angle, data.use_shadow = energy, math.radians(2), shadow
    obj = bpy.data.objects.new(name, data)
    obj.rotation_euler = rotation
    bpy.context.scene.collection.objects.link(obj)
    return obj


def setup():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)
    scene = bpy.context.scene
    r = scene.render
    r.resolution_x = r.resolution_y = CANVAS * PX
    r.resolution_percentage = 100
    r.film_transparent = True
    r.image_settings.media_type = "IMAGE"
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"

    cam_data = bpy.data.cameras.new("Camera")
    cam_data.type, cam_data.sensor_fit, cam_data.ortho_scale = "ORTHO", "HORIZONTAL", CANVAS
    cam = bpy.data.objects.new("Camera", cam_data)
    cam.location, cam.rotation_euler = (0, -20, 20), (math.radians(45), 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam

    sun("Sun", (0, -math.radians(SUN_TILT), 0), 4.0, True)
    # The sun shines sideways and misses the side we look at. A weak light from
    # the camera, without shadows, keeps that side from going black.
    sun("Fill", (math.radians(45), 0, 0), 1.2, False)

    world = bpy.data.worlds.new("Sky")
    background = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    background.inputs["Color"].default_value = (0.75, 0.82, 0.9, 1)
    background.inputs["Strength"].default_value = 0.4
    scene.world = world
    return scene, background


def ground_plane():
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30)
    return add("ground", bm, "soil", 0)


# --- rendering ---------------------------------------------------------------

def render_hot(building, shoot, parts, plane):
    """Pictures of light alone: hot parts, fire, and what falls on the ground."""
    bpy.data.objects["Sun"].hide_render = True
    plane.hide_render = True
    for obj in parts:
        obj.visible_camera = True
    lamps = [o for o in bpy.data.objects if o.name.startswith("glow")]
    status = bpy.data.materials.get("light")        # a status light isn't heat
    if status:
        lit = next(n for n in status.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
        usual, lit.default_value = lit.default_value, 0

    def heat(amount):
        set_control("HEAT", amount)
        for lamp in lamps:
            lamp.hide_render = amount == 0
            lamp.data.energy = lamp.data["power"] * amount ** 3

    for name, amount in (("glow-warm", 0.6), ("glow", 1.0)):
        heat(amount)
        shoot(name)

    # Ground light: a pale ground, with the building cut out but still in the way.
    pale = bpy.data.materials.new("pale ground")
    bsdf = next(n for n in pale.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.8, 0.8, 0.8, 1)
    bsdf.inputs["Roughness"].default_value = 1
    soil = plane.data.materials[0]
    plane.data.materials[0] = pale
    plane.hide_render, plane.is_shadow_catcher = False, False
    for obj in parts:
        obj.is_holdout = True
    shoot("ground")
    for obj in parts:
        obj.is_holdout = False
    plane.data.materials[0] = soil
    plane.hide_render, plane.is_shadow_catcher = True, True

    heat(0)
    set_control("FIRE", 1)
    for frame in range(building.fire_frames):
        angle = frame / building.fire_frames * math.tau
        set_control("FIRE_X", 0.55 * math.cos(angle))
        set_control("FIRE_Y", 0.55 * math.sin(angle))
        shoot(f"fire-{frame}", 16)
    set_control("FIRE", 0)
    if status:
        lit.default_value = usual
    bpy.data.objects["Sun"].hide_render = False


def render_all(building):
    raw = building.out / "raw"
    scene, background = setup()
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    raw.mkdir(parents=True, exist_ok=True)
    plane = ground_plane()
    plane.is_shadow_catcher = True
    fill = bpy.data.objects["Fill"]

    def shoot(name, samples=SAMPLES):
        scene.cycles.samples = samples
        scene.render.filepath = str(raw / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    if "--quick" in sys.argv:
        plane.hide_render = True
        facing = option("--quick", "north")
        build(building, DIRECTIONS.index(facing))
        shoot(f"quick-{facing}")
        print("RESULT quick picture in", raw)
        return

    chosen = option("--facing", ",".join(building.directions)).split(",")
    for facing in chosen:
        turns = DIRECTIONS.index(facing)
        build(building, turns)
        parts = [o for o in bpy.data.objects if o.type == "MESH" and o is not plane]
        mover = bpy.data.objects.get(building.moving or "")

        # Body: no ground, and no moving part (that's its own layer).
        plane.hide_render = True
        if mover:
            mover.hide_render = True
        shoot(f"body-{facing}")

        # Moving part: the whole building with it in; make_sheets.py cuts out the opening.
        if mover and turns == 0:
            mover.hide_render = False
            for frame in range(building.frames):
                mover.rotation_euler.z = -frame / building.frames * math.radians(building.loop)
                shoot(f"{building.moving}-{frame}")
            mover.hide_render = True

        # For measuring only: the base alone and each pipe alone.
        masks = [("base", building.base_parts)]
        masks += [(p, (p, f"{p}_flange", f"{p}_collar")) for *_, p in building.pipes]
        for mask, wanted in masks:
            for obj in parts:
                obj.hide_render = obj.name.split(".")[0] not in wanted
            shoot(f"measure-{mask}-{facing}", 8)

        # Shadow: sun only, the building unseen but still casting.
        for obj in parts:
            obj.hide_render, obj.visible_camera = False, False
        plane.hide_render, fill.hide_render = False, True
        background.inputs["Strength"].default_value = 0
        shoot(f"shadow-{facing}")
        if building.fire_frames:
            render_hot(building, shoot, parts, plane)       # sun and sky are off already
        fill.hide_render = False
        background.inputs["Strength"].default_value = 0.4

    layout = {"px_per_tile": PX, "canvas_tiles": CANVAS, "directions": building.directions,
              "moving": building.moving, "frames": building.frames, "opening": building.opening,
              "pipes": building.pipes, "flange_radius": FLANGE_R,
              "base_height": building.base_height, "square_base": building.square_base,
              "fire_frames": building.fire_frames}
    (raw / "layout.json").write_text(json.dumps(layout, indent=2), encoding="utf-8")
    print("RESULT rendered into", raw)


# --- watching ----------------------------------------------------------------

def tile_lines():
    """Lines around the 3x3 tiles, on ground that is 1.414 deeper than wide."""
    for i in range(4):
        at = i - 1.5
        for name, x, y, w, d in (("ground_x", at, 0, 0.03, 3.03), ("ground_y", 0, at, 3.03, 0.03)):
            box(name, 0, x, y, w, d, 0, 0.012, "light", 0)


def watch(building):
    setup()
    bpy.context.preferences.view.show_splash = False
    ground_plane()
    tile_lines()

    def script():
        """Yields how long to pause after each step."""
        window = bpy.context.window_manager.windows[0]
        area = next(a for a in window.screen.areas if a.type == "VIEW_3D")
        space = area.spaces.active
        space.region_3d.view_perspective = "CAMERA"
        space.overlay.show_overlays = False
        space.shading.type = "MATERIAL"
        space.shading.use_scene_lights = space.shading.use_scene_world = True

        def say(text):
            window.workspace.status_text_set(text)
            print("WATCH", text, flush=True)

        say("The green lines mark 3x3 tiles. Building starts in 5 seconds.")
        yield 5
        last = None
        for label, make in building.steps(0):
            if label != last:
                say(f"Adding: {label}")
            make()
            yield 0.5 if label == last else 1.3
            last = label
        for turns, facing in [(DIRECTIONS.index(d), d) for d in building.directions] + [(0, "north")]:
            say(f"Facing {facing}: the parts are laid out again, the camera and sun stay still")
            build(building, turns)
            mover = bpy.data.objects.get(building.moving or "")
            for _ in range(60):
                if mover:
                    mover.rotation_euler.z -= math.radians(6)
                yield 0.04
        if "--screenshot" in sys.argv:
            building.out.mkdir(parents=True, exist_ok=True)
            with bpy.context.temp_override(window=window, area=area):
                bpy.ops.screen.screenshot(filepath=str(building.out / "watch.png"))
        say("Done. Drag with the middle mouse button to look around, scroll to zoom, "
            "Numpad 0 for the game's view. Close without saving.")

    running = script()

    def tick():
        return next(running, None)      # None ends the timer
    bpy.app.timers.register(tick, first_interval=1.0)


def run(building):
    if WATCH:
        watch(building)
    else:
        render_all(building)
