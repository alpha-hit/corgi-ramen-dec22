#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity -- one square picture.

Three original concepts were drafted in-session; only the sharpest is drawn:

1. CHOSEN -- "Houston, the Noodle Is in Orbit". A corgi in a bubble helmet
   floats sideways, eyes shut in bliss, slurping one endless noodle. The
   strand leaves the floating bowl, loops right around a tiny Earth like a
   Saturn ring, and still reaches his mouth. A halved egg, a narutomaki
   swirl and broth droplets drift past as minor planets. One joke, readable
   at thumbnail size: zero gravity turned lunch into an orbit.
2. Rejected -- "Zero-G Slurp Physics". Noodles escaping the bowl form a
   DNA double helix the corgi chases with chopsticks. Clever, but the helix
   reads as decoration and the chase needs a second look.
3. Rejected -- "Ramen Rain". The bowl tips upside down and a perfect sphere
   of broth floats free with the corgi's reflection in it. Pretty, but the
   reflection is a rendering trick a judge cannot see at small size, and
   nothing is actually being slurped.

Drawn deterministically with PIL at 2x supersampling, downscaled to one
1024x1024 PNG. No external assets, no network, fixed seed for the stars.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default: current directory).
"""

import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor
W = H = 1024

# Palette -- deep space against poster-warm corgi and ramen colours.
SPACE_TOP = (7, 12, 38)
SPACE_BOT = (24, 22, 66)
NEBULA_A = (52, 38, 104)
NEBULA_B = (18, 74, 96)
STAR = (255, 248, 220)
INK = (24, 20, 44)
CORGI = (238, 140, 54)
CORGI_D = (196, 96, 30)
CREAM = (255, 240, 214)
PINK = (244, 130, 145)
SUIT = (240, 244, 248)
SUIT_SH = (196, 208, 224)
TEAL = (20, 170, 178)
TEAL_D = (12, 116, 130)
RED = (214, 48, 64)
RED_D = (158, 28, 46)
BROTH = (250, 190, 84)
NOODLE = (252, 214, 120)
NOODLE_D = (226, 168, 72)
EGG_W = (255, 250, 238)
YOLK = (250, 166, 36)
GREEN = (74, 190, 96)
EARTH = (52, 132, 220)
EARTH_L = (74, 196, 120)
GLASS = (190, 230, 250)
BANNER = (10, 14, 40)
CAPTION = (255, 236, 190)


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size * S)
    return ImageFont.load_default(size=size * S)


def sc(box):
    return [v * S for v in box]


def ellipse(d, box, **kw):
    d.ellipse(sc(box), **kw)


def line(d, pts, **kw):
    d.line([(x * S, y * S) for x, y in pts], **kw)


def poly(d, pts, **kw):
    d.polygon([(x * S, y * S) for x, y in pts], **kw)


def rrect(d, box, radius, **kw):
    d.rounded_rectangle(sc(box), radius=radius * S, **kw)


def arc(d, box, start, end, **kw):
    d.arc(sc(box), start, end, **kw)


def noodle_curve(d, pts, width=13, color=NOODLE, edge=NOODLE_D):
    """A fat noodle stamped as overlapping discs: dark edge, pale body.

    Stamping discs avoids the tick marks a dense polyline joint leaves
    at supersampled widths.
    """
    dense = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(1, int(math.hypot(x1 - x0, y1 - y0) / 3))
        for i in range(steps):
            dense.append((x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps))
    dense.append(pts[-1])
    for col, r in ((edge, (width + 5) / 2), (color, width / 2)):
        for x, y in dense:
            ellipse(d, (x - r, y - r, x + r, y + r), fill=col)


def bezier(p0, p1, p2, n=90):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def wave(x0, y0, x1, y1, amp, waves, n=90, phase=0.0):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t + amp * math.sin(phase + t * waves * 2 * math.pi) * math.sin(t * math.pi)
        pts.append((x, y))
    return pts


def background(img, d):
    for y in range(H):
        t = y / H
        c = tuple(int(SPACE_TOP[i] + (SPACE_BOT[i] - SPACE_TOP[i]) * t) for i in range(3))
        d.line([(0, y * S), (W * S, y * S)], fill=c, width=S)
    # Nebula washes (soft stacked ellipses on an overlay).
    overlay = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for box, col, alpha in (
        ((-260, -140, 520, 360), NEBULA_A, 90),
        ((560, 420, 1240, 900), NEBULA_B, 70),
        ((120, 620, 700, 1040), NEBULA_A, 55),
    ):
        od.ellipse(sc(box), fill=col + (alpha,))
    img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img)
    rng = random.Random(20261222)
    for _ in range(240):
        x, y = rng.uniform(0, W), rng.uniform(0, 900)
        r = rng.choice((1.2, 1.8, 2.6, 3.6))
        ellipse(d, (x - r, y - r, x + r, y + r), fill=STAR)
    for x, y, r in ((120, 120, 15), (930, 96, 18), (860, 640, 13), (70, 700, 12), (520, 70, 11)):
        line(d, [(x - r, y), (x + r, y)], fill=STAR, width=3 * S)
        line(d, [(x, y - r), (x, y + r)], fill=STAR, width=3 * S)
        ellipse(d, (x - 3, y - 3, x + 3, y + 3), fill=(255, 255, 255))
    return d


def earth(d, cx, cy, r):
    """Tiny Earth whose ring is one escaping noodle."""
    # Back half of the noodle ring first, planet over it, front half last.
    ring = []
    for i in range(121):
        a = math.pi + i / 120 * math.pi
        ring.append((cx + (r + 58) * math.cos(a), cy + (r * 0.34 + 16) * math.sin(a) - 4))
    noodle_curve(d, ring, width=11)
    ellipse(d, (cx - r, cy - r, cx + r, cy + r), fill=EARTH, outline=INK, width=5 * S)
    for box in (
        (cx - r * 0.72, cy - r * 0.55, cx - r * 0.05, cy - r * 0.05),
        (cx + r * 0.05, cy + r * 0.12, cx + r * 0.78, cy + r * 0.68),
        (cx - r * 0.55, cy + r * 0.38, cx - r * 0.02, cy + r * 0.82),
        (cx + r * 0.30, cy - r * 0.78, cx + r * 0.82, cy - r * 0.34),
    ):
        ellipse(d, box, fill=EARTH_L)
    ellipse(d, (cx - r * 0.62, cy - r * 0.78, cx - r * 0.10, cy - r * 0.38), fill=(255, 255, 255))
    front = []
    for i in range(121):
        a = i / 120 * math.pi
        front.append((cx + (r + 58) * math.cos(a), cy + (r * 0.34 + 16) * math.sin(a) - 4))
    noodle_curve(d, front, width=11)
    return (cx - r - 58, cy - 4)  # where the ring strand leaves, heading left


def bowl(d, cx, cy):
    """Floating ramen bowl; returns the broth surface centre."""
    # Chopsticks lifting a noodle bundle, tips up-right.
    line(d, [(cx + 26, cy - 58), (cx + 168, cy - 196)], fill=(120, 72, 36), width=11 * S)
    line(d, [(cx + 58, cy - 44), (cx + 196, cy - 168)], fill=(150, 94, 48), width=11 * S)
    for k in range(3):
        x = cx + 78 + k * 42
        top = cy - 158 + (k % 2) * 14
        loop = [(x + 46 * t, top + (cy - 96 - top) * math.sin(t * math.pi))
                for t in (i / 40 for i in range(41))]
        noodle_curve(d, loop, width=9)
    # Bowl body: a wide half-disc with a foot ring.
    poly(d, [(cx - 168, cy), (cx + 168, cy), (cx + 118, cy + 108), (cx - 118, cy + 108)], fill=RED)
    arc(d, (cx - 168, cy - 84, cx + 168, cy + 84), 0, 180, fill=RED, width=8 * S)
    ellipse(d, (cx - 168, cy - 84, cx + 168, cy + 84), fill=BROTH, outline=INK, width=6 * S)
    # Redraw the lower bowl over the broth ellipse's bottom half.
    d.pieslice(sc((cx - 168, cy - 84, cx + 168, cy + 196)), 0, 180, fill=RED)
    line(d, [(cx - 168, cy), (cx + 168, cy)], fill=INK, width=5 * S)
    # White wave pattern on the bowl.
    for i, wx in enumerate(range(cx - 128, cx + 110, 42)):
        arc(d, (wx, cy + 44 + (i % 2) * 26, wx + 44, cy + 82 + (i % 2) * 26), 180, 360,
            fill=(255, 226, 220), width=6 * S)
    # Broth surface details: noodle swirls, egg, narutomaki, spring onion.
    ellipse(d, (cx - 168, cy - 84, cx + 168, cy + 30), fill=BROTH)
    arc(d, (cx - 168, cy - 84, cx + 168, cy + 30), 180, 360, fill=INK, width=6 * S)
    for k in range(4):
        noodle_curve(d, wave(cx - 130 + k * 18, cy - 44 + k * 13, cx + 40 + k * 22, cy - 52 + k * 14,
                             8, 3.0, phase=k * 1.7), width=9)
    # Halved egg.
    ellipse(d, (cx + 62, cy - 78, cx + 146, cy - 16), fill=EGG_W, outline=INK, width=4 * S)
    ellipse(d, (cx + 86, cy - 64, cx + 124, cy - 30), fill=YOLK, outline=(214, 124, 20), width=3 * S)
    # Narutomaki swirl.
    ellipse(d, (cx - 100, cy - 72, cx - 42, cy - 18), fill=(255, 246, 248), outline=INK, width=4 * S)
    spiral = []
    for i in range(61):
        a = i / 60 * 4.4 * math.pi
        rr = 3 + i / 60 * 17
        spiral.append((cx - 71 + rr * math.cos(a), cy - 45 + rr * 0.82 * math.sin(a)))
    line(d, spiral, fill=PINK, width=6 * S, joint="curve")
    for gx, gy in ((cx - 30, cy - 66), (cx + 18, cy - 34), (cx - 66, cy - 24), (cx - 104, cy - 70)):
        ellipse(d, (gx - 10, gy - 7, gx + 10, gy + 7), outline=GREEN, width=5 * S)
    return cx, cy - 40


def corgi(d):
    """Sideways-floating corgi astronaut, head right, slurping rightwards.

    Returns the mouth point the noodle strand must reach.
    """
    # Backpack with two little tanks, behind the body (left).
    rrect(d, (118, 356, 232, 566), 34, fill=TEAL_D, outline=INK, width=6 * S)
    rrect(d, (138, 380, 176, 540), 18, fill=TEAL, outline=INK, width=4 * S)
    rrect(d, (186, 380, 218, 540), 15, fill=(250, 196, 64), outline=INK, width=4 * S)
    # Air hose curving from the pack up to the helmet rim.
    hose = wave(216, 392, 448, 540, 42, 0.7)
    line(d, hose, fill=INK, width=19 * S, joint="curve")
    line(d, hose, fill=SUIT_SH, width=13 * S, joint="curve")

    # Tail stub and back leg paddling in the void.
    ellipse(d, (196, 470, 268, 540), fill=CORGI, outline=INK, width=5 * S)
    ellipse(d, (216, 488, 258, 528), fill=CREAM)
    poly(d, [(286, 566), (352, 566), (366, 660), (300, 676)], fill=SUIT, outline=INK, width=5 * S)
    ellipse(d, (288, 640, 380, 700), fill=CORGI, outline=INK, width=5 * S)
    ellipse(d, (330, 656, 376, 692), fill=CREAM)

    # Long orange corgi body in an open white suit vest, cream belly showing
    # (a plain white oval read as a spaceship, not a dog).
    ellipse(d, (210, 380, 560, 610), fill=CORGI, outline=INK, width=6 * S)
    ellipse(d, (258, 452, 540, 606), fill=CREAM)
    ellipse(d, (222, 392, 428, 602), fill=SUIT, outline=INK, width=5 * S)
    ellipse(d, (262, 452, 540, 606), fill=CREAM)
    rrect(d, (300, 470, 424, 562), 20, fill=SUIT_SH, outline=INK, width=5 * S)
    for i, col in enumerate((RED, TEAL, (250, 196, 64))):
        ellipse(d, (320 + i * 36, 488, 346 + i * 36, 514), fill=col, outline=INK, width=3 * S)
    rrect(d, (320, 524, 404, 550), 8, fill=(18, 40, 66))
    line(d, [(330, 537), (350, 528), (364, 542), (392, 531)], fill=(120, 255, 190), width=4 * S)
    line(d, [(238, 560), (540, 548)], fill=TEAL, width=20 * S)
    rrect(d, (372, 536, 420, 578), 8, fill=(250, 196, 64), outline=INK, width=4 * S)
    ellipse(d, (208, 536, 284, 612), fill=CORGI, outline=INK, width=5 * S)
    ellipse(d, (226, 556, 270, 600), fill=CREAM)
    # Mission patch: a tiny noodle bowl.
    ellipse(d, (282, 408, 352, 478), fill=(18, 40, 66), outline=(250, 196, 64), width=5 * S)
    arc(d, (297, 425, 337, 457), 0, 180, fill=RED, width=9 * S)
    noodle_curve(d, wave(301, 431, 335, 427, 4, 2), width=5)

    # Front leg reaching toward the bowl, paw open.
    poly(d, [(500, 520), (566, 500), (640, 566), (588, 620)], fill=SUIT, outline=INK, width=5 * S)
    ellipse(d, (584, 548, 676, 632), fill=CORGI, outline=INK, width=5 * S)
    for tx in (612, 636, 658):
        line(d, [(tx, 566), (tx - 2, 592)], fill=CORGI_D, width=5 * S)
    ellipse(d, (606, 592, 652, 624), fill=PINK)

    # Head: big ears first (they poke up inside the helmet).
    poly(d, [(452, 372), (470, 196), (556, 322)], fill=CORGI, outline=INK, width=6 * S)
    poly(d, [(482, 340), (488, 242), (530, 320)], fill=PINK)
    poly(d, [(548, 340), (610, 182), (652, 338)], fill=CORGI, outline=INK, width=6 * S)
    poly(d, [(576, 322), (608, 232), (630, 322)], fill=PINK)
    # Face: orange dome, cream muzzle blaze, closed blissful eye.
    ellipse(d, (428, 300, 668, 540), fill=CORGI, outline=INK, width=6 * S)
    poly(d, [(520, 316), (584, 316), (612, 470), (556, 528), (492, 470)], fill=CREAM)
    ellipse(d, (492, 420, 664, 540), fill=CREAM)
    ellipse(d, (428, 380, 512, 500), fill=CORGI)  # keep the cheek orange
    arc(d, (496, 392, 566, 448), 195, 345, fill=INK, width=9 * S)  # shut eye, upside arc
    arc(d, (470, 356, 540, 392), 200, 330, fill=CORGI_D, width=7 * S)  # brow
    ellipse(d, (452, 452, 512, 496), fill=(250, 168, 120))  # blush cheek
    # Snout and puckered slurp mouth at the right edge.
    ellipse(d, (600, 428, 682, 500), fill=CREAM, outline=INK, width=5 * S)
    ellipse(d, (650, 440, 684, 472), fill=INK)
    ellipse(d, (656, 444, 672, 456), fill=(255, 255, 255))
    ellipse(d, (618, 486, 662, 524), fill=(150, 60, 60), outline=INK, width=5 * S)
    ellipse(d, (630, 494, 650, 514), fill=(90, 30, 40))

    # Glass helmet over the whole head, with a shine streak and rim ring.
    ellipse(d, (398, 158, 716, 566), outline=(210, 240, 255), width=10 * S)
    arc(d, (398, 158, 716, 566), 118, 232, fill=(255, 255, 255), width=16 * S)
    arc(d, (430, 190, 684, 534), 128, 196, fill=(255, 255, 255), width=7 * S)
    rrect(d, (472, 532, 648, 572), 18, fill=TEAL, outline=INK, width=5 * S)
    for bx in (500, 552, 604):
        ellipse(d, (bx, 543, bx + 17, 560), fill=(250, 196, 64), outline=INK, width=3 * S)
    return (640, 505)  # mouth


def floating_toppings(d):
    # A drifting halved egg, upper left, yolk facing us.
    ellipse(d, (86, 196, 190, 282), fill=EGG_W, outline=INK, width=5 * S)
    ellipse(d, (116, 216, 164, 262), fill=YOLK, outline=(214, 124, 20), width=4 * S)
    # A narutomaki moon, lower left.
    ellipse(d, (96, 742, 196, 842), fill=(255, 246, 248), outline=INK, width=5 * S)
    spiral = []
    for i in range(71):
        a = i / 70 * 4.6 * math.pi
        rr = 4 + i / 70 * 34
        spiral.append((146 + rr * math.cos(a), 792 + rr * math.sin(a)))
    line(d, spiral, fill=PINK, width=9 * S, joint="curve")
    # Broth droplets: perfect spheres in zero gravity, each with a glint.
    for x, y, r in ((696, 764, 24), (852, 724, 17), (300, 742, 20), (706, 150, 15),
                    (452, 96, 13), (930, 300, 19), (168, 618, 14)):
        ellipse(d, (x - r, y - r, x + r, y + r), fill=BROTH, outline=NOODLE_D, width=3 * S)
        ellipse(d, (x - r * 0.45, y - r * 0.55, x - r * 0.05, y - r * 0.15), fill=(255, 244, 200))
    # Spring-onion rings drifting like tiny life buoys.
    for x, y in ((760, 828), (392, 806), (884, 452), (250, 128)):
        ellipse(d, (x - 20, y - 14, x + 20, y + 14), outline=GREEN, width=9 * S)


def caption(d):
    rrect(d, (36, 884, 988, 972), 28, fill=BANNER, outline=(250, 196, 64), width=5 * S)
    text = "HOUSTON, THE NOODLE IS IN ORBIT."
    f = font(40)
    box = d.textbbox((0, 0), text, font=f)
    d.text(((W * S - (box[2] - box[0])) / 2, 928 * S - (box[3] - box[1]) / 2 - box[1]),
           text, font=f, fill=CAPTION)


def render():
    img = Image.new("RGB", (W * S, H * S), SPACE_TOP)
    d = background(img, ImageDraw.Draw(img))
    ring_exit = earth(d, 838, 196, 74)
    bx, by = bowl(d, 800, 552)
    mouth = corgi(d)
    floating_toppings(d)
    # The one endless noodle: bowl -> up around Earth -> down to the mouth.
    # Drawn last so it crosses in front of helmet glass and bowl rim.
    noodle_curve(d, bezier((bx - 10, by - 18), (930, 400), (ring_exit[0] + 38, ring_exit[1] + 38)), width=12)
    noodle_curve(d, bezier((ring_exit[0] + 4, ring_exit[1] + 16), (612, 252), (mouth[0] + 14, mouth[1] + 2)), width=13)
    # A second, shorter strand straight from bowl to mouth: the slurp itself.
    pts = wave(bx - 36, by - 34, mouth[0] + 12, mouth[1] + 6, 13, 2.6, phase=0.6)
    noodle_curve(d, pts, width=12)
    caption(d)
    return img.resize((W, H), Image.LANCZOS)


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "."))
    out_dir.mkdir(parents=True, exist_ok=True)
    img = render()
    assert img.size == (1024, 1024)
    path = out_dir / "entry.png"
    img.save(path, format="PNG", optimize=True)
    print(f"wrote {path} {img.size[0]}x{img.size[1]} {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
