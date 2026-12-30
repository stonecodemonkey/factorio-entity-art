"""Check our Factorio camera, scale and shadow setup by measuring simple shapes.

Renders four small pictures into out/check/ and compares them with what the
arithmetic predicts. Writes nothing anywhere else. Run it from the project folder:

    blender --background --factory-startup --disable-autoexec --offline-mode
            --python-exit-code 1 --python .claude/skills/factorio-sprites/scripts/check_setup.py
"""
import math
from pathlib import Path

import bpy
import numpy as np

PX_PER_TILE = 64
DEPTH = math.sqrt(2)      # ground depth that fills one tile on screen
SUN_TILT = 39.3           # degrees from straight overhead (one modder's value)
CANVAS_TILES = 6
OUT = Path(__file__).resolve().parents[4] / "out" / "check"

failures = []


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    r = scene.render
    r.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    r.film_transparent = True
    r.resolution_x = r.resolution_y = CANVAS_TILES * PX_PER_TILE
    r.resolution_percentage = 100
    r.image_settings.media_type = "IMAGE"      # must come before file_format
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"

    cam_data = bpy.data.cameras.new("Camera")
    cam_data.type = "ORTHO"
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.ortho_scale = CANVAS_TILES        # canvas width in tiles
    cam = bpy.data.objects.new("Camera", cam_data)
    cam.location = (0, -20, 20)                # south and up, looking at the origin
    cam.rotation_euler = (math.radians(45), 0, 0)
    scene.collection.objects.link(cam)
    scene.camera = cam

    sun_data = bpy.data.lights.new("Sun", "SUN")
    sun_data.energy = 4
    sun_data.angle = math.radians(1)
    sun = bpy.data.objects.new("Sun", sun_data)
    sun.rotation_euler = (0, -math.radians(SUN_TILT), 0)   # light travels right and down
    scene.collection.objects.link(sun)
    return scene


def box(name, size, base_z=0.0):
    x, y, z = (s / 2 for s in size)
    verts = [(sx * x, sy * y, base_z + z + sz * z)
             for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return add(name, verts, faces)


def disc(name, radius, sides=128):
    verts = [(radius * math.cos(i * math.tau / sides), radius * math.sin(i * math.tau / sides), 0)
             for i in range(sides)]
    return add(name, verts, [tuple(range(sides))])


def add(name, verts, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def render(name):
    """Render, then return the picture as rows from the top, values 0 to 1."""
    path = OUT / f"{name}.png"
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(path))
    w, h = img.size
    data = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(data)
    bpy.data.images.remove(img)
    return data.reshape(h, w, 4)[::-1]


def bounds(picture):
    ys, xs = np.nonzero(picture[:, :, 3] > 0.3)
    if not len(xs):
        raise SystemExit("FAIL: the picture is empty")
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def check(what, got, want, tolerance):
    ok = abs(got - want) <= tolerance
    if not ok:
        failures.append(what)
    print(f"CHECK {'ok  ' if ok else 'FAIL'} {what}: got {got:.2f}, expected {want:.2f}")


OUT.mkdir(parents=True, exist_ok=True)
scene = setup()

# 1. A 3x3 footprint made 1.414 deeper fills 192 x 192 pixels, centred.
plate = box("plate", (3, 3 * DEPTH, 0.001))
x0, y0, x1, y1 = bounds(render("plate"))
check("3x3 plate width", x1 - x0, 192, 2)
check("3x3 plate height", y1 - y0, 192, 2)
check("plate centre x", (x0 + x1) / 2, 192, 1)
check("plate centre y", (y0 + y1) / 2, 192, 1)

# 2. The same plate turned 90 degrees does NOT fit its tiles any more.
plate.rotation_euler.z = math.radians(90)
x0, y0, x1, y1 = bounds(render("plate-turned"))
check("turned plate width (too wide)", x1 - x0, 192 * DEPTH, 2)
check("turned plate height (too short)", y1 - y0, 192 / DEPTH, 2)
bpy.data.objects.remove(plate)

# 3. A round lid keeps the 0.707 ratio.
lid = disc("lid", 1.4)
x0, y0, x1, y1 = bounds(render("disc"))
check("disc height / width", (y1 - y0) / (x1 - x0), 1 / DEPTH, 0.01)
bpy.data.objects.remove(lid)

# 4. Shadow only: the post is hidden from the camera but still casts a shadow.
post = box("post", (0.2, 0.2, 2))
post.visible_camera = False
ground = box("ground", (40, 40, 0.001), base_z=-0.001)
ground.is_shadow_catcher = True
picture = render("shadow")
x0, y0, x1, y1 = bounds(picture)
length = 2 * math.tan(math.radians(SUN_TILT)) * PX_PER_TILE
check("shadow reaches right of the post's centre", x1 - 192, length + 0.1 * PX_PER_TILE, 3)
check("shadow stays level (height in pixels)", y1 - y0, 0.2 * PX_PER_TILE / DEPTH, 2)
solid = picture[picture[:, :, 3] > 0.3]
print(f"INFO shadow: darkest alpha {solid[:, 3].max():.2f}, brightest colour {solid[:, :3].max():.2f}")

print("RESULT", "FAILED: " + ", ".join(failures) if failures else "all checks passed")
if failures:
    raise SystemExit(1)
