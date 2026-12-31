"""Pack the wagon frames into sprite sheets and Lua for the test mod, and check them.

Run from the project folder, after wagons.py with --frames for all three (needs Pillow):

    python scripts/wagon_sprites.py

Reads out/wagons/frames/. Writes only into trains-mod/entity-art-trains (graphics and art).
Each sheet holds 32 pictures, 4 across and 8 down, as the game's own wagon sheets do.
"""
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops

from finish import finish

HOME = Path(__file__).resolve().parent.parent
FRAMES = HOME / "out" / "wagons" / "frames"
MOD = HOME / "trains-mod" / "entity-art-trains"
CANVAS, PX = 640, 64
ACROSS, DOWN = 4, 8
# Moves the pictures, in tiles (x, y). The game's own wheels hang 0.2 below the point where the
# game puts them, and the deck sits high enough to show them turn (the user's choice of three).
# The shadow falls further to the right because the wagon stands higher than in the render.
MOVE = {"body": (0, -0.35), "shadow": (0.30, 0.10), "wheels": (0, 0.20)}
# pictures, degrees they cover, layers. The same numbers as COUNTS in wagons.py.
KINDS = {
    "roboport": (128, 180, ("body", "shadow")),
    "generator": (256, 360, ("body", "shadow")),
    "wheels": (256, 360, ("body",)),
}


def load(name, frame, layer):
    img = Image.open(FRAMES / f"{name}-{frame:03}-{layer}.png").convert("RGBA")
    if layer == "body":
        return finish(img)
    alpha = img.getchannel("A").point(lambda a: a if a > 8 else 0)      # clear almost invisible haze
    black = Image.new("RGBA", img.size)
    black.putalpha(alpha)
    return black


def lean(img):
    """Which way a long shape points on the screen, in degrees from north, 0 to 180."""
    alpha = img.getchannel("A").resize((CANVAS // 4, CANVAS // 4)).tobytes()
    points = [(i % (CANVAS // 4), i // (CANVAS // 4)) for i, a in enumerate(alpha) if a > 128]
    n = len(points)
    mx, my = sum(p[0] for p in points) / n, sum(p[1] for p in points) / n
    xx = sum((x - mx) ** 2 for x, _ in points)
    yy = sum((y - my) ** 2 for _, y in points)
    xy = sum((x - mx) * (y - my) for x, y in points)
    return (math.degrees(0.5 * math.atan2(2 * xy, xx - yy)) + 90) % 180


def pack(job):
    name, layer = job
    count, turn, _ = KINDS[name]
    pictures = [load(name, i, layer) for i in range(count)]

    # One box for all pictures, with an even size, so the middle is a whole pixel.
    together = Image.new("L", (CANVAS, CANVAS))
    for img in pictures:
        together = ImageChops.lighter(together, img.getchannel("A"))
    x0, y0, x1, y1 = together.getbbox()
    problems = []
    if min(x0, y0) <= 0 or max(x1, y1) >= CANVAS:
        problems.append("a picture touches the edge of the canvas")
    x1, y1 = x1 + (x1 - x0) % 2, y1 + (y1 - y0) % 2
    w, h = x1 - x0, y1 - y0

    # Does each wagon point where the game will expect it?
    worst = 0
    if layer == "body" and name != "wheels":
        for i, img in enumerate(pictures):
            ground = math.radians(i * turn / count)
            want = math.degrees(math.atan2(math.sin(ground), math.cos(ground) * math.sqrt(0.5))) % 180
            off = abs((lean(img) - want + 90) % 180 - 90)
            worst = max(worst, off)
        if worst > 4:
            problems.append(f"a picture points {worst:.1f} degrees the wrong way")

    stem = f"wagon-{name}" + ("-shadow" if layer == "shadow" else "")
    per_file = ACROSS * DOWN
    for f in range(count // per_file):
        sheet = Image.new("RGBA", (ACROSS * w, DOWN * h))
        for k, img in enumerate(pictures[f * per_file:(f + 1) * per_file]):
            sheet.paste(img.crop((x0, y0, x1, y1)), (k % ACROSS * w, k // ACROSS * h))
        sheet.save(MOD / "graphics" / f"{stem}-{f + 1}.png", optimize=True)

    if layer == "body" and name != "wheels":            # an icon from one picture
        icon = pictures[round(count * 55 / turn)]
        icon = icon.crop(icon.getbbox())
        icon.thumbnail((64, 64), Image.LANCZOS)
        square = Image.new("RGBA", (64, 64))
        square.paste(icon, ((64 - icon.width) // 2, (64 - icon.height) // 2))
        square.save(MOD / "graphics" / f"wagon-{name}-icon.png")

    dx, dy = MOVE["wheels" if name == "wheels" else layer]
    files = "".join(f'      "__entity-art-trains__/graphics/{stem}-{f + 1}.png",\n' for f in range(count // per_file))
    lua = (f"    direction_count = {count},\n"
           + ("    back_equals_front = true,\n" if turn == 180 else "")
           + ("    draw_as_shadow = true,\n" if layer == "shadow" else "")
           + ("    allow_low_quality_rotation = true,\n" if name != "wheels" else "")
           + f"    width = {w},\n    height = {h},\n    scale = 0.5,\n"
           f"    shift = {{ {((x0 + x1) / 2 - CANVAS / 2) / PX + dx:.4f}, {((y0 + y1) / 2 - CANVAS / 2) / PX + dy:.4f} }},\n"
           f"    line_length = {ACROSS},\n    lines_per_file = {DOWN},\n"
           "    priority = \"very-low\",\n    usage = \"train\",\n    dice = 4,\n"
           f"    filenames = {{\n{files}    }},\n")
    size = sum((MOD / "graphics" / f"{stem}-{f + 1}.png").stat().st_size for f in range(count // per_file)) / 1e6
    note = f"{stem}: {count} pictures of {w}x{h}, {size:.1f} MB" + (f", worst lean {worst:.1f} degrees off" if worst else "")
    return name, layer, lua, note, problems


def main():
    missing = [f"{n}-{i:03}-{layer}" for n, (count, _, layers) in KINDS.items() for layer in layers
               for i in range(count) if not (FRAMES / f"{n}-{i:03}-{layer}.png").exists()]
    if missing:
        sys.exit(f"{len(missing)} pictures are missing, such as {missing[0]}")
    jobs = [(name, layer) for name, (_, _, layers) in KINDS.items() for layer in layers]
    bad = False
    made = {}
    with ProcessPoolExecutor(len(jobs)) as pool:
        for name, layer, lua, note, problems in pool.map(pack, jobs):
            made.setdefault(name, []).append(lua)
            print(("PROBLEM " + "; ".join(problems) + " in " if problems else "ok ") + note)
            bad = bad or bool(problems)
    text = "-- Written by scripts/wagon_sprites.py. Frames are evenly spaced on the ground, as the game expects.\nreturn {\n"
    for name, layers in made.items():
        text += f"  {name} = {{ layers = {{\n" + "".join("  {\n" + lua + "  },\n" for lua in layers) + "  } },\n"
    (MOD / "art" / "wagons.lua").write_text(text + "}\n", encoding="utf-8", newline="\n")
    sys.exit(bad)


if __name__ == "__main__":
    main()
