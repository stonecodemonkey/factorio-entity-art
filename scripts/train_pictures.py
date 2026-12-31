"""Make the pictures for the train story, docs/pictures/trains/*.jpg and trains.gif, and the mod's thumbnail.

Run from the project folder, after wagon_sprites.py and heavy_sprites.py (needs Pillow):

    python scripts/train_pictures.py [--still]

--still leaves out the animation. Reads our own renders in out/ and the sprites in trains-mod; none
of the game's art. The wagons in the animation are placed by the rules measured in the game (docs/heavy-haul.md).
"""
import math
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

HOME = Path(__file__).resolve().parent.parent
MOD = HOME / "trains-mod" / "entity-art-trains"
PICTURES = HOME / "docs" / "pictures" / "trains"
DARK = (30, 28, 24)
PX = 64                             # pixels in a tile, in the sprites

# --- stills: crops of older pictures, side by side or stacked ---


def old(path, box=None):
    img = Image.open(HOME / "out" / path).convert("RGB")
    return img.crop(box) if box else img


def top(path):
    img = old(path)
    return img.crop((0, 0, img.width, img.height // 2))


def join(images, across, size):
    """Bring the pictures to one height (or width) and put them in a row (or a column)."""
    done = [i.resize((round(i.width * size / i.height), size) if across else (size, round(i.height * size / i.width)), Image.LANCZOS)
            for i in images]
    w = sum(i.width for i in done) + 8 * (len(done) - 1) if across else size
    h = size if across else sum(i.height for i in done) + 8 * (len(done) - 1)
    out, at = Image.new("RGB", (w, h), DARK), 0
    for i in done:
        out.paste(i, (at, 0) if across else (0, at))
        at += (i.width if across else i.height) + 8
    return out


def stills():
    yield "1-first-try", old("wagons/close.png")
    yield "2-roboport", old("wagons/roboport-before-after.png")
    yield "3-turbine", old("wagons/slant.png")
    yield "4-blocks", old("wagons/blocks.png")
    yield "5-wheels", old("wagons/wheels-before-after.png")
    yield "6-pair", old("wagons/coupled.png")
    yield "7-diesel", join([old("heavy-haul/v1/side.png"), top("heavy-haul/v3/side.png"), top("heavy-haul/side.png")], False, 1300)
    yield "8-pivot", join([old("heavy-haul/v3/angles.png", (0, 440, 370, 810)), old("heavy-haul/pivot.png")], True, 700)
    yield "9-engine", join([old(f"heavy-haul/{v}corner.png") for v in ("v2/", "v3/", "")], True, 560)
    yield "10-directions", old("heavy-haul/in-place.png")
    yield "11-shadows", old("heavy-haul/shadow-sizes.png")


# --- the animation: the three wagons on an oval ---

SIDE, RADIUS = 10, 11               # the oval, in tiles
SCALE, WIDE, HIGH = 22, 37, 28      # pixels in a tile, and the size of the picture in tiles
MIDDLE = 0                          # which y is in the middle of the picture
FRAMES, WAIT = 90, 70               # pictures in one round, and milliseconds for each
# body, wheels, distance between its two points on the track
TRAIN = (("wagon-roboport", "wagon-wheels", 4), ("wagon-generator", "wagon-wheels", 4), ("heavy-haul-beam", "heavy-haul-half", 14))
GAP = 3                             # from one wagon's point to the next wagon's


def length():
    return 2 * SIDE + math.tau * RADIUS


def track(s):
    """The place after s tiles, clockwise from the top left, and the heading there."""
    s %= length()
    half, bend = SIDE / 2, math.pi * RADIUS
    if s < SIDE:
        return s - half, -RADIUS, math.pi / 2
    if s < SIDE + bend:
        a = (s - SIDE) / RADIUS
        return half + RADIUS * math.sin(a), -RADIUS * math.cos(a), math.pi / 2 + a
    x, y, heading = track(s - SIDE - bend)
    return -x, -y, heading + math.pi


def behind(s, distance):
    """The point on the track that lies this far behind s, in a straight line."""
    x, y, _ = track(s)
    low, high = distance, distance * 1.6
    for _ in range(30):
        mid = (low + high) / 2
        if math.dist((x, y), track(s - mid)[:2]) < distance:
            low = mid
        else:
            high = mid
    return s - low


@lru_cache(None)
def layer(stem):
    """Size, shift and number of pictures, from the Lua that the game reads."""
    lua = (MOD / "art" / ("wagons.lua" if stem.startswith("wagon") else "heavy-haul.lua")).read_text(encoding="utf-8")
    text = next(t for t in lua.split("direction_count")[1:] if f"/{stem}-1.png" in t)
    number = {k: float(re.search(k + r" = ([\d.]+)", text)[1]) for k in ("width", "height", "scale", "line_length", "lines_per_file")}
    number["count"] = int(re.match(r" = (\d+)", text)[1])
    number["half"] = "back_equals_front" in text
    number["shift"] = [float(v) for v in re.search(r"shift = \{ (\S+), (\S+) \}", text).groups()]
    return number


@lru_cache(None)
def sheet(stem, number):
    return Image.open(MOD / "graphics" / f"{stem}-{number}.png").convert("RGBA")


@lru_cache(None)
def sprite(stem, index):
    of = layer(stem)
    w, h, across, down = (int(of[k]) for k in ("width", "height", "line_length", "lines_per_file"))
    n, k = divmod(index, across * down)
    img = sheet(stem, n + 1).crop((k % across * w, k // across * h, (k % across + 1) * w, (k // across + 1) * h))
    small = SCALE * of["scale"] * 2 / PX
    img = img.resize((round(w * small), round(h * small)), Image.LANCZOS)
    if "shadow" in stem:
        img.putalpha(img.getchannel("A").point(lambda a: a // 2))
    return img


def draw(img, stem, x, y, heading):
    of = layer(stem)
    turn = math.atan2(math.sin(heading), math.cos(heading) / math.sqrt(0.5)) / math.tau % 1     # as the frames are spaced
    steps = of["count"] * (2 if of["half"] else 1)
    picture = sprite(stem, round(turn * steps) % of["count"])
    left = (x + of["shift"][0] + WIDE / 2) * SCALE - picture.width / 2
    upper = (y - MIDDLE + of["shift"][1] + HIGH / 2) * SCALE - picture.height / 2
    img.alpha_composite(picture, (round(left), round(upper)))


def lift(heading):
    return 0.25 * abs(math.sin(heading))        # the game draws wheels this much higher


def ground():
    soil = Image.open(HOME / "test-mod/entity-art-test/graphics/photo-soil.png").convert("RGB")
    size = (WIDE * SCALE, HIGH * SCALE)
    img = soil.crop((0, 0, 1024, min(704, 1024 * HIGH // WIDE))).resize(size, Image.LANCZOS).resize((size[0] * 2, size[1] * 2))
    pen = ImageDraw.Draw(img)
    unit = SCALE * 2

    def spot(s, side, up=0.0):
        x, y, h = track(s)
        return ((x + side * math.cos(h) + WIDE / 2) * unit, (y + side * math.sin(h) - MIDDLE + 0.20 - lift(h) - up + HIGH / 2) * unit)

    ties = round(length())
    for n in range(ties):
        s = n * length() / ties
        pen.line([spot(s, -0.95), spot(s, 0.95)], (58, 34, 30), round(unit * 0.36))
        pen.line([spot(s, -0.95, 0.04), spot(s, 0.95, 0.04)], (84, 48, 42), round(unit * 0.28))
    for side in (-0.57, 0.57):
        points = [spot(n * length() / 400, side) for n in range(401)]
        pen.line(points, (44, 42, 40), round(unit * 0.17), "curve")
        pen.line([(x, y - 2) for x, y in points], (140, 136, 128), round(unit * 0.09), "curve")
    return img.resize(size, Image.LANCZOS).convert("RGBA")


def picture(n):
    img, s, bodies, wheels = ground(), n * length() / FRAMES, [], []
    for body, wheel, apart in TRAIN:
        rear = behind(s, apart)
        (x1, y1, h1), (x2, y2, h2) = track(s), track(rear)
        x, y, heading = (x1 + x2) / 2, (y1 + y2) / 2, math.atan2(x1 - x2, y2 - y1)
        reach = apart / 2 * (1 - 0.142 * abs(math.cos(heading)))
        for way, h in ((1, h1), (-1, h2)):          # the coupling points away from the wagon's middle
            wheels.append((wheel, x + way * reach * math.sin(heading), y - way * reach * math.cos(heading) - lift(heading),
                           h + (math.pi if way > 0 else 0)))
        bodies.append((body, x, y, heading))
        s = behind(rear, GAP)
    for body, x, y, heading in bodies:
        draw(img, "heavy-haul-shadow" if body == "heavy-haul-beam" else body + "-shadow", x, y, heading)
    for part in sorted(wheels, key=lambda w: w[2]) + sorted(bodies, key=lambda b: b[2]):
        draw(img, *part)
    return img.convert("RGB")


def banner():
    """The three wagons on a straight, from the side. Runs in a process of its own, because it changes the view."""
    global SIDE, SCALE, WIDE, HIGH, MIDDLE
    SIDE, SCALE, WIDE, HIGH, MIDDLE = 60, 40, 35, 6, -RADIUS - 1
    return picture(FRAMES * (30 + 14.9) / length())


def main():
    PICTURES.mkdir(parents=True, exist_ok=True)
    for name, img in stills():
        if img.width > 1400:
            img = img.resize((1400, round(img.height * 1400 / img.width)), Image.LANCZOS)
        img.save(PICTURES / f"{name}.jpg", quality=86)
    with ProcessPoolExecutor(1) as pool:
        pool.submit(banner).result().save(PICTURES / "all-three.jpg", quality=88)
    old("wagons/slant.png", (45, 0, 1155, 1110)).resize((144, 144), Image.LANCZOS).save(MOD / "thumbnail.png")    # for the mod list
    if "--still" not in sys.argv:
        with ProcessPoolExecutor(8) as pool:
            frames = list(pool.map(picture, range(FRAMES), chunksize=6))
        palette = frames[0].quantize(128)
        frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
        frames[0].save(PICTURES / "trains.gif", save_all=True, append_images=frames[1:], duration=WAIT, loop=0, optimize=True)
    for f in sorted(PICTURES.iterdir()):
        print(f"{f.name:22} {f.stat().st_size / 1000:6.0f} KB")


if __name__ == "__main__":
    main()
