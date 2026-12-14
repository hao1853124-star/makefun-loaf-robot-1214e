#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.

One picture, drawn with the standard library.  A tiny earnest
kitchen robot hoists its first sourdough on a tilted board: the
loaf's left side rose proudly, the right side is sagging over the
edge like it might slide off.  One glowing eye squints with pride,
the other stares up at the droop.  Apron, cheeks and chef hat are
dusted white; the flour sack lies tipped on the floor behind it.
Rendered at double size and averaged down for smooth edges, then
written as a 1024x1024 PNG to /output/entry.png.  No caption: the
asymmetric eyes tell the whole story.
"""

import math
import os
import struct
import zlib
from pathlib import Path

SS = 2                      # supersampling factor
W = H = 1024
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

# Palette: warm kitchen, cream enamel robot, golden crust, white flour.
WALL = (248, 233, 206)
WALL_SHADE = (240, 218, 182)
FLOOR = (183, 130, 86)
FLOOR_DARK = (156, 106, 66)
RUG = (196, 96, 78)
RUG_RING = (246, 222, 186)
WINDOW = (198, 228, 240)
SUN = (252, 216, 112)
WOOD = (168, 116, 70)
WOOD_DARK = (138, 92, 54)
ENAMEL = (250, 244, 230)
ENAMEL_SHADE = (232, 220, 196)
METAL = (150, 164, 176)
METAL_DARK = (110, 126, 140)
TEAL = (64, 150, 156)
TEAL_DARK = (44, 116, 124)
APRON = (255, 252, 246)
APRON_SHADE = (236, 230, 216)
FLOUR = (255, 253, 248)
FLOUR_SHADE = (234, 228, 214)
CRUST = (206, 138, 66)
CRUST_DARK = (170, 104, 44)
CRUST_LIGHT = (232, 176, 102)
SCORE = (250, 232, 196)
INK = (52, 40, 34)
EYE_GLOW = (255, 196, 64)
CHEEK = (246, 168, 150)
SACK = (198, 162, 112)
SACK_DARK = (162, 128, 82)
SPARKLE = (252, 204, 84)


class Canvas:
    """A tiny RGB raster with ellipse / polygon / thick-line brushes."""

    def __init__(self, width, height, colour):
        self.w, self.h = width * SS, height * SS
        self.px = bytearray(colour * (self.w * self.h))

    def put(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x0, y0, x1, y1, colour):
        for y in range(int(y0 * SS), int(y1 * SS)):
            row = y * self.w * 3
            for x in range(int(x0 * SS), int(x1 * SS)):
                i = row + x * 3
                self.px[i:i + 3] = bytes(colour)

    def ellipse(self, cx, cy, rx, ry, colour):
        for y in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
            dy = (y / SS - cy) / ry
            if abs(dy) > 1:
                continue
            span = rx * math.sqrt(1 - dy * dy)
            for x in range(int((cx - span) * SS), int((cx + span) * SS) + 1):
                self.put(x, y, colour)

    def ring(self, cx, cy, rx, ry, width, colour):
        for y in range(int((cy - ry - width) * SS),
                       int((cy + ry + width) * SS) + 1):
            for x in range(int((cx - rx - width) * SS),
                           int((cx + rx + width) * SS) + 1):
                d = math.hypot((x / SS - cx) / rx, (y / SS - cy) / ry)
                if abs(d - 1) * min(rx, ry) < width / 2:
                    self.put(x, y, colour)

    def polygon(self, points, colour):
        ys = [p[1] for p in points]
        for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
            fy = y / SS
            nodes = []
            for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
                if (y0 <= fy < y1) or (y1 <= fy < y0):
                    nodes.append(x0 + (fy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                for x in range(int(a * SS), int(b * SS) + 1):
                    self.put(x, y, colour)

    def thick_line(self, points, width, colour):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
            for s in range(steps + 1):
                t = s / steps
                self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                             width / 2, width / 2, colour)

    def downsample(self):
        out = bytearray(W * H * 3)
        for y in range(H):
            for x in range(W):
                acc = [0, 0, 0]
                for dy in range(SS):
                    base = ((y * SS + dy) * self.w + x * SS) * 3
                    for dx in range(SS):
                        i = base + dx * 3
                        acc[0] += self.px[i]
                        acc[1] += self.px[i + 1]
                        acc[2] += self.px[i + 2]
                j = (y * W + x) * 3
                out[j:j + 3] = bytes(v // (SS * SS) for v in acc)
        return out


def sparkle(cv, cx, cy, r):
    """A four-point pride sparkle beside the loaf."""
    cv.polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22),
                (cx + r, cy), (cx + r * 0.22, cy + r * 0.22),
                (cx, cy + r), (cx - r * 0.22, cy + r * 0.22),
                (cx - r, cy), (cx - r * 0.22, cy - r * 0.22)], SPARKLE)


def draw_kitchen(cv):
    cv.rect(0, 0, W, 660, WALL)
    cv.rect(0, 660, W, H, FLOOR)
    for x in range(0, W, 170):                      # floorboards
        cv.thick_line([(x, 660), (x - 90, H)], 5, FLOOR_DARK)
    cv.rect(0, 642, W, 666, (255, 250, 238))        # baseboard
    cv.ellipse(512, 930, 420, 95, RUG)              # rug under the robot
    cv.ring(512, 930, 372, 74, 10, RUG_RING)
    # Morning window, left: the loaf rose with the sun.
    cv.rect(64, 84, 300, 372, WINDOW)
    cv.ellipse(228, 152, 40, 40, SUN)
    cv.rect(64, 84, 300, 106, (255, 250, 238))
    cv.rect(64, 350, 300, 372, (255, 250, 238))
    cv.rect(64, 84, 86, 372, (255, 250, 238))
    cv.rect(278, 84, 300, 372, (255, 250, 238))
    cv.rect(171, 84, 193, 372, (255, 250, 238))
    cv.rect(64, 217, 300, 239, (255, 250, 238))
    # Shelf with jars, right.
    cv.rect(724, 300, 972, 322, WOOD)
    cv.rect(740, 322, 758, 356, WOOD_DARK)
    cv.rect(938, 322, 956, 356, WOOD_DARK)
    for jx, jh, jc in ((770, 92, TEAL), (846, 70, RUG), (916, 104, CRUST_LIGHT)):
        cv.rect(jx - 30, 300 - jh, jx + 30, 300, jc)
        cv.rect(jx - 34, 292 - jh, jx + 34, 306 - jh, WOOD_DARK)
        cv.ellipse(jx, 300 - jh // 2, 18, 22, FLOUR_SHADE)
    # Pendant lamp, warm pool of light over the triumph.
    cv.thick_line([(512, 0), (512, 66)], 7, INK)
    cv.polygon([(452, 128), (572, 128), (536, 62), (488, 62)], TEAL_DARK)
    cv.ellipse(512, 132, 26, 14, SUN)


def draw_flour_sack(cv):
    # The defeated flour sack, tipped on its side, still spilling.
    cv.polygon([(84, 806), (262, 752), (330, 852), (292, 952),
                (118, 966), (66, 886)], SACK)
    cv.polygon([(84, 806), (262, 752), (282, 816), (116, 866)], SACK_DARK)
    cv.ellipse(300, 878, 56, 76, SACK_DARK)         # open mouth
    cv.ellipse(300, 878, 40, 58, FLOUR)
    cv.ellipse(196, 884, 54, 36, (242, 230, 202))   # blank label patch
    cv.ellipse(392, 946, 96, 32, FLOUR)             # spill pool
    cv.ellipse(338, 964, 70, 22, FLOUR_SHADE)
    for cx, cy, r in ((452, 922, 22), (252, 986, 26), (640, 968, 18)):
        cv.ellipse(cx, cy, r, r * 0.45, FLOUR)      # stray dustings
    # Rolling pin abandoned on the right.
    cv.thick_line([(796, 928), (934, 884)], 34, WOOD)
    cv.thick_line([(772, 936), (800, 928)], 16, WOOD_DARK)
    cv.thick_line([(930, 886), (960, 876)], 16, WOOD_DARK)
    cv.ellipse(862, 904, 40, 14, FLOUR)             # flour on the pin


def draw_robot(cv):
    cx = 512
    # Stubby legs and big earnest feet, planted for the lift.
    cv.rect(cx - 92, 884, cx - 40, 950, METAL_DARK)
    cv.rect(cx + 40, 884, cx + 92, 950, METAL_DARK)
    cv.ellipse(cx - 78, 958, 62, 26, TEAL_DARK)
    cv.ellipse(cx + 78, 958, 62, 26, TEAL_DARK)
    cv.ellipse(cx - 96, 948, 26, 12, FLOUR)         # floury toe
    # Round enamel body in a teal sweater, flour-dusted apron over it.
    cv.ellipse(cx, 782, 178, 196, TEAL)
    cv.ellipse(cx, 806, 150, 168, TEAL_DARK)
    cv.polygon([(cx - 118, 668), (cx + 118, 668), (cx + 142, 922),
                (cx - 142, 922)], APRON)
    cv.polygon([(cx - 118, 668), (cx + 118, 668), (cx + 124, 736),
                (cx - 124, 736)], APRON_SHADE)
    cv.thick_line([(cx - 118, 672), (cx - 70, 606)], 13, APRON_SHADE)
    cv.thick_line([(cx + 118, 672), (cx + 70, 606)], 13, APRON_SHADE)
    cv.rect(cx - 52, 826, cx + 52, 896, APRON_SHADE)    # pocket
    cv.rect(cx - 52, 826, cx + 52, 842, FLOUR_SHADE)
    for dx, dy, r in ((-72, 760, 34), (58, 806, 42), (-18, 882, 30),
                      (92, 716, 24), (-102, 850, 22)):
        cv.ellipse(cx + dx, dy, r, r * 0.62, FLOUR_SHADE)  # apron flour
    cv.ellipse(cx + 30, 862, 20, 13, FLOUR)
    cv.ellipse(cx - 152, 812, 26, 40, FLOUR)           # flour on sweater
    cv.ellipse(cx + 156, 776, 22, 34, FLOUR_SHADE)
    # Arms raised high, elbows bent with effort, toward the board.
    cv.thick_line([(cx - 150, 706), (cx - 238, 560), (cx - 196, 386)],
                  52, TEAL)
    cv.thick_line([(cx + 150, 706), (cx + 246, 540), (cx + 206, 352)],
                  52, TEAL)
    cv.ellipse(cx - 238, 560, 34, 34, METAL)            # elbow joints
    cv.ellipse(cx + 246, 540, 34, 34, METAL)
    cv.ellipse(cx - 196, 386, 30, 30, FLOUR)            # floury hands
    cv.ellipse(cx + 206, 352, 30, 30, FLOUR)
    # Neck, ear knobs, antenna with a hopeful light.
    cv.rect(cx - 34, 612, cx + 34, 668, METAL)
    cv.ellipse(cx - 158, 516, 30, 42, METAL)
    cv.ellipse(cx + 158, 516, 30, 42, METAL)
    cv.ellipse(cx - 158, 516, 15, 24, TEAL)
    cv.ellipse(cx + 158, 516, 15, 24, TEAL)
    # Round cream face.
    cv.ellipse(cx, 508, 156, 140, ENAMEL)
    cv.ellipse(cx, 560, 156, 92, ENAMEL_SHADE)
    cv.ellipse(cx, 492, 148, 126, ENAMEL)
    # Tilted chef hat, also losing its fight with the flour.
    cv.polygon([(cx - 96, 408), (cx + 84, 378), (cx + 96, 424),
                (cx - 84, 452)], APRON_SHADE)
    cv.ellipse(cx - 62, 372, 62, 48, APRON)
    cv.ellipse(cx + 6, 344, 74, 56, APRON)
    cv.ellipse(cx + 70, 368, 56, 44, APRON)
    cv.ellipse(cx - 30, 356, 34, 20, FLOUR_SHADE)
    cv.thick_line([(cx + 118, 430), (cx + 148, 356)], 9, METAL_DARK)
    cv.ellipse(cx + 150, 344, 17, 17, EYE_GLOW)         # antenna light
    # Flour dusted across one cheek and the forehead.
    cv.ellipse(cx - 104, 548, 34, 22, FLOUR)
    cv.ellipse(cx + 66, 436, 40, 18, FLOUR)
    cv.ellipse(cx - 128, 470, 20, 30, FLOUR_SHADE)
    # Left eye: squinting shut with pride, glowing seam.
    squint = [(cx - 96 + i * 6, 508 - int(16 * math.sin(i * math.pi / 12)))
              for i in range(13)]
    cv.thick_line(squint, 13, INK)
    cv.thick_line([(x, y + 9) for x, y in squint[2:-2]], 6, EYE_GLOW)
    # Right eye: wide open, pupil rolled up at the sagging loaf.
    cv.ellipse(cx + 66, 500, 34, 42, FLOUR)
    cv.ring(cx + 66, 500, 34, 42, 6, INK)
    cv.ellipse(cx + 78, 478, 16, 20, INK)
    cv.ellipse(cx + 84, 468, 6, 8, FLOUR)
    cv.thick_line([(cx + 34, 446), (cx + 92, 436)], 11, INK)  # raised brow
    # Rosy cheeks and a small open smile of disbelief.
    cv.ellipse(cx - 108, 566, 30, 18, CHEEK)
    cv.ellipse(cx + 112, 560, 30, 18, CHEEK)
    cv.ellipse(cx - 6, 580, 30, 24, INK)
    cv.ellipse(cx - 6, 592, 20, 12, (214, 110, 110))    # tongue
    cv.rect(cx - 30, 558, cx + 18, 572, FLOUR)          # top teeth


def draw_loaf(cv):
    # Tilted board, held high; ends stick out past the loaf so the
    # hoist reads at a glance, and the loaf leans with it.
    cv.polygon([(196, 366), (836, 302), (842, 340), (202, 406)], WOOD)
    cv.polygon([(202, 392), (842, 326), (842, 340), (202, 406)], WOOD_DARK)
    cv.thick_line([(262, 382), (782, 326)], 6, WOOD_DARK)   # board grain
    cv.ellipse(238, 376, 30, 12, FLOUR)                 # flour on board
    # Lopsided loaf: proud dome on the left, sagging shoulder right,
    # one droop already sliding over the board's edge.
    cv.ellipse(742, 356, 52, 74, CRUST_DARK)            # the droop
    cv.ellipse(742, 330, 56, 52, CRUST)
    cv.ellipse(648, 292, 158, 88, CRUST)                # sagging right
    cv.ellipse(428, 262, 216, 128, CRUST)               # proud left dome
    cv.ellipse(420, 238, 186, 104, CRUST_LIGHT)
    cv.ellipse(648, 272, 128, 66, CRUST_LIGHT)
    cv.ellipse(322, 306, 72, 56, CRUST_DARK)            # toasted heel
    cv.ellipse(356, 330, 150, 42, CRUST_DARK)           # shadowed underside
    cv.ellipse(428, 262, 216, 128, CRUST)               # redraw dome over it
    cv.ellipse(420, 238, 186, 104, CRUST_LIGHT)
    cv.ellipse(648, 272, 128, 66, CRUST_LIGHT)
    cv.ellipse(408, 192, 84, 26, FLOUR)                 # flour dusting
    cv.ellipse(596, 222, 56, 20, FLOUR_SHADE)
    cv.ellipse(300, 232, 36, 16, FLOUR_SHADE)
    # Scoring slashes, opened like a grin on the proud side only.
    for x0, y0, x1, y1 in ((322, 262, 392, 222), (414, 244, 484, 206),
                           (506, 240, 566, 212)):
        cv.thick_line([(x0, y0), (x1, y1)], 17, SCORE)
        cv.thick_line([(x0, y0 + 10), (x1, y1 + 10)], 6, CRUST_DARK)
    cv.thick_line([(640, 268), (700, 248)], 13, SCORE)  # one shy slash
    # A few flour motes still settling around the triumph.
    for cx, cy, r in ((268, 210, 9), (806, 196, 8), (700, 150, 7),
                      (330, 130, 6), (862, 300, 7)):
        cv.ellipse(cx, cy, r, r, FLOUR)
    sparkle(cv, 196, 262, 34)
    sparkle(cv, 856, 240, 28)
    sparkle(cv, 512, 108, 24)


def write_png(path, rgb):
    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + bytes(rgb[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    path.write_bytes(png)
    return len(png)


def main():
    cv = Canvas(W, H, WALL)
    draw_kitchen(cv)
    draw_flour_sack(cv)
    draw_robot(cv)
    draw_loaf(cv)
    OUT.mkdir(parents=True, exist_ok=True)
    size = write_png(OUT / "entry.png", cv.downsample())
    assert size <= 1_048_576, f"PNG is {size} bytes, gate is 1 MiB"
    print(f"loaf achieved: {W}x{H} PNG, {size} bytes, "
          "one eye proud, one eye worried")


if __name__ == "__main__":
    main()
