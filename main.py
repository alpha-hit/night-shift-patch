#!/usr/bin/env python3
"""
Night Shift Operator: Retro-Futuristic Mission Patch
-----------------------------------------------------
Candidates drafted in-session (win method: submit only the sharpest):
  1. Owl robot with crescent antenna + lightning coffee cup.
     REJECTED: owl/coffee is the obvious night-shift shorthand; a crowded
     field already uses it, so it reads generic at sleeve size.
  2. Rocket/orbit-ring operator silhouette over a planet horizon.
     REJECTED: pure space-agency pastiche; nothing says "operator", and
     the rocket steals the focal point from the character.
  3. CHOSEN - "THE 03:17 WATCH": the operator's head IS a clock/moon
     dial. One huge amber lens-eye throws a lighthouse beam, the chest
     is a switchboard of gauges and toggles, an orbit ring with a tiny
     satellite circles the bust, and the banner reads
     "NO SLEEP REQUIRED". Specific time (03:17), specific unit (UNIT 7),
     one twist (head = the shift clock itself), three colours + cream,
     every shape readable as a sleeve patch.

Draws one 1024x1024 PNG to $OUTPUT_DIR/entry.png (default /output).
Deterministic, no network, Pillow only.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 3                      # supersample factor
W = H = 1024
NAVY = (10, 22, 52)
NAVY2 = (16, 36, 82)
CREAM = (246, 231, 199)
ORANGE = (238, 92, 36)
AMBER = (255, 178, 44)
TEAL = (32, 178, 170)
INK = (6, 12, 32)


def font(size, bold=True):
    names = (["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
              "NotoSans-Bold.ttf"] if bold else
             ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"])
    roots = ["/usr/share/fonts/truetype/dejavu/",
             "/usr/share/fonts/truetype/liberation/",
             "/usr/share/fonts/truetype/noto/", "/usr/share/fonts/"]
    for root in roots:
        for name in names:
            path = root + name
            if os.path.exists(path):
                return ImageFont.truetype(path, size * S)
    return ImageFont.load_default(size=size * S)


def text(d, xy, s, size, fill, anchor="mm", spacing=0):
    d.text((xy[0] * S, xy[1] * S), s, font=font(size), fill=fill,
           anchor=anchor, stroke_width=0)


def arc_text(d, center, radius, s, size, fill, start_deg, end_deg, flip=False):
    """Letters along a circular arc, each rotated to the tangent."""
    cx, cy = center
    n = len(s)
    for i, ch in enumerate(s):
        t = i / max(n - 1, 1)
        ang = math.radians(start_deg + (end_deg - start_deg) * t)
        x, y = cx + radius * math.cos(ang), cy + radius * math.sin(ang)
        tile = Image.new("RGBA", (size * 2 * S, size * 2 * S), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((size * S, size * S), ch, font=font(size), fill=fill,
                anchor="mm")
        rot = -math.degrees(ang) - 90
        if flip:
            rot += 180
        tile = tile.rotate(rot, resample=Image.BICUBIC, expand=False)
        d._image.paste(tile, (int(x * S - size * S), int(y * S - size * S)),
                       tile)


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.32
        pts.append(((cx + rad * math.cos(ang)) * S,
                    (cy + rad * math.sin(ang)) * S))
    d.polygon(pts, fill=fill)


def build():
    img = Image.new("RGB", (W * S, H * S), NAVY)
    d = ImageDraw.Draw(img, "RGBA")
    cx = cy = 512

    # --- backdrop: deep navy field, halftone-ish star dots, sunburst rays
    for i in range(24):
        a = math.radians(i * 15)
        if i % 2 == 0:
            d.polygon([(cx * S, cy * S),
                       ((cx + 760 * math.cos(a)) * S,
                        (cy + 760 * math.sin(a)) * S),
                       ((cx + 760 * math.cos(a + math.radians(7.5))) * S,
                        (cy + 760 * math.sin(a + math.radians(7.5))) * S)],
                      fill=NAVY2)
    stars = [(150, 150), (860, 130), (110, 420), (905, 430), (210, 830),
             (830, 820), (512, 92), (330, 120), (700, 105), (90, 660),
             (935, 650), (640, 880), (380, 895)]
    for i, (x, y) in enumerate(stars):
        star(d, x, y, 13 if i % 3 else 20, CREAM if i % 2 else AMBER)

    # --- patch body: cream rim, orange stitch ring, navy disc
    d.ellipse([(cx - 452) * S, (cy - 452) * S, (cx + 452) * S,
               (cy + 452) * S], fill=CREAM)
    d.ellipse([(cx - 430) * S, (cy - 430) * S, (cx + 430) * S,
               (cy + 430) * S], fill=ORANGE)
    d.ellipse([(cx - 408) * S, (cy - 408) * S, (cx + 408) * S,
               (cy + 408) * S], fill=NAVY)
    # stitch dashes on the orange ring
    for i in range(72):
        a = math.radians(i * 5)
        x1, y1 = cx + 411 * math.cos(a), cy + 411 * math.sin(a)
        x2, y2 = cx + 427 * math.cos(a), cy + 427 * math.sin(a)
        d.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=CREAM, width=4 * S)

    # --- inner sky disc with horizon stripes (mid-century screen print)
    d.ellipse([(cx - 300) * S, (cy - 300) * S, (cx + 300) * S,
               (cy + 300) * S], fill=(13, 52, 96))
    for i, yy in enumerate(range(560, 800, 42)):
        d.line([(cx - 296) * S, yy * S, (cx + 296) * S, yy * S],
               fill=(20, 84, 128), width=10 * S)
    d.ellipse([(cx - 300) * S, (cy - 300) * S, (cx + 300) * S,
               (cy + 300) * S], outline=TEAL, width=5 * S)

    # --- orbit ring behind the bust (front arc added later via satellite)
    ring = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse([(512 - 330) * S, (512 - 118) * S, (512 + 330) * S,
                (512 + 118) * S], outline=AMBER + (255,), width=9 * S)
    ring = ring.rotate(-16, resample=Image.BICUBIC, center=(512 * S, 512 * S))
    img.paste(ring, (0, 0), ring)
    d = ImageDraw.Draw(img, "RGBA")

    # --- shoulders / torso: a switchboard console the operator wears
    d.rounded_rectangle([(352) * S, 560 * S, 672 * S, 800 * S],
                        radius=70 * S, fill=CREAM, outline=INK, width=7 * S)
    d.rounded_rectangle([(384) * S, 592 * S, 640 * S, 768 * S],
                        radius=44 * S, fill=NAVY2, outline=INK, width=5 * S)
    # chest gauges
    for gx, needle in [(448, -50), (512, 25), (576, 65)]:
        d.ellipse([(gx - 34) * S, 618 * S, (gx + 34) * S, 686 * S],
                  fill=CREAM, outline=INK, width=5 * S)
        a = math.radians(needle - 90)
        d.line([gx * S, 652 * S, (gx + 24 * math.cos(a)) * S,
                (652 + 24 * math.sin(a)) * S], fill=ORANGE, width=6 * S)
        d.ellipse([(gx - 6) * S, 646 * S, (gx + 6) * S, 658 * S], fill=INK)
    # toggle switches row
    for tx in (430, 482, 534, 586):
        d.rounded_rectangle([(tx - 13) * S, 706 * S, (tx + 13) * S, 744 * S],
                            radius=10 * S, fill=TEAL, outline=INK, width=4 * S)
        d.ellipse([(tx - 8) * S, 700 * S, (tx + 8) * S, 716 * S],
                  fill=AMBER, outline=INK, width=4 * S)
    # name plate
    d.rounded_rectangle([(452) * S, 752 * S, 572 * S, 786 * S],
                        radius=8 * S, fill=ORANGE, outline=INK, width=4 * S)
    text(d, (512, 770), "UNIT 7", 26, CREAM)

    # --- neck + head: the shift clock itself
    d.rectangle([486 * S, 520 * S, 538 * S, 575 * S], fill=TEAL,
                outline=INK, width=5 * S)
    # antenna with star (kept clear of the arc lettering)
    d.line([512 * S, 240 * S, 512 * S, 206 * S], fill=CREAM, width=9 * S)
    star(d, 512, 192, 24, AMBER)
    star(d, 512, 192, 11, ORANGE)
    # ear dials
    for ex in (356, 668):
        d.ellipse([(ex - 34) * S, 358 * S, (ex + 34) * S, 426 * S],
                  fill=ORANGE, outline=INK, width=6 * S)
        d.ellipse([(ex - 15) * S, 377 * S, (ex + 15) * S, 407 * S],
                  fill=CREAM, outline=INK, width=4 * S)
    # clock-dial head
    d.ellipse([(512 - 158) * S, (392 - 158) * S, (512 + 158) * S,
               (392 + 158) * S], fill=CREAM, outline=INK, width=8 * S)
    d.ellipse([(512 - 132) * S, (392 - 132) * S, (512 + 132) * S,
               (392 + 132) * S], fill=NAVY, outline=TEAL, width=5 * S)
    # hour ticks
    for i in range(12):
        a = math.radians(i * 30)
        r1 = 104 if i % 3 else 94
        d.line([(512 + r1 * math.cos(a)) * S, (392 + r1 * math.sin(a)) * S,
                (512 + 122 * math.cos(a)) * S,
                (392 + 122 * math.sin(a)) * S],
               fill=CREAM, width=(7 if i % 3 == 0 else 4) * S)
    # crescent moon inside the dial, upper right
    d.ellipse([548 * S, 292 * S, 624 * S, 368 * S], fill=AMBER)
    d.ellipse([576 * S, 282 * S, 644 * S, 358 * S], fill=NAVY)
    # clock hands frozen at 03:17
    for ang_deg, length, width, col in [(3.283 * 30 - 90, 90, 13, CREAM),
                                        (17 * 6 - 90, 108, 9, ORANGE)]:
        a = math.radians(ang_deg)
        d.line([512 * S, 392 * S, (512 + length * math.cos(a)) * S,
                (392 + length * math.sin(a)) * S], fill=col, width=width * S)
    # the one huge lens-eye at the dial's centre
    d.ellipse([(512 - 46) * S, (392 - 46) * S, (512 + 46) * S,
               (392 + 46) * S], fill=AMBER, outline=INK, width=7 * S)
    d.ellipse([(512 - 24) * S, (392 - 24) * S, (512 + 24) * S,
               (392 + 24) * S], fill=INK)
    d.ellipse([(512 - 15) * S, (392 - 22) * S, (512 - 3) * S,
               (392 - 10) * S], fill=CREAM)
    # grille mouth: one deadpan speaker slot under the eye
    d.rounded_rectangle([(462) * S, 472 * S, 562 * S, 496 * S],
                        radius=12 * S, outline=TEAL, width=5 * S)
    for mx in (486, 512, 538):
        d.line([mx * S, 478 * S, mx * S, 490 * S], fill=TEAL, width=6 * S)

    # --- lighthouse beam from the eye, sweeping left (over the ear dial)
    d.polygon([(486 * S, 392 * S), (228 * S, 322 * S), (228 * S, 462 * S)],
              fill=(255, 178, 44, 105))
    d.polygon([(486 * S, 392 * S), (248 * S, 348 * S), (248 * S, 436 * S)],
              fill=(255, 220, 130, 120))
    # redraw the lens-eye so the beam clearly starts there
    d.ellipse([(512 - 46) * S, (392 - 46) * S, (512 + 46) * S,
               (392 + 46) * S], fill=AMBER, outline=INK, width=7 * S)
    d.ellipse([(512 - 24) * S, (392 - 24) * S, (512 + 24) * S,
               (392 + 24) * S], fill=INK)
    d.ellipse([(512 - 15) * S, (392 - 22) * S, (512 - 3) * S,
               (392 - 10) * S], fill=CREAM)

    # --- tiny satellite riding the orbit ring, lower right
    sx, sy = 812, 600
    d.rounded_rectangle([(sx - 26) * S, (sy - 18) * S, (sx + 26) * S,
                         (sy + 18) * S], radius=8 * S, fill=CREAM,
                        outline=INK, width=5 * S)
    d.rectangle([(sx - 68) * S, (sy - 12) * S, (sx - 30) * S, (sy + 12) * S],
                fill=TEAL, outline=INK, width=4 * S)
    d.rectangle([(sx + 30) * S, (sy - 12) * S, (sx + 68) * S, (sy + 12) * S],
                fill=TEAL, outline=INK, width=4 * S)
    d.ellipse([(sx - 9) * S, (sy - 9) * S, (sx + 9) * S, (sy + 9) * S],
              fill=ORANGE, outline=INK, width=4 * S)

    # --- arc lettering on the navy band
    arc_text(d, (512, 512), 352, "NIGHT SHIFT OPERATOR", 54, CREAM,
             -158, -22)
    # bottom lettering split either side of the banner so nothing hides
    arc_text(d, (512, 512), 348, "EST. 03:17", 38, AMBER,
             156, 120, flip=True)
    arc_text(d, (512, 512), 348, "EVERY NIGHT", 38, AMBER,
             60, 24, flip=True)
    star(d, 176, 512, 22, ORANGE)
    star(d, 848, 512, 22, ORANGE)

    # --- bottom banner ribbon
    d.polygon([(186 * S, 836 * S), (838 * S, 836 * S), (872 * S, 884 * S),
               (838 * S, 932 * S), (186 * S, 932 * S), (152 * S, 884 * S)],
              fill=ORANGE, outline=INK, width=6 * S)
    text(d, (512, 886), "NO SLEEP REQUIRED", 50, CREAM)

    return img.resize((W, H), Image.LANCZOS)


def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        build().save(path, "PNG", optimize=True)
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.png")
        build().save(path, "PNG", optimize=True)
    print(path)


if __name__ == "__main__":
    main()
