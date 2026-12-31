"""Add names to the pictures from blender_tour.py and material_tour.py (needs Pillow).

    python scripts/blender_pictures.py

Reads out/blender-tour and out/material-tour, writes docs/pictures/blender and docs/pictures/materials.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HOME = Path(__file__).resolve().parent.parent
SHOTS = HOME / "out" / "blender-tour"
RENDERS = HOME / "out" / "material-tour"
PICTURES = HOME / "docs" / "pictures"
YELLOW, DARK = (255, 200, 60), (24, 22, 20)


def shot(name, box=None):
    img = Image.open(SHOTS / f"{name}.png").convert("RGB")
    return img.crop(box) if box else img


def label(img, text, at, to=None, frame=None, size=24):
    """A dark tag with its middle at `at`, a line from it to `to`, and a frame around a part of the window."""
    pen = ImageDraw.Draw(img)
    font = ImageFont.truetype("segoeuib.ttf", size)
    if frame:
        pen.rounded_rectangle(frame, 8, outline=YELLOW, width=3)
    if to:
        pen.line([at, to], YELLOW, 3)
        pen.ellipse((to[0] - 6, to[1] - 6, to[0] + 6, to[1] + 6), YELLOW)
    left, upper, right, lower = pen.textbbox(at, text, font, "mm")
    pen.rounded_rectangle((left - 12, upper - 9, right + 12, lower + 9), 8, DARK, YELLOW, 2)
    pen.text(at, text, YELLOW, font, "mm")


def side_by_side(*images):
    out, at = Image.new("RGB", (sum(i.width for i in images) + 8 * (len(images) - 1), images[0].height), DARK), 0
    for img in images:
        out.paste(img, (at, 0))
        at += img.width + 8
    return out


def named(name, text, width):
    """A render with its name on a bar below it."""
    img = Image.open(RENDERS / f"{name}.png").convert("RGB")
    img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    out = Image.new("RGB", (width, img.height + 44), DARK)
    out.paste(img, (0, 0))
    ImageDraw.Draw(out).text((width / 2, img.height + 21), text, YELLOW, ImageFont.truetype("segoeuib.ttf", 22), "mm")
    return out


def screenshots():
    img = shot("window")
    label(img, "1  Your model", (330, 330), (560, 440))
    label(img, "2  How it is shown", (1120, 130), (1318, 58), (1270, 31, 1364, 57))
    label(img, "3  Everything in the scene", (1190, 215), (1404, 140), (1400, 62, 1697, 203))
    label(img, "4  Settings of the thing you picked", (1130, 640), (1404, 600), (1400, 208, 1697, 972))
    label(img, "You can ignore the rest", (700, 860), None)
    yield "window", img

    yield "shape", side_by_side(shot("shape-lines", (200, 230, 1100, 850)), shot("shape-solid", (200, 230, 1100, 850)))

    panel = shot("material-panel", (0, 180, 300, 520)).resize((900, 1020), Image.LANCZOS)
    img = Image.new("RGB", (1500, 1020), DARK)
    img.paste(panel, (0, 0))
    for text, y in (("What colour is it?", 438), ("Is it metal?  0 no, 1 yes", 517), ("Is it rough?  0 mirror, 1 dull", 598)):
        label(img, text, (1210, y), (770, y), size=30)
    yield "material-panel", img

    img = shot("light-and-camera", (330, 25, 1390, 760))
    label(img, "Camera, tilted 45 degrees", (190, 70), (230, 163))
    label(img, "The sun", (610, 205), (450, 262))
    label(img, "The machine", (760, 660), (560, 560))
    yield "light-and-camera", img

    box = (325, 60, 1075, 810)
    yield "render", side_by_side(shot("camera-solid", box), shot("camera-rendered", box))
    yield "nodes", shot("nodes", (90, 180, 1393, 730))


BOARD = (("Teal paint", "Mustard paint", "Red primer", "Dark grey paint", "Casting grey", "Old teal"),
         ("Wagon red", "Wagon yellow", "Engine grey", "Slate", "Bright red", "Rubber"),
         ("Steel", "Dark iron", "Copper", "Dull aluminium", "Pale steel", "Heat-stained metal"))


def materials():
    img = Image.open(RENDERS / "basics.png").convert("RGB")
    for text, x in (("Mirror smooth", 185), ("Smooth", 475), ("Rough", 765), ("Very rough", 1055)):
        label(img, text, (x, 722), size=22)
    label(img, "Paint", (52, 180), size=22)
    label(img, "Metal", (52, 510), size=22)
    yield "basics", img

    steps = ("1  Plain colour", "2  Patches", "3  Rust streaks", "4  Chipped edges", "5  Dirt")
    yield "wear", side_by_side(*(named(f"layer-{n}", text, 380) for n, text in enumerate(steps)))

    img = Image.open(RENDERS / "board.png").convert("RGB")
    for r, row in enumerate(BOARD):
        for c, text in enumerate(row):
            label(img, text, (720 + (c - 2.5) * 232, 275 + r * 264), size=17)
    yield "board", img

    yield "themes", side_by_side(named("theme-space-lab", "Clean plastic and chrome", 480),
                                 named("layer-4", "Our worn paint and steel", 480),
                                 named("theme-wood-and-brass", "Wood, brass and green enamel", 480))


def main():
    for folder, pictures, kind in (("blender", screenshots, "png"), ("materials", materials, "jpg")):
        (PICTURES / folder).mkdir(parents=True, exist_ok=True)
        for name, img in pictures():
            path = PICTURES / folder / f"{name}.{kind}"
            img.save(path, optimize=True, **({"quality": 90} if kind == "jpg" else {}))
            print(f"{folder}/{name:18} {img.size} {path.stat().st_size / 1000:.0f} KB")


if __name__ == "__main__":
    main()
