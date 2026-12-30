"""Finish a render as an artist would by hand: deeper darks, more contrast, sharper.

Used by make_sheets.py with --finish. Works on whole renders, before trimming, so
the body and the fan are treated alike and still fit together. Shadows are left alone.

dirt_edge() adds a thinning scatter of dark specks where the base meets the ground.
"""
import random

from PIL import Image, ImageChops, ImageFilter

DARKEN = 1.13           # above 1 darkens the darker half most
BRIGHTEN = 1.06         # then lifts everything a little, so highlights come back
LOCAL = (7, 0.30)       # contrast between neighbouring parts: radius in pixels, amount
SHARPEN = (0.9, 0.75)   # crisp edges: radius in pixels, amount

DIRT = (26, 19, 12)     # colour of the specks
DIRT_REACH = 7          # roughly how far they spread, in pixels


def stronger(img, radius, amount):
    """Push every pixel away from the blurred picture around it."""
    # RGBa is colour multiplied by transparency. Blurring that way keeps the empty
    # background from leaking in and drawing a bright line around the building.
    blurred = img.convert("RGBa").filter(ImageFilter.GaussianBlur(radius)).convert("RGBA")
    return Image.blend(blurred.convert("RGB"), img.convert("RGB"), 1 + amount)


def finish(img):
    alpha = img.getchannel("A")
    curve = [min(255, round(255 * (v / 255) ** DARKEN * BRIGHTEN)) for v in range(256)]
    out = img.convert("RGB").point(curve * 3)
    for step in (LOCAL, SHARPEN):
        out.putalpha(alpha)
        out = stronger(out, *step)
    out.putalpha(alpha)
    return out


def noise(size, cell, seed):
    """Random grey values. A cell above 1 makes soft blotches that size."""
    rng = random.Random(seed)
    small = (size[0] // cell + 2, size[1] // cell + 2)
    img = Image.new("L", small)
    img.putdata([rng.randrange(256) for _ in range(small[0] * small[1])])
    return img.resize((small[0] * cell, small[1] * cell), Image.BICUBIC).crop((0, 0, *size)) if cell > 1 \
        else img.crop((0, 0, *size))


def dirt_edge(img, footprint):
    """Put specks under img, around the parts in footprint (a render of the base alone).

    Using the base, not the whole building, keeps dirt off the air around the roof.
    """
    base = footprint.getchannel("A").point(lambda a: 255 * (a > 100))
    grown = base.filter(ImageFilter.MaxFilter(DIRT_REACH // 2 * 2 + 1))
    nearness = grown.filter(ImageFilter.GaussianBlur(DIRT_REACH * 0.6))
    blotches = noise(img.size, 11, 1).point(lambda v: 90 + v * 165 // 255)
    chance = ImageChops.multiply(nearness, blotches)
    # A speck appears where the chance beats a random value, and is stronger close in.
    specks = ImageChops.subtract(chance, noise(img.size, 1, 2)).point(lambda v: 255 * (v > 0))
    strength = nearness.point(lambda v: v * 200 // 255)
    alpha = ImageChops.multiply(specks, strength)
    soft = nearness.point(lambda v: max(0, v - 90) * 110 // 165)     # a faint stain under the specks
    ground = Image.new("RGBA", img.size, DIRT)
    ground.putalpha(ImageChops.lighter(alpha, soft))
    ground.alpha_composite(img)
    return ground
