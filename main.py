"""World's worst guard dog: the snack heist (wordless PNG).

Draws a charming kitchen scene with only the standard library:
a big proud guard dog (star badge, tongue out) steadies a stool
with one paw and points with the other while a tiny masked
raccoon standing on the stool raids the cookie jar on the
counter. No text or letters anywhere.

Rendering: shapes are rasterised at 2x (rectangles, ellipses,
polygons, thick lines) and box-downscaled for smooth edges,
then encoded as PNG by hand (zlib + struct). Output is
1024x768, well under 1 MiB, written to /output/entry.png.
"""

import math
import os
import struct
import zlib

W, H, SS = 1024, 768, 2
PW, PH = W * SS, H * SS
px = bytearray(PW * PH * 3)


def _set(x, y, rgb):
    if 0 <= x < PW and 0 <= y < PH:
        i = (y * PW + x) * 3
        px[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    for y in range(int(y0 * SS), int(y1 * SS)):
        base = y * PW
        for x in range(int(x0 * SS), int(x1 * SS)):
            i = (base + x) * 3
            px[i:i + 3] = bytes(rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        dy = (y / SS - cy) / ry
        if abs(dy) > 1:
            continue
        half = rx * math.sqrt(1 - dy * dy)
        for x in range(int((cx - half) * SS), int((cx + half) * SS) + 1):
            _set(x, y, rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def polygon(points, rgb):
    ys = [p[1] for p in points]
    for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        fy = y / SS
        nodes = []
        for i in range(len(points)):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % len(points)]
            if (y0 <= fy < y1) or (y1 <= fy < y0):
                nodes.append(x0 + (fy - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i] * SS), int(nodes[i + 1] * SS) + 1):
                _set(x, y, rgb)


def line(x0, y0, x1, y1, width, rgb):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, rgb)


def star(cx, cy, r, rgb):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    polygon(pts, rgb)


# Palette
WALL = (252, 238, 205); WALL2 = (246, 222, 178); FLOOR = (196, 141, 96)
FLOOR2 = (176, 122, 80); SKY = (168, 216, 240); SUN = (255, 214, 90)
WOOD = (150, 98, 58); WOOD_D = (118, 74, 42); COUNTER = (240, 232, 218)
CABINET = (106, 168, 152); CABINET_D = (84, 140, 126)
DOG = (214, 158, 96); DOG_L = (240, 198, 145); DOG_D = (166, 112, 62)
CREAM = (255, 244, 224); INK = (52, 40, 34); PINK = (244, 130, 150)
RED = (205, 64, 64); GOLD = (250, 196, 64)
RAC = (138, 142, 152); RAC_D = (84, 88, 100); RAC_L = (216, 218, 224)
COOKIE = (206, 150, 84); CHOC = (96, 58, 36); JAR = (196, 228, 236)
GREEN = (110, 190, 110)


def draw():
    # Room: wall, wainscot stripe, floor with planks
    rect(0, 0, W, 610, WALL)
    rect(0, 560, W, 610, WALL2)
    rect(0, 610, W, H, FLOOR)
    for x in range(0, W, 128):
        rect(x, 610, x + 5, H, FLOOR2)
    rect(0, 606, W, 614, WOOD_D)

    # Window with sun and hills (left)
    rect(56, 64, 316, 344, WOOD)
    rect(72, 80, 300, 328, SKY)
    circle(248, 132, 34, SUN)
    ellipse(150, 332, 78, 44, GREEN)             # hills inside the window
    ellipse(248, 338, 52, 48, (86, 168, 96))
    rect(0, 344, 340, 400, WALL)                 # clip hill spill under sill
    rect(40, 344, 332, 360, WOOD)                # sill
    rect(180, 80, 192, 328, WOOD)
    rect(72, 196, 300, 208, WOOD)
    rect(56, 64, 316, 80, WOOD); rect(56, 328, 316, 344, WOOD)
    rect(56, 64, 72, 344, WOOD); rect(300, 64, 316, 344, WOOD)
    # Curtains
    polygon([(56, 64), (116, 64), (96, 250), (56, 300)], RED)
    polygon([(316, 64), (256, 64), (276, 250), (316, 300)], RED)
    # Plant on sill
    polygon([(128, 344), (176, 344), (166, 386), (138, 386)], (190, 100, 70))
    for dx, dy in ((-24, -34), (0, -48), (24, -34), (-12, -22), (14, -24)):
        ellipse(152 + dx, 344 + dy, 15, 24, GREEN)

    # Wall clock (dots only, no numerals) and picture of a bone
    circle(452, 128, 52, WOOD)
    circle(452, 128, 43, CREAM)
    for i in range(12):
        a = i * math.pi / 6
        circle(452 + 34 * math.sin(a), 128 - 34 * math.cos(a), 3.5, INK)
    line(452, 128, 452, 98, 6, INK)
    line(452, 128, 476, 140, 6, INK)
    rect(560, 78, 700, 196, WOOD)
    rect(572, 90, 688, 184, (255, 250, 238))
    line(606, 158, 654, 116, 17, DOG_L)          # bone
    for cx, cy in ((600, 146), (612, 166), (648, 106), (660, 126)):
        circle(cx, cy, 13, DOG_L)

    # Counter + cabinets (right)
    rect(596, 428, 1010, 462, COUNTER)
    rect(596, 428, 1010, 438, (255, 252, 244))
    rect(612, 462, 994, 612, CABINET)
    for x in (612, 738, 864):
        rect(x + 14, 480, x + 112, 594, CABINET_D)
        rect(x + 20, 486, x + 106, 588, CABINET)
        circle(x + 63, 540, 7, GOLD)
    # Hanging pans
    line(800, 60, 800, 108, 5, INK); circle(800, 140, 34, (170, 178, 188))
    circle(800, 140, 25, (196, 204, 214))
    line(896, 60, 896, 96, 5, INK); circle(896, 124, 28, (170, 178, 188))
    circle(896, 124, 20, (196, 204, 214))

    # Jars on the counter: candy, pasta, and the raided cookie jar
    rect(626, 348, 690, 428, JAR); rect(622, 336, 694, 352, RED)
    for cx, cy, c in ((644, 380, PINK), (668, 398, GOLD), (650, 410, GREEN), (672, 368, SKY)):
        circle(cx, cy, 11, c)
    rect(706, 362, 762, 428, JAR); rect(702, 350, 766, 366, WOOD)
    for x in range(716, 758, 9):
        line(x, 420, x + 6, 372, 4, (238, 206, 130))
    # Cookie jar, lid off and leaning, cookies spilling
    rect(856, 330, 958, 428, JAR)
    ellipse(907, 330, 51, 12, (220, 240, 246))
    ellipse(970, 416, 30, 13, RED)               # lid on counter
    for cx, cy in ((884, 398), (918, 406), (900, 372), (932, 378)):
        circle(cx, cy, 19, COOKIE)
        for dx, dy in ((-7, -4), (6, 3), (0, 9)):
            circle(cx + dx, cy + dy, 3.4, CHOC)
    for cx, cy in ((820, 440), (972, 444), (800, 452)):
        circle(cx, cy, 15, COOKIE)
        circle(cx - 5, cy - 3, 3, CHOC); circle(cx + 6, cy + 4, 3, CHOC)

    # Rug
    ellipse(430, 692, 330, 52, (232, 120, 110))
    ellipse(430, 692, 272, 40, (244, 170, 140))
    ellipse(430, 692, 200, 28, (252, 214, 180))

    # Stool the raccoon stands on
    rect(640, 520, 806, 544, WOOD)
    rect(640, 520, 806, 530, (176, 124, 78))
    for x in (656, 772):
        rect(x, 544, x + 20, 676, WOOD_D)
    rect(656, 612, 792, 628, WOOD)

    # ---- Big proud guard dog (centre-left, sitting tall) ----
    line(258, 636, 168, 576, 34, DOG_D)          # wagging tail
    circle(164, 570, 22, DOG_L)
    ellipse(392, 560, 128, 118, DOG)             # body
    ellipse(408, 588, 82, 88, DOG_L)             # belly
    ellipse(300, 656, 74, 34, DOG_D)             # haunch / back foot
    ellipse(500, 656, 74, 34, DOG_D)
    ellipse(286, 668, 46, 20, DOG_L)
    ellipse(516, 668, 46, 20, DOG_L)
    for x in (268, 288, 498, 518):               # toe beans
        ellipse(x, 672, 7, 5, PINK)
    # Raised pointing paw (toward the jar) + paw steadying the stool
    line(478, 500, 566, 402, 44, DOG)
    circle(574, 394, 30, DOG_L)
    for dx, dy in ((-14, -16), (2, -22), (18, -14)):
        circle(574 + dx, 394 + dy, 9, DOG_L)
    line(486, 566, 648, 540, 42, DOG)            # to stool edge
    circle(656, 538, 27, DOG_L)
    # Head: ears, face, snout, proud closed-eye grin, tongue
    ellipse(306, 300, 42, 92, DOG_D)
    ellipse(502, 300, 42, 92, DOG_D)
    circle(404, 316, 112, DOG)
    ellipse(404, 252, 66, 40, DOG_L)             # forehead patch
    ellipse(404, 368, 62, 44, CREAM)             # snout
    ellipse(404, 344, 26, 18, INK)               # nose
    ellipse(396, 338, 8, 5, (255, 255, 255))
    line(404, 360, 404, 380, 5, INK)
    polygon([(378, 388), (430, 388), (420, 436), (388, 436)], PINK)  # tongue
    ellipse(404, 434, 17, 9, PINK)
    line(404, 392, 404, 428, 4, (214, 96, 120))
    for cx in (352, 456):                        # happy closed eyes (arcs)
        for i in range(13):
            a = math.pi * (0.08 + 0.84 * i / 12)
            circle(cx + 24 * math.cos(a), 316 - 16 * math.sin(a), 5.5, INK)
    ellipse(322, 356, 20, 12, (248, 178, 150))    # blush
    ellipse(486, 356, 20, 12, (248, 178, 150))
    # Guard cap + collar with star badge
    polygon([(322, 238), (486, 238), (462, 186), (346, 186)], (64, 96, 160))
    rect(306, 232, 502, 252, (48, 74, 128))
    star(404, 212, 17, GOLD)
    polygon([(330, 424), (478, 424), (466, 458), (342, 458)], RED)
    circle(404, 470, 24, GOLD)
    star(404, 470, 15, (255, 226, 130))

    # ---- Tiny raccoon on the stool, reaching into the jar ----
    # Striped tail curling behind, low and to the left
    for i, (cx, cy) in enumerate(((686, 500), (648, 502), (622, 484), (612, 456))):
        circle(cx, cy, 24 - i * 2, RAC if i % 2 == 0 else RAC_D)
    ellipse(730, 452, 56, 66, RAC)               # body
    ellipse(738, 472, 34, 44, RAC_L)             # belly
    ellipse(700, 522, 30, 14, RAC_D)             # feet on stool
    ellipse(764, 522, 30, 14, RAC_D)
    line(772, 420, 896, 366, 30, RAC)            # arm deep into the jar
    circle(902, 362, 17, RAC_D)
    circle(916, 348, 18, COOKIE)                 # cookie being grabbed
    circle(910, 342, 3.4, CHOC); circle(922, 354, 3.4, CHOC)
    line(692, 436, 646, 486, 28, RAC)            # other arm, cookie in paw
    circle(642, 492, 16, RAC_D)
    circle(628, 478, 24, COOKIE)                 # the loot
    for dx, dy in ((-8, -5), (7, 2), (-1, 10), (10, -10)):
        circle(628 + dx, 478 + dy, 3.6, CHOC)
    # Head: ears, mask, wide innocent eyes
    polygon([(688, 330), (700, 292), (726, 322)], RAC_D)
    polygon([(762, 322), (788, 292), (800, 330)], RAC_D)
    polygon([(696, 322), (702, 304), (716, 320)], PINK)
    polygon([(772, 320), (786, 304), (792, 322)], PINK)
    circle(744, 356, 54, RAC)
    ellipse(744, 392, 32, 22, RAC_L)             # muzzle
    ellipse(744, 380, 11, 8, INK)                # nose
    ellipse(716, 350, 27, 19, RAC_D)             # mask
    ellipse(772, 350, 27, 19, RAC_D)
    rect(728, 340, 760, 360, RAC_D)
    for cx in (716, 772):
        circle(cx, 350, 12, (255, 255, 255))
        circle(cx + 4, 348, 6, INK)              # looking at the jar
        circle(cx + 6, 345, 2.2, (255, 255, 255))
    ellipse(700, 382, 12, 8, (248, 178, 150))
    ellipse(788, 382, 12, 8, (248, 178, 150))

    # Crumbs, paw prints and floating hearts: the crime scene
    for cx, cy in ((560, 640), (596, 668), (700, 652), (828, 630), (880, 664)):
        circle(cx, cy, 6, COOKIE)
        circle(cx + 14, cy + 8, 4, COOKIE)
    for cx, cy in ((150, 680), (212, 706), (120, 722)):
        ellipse(cx, cy, 15, 11, FLOOR2)
        for dx in (-16, -5, 6, 17):
            ellipse(cx + dx, cy - 15, 5, 7, FLOOR2)
    for cx, cy, s in ((560, 250, 15), (616, 196, 11), (530, 168, 9)):
        circle(cx - s * 0.55, cy, s * 0.62, PINK)
        circle(cx + s * 0.55, cy, s * 0.62, PINK)
        polygon([(cx - s, cy + s * 0.25), (cx + s, cy + s * 0.25),
                 (cx, cy + s * 1.5)], PINK)


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * PW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += px[i]; g += px[i + 1]; b += px[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(encode_png())


if __name__ == "__main__":
    main()
