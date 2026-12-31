"""Take the screenshots of Blender's own window for the pages about its ideas.

    BLENDER --factory-startup --disable-autoexec --offline-mode --window-geometry 60 40 1700 1050
            --python scripts/blender_tour.py

Not with --background: a window opens, changes by itself for about a minute, and closes.
Don't click in it. It builds the simple test machine, and writes only into out/blender-tour.
"""
import math
import os
import sys
import traceback
from pathlib import Path

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv += ["--", "--look", "worn"]
import kit

caught = []
kit.run = caught.append             # test_building.py hands over its building here, instead of rendering it
import test_building  # noqa: F401

OUT = kit.OUT / "blender-tour"
VIEW = Euler((math.radians(62), 0, math.radians(32)))      # from the front right, a little above


def lay_out(mat):
    """Our materials are wired by a script, all in one spot. Spread the boxes out, in one named frame for each layer."""
    tree, nodes = mat.node_tree, list(mat.node_tree.nodes)
    ends = [n for n in nodes if n.type in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL")]
    made = [n for n in nodes if n not in ends]              # in the order that worn() makes them
    at = {}
    for i, n in enumerate(made):
        at.setdefault(n.type, []).append(i)
    mixes, corners = at["MIX"], at["AMBIENT_OCCLUSION"]
    starts = [("Position and noise", 0), ("Find the edges", at["BEVEL"][0]), ("Find the corners", corners[0]),
              ("1. Patchy colour", corners[1] + 2), ("2. Rust streaks", mixes[1] + 1), ("3. Rust and chips", mixes[2] + 1),
              ("4. Dirt", mixes[4] + 1), ("Metal and roughness", mixes[5] + 1), ("Dents", at["BUMP"][0])]
    colours = [(.25, .25, .28), (.22, .30, .36), (.22, .30, .36), (.12, .34, .33), (.42, .20, .09), (.45, .33, .16),
               (.20, .15, .11), (.33, .33, .36), (.25, .25, .28)]
    places = [(0, 0), (0, -1), (0, -2), (1, 0), (1, -1), (1, -2), (2.5, 0), (2.5, -1), (2.5, -2)]
    for k, (label, start) in enumerate(starts):
        group = made[start:starts[k + 1][1] if k + 1 < len(starts) else len(made)]
        depth = {}
        for n in group:                                     # a box goes to the right of the boxes it gets something from
            before = [depth[l.from_node] for i in n.inputs for l in i.links if l.from_node in depth]
            depth[n] = max(before, default=-1) + 1
        frame = tree.nodes.new("NodeFrame")
        frame.label, frame.label_size, frame.use_custom_color, frame.color = label, 64, True, colours[k]
        rows = {}
        for n in group:
            row = rows[depth[n]] = rows.get(depth[n], -1) + 1
            n.parent, n.hide = frame, True
            n.location = (places[k][0] * 1050 + depth[n] * 205, places[k][1] * 700 - row * 75)
    for n in ends:
        n.location = (4300 + (330 if n.type == "OUTPUT_MATERIAL" else 0), -450)
    for n in tree.nodes:
        n.select = False
    tree.nodes.active = None


def plain_material():
    mat = bpy.data.materials.new("plain paint")
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.07, 0.30, 0.33, 1)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.6
    return mat


def script():
    """Yields how long to wait after each step, so that Blender can draw it."""
    OUT.mkdir(parents=True, exist_ok=True)
    scene, _ = kit.setup()
    soil = kit.ground_plane()
    kit.WORN = False                            # plain materials first: their panel shows simple numbers
    kit.build(caught[0], 0)
    body = bpy.data.objects["body"]
    for obj in bpy.data.objects:
        obj.select_set(obj is body)
    bpy.context.view_layer.objects.active = body

    window = bpy.context.window_manager.windows[0]
    find = lambda kind: next(a for a in window.screen.areas if a.type == kind)
    area = find("VIEW_3D")
    space = area.spaces.active
    look = space.region_3d

    def shoot(name, of=None):
        if of:
            with bpy.context.temp_override(window=window, area=of):
                bpy.ops.screen.screenshot_area(filepath=str(OUT / f"{name}.png"), check_existing=False)
        else:
            with bpy.context.temp_override(window=window):
                bpy.ops.screen.screenshot(filepath=str(OUT / f"{name}.png"), check_existing=False)
        print("RESULT", name, flush=True)

    def stand(distance, at=(0, 0, 0.5), turn=VIEW):
        look.view_perspective = "PERSP"
        look.view_rotation, look.view_location, look.view_distance = turn.to_quaternion(), Vector(at), distance

    # The whole window
    body.data.materials[0] = plain_material()
    find("PROPERTIES").spaces.active.context = "MATERIAL"
    space.shading.type = "MATERIAL"
    space.shading.use_scene_lights = space.shading.use_scene_world = True
    stand(8.5)
    yield 9
    shoot("window")
    shoot("material-panel", find("PROPERTIES"))

    # The shape: lines, then a solid
    body.select_set(False)
    bpy.context.view_layer.objects.active = None
    stand(6.5)
    soil.hide_viewport = True
    space.overlay.show_cursor = False
    space.shading.type = "WIREFRAME"
    yield 2
    shoot("shape-lines", area)
    space.shading.type = "SOLID"
    yield 2
    shoot("shape-solid", area)

    # Where the light and the camera are
    camera, light = scene.camera, bpy.data.objects["Sun"]
    camera.data.display_size = 2.2
    camera.location = (0, -5.5, 5.5)                # closer, along the same line: without perspective it sees the same
    light.location = (-3.5, 0.6, 4.5)               # a sun works the same from anywhere: this is only its mark
    stand(13, (0, -2.4, 2.5), Euler((math.radians(80), 0, math.radians(68))))
    yield 2
    shoot("light-and-camera", area)

    # Through the camera: solid, then rendered with the worn materials
    look.view_perspective, look.view_camera_zoom = "CAMERA", 22
    space.overlay.show_extras = space.overlay.show_floor = space.overlay.show_axis_x = space.overlay.show_axis_y = False
    yield 2
    shoot("camera-solid", area)
    for mat in list(bpy.data.materials):
        if mat.name != "soil":
            bpy.data.materials.remove(mat)
    kit.WORN = True
    kit.build(caught[0], 0)
    body = bpy.data.objects["body"]
    soil.hide_viewport = False
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.preview_samples = 48
    space.shading.type = "RENDERED"
    yield 20
    shoot("camera-rendered", area)
    space.shading.type = "SOLID"

    # The boxes and wires behind the worn paint
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    lay_out(body.data.materials[0])
    area.type = "NODE_EDITOR"
    area.ui_type = "ShaderNodeTree"
    area.spaces.active.shader_type = "OBJECT"
    area.spaces.active.show_region_ui = False
    yield 2
    region = next(r for r in area.regions if r.type == "WINDOW")
    with bpy.context.temp_override(window=window, area=area, region=region):
        bpy.ops.node.view_all()
    yield 2
    shoot("nodes", area)


def main():
    view = bpy.context.preferences.view
    view.show_splash, view.ui_scale = False, 1.15
    running = script()

    def tick():
        try:
            return next(running)
        except StopIteration:
            print("RESULT done", flush=True)
        except Exception:
            traceback.print_exc()
        sys.stdout.flush()
        os._exit(0)             # close our own Blender, without asking to save

    bpy.app.timers.register(tick, first_interval=2.0)


main()
