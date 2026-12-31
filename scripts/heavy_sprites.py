"""Pack the heavy-haul frames into sprite sheets and Lua for the test mod, and check them.

Run from the project folder, after heavy_haul.py with --frames for all three layers (needs Pillow):

    python scripts/heavy_sprites.py [--step 2]

The set for the game: 256 directions each of the beam, the shadow and the half wagon.
--step 2 halves all three: a coarse set for a first try.
Reads out/heavy-haul/frames/. Writes only into trains-mod/entity-art-trains (graphics and art).
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops

from finish import finish

HOME = Path(__file__).resolve().parent.parent
FRAMES = HOME / "out" / "heavy-haul" / "frames"
MOD = HOME / "trains-mod" / "entity-art-trains"
PX, FULL = 64, 512
SHADOW_RIGHT = 1.25         # as in heavy_haul.py
GROUND = 0.20               # the rails lie this far below the points where the game puts a wagon
ACROSS, DOWN = 4, 4
STEP = int(sys.argv[sys.argv.index("--step") + 1]) if "--step" in sys.argv else 1
SMALLER = {"shadow": 2}     # a soft dark shape: half the width and height saves graphics memory
LAYERS = {"beam": STEP * 2, "shadow": STEP * 2,   # the game wants as many shadows as beams
           "half": STEP * 2}


def load(layer, frame):
    img = Image.open(FRAMES / f"{layer}-{frame:03}.png").convert("RGBA")
    if layer != "shadow":
        return finish(img)
    black = Image.new("RGBA", img.size)
    black.putalpha(img.getchannel("A").point(lambda a: a if a > 8 else 0))      # clear almost invisible haze
    return black


def pack(layer):
    pictures = [load(layer, f) for f in range(0, FULL, LAYERS[layer])]
    canvas = pictures[0].width
    together = Image.new("L", (canvas, canvas))
    for img in pictures:
        together = ImageChops.lighter(together, img.getchannel("A"))
    x0, y0, x1, y1 = together.getbbox()
    problem = "a picture touches the edge of the canvas" if min(x0, y0) <= 0 or max(x1, y1) >= canvas else ""
    x1, y1 = x1 + (x1 - x0) % 2, y1 + (y1 - y0) % 2     # an even size, so the middle is a whole pixel
    w, h = x1 - x0, y1 - y0
    small = SMALLER.get(layer, 1)                       # stored smaller, drawn larger
    cell_w, cell_h = w // small, h // small

    stem = "heavy-haul-" + layer
    for old in (MOD / "graphics").glob(stem + "-*.png"):    # a finer set may have left more files
        old.unlink()
    names = []
    for f in range(0, len(pictures), ACROSS * DOWN):
        sheet = Image.new("RGBA", (ACROSS * cell_w, DOWN * cell_h))
        for k, img in enumerate(pictures[f:f + ACROSS * DOWN]):
            sheet.paste(img.crop((x0, y0, x1, y1)).reduce(small), (k % ACROSS * cell_w, k // ACROSS * cell_h))
        names.append(f"{stem}-{len(names) + 1}.png")
        sheet.save(MOD / "graphics" / names[-1], compress_level=9)

    if layer == "beam":
        icon = pictures[round(len(pictures) * 55 / 360)]
        icon = icon.crop(icon.getbbox())
        icon.thumbnail((64, 64), Image.LANCZOS)
        square = Image.new("RGBA", (64, 64))
        square.paste(icon, ((64 - icon.width) // 2, (64 - icon.height) // 2))
        square.save(MOD / "graphics" / "heavy-haul-icon.png")

    dx = ((x0 + x1) / 2 - canvas / 2) / PX + (SHADOW_RIGHT if layer == "shadow" else 0)
    dy = ((y0 + y1) / 2 - canvas / 2) / PX + GROUND
    files = "".join(f'      "__entity-art-trains__/graphics/{n}",\n' for n in names)
    lua = (f"    direction_count = {len(pictures)},\n"
           + ("    draw_as_shadow = true,\n" if layer == "shadow" else "")
           + ("    allow_low_quality_rotation = true,\n" if layer != "half" else "")
           + f"    width = {cell_w},\n    height = {cell_h},\n    scale = {0.5 * small:g},\n    shift = {{ {dx:.4f}, {dy:.4f} }},\n"
           f"    line_length = {ACROSS},\n    lines_per_file = {DOWN},\n"
           "    priority = \"very-low\",\n    usage = \"train\",\n    dice = 4,\n"
           f"    filenames = {{\n{files}    }},\n")
    size = sum((MOD / "graphics" / n).stat().st_size for n in names) / 1e6
    return layer, lua, f"{stem}: {len(pictures)} pictures of {cell_w}x{cell_h} in {len(names)} files, {size:.1f} MB", problem


def main():
    missing = [f"{layer}-{f:03}" for layer, step in LAYERS.items() for f in range(0, FULL, step)
               if not (FRAMES / f"{layer}-{f:03}.png").exists()]
    if missing:
        sys.exit(f"{len(missing)} pictures are missing, such as {missing[0]}")
    made, bad = {}, False
    with ProcessPoolExecutor(3) as pool:
        for layer, lua, note, problem in pool.map(pack, LAYERS):
            made[layer] = lua
            bad = bad or bool(problem)
            print(f"PROBLEM {problem} in {note}" if problem else "ok " + note)
    text = "-- Written by scripts/heavy_sprites.py. Frames are evenly spaced on the ground, as the game expects.\nreturn {\n"
    for name, layers in (("beam", ("beam", "shadow")), ("half", ("half",))):
        text += f"  {name} = {{ layers = {{\n" + "".join("  {\n" + made[layer] + "  },\n" for layer in layers) + "  } },\n"
    (MOD / "art" / "heavy-haul.lua").write_text(text + "}\n", encoding="utf-8", newline="\n")
    sys.exit(bad)


if __name__ == "__main__":
    main()
