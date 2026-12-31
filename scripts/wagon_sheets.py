"""Put the rendered wagons together, coupled, on track and soil: out/wagons/coupled.png.

Run after wagons.py, from the project folder (needs Pillow):

    python scripts/wagon_sheets.py
"""
import math
from pathlib import Path

from PIL import Image

from finish import finish

HOME = Path(__file__).resolve().parent.parent
RAW = HOME / "out" / "wagons" / "raw"
SPACING = 7 * 64            # pixels between the middles of coupled wagons
CANVAS = 640
SHADOW = 0.5                # about as dark as the game draws them


def load(name):
    return Image.open(RAW / f"{name}.png").convert("RGBA")


def coupled(angle, size):
    """Two wagons in a row on their track, the generator in front."""
    soil = Image.open(HOME / "test-mod/entity-art-test/graphics/photo-soil.png").convert("RGBA")
    scene = soil.resize((max(size),) * 2, Image.LANCZOS).crop((0, 0, *size))
    dx, dy = math.sin(math.radians(angle)) * SPACING, -math.cos(math.radians(angle)) * SPACING

    def put(picture, step):
        at = (round(size[0] / 2 + dx * step - CANVAS / 2), round(size[1] / 2 + dy * step - CANVAS / 2))
        layer = Image.new("RGBA", size)
        layer.paste(picture, at)
        scene.alpha_composite(layer)
    for step in (-1.5, -0.5, 0.5, 1.5):
        put(finish(load(f"track-{angle}")), step)
    wagons = [("roboport", -0.5), ("generator", 0.5)]
    for name, step in wagons:
        shadow = load(f"{name}-{angle}-shadow")
        shadow.putalpha(shadow.getchannel("A").point(lambda a: round(a * SHADOW) if a > 8 else 0))
        put(shadow, step)
    for name, step in sorted(wagons, key=lambda w: dy * w[1]):      # the one further south is in front
        put(finish(load(f"{name}-{angle}-body")), step)
    return scene.convert("RGB")


if __name__ == "__main__":
    east = coupled(90, (1000, 300))
    north = coupled(0, (420, 1150))
    slant = coupled(45, (1000, 840))
    sheet = Image.new("RGB", (1430, 1150), (30, 26, 20))
    sheet.paste(east, (0, 0))
    sheet.paste(slant, (0, 310))
    sheet.paste(north, (1010, 0))
    sheet.save(HOME / "out" / "wagons" / "coupled.png")
    print("RESULT out/wagons/coupled.png")
