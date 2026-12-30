"""Copy the finished sprites and their Lua into the test mod, and make its icons.

Run from the project folder, after make_sheets.py for both buildings:

    python scripts/update_test_mod.py

Writes only inside test-mod/entity-art-test. Needs Pillow.
"""
import shutil
from pathlib import Path

from PIL import Image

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
