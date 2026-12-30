"""Copy the finished sprites and their Lua into the test mod, and make its icons and photo soil.

Run from the project folder, after make_sheets.py for both buildings:

    python scripts/update_test_mod.py

Writes only inside test-mod/entity-art-test. Needs Pillow.
"""
import random
import shutil
from pathlib import Path

from PIL import Image, ImageChops

HOME = Path(__file__).resolve().parent.parent
MOD = HOME / "test-mod" / "entity-art-test"

for name in ("mixing-vat", "hot-furnace"):
    made = HOME / "out" / f"{name}-finished"
    shutil.copy2(made / f"{name}.lua", MOD / "art")
    sprites = sorted(made.glob(f"{name}-*.png"))
    for sprite in sprites:
        shutil.copy2(sprite, MOD / "graphics")

    # The icon is the north picture, made to fit 64x64.
    icon = Image.open(made / f"{name}-north.png").convert("RGBA")
    stirrer = made / f"{name}-stirrer.png"
    if stirrer.exists():        # its first frame, put where the Lua puts it
        frame = Image.open(stirrer).convert("RGBA").crop((0, 0, 124, 90))
        layer = Image.new("RGBA", icon.size)
        layer.paste(frame, ((icon.width - 124) // 2, (icon.height - 90) // 2 - 46))
        icon.alpha_composite(layer)
    icon.thumbnail((64, 64), Image.LANCZOS)
    square = Image.new("RGBA", (64, 64))
    square.paste(icon, ((64 - icon.width) // 2, (64 - icon.height) // 2))
    square.save(MOD / "graphics" / f"{name}-icon.png")
    print(name, len(sprites), "sprites, 1 icon, 1 Lua file")

# Soil for the photo scene, so its pictures hold none of the game's art: 16x11 tiles of our own noise.
WIDE, HIGH = 1024, 704
soil = Image.new("RGB", (WIDE, HIGH), (104, 84, 59))
random.seed(1)
for size, strength in ((160, 0.10), (48, 0.10), (12, 0.10), (3, 0.13), (1, 0.10)):
    small = Image.new("L", (WIDE // size + 2, HIGH // size + 2))
    small.putdata([random.randrange(256) for _ in range(small.width * small.height)])
    noise = small.resize((small.width * size, small.height * size), Image.BICUBIC).crop((0, 0, WIDE, HIGH))
    # Lighter and darker by the same amount, around the middle grey.
    low, high = 1 - strength, 1 + strength
    shade = noise.point(lambda v: round(128 * (low + (high - low) * v / 255)))
    soil = ImageChops.multiply(soil, Image.merge("RGB", (shade,) * 3)).point(lambda v: min(255, round(v * 255 / 128)))
soil.quantize(48, dither=Image.Dither.NONE).save(MOD / "graphics" / "photo-soil.png")
print("soil for the photo scene")
