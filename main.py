#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot proudly hoists its first sourdough.

Deterministic Pillow-only illustration. Writes entry.png (1024x1024)
into $MAKEFUN_OUTPUT_DIR, or ./out when the variable is unset.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

# Palette -----------------------------------------------------------------
INK = (62, 42, 36)
WALL_TOP = (255, 231, 194)
WALL_BOT = (222, 158, 104)
WOOD = (154, 96, 55)
WOOD_DARK = (110, 64, 36)
WOOD_LIGHT = (196, 138, 82)
TEAL = (94, 168, 164)
TEAL_DARK = (52, 116, 118)
TEAL_LIGHT = (158, 214, 205)
FACE = (43, 58, 66)
CREAM = (255, 248, 231)
FLOUR = (255, 253, 247)
APRON = (250, 240, 218)
RED = (196, 74, 62)
AMBER = (255, 190, 64)
CRUST = (205, 130, 55)
CRUST_DARK = (160, 88, 36)
CRUST_LIGHT = (238, 178, 96)
SCORE = (250, 224, 170)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def thick_line(d, pts, fill, width):
    d.line(pts, fill=fill, width=width, joint="curve")
    for x, y in (pts[0], pts[-1]):
        ellipse(d, x, y, width // 2, width // 2, fill=fill)


def speckles(d, rng, box, count, rmin=2, rmax=6, colour=FLOUR):
    x0, y0, x1, y1 = box
    for _ in range(count):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y1)
        r = rng.uniform(rmin, rmax)
        ellipse(d, x, y, r, r * 0.75, fill=colour)


def flour_blob(d, cx, cy, r, rng):
    """An irregular white flour patch made of overlapping ellipses."""
    for _ in range(7):
        ox = rng.uniform(-r * 0.7, r * 0.7)
        oy = rng.uniform(-r * 0.35, r * 0.35)
        rr = rng.uniform(r * 0.35, r * 0.65)
        ellipse(d, cx + ox, cy + oy, rr, rr * 0.62, fill=FLOUR)


def background(d, rng):
    # Warm wall gradient.
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(WALL_TOP, WALL_BOT, y / H))
    # Faint kitchen tiles.
    for y in range(60, 820, 92):
        d.line([(0, y), (W, y)], fill=(238, 196, 150), width=3)
    for x in range(46, W, 128):
        d.line([(x, 0), (x, 820)], fill=(240, 202, 158), width=3)

    # Window, morning light (left).
    d.rounded_rectangle([58, 84, 268, 352], 26, fill=(255, 214, 140),
                        outline=WOOD_DARK, width=10)
    d.rounded_rectangle([78, 104, 248, 332], 18, fill=(255, 238, 186))
    ellipse(d, 118, 158, 34, 34, fill=(255, 196, 84))          # sun
    ellipse(d, 196, 150, 44, 20, fill=(255, 250, 232))         # cloud
    ellipse(d, 222, 138, 30, 18, fill=(255, 250, 232))
    hill = [(78, 332)] + [(78 + i * 10, 332 - 46 * math.sin(i / 17 * math.pi)
                           - 14 * math.sin(i / 17 * 2 * math.pi))
                          for i in range(18)] + [(248, 332)]
    d.polygon(hill, fill=(233, 170, 105))                      # hills
    d.line([(163, 92), (163, 344)], fill=WOOD_DARK, width=8)
    d.line([(64, 218), (262, 218)], fill=WOOD_DARK, width=8)
    # Curtains.
    d.polygon([(58, 84), (112, 84), (96, 210), (58, 250)], fill=RED)
    d.polygon([(268, 84), (214, 84), (230, 210), (268, 250)], fill=RED)

    # Shelf with jars (right).
    d.rounded_rectangle([742, 262, 972, 284], 8, fill=WOOD,
                        outline=WOOD_DARK, width=5)
    jars = [(772, 196, 52, 66, (244, 196, 110)),
            (838, 178, 58, 84, (214, 120, 84)),
            (910, 202, 50, 60, (168, 196, 140))]
    for x, y, w, h, colour in jars:
        d.rounded_rectangle([x, y, x + w, y + h], 12, fill=colour,
                            outline=WOOD_DARK, width=5)
        d.rounded_rectangle([x + 4, y - 14, x + w - 4, y + 4], 6,
                            fill=WOOD_DARK)
        d.line([(x + 12, y + 16), (x + 12, y + h - 14)],
               fill=(255, 240, 210), width=6)
    # Hanging utensils under the shelf.
    for x in (786, 856, 926):
        d.line([(x, 284), (x, 322)], fill=INK, width=5)
    ellipse(d, 786, 346, 20, 26, outline=INK, width=6)         # ladle
    d.rounded_rectangle([842, 322, 870, 376], 8, outline=INK, width=6)
    d.polygon([(912, 322), (940, 322), (934, 380), (918, 380)],
              outline=INK, width=6)

    # Pendant lamps.
    for cx in (330, 700):
        d.line([(cx, 0), (cx, 66)], fill=INK, width=6)
        d.polygon([(cx - 52, 118), (cx + 52, 118), (cx + 22, 62),
                   (cx - 22, 62)], fill=RED, outline=INK, width=5)
        ellipse(d, cx, 126, 26, 14, fill=(255, 224, 140))

    # Counter top + front.
    d.rectangle([0, 836, W, H], fill=WOOD)
    d.rectangle([0, 836, W, 866], fill=WOOD_LIGHT)
    d.line([(0, 866), (W, 866)], fill=WOOD_DARK, width=6)
    for x in range(90, W, 180):
        d.line([(x, 872), (x, H)], fill=WOOD_DARK, width=5)
    for _ in range(26):                                        # wood grain
        y = rng.uniform(884, 1006)
        x = rng.uniform(0, 900)
        d.line([(x, y), (x + rng.uniform(50, 120), y)],
               fill=(132, 80, 44), width=3)


def flour_sack(d, rng):
    """Tipped-over flour sack, bottom left, spilling its contents."""
    # Spilled pile first so the sack sits in it.
    ellipse(d, 205, 928, 150, 34, fill=FLOUR)
    ellipse(d, 150, 912, 90, 28, fill=FLOUR)
    speckles(d, rng, (40, 880, 380, 960), 60, 2, 6)
    # Sack body, squat and leaning, with stitched seams.
    d.polygon([(92, 920), (78, 768), (104, 706), (150, 682),
               (224, 678), (266, 714), (280, 786), (274, 920)],
              fill=(232, 214, 178), outline=(150, 122, 84), width=7)
    for sx in (108, 258):
        for y in range(730, 906, 26):
            d.line([(sx, y), (sx, y + 13)], fill=(170, 140, 96), width=4)
    # Rolled-open mouth with flour heaped inside.
    ellipse(d, 183, 684, 78, 30, fill=(198, 168, 122),
            outline=(150, 122, 84), width=6)
    ellipse(d, 183, 676, 62, 24, fill=FLOUR)
    flour_blob(d, 150, 668, 34, rng)
    flour_blob(d, 222, 672, 28, rng)
    # Label + wheat sprig.
    d.rounded_rectangle([122, 758, 246, 856], 14, fill=CREAM,
                        outline=(150, 122, 84), width=5)
    label = "FLOUR"
    f = font(34)
    tw = d.textlength(label, font=f)
    d.text((184 - tw / 2, 768), label, font=f, fill=(150, 96, 48))
    for i in range(4):                                         # wheat
        y = 852 - i * 11
        d.line([(184, y), (168, y - 12)], fill=(198, 150, 70), width=5)
        d.line([(184, y), (200, y - 12)], fill=(198, 150, 70), width=5)
    # Dust everywhere except across the label, so FLOUR stays readable.
    speckles(d, rng, (92, 700, 276, 750), 26, 2, 6)
    speckles(d, rng, (92, 862, 276, 914), 22, 2, 6)


def robot(d, rng):
    cx = 512
    # Antenna with a flour blob on top.
    d.line([(cx, 196), (cx, 140)], fill=TEAL_DARK, width=12)
    ellipse(d, cx, 132, 24, 24, fill=RED, outline=INK, width=5)
    flour_blob(d, cx + 8, 116, 26, rng)

    # Ear knobs.
    for ex in (332, 692):
        ellipse(d, ex, 340, 34, 44, fill=TEAL_DARK, outline=INK, width=6)
        ellipse(d, ex, 340, 15, 20, fill=AMBER, outline=INK, width=4)

    # Body (behind the board/loaf).
    d.rounded_rectangle([366, 472, 658, 892], 64, fill=TEAL,
                        outline=INK, width=8)
    d.rounded_rectangle([386, 492, 638, 560], 40, fill=TEAL_LIGHT)

    # Apron: straps, bib, pocket, flour smears.
    d.polygon([(428, 500), (596, 500), (632, 892), (392, 892)],
              fill=APRON, outline=INK, width=7)
    d.line([(452, 500), (486, 452)], fill=APRON, width=26)
    d.line([(452, 500), (486, 452)], fill=INK, width=3)
    d.line([(572, 500), (538, 452)], fill=APRON, width=26)
    d.rounded_rectangle([462, 776, 562, 856], 16, fill=(244, 228, 196),
                        outline=INK, width=5)
    # Little red heart on the pocket.
    ellipse(d, 496, 806, 15, 15, fill=RED)
    ellipse(d, 528, 806, 15, 15, fill=RED)
    d.polygon([(483, 812), (541, 812), (512, 846)], fill=RED)
    flour_blob(d, 452, 600, 52, rng)
    flour_blob(d, 580, 668, 44, rng)
    flour_blob(d, 500, 742, 58, rng)
    speckles(d, rng, (404, 512, 622, 884), 150, 2, 7)

    # Head.
    d.rounded_rectangle([342, 190, 682, 478], 84, fill=TEAL,
                        outline=INK, width=9)
    d.rounded_rectangle([366, 210, 658, 292], 60, fill=TEAL_LIGHT)
    # Face plate.
    d.rounded_rectangle([384, 238, 640, 444], 66, fill=FACE,
                        outline=INK, width=6)

    # The one glowing eye, squinting with pride: a slanted upper lid
    # pressing down and a lower lid pushed up by the grin.
    ellipse(d, cx, 336, 106, 82, fill=(255, 214, 110))         # glow halo
    ellipse(d, cx, 336, 90, 68, fill=CREAM, outline=INK, width=6)
    ellipse(d, cx + 12, 344, 42, 42, fill=AMBER, outline=INK, width=5)
    ellipse(d, cx + 16, 346, 20, 20, fill=INK)
    ellipse(d, cx + 4, 330, 10, 10, fill=(255, 255, 255))
    # Slanted proud eyelid (lower on the outer side = smug squint).
    d.polygon([(cx - 94, 300), (cx + 94, 268), (cx + 94, 240),
               (cx - 94, 240)], fill=FACE)
    d.line([(cx - 94, 300), (cx + 94, 268)], fill=INK, width=9)
    # Lower lid rising in a happy squint.
    d.arc([cx - 90, 322, cx + 90, 430], 25, 155, fill=INK, width=8)
    # Raised brow above the lid, smug and delighted.
    d.arc([cx - 84, 226, cx + 84, 302], 205, 335, fill=AMBER, width=11)
    # Proud little smirk + rosy cheek lights.
    d.arc([cx - 40, 384, cx + 56, 440], 15, 150, fill=AMBER, width=9)
    ellipse(d, 428, 398, 24, 14, fill=(255, 140, 120))
    ellipse(d, 596, 398, 24, 14, fill=(255, 140, 120))

    # Flour dusted all over the face and head.
    flour_blob(d, 406, 262, 32, rng)
    flour_blob(d, 622, 276, 28, rng)
    flour_blob(d, 402, 420, 24, rng)
    flour_blob(d, 430, 204, 46, rng)
    flour_blob(d, 592, 198, 38, rng)
    speckles(d, rng, (356, 200, 668, 468), 130, 2, 6)


def arms_and_board(d, rng):
    # Segmented arms reaching out and up to hoist the board.
    for side in (-1, 1):
        shoulder = (512 + side * 142, 556)
        elbow = (512 + side * 306, 648)
        hand = (512 + side * 330, 724)
        thick_line(d, [shoulder, elbow, hand], INK, 58)
        thick_line(d, [shoulder, elbow, hand], TEAL, 42)
        ellipse(d, elbow[0], elbow[1], 34, 34, fill=TEAL_DARK,
                outline=INK, width=6)
        ellipse(d, elbow[0], elbow[1], 13, 13, fill=AMBER)
        speckles(d, rng,
                 (min(shoulder[0], hand[0]) - 20, 548,
                  max(shoulder[0], hand[0]) + 20, 726), 26, 2, 5)

    # Wooden board, tilted by the loaf's weight, ends clear of the hands.
    d.polygon([(224, 706), (800, 730), (800, 764), (224, 740)],
              fill=WOOD_DARK, outline=INK, width=6)
    d.polygon([(224, 688), (800, 712), (800, 732), (224, 708)],
              fill=WOOD_LIGHT, outline=INK, width=6)
    for i in range(3):
        y = 696 + i * 8
        d.line([(252, y), (772, y + 20)], fill=WOOD, width=3)
    speckles(d, rng, (240, 684, 786, 718), 70, 2, 6)

    # Mitten hands gripping the board ends, out where they can be seen.
    for side in (-1, 1):
        hx, hy = 512 + side * 330, 732
        ellipse(d, hx, hy, 46, 38, fill=TEAL, outline=INK, width=7)
        for f in (-1, 0, 1):
            d.line([(hx + f * 20, hy - 26), (hx + f * 20, hy + 6)],
                   fill=INK, width=5)
        flour_blob(d, hx, hy - 8, 26, rng)


def loaf(d, rng):
    """The hilariously lopsided sourdough: proud peak, sagging right side.

    The left crown rises high while the right side slumps down and droops
    past the board's edge, as if about to slide off entirely.
    """
    # Soft shadow on the board.
    ellipse(d, 516, 702, 246, 24, fill=(120, 74, 40))

    # Main body: tall bulge on the left, long droop sliding right/down.
    body = [
        (286, 690), (272, 606), (296, 536), (356, 492), (440, 470),
        (516, 486), (584, 524), (656, 568), (728, 618), (782, 664),
        (800, 716), (772, 750), (706, 738), (612, 720), (496, 716),
        (392, 708), (314, 700),
    ]
    d.polygon(body, fill=CRUST, outline=CRUST_DARK, width=8)
    # Round the silhouette with matching crust ellipses.
    ellipse(d, 414, 574, 142, 102, fill=CRUST)
    ellipse(d, 596, 618, 148, 80, fill=CRUST)
    ellipse(d, 742, 686, 62, 56, fill=CRUST)          # drooping tip
    # Re-outline so the peak and the sag both read clearly.
    d.arc([268, 464, 572, 718], 118, 302, fill=CRUST_DARK, width=8)
    d.arc([648, 596, 806, 756], -52, 128, fill=CRUST_DARK, width=8)
    d.line([(300, 696), (700, 724)], fill=CRUST_DARK, width=7)

    # Baked shading: golden crown, warmer belly, no hard base band.
    ellipse(d, 424, 536, 126, 56, fill=CRUST_LIGHT)
    ellipse(d, 604, 592, 100, 42, fill=CRUST_LIGHT)
    ellipse(d, 470, 656, 168, 40, fill=(219, 152, 74))

    # Scoring slashes opening pale along the proud left crown.
    for x, y in ((356, 542), (440, 518), (524, 528)):
        d.arc([x - 60, y - 36, x + 60, y + 54], 198, 338,
              fill=SCORE, width=18)
        d.arc([x - 60, y - 43, x + 60, y + 47], 198, 338,
              fill=CRUST_DARK, width=4)
    # One sad little slash on the sagging side.
    d.arc([618, 578, 722, 656], 205, 322, fill=SCORE, width=14)

    # Flour dusting + crust freckles.
    flour_blob(d, 414, 500, 40, rng)
    flour_blob(d, 552, 534, 30, rng)
    speckles(d, rng, (296, 496, 782, 716), 90, 2, 5, colour=SCORE)
    speckles(d, rng, (296, 520, 782, 722), 60, 2, 4, colour=CRUST_DARK)


def foreground(d, rng):
    # Small bowl on the counter (right), rolling pin in front of it.
    d.pieslice([742, 742, 902, 872], 0, 180, fill=RED, outline=INK, width=6)
    ellipse(d, 822, 806, 80, 18, fill=(232, 120, 104), outline=INK, width=5)
    ellipse(d, 822, 802, 58, 13, fill=FLOUR)
    thick_line(d, [(724, 928), (918, 902)], INK, 42)
    thick_line(d, [(724, 928), (918, 902)], WOOD_LIGHT, 34)
    thick_line(d, [(696, 932), (728, 928)], WOOD_DARK, 18)
    thick_line(d, [(914, 902), (948, 898)], WOOD_DARK, 18)
    speckles(d, rng, (736, 896, 910, 934), 24, 2, 5)

    # Small flour puffs near the robot: evidence of the battle.
    for cx, cy, r in ((268, 486, 26), (762, 470, 28), (846, 612, 22),
                      (196, 618, 20)):
        flour_blob(d, cx, cy, r, rng)
    speckles(d, rng, (120, 240, 904, 736), 110, 2, 5)


def main():
    rng = random.Random(20261217)
    img = Image.new("RGB", (W, H), WALL_TOP)
    d = ImageDraw.Draw(img)
    background(d, rng)
    flour_sack(d, rng)
    robot(d, rng)
    arms_and_board(d, rng)
    loaf(d, rng)
    foreground(d, rng)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "./out")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, "PNG", optimize=True)
    print(f"wrote {path} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
