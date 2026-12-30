"""Turn a building's raw renders into sprites, a sprite sheet and Lua.

Run after the building's own script, from the project folder (needs Pillow):

    python scripts/make_sheets.py [LOOK] [--building NAME] [--finish [--dirt]]

NAME is test-building unless given. LOOK is only for the test building: worn,
detailed or outline. Reads raw/ in the building's folder in out/, and writes beside it.
--finish also deepens and sharpens the pictures (finish.py), into a folder ending
in -finished. --dirt adds a speckled dirt edge on the ground. It trims empty edges,
joins the frames, writes the Lua, makes preview.png, and measures the result.
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat

from finish import dirt_edge, finish

FINISH = "--finish" in sys.argv
DIRT = FINISH and "--dirt" in sys.argv
words = sys.argv[1:]
NAME = "test-building"
if "--building" in words:
    at = words.index("--building")
    NAME = words[at + 1]
    del words[at:at + 2]
LOOK = next((a for a in words if not a.startswith("--")), "clean")
OUT = Path(__file__).resolve().parent.parent / "out" / (NAME + (f"-{LOOK}" if LOOK != "clean" else ""))
RAW = OUT / "raw"
if FINISH:
    OUT = OUT.with_name(OUT.name + "-finished")
    OUT.mkdir(exist_ok=True)
MOD_PATH = "__entity-art-test__/graphics/"
LINE_LENGTH = 4
SQUASH = math.sqrt(0.5)      # a height or depth of 1 looks 0.707 tall

layout = json.loads((RAW / "layout.json").read_text(encoding="utf-8"))
PX = layout["px_per_tile"]
SIZE = layout["canvas_tiles"] * PX
MID = SIZE // 2
FRAMES = layout["frames"]
MOVING = layout["moving"]
failures = []


def load(name):
    img = Image.open(RAW / f"{name}.png").convert("RGBA")
    return finish(img) if FINISH and name.startswith(("body", MOVING or "body")) else img


def bounds(img, level=0):
    return img.getchannel("A").point(lambda a: 255 * (a > level)).getbbox()


def clear_haze(img, level=8):
    """Shadow renders have a few almost invisible pixels far away. Clear them."""
    img.putalpha(img.getchannel("A").point(lambda a: a if a > level else 0))
    return img


def even(box):
    """Grow a box to an even width and height, so its middle is a whole pixel."""
    x0, y0, x1, y1 = box
    return x0, y0, x1 + (x1 - x0) % 2, y1 + (y1 - y0) % 2


def shift_of(box):
    return ((box[0] + box[2]) / 2 - MID) / PX, ((box[1] + box[3]) / 2 - MID) / PX


def check(what, ok, detail):
    if not ok:
        failures.append(what)
    print(f"{'ok  ' if ok else 'FAIL'} {what}: {detail}")


def near(what, got, want, tolerance=2):
    check(what, all(abs(g - w) <= tolerance for g, w in zip(got, want)),
          f"got {tuple(got)}, expected {tuple(round(w, 1) for w in want)}")


def place(canvas, sprite, shift):
    """Put a sprite where the game would: its middle at the entity's middle plus shift."""
    x = canvas.width // 2 + shift[0] * PX - sprite.width / 2
    y = canvas.height // 2 + shift[1] * PX - sprite.height / 2
    canvas.alpha_composite(sprite, (round(x), round(y)))


def lua(name, box, extra):
    sx, sy = shift_of(box)
    return (f'      {{ filename = "{MOD_PATH}{name}.png", width = {box[2] - box[0]}, '
            f'height = {box[3] - box[1]}, scale = 0.5, shift = {{{sx:g}, {sy:g}}}, {extra} }},')


if MOVING:
    # The moving part: one box around the opening, the same for every frame.
    opening = layout["opening"]
    half_w, half_h = opening["radius"] * PX + 2, opening["radius"] * SQUASH * PX + 2
    centre_y = MID - opening["height"] * SQUASH * PX
    fan_box = even((math.floor(MID - half_w), math.floor(centre_y - half_h),
                    math.ceil(MID + half_w), math.ceil(centre_y + half_h)))
    fw, fh = fan_box[2] - fan_box[0], fan_box[3] - fan_box[1]


def cut_out(picture):
    """The opening, as a rectangle, or as an oval when its corners would show other parts."""
    piece = picture.crop(fan_box)
    if opening.get("round"):
        oval = Image.new("L", (fw * 4, fh * 4))             # drawn large, then shrunk, for a clean edge
        ImageDraw.Draw(oval).ellipse((0, 0, fw * 4 - 1, fh * 4 - 1), fill=255)
        piece.putalpha(ImageChops.multiply(piece.getchannel("A"), oval.resize((fw, fh), Image.LANCZOS)))
    return piece


def flat(piece):
    """Colours on black, so see-through parts don't count in comparisons."""
    return Image.alpha_composite(Image.new("RGBA", piece.size, (0, 0, 0, 255)), piece).convert("RGB")


if MOVING:
    frames = [load(f"{MOVING}-{i}") for i in range(FRAMES)]
    sheet = Image.new("RGBA", (fw * LINE_LENGTH, fh * math.ceil(FRAMES / LINE_LENGTH)))
    for i, frame in enumerate(frames):
        sheet.paste(cut_out(frame), (i % LINE_LENGTH * fw, i // LINE_LENGTH * fh))
    sheet.save(OUT / f"{NAME}-{MOVING}.png")
    first_fan = sheet.crop((0, 0, fw, fh))

lua_lines = ["-- Written by scripts/make_sheets.py", "return {", "  animation = {"]
finished = {}
bodies = {}
for facing in layout["directions"]:
    body, shadow = load(f"body-{facing}"), clear_haze(load(f"shadow-{facing}"))
    bb = bounds(body, 100)                  # the building itself, before any dirt
    if DIRT:
        body = dirt_edge(body, load(f"measure-base-{facing}"))
    bodies[facing] = body
    boxes = {}
    lua_lines.append(f"    {facing} = {{ layers = {{")
    for name, picture in (("", body), ("-shadow", shadow)):
        box = boxes[name] = even(bounds(picture))
        check(f"{facing}{name} clear of the canvas edge",
              min(box[:2]) > 0 and max(box[2:]) < SIZE, f"box {box}")
        picture.crop(box).save(OUT / f"{NAME}-{facing}{name}.png")
    lua_lines += [
        lua(f"{NAME}-{facing}", boxes[""], f"repeat_count = {FRAMES}"),
        *([lua(f"{NAME}-{MOVING}", fan_box, f"frame_count = {FRAMES}, line_length = {LINE_LENGTH}")] if MOVING else []),
        lua(f"{NAME}-{facing}-shadow", boxes["-shadow"],
            f"repeat_count = {FRAMES}, draw_as_shadow = true"),
        "    } },"]

    # Do the finished files plus their shifts rebuild the original picture?
    rebuilt = Image.new("RGBA", (SIZE, SIZE))
    place(rebuilt, Image.open(OUT / f"{NAME}-{facing}.png"), shift_of(boxes[""]))
    check(f"{facing} file and shift rebuild the render",
          not ImageChops.difference(rebuilt, body).getbbox(), "compared every pixel")
    if MOVING:
        place(rebuilt, first_fan, shift_of(fan_box))

    shown = Image.new("RGBA", (SIZE, SIZE))
    place(shown, Image.open(OUT / f"{NAME}-{facing}-shadow.png"), shift_of(boxes["-shadow"]))
    alpha = shown.getchannel("A").point(lambda a: a // 2)      # the game draws shadows see-through
    shown.putalpha(alpha)
    shown.alpha_composite(rebuilt)
    finished[facing] = shown

    # Base and pipe, measured from pictures of those parts alone.
    half = 1.5 * PX
    x0, y0, x1, y1 = bounds(load(f"measure-base-{facing}"), 100)
    if layout.get("square_base", True):
        near(f"{facing} base on its 3x3 tiles", (x0, y0, x1, y1),
             (MID - half, MID - half - layout["base_height"] * SQUASH * PX, MID + half, MID + half))
    else:
        rise = layout["base_height"] * SQUASH * PX      # height shows as further up, as for the slab
        gaps = (x0 - (MID - half), y0 - (MID - half) + rise, MID + half - x1, MID + half - y1)
        check(f"{facing} base inside its 3x3 tiles and near every edge",
              all(-1 <= g <= 14 for g in gaps), f"pixels to spare left, top, right, bottom: {gaps}")
    for dx, dy, _, pipe in layout["pipes"]:
        for _ in range(layout["directions"].index(facing)):
            dx, dy = -dy, dx
        x0, y0, x1, y1 = bounds(load(f"measure-{pipe}-{facing}"), 100)
        r = layout["flange_radius"] * PX
        if dx:
            near(f"{facing} {pipe} end and centre line", (x1 if dx > 0 else x0, (y0 + y1) / 2),
                 (MID + dx * half, MID))
        else:
            near(f"{facing} {pipe} end and centre line", (y1 if dy > 0 else y0, (x0 + x1) / 2),
                 (MID + dy * (half + r * SQUASH), MID))

    # Shadow: black, and only to the right.
    colour = Image.new("RGBA", shadow.size)
    colour.paste(shadow, mask=shadow.getchannel("A").point(lambda a: 255 * (a > 20)))
    brightest = max(c[1] for c in colour.convert("RGB").getextrema())
    sb = bounds(shadow, 100)
    check(f"{facing} shadow black and to the right", brightest <= 3 and sb[2] > bb[2] + 5 and sb[0] >= bb[0] - 2,
          f"brightest {brightest}, x {sb[0]} to {sb[2]}, body x {bb[0]} to {bb[2]}")

if MOVING:
    # One moving layer is shared by all directions, so what surrounds it must match.
    for facing in layout["directions"][1:]:
        difference = ImageChops.difference(flat(cut_out(bodies["north"])), flat(cut_out(bodies[facing])))
        worst = max(c[1] for c in difference.getextrema())
        average = max(ImageStat.Stat(difference).mean)
        check(f"{MOVING} opening looks the same facing {facing}", average <= 1 and worst <= 25,
              f"average difference {average:.2f}, largest {worst}, of 255")

    moves = [max(c[1] for c in ImageChops.difference(frames[i], frames[(i + 1) % FRAMES]).convert("RGB").getextrema())
             for i in range(FRAMES)]
    check(f"every {MOVING} frame differs from the next", min(moves) > 20, f"smallest change {min(moves)} of 255")


# --- hot layers: pictures of light on black, which the game adds on top ---

def light(name):
    """A light picture, with whatever was see-through turned black."""
    img = Image.open(RAW / f"{name}.png").convert("RGBA")
    return Image.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, 255)), img).convert("RGB")


def lit_box(pictures, level=5):
    """One box around everything brighter than level in any of the pictures."""
    boxes = [img.convert("L").point(lambda v: 255 * (v > level)).getbbox() for img in pictures]
    boxes = [b for b in boxes if b]
    return even((min(b[0] for b in boxes), min(b[1] for b in boxes),
                 max(b[2] for b in boxes), max(b[3] for b in boxes)))


hot_lua = []
if layout.get("fire_frames"):
    count = layout["fire_frames"]
    glow, warm, ground = light("glow"), light("glow-warm"), light("ground")
    flames = [light(f"fire-{i}") for i in range(count)]
    fire_box = lit_box(flames)
    w, h = fire_box[2] - fire_box[0], fire_box[3] - fire_box[1]
    per_row = LINE_LENGTH * 2
    sheet = Image.new("RGB", (w * per_row, h * math.ceil(count / per_row)))
    for i, picture in enumerate(flames):
        sheet.paste(picture.crop(fire_box), (i % per_row * w, i // per_row * h))
    sheet.save(OUT / f"{NAME}-fire.png")
    added = 'blend_mode = "additive"'
    layers = [(f"{NAME}-fire", fire_box, f"frame_count = {count}, line_length = {per_row}, animation_speed = 0.33, draw_as_glow = true, {added}")]
    for name, picture, how in (("glow", glow, "draw_as_glow"), ("ground-light", ground, "draw_as_light")):
        box = lit_box([picture])
        picture.crop(box).save(OUT / f"{NAME}-{name}.png")
        layers.append((f"{NAME}-{name}", box, f"repeat_count = {count}, {how} = true, {added}"))
    for name, box, extra in layers:
        hot_lua.append("    { fadeout = true, effect = \"flicker\", animation =\n" + lua(name, box, extra).rstrip(",") + " },")

    # Light must stay on the machine, fade out before the canvas ends, and move.
    solid = bodies["north"].getchannel("A").point(lambda a: 255 * (a > 0)).filter(ImageFilter.MaxFilter(3))
    stray = ImageChops.multiply(glow.convert("L"), ImageChops.invert(solid)).getextrema()[1]
    check("glow stays on the machine", stray <= 8, f"brightest pixel outside it {stray} of 255")
    rim = ground.convert("L")
    rim.paste(0, (2, 2, SIZE - 2, SIZE - 2))
    check("ground light fades before the canvas ends", rim.getextrema()[1] <= 8, f"brightest at the edge {rim.getextrema()[1]} of 255")
    change = [ImageStat.Stat(ImageChops.difference(flames[i], flames[(i + 1) % count]).crop(fire_box)).mean[0] for i in range(count)]
    check("fire moves evenly and loops", min(change) > 1 and max(change) < 3 * min(change),
          f"average change per frame {min(change):.1f} to {max(change):.1f}, last to first {change[-1]:.1f}")

    # Four states for the preview, on the ground colour. Night is only an impression.
    soil = Image.new("RGBA", (SIZE, SIZE), (112, 92, 66, 255))
    soil.alpha_composite(finished["north"])
    cold = soil.convert("RGB")
    burning = ImageChops.add(ImageChops.add(cold, glow), flames[0])
    seen = ImageChops.add(Image.new("RGB", cold.size, (42, 44, 56)), ImageChops.add(ground, glow))
    night = ImageChops.add(ImageChops.add(ImageChops.multiply(cold, seen), glow), flames[0])
    moving = [ImageChops.add(ImageChops.add(cold, glow), f).crop((64, 48, 336, 320)).resize((816, 816), Image.LANCZOS)
              for f in flames]
    moving[0].save(OUT / "preview-fire.gif", save_all=True, append_images=moving[1:], duration=50, loop=0)
    finished = {"cold": cold, "warming up": ImageChops.add(cold, warm), "hot": burning, "hot, at night": night}
    finished = {k: v.convert("RGBA") for k, v in finished.items()}

lua_lines += [
    "  },"]
if hot_lua:
    lua_lines += ["  -- Shown while the machine works. If it burns fuel, also set light_flicker = { color = { 0, 0, 0 } } in its energy_source, or the game lights its whole body at night.", "  working_visualisations = {", *hot_lua, "  },"]
if layout["pipes"]:
    lua_lines += ["  -- The connections in the art. Add the rest of the fluid boxes for the real entity.",
                  "  pipe_connections = {"]
    SIDES = {(0, -1): "north", (1, 0): "east", (0, 1): "south", (-1, 0): "west"}
    for x, y, flow, _ in layout["pipes"]:
        side = SIDES[(x > 0) - (x < 0), (y > 0) - (y < 0)]
        lua_lines.append(f'    {{ flow_direction = "{flow}", position = {{{x}, {y}}}, direction = defines.direction.{side} }},')
    lua_lines.append("  },")
lua_lines.append("}")
(OUT / f"{NAME}.lua").write_text("\n".join(lua_lines) + "\n", encoding="utf-8")

# Preview: the four directions, or the four states of a hot machine, on a drawn tile grid, twice actual size.
preview = Image.new("RGBA", (SIZE * 2, SIZE * 2), (112, 92, 66, 255))
draw = ImageDraw.Draw(preview)
for i in range(0, SIZE * 2 + 1, PX):       # tile edges fall on multiples of 64 plus half a tile
    draw.line((i + PX // 2, 0, i + PX // 2, SIZE * 2), fill=(126, 106, 80, 255))
    draw.line((0, i + PX // 2, SIZE * 2, i + PX // 2), fill=(126, 106, 80, 255))
for i, facing in enumerate(finished):
    corner = (i % 2 * SIZE, i // 2 * SIZE)
    preview.alpha_composite(finished[facing], corner)
    draw.text((corner[0] + 12, corner[1] + 10), facing, fill="white", font_size=20)
preview.resize((SIZE * 3, SIZE * 3), Image.LANCZOS).convert("RGB").save(OUT / "preview.png")

# Before and after: north and south (east and west for the vat, where its welds show), beside the stage before.
KEPT = OUT.parent.parent / "docs" / "pictures"
before = {"worn": KEPT / "1-clean.png", "detailed": KEPT / "2-worn.png", "outline": KEPT / "4-finished.png"}.get(LOOK) if NAME == "test-building" \
    else KEPT / "7-vat-connected.png" if NAME == "mixing-vat" else None
if FINISH and NAME == "test-building" and LOOK != "outline":
    before = RAW.parent / "preview.png"
if before and before.exists():
    half = SIZE * 3 // 2
    left = half if NAME == "mixing-vat" else 0
    pair = Image.new("RGB", (half * 2, half * 2 + 40), (40, 34, 26))
    draw = ImageDraw.Draw(pair)
    for i, (title, path) in enumerate((("Before", before), ("After", OUT / "preview.png"))):
        picture = Image.open(path)
        draw.text((i * half + 12, 8), title, fill="white", font_size=24)
        for row in (0, 1):
            pair.paste(picture.crop((left, row * half, left + half, (row + 1) * half)), (i * half, 40 + row * half))
    pair.save(OUT / "before-after.png")

print("RESULT", "FAILED: " + ", ".join(failures) if failures else "all checks passed")
raise SystemExit(1 if failures else 0)
