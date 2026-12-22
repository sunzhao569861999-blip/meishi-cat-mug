# The cat clearly did not knock over that mug.
# Pure-Python PNG (struct + zlib only, no PIL) so it runs in the scorer.
import math
import os
import struct
import zlib

W = H = 900
buf = bytearray(W * H * 3)


def px(x, y, c, a=255):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            buf[i], buf[i + 1], buf[i + 2] = c
        else:
            t = a / 255.0
            for k in range(3):
                buf[i + k] = int(buf[i + k] * (1 - t) + c[k] * t)


def rect(x0, y0, x1, y1, c, a=255):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            px(x, y, c, a)


def ellipse(cx, cy, rx, ry, c, a=255):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                px(x, y, c, a)


def ring(cx, cy, r, thick, c, a=255):
    for y in range(int(cy - r - thick), int(cy + r + thick) + 1):
        for x in range(int(cx - r - thick), int(cx + r + thick) + 1):
            if abs(math.hypot(x - cx, y - cy) - r) <= thick:
                px(x, y, c, a)


def line(x0, y0, x1, y1, thick, c, a=255):
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
    for i in range(n + 1):
        t = i / n
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick, thick, c, a)


def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1], y + 1, c, a)


def arc(cx, cy, r, a0, a1, thick, c, a=255):
    prev = None
    for i in range(61):
        t = a0 + (a1 - a0) * i / 60
        p = (cx + r * math.cos(t), cy + r * math.sin(t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], thick, c, a)
        prev = p


WALL = (250, 232, 204)
WALL_D = (240, 214, 178)
TABLE = (176, 120, 76)
TABLE_D = (146, 96, 58)
CAT = (128, 134, 148)
CAT_D = (96, 102, 118)
CAT_L = (214, 218, 228)
CREAM = (252, 248, 240)
DARK = (38, 34, 40)
PINK = (248, 160, 178)
GREEN = (86, 178, 110)
COFFEE = (96, 54, 30)
COFFEE_L = (140, 88, 50)
MUG = (52, 140, 200)
MUG_D = (36, 106, 160)


def background():
    rect(0, 0, W, 620, WALL)
    for x in range(0, W, 150):           # subtle wallpaper stripes
        rect(x, 0, x + 40, 620, WALL_D, 90)
    # window with morning light, top right
    rect(612, 64, 852, 330, (255, 252, 244))
    rect(628, 80, 836, 314, (186, 226, 250))
    ellipse(782, 138, 36, 36, (252, 214, 92))
    ellipse(688, 150, 56, 20, (255, 255, 255), 220)
    ellipse(742, 238, 66, 22, (255, 255, 255), 200)
    rect(724, 80, 740, 314, (255, 252, 244))
    rect(628, 188, 836, 204, (255, 252, 244))
    # picture frame, top left
    rect(70, 84, 268, 262, (150, 104, 64))
    rect(88, 102, 250, 244, (222, 240, 228))
    ellipse(169, 160, 40, 34, CAT)
    poly([(140, 140), (132, 104), (162, 126)], CAT)
    poly([(198, 140), (206, 104), (176, 126)], CAT)
    ellipse(155, 158, 6, 8, DARK)
    ellipse(183, 158, 6, 8, DARK)
    # table
    rect(0, 620, W, H, TABLE)
    rect(0, 620, W, 640, TABLE_D)
    for y in (700, 780, 850):
        rect(0, y, W, y + 4, TABLE_D, 110)


def coffee_spill():
    # big glossy puddle spreading from the mug toward the cat (but not touching paws)
    ellipse(640, 792, 220, 52, COFFEE)
    ellipse(520, 806, 130, 38, COFFEE)
    ellipse(760, 772, 120, 36, COFFEE)
    ellipse(600, 782, 150, 30, COFFEE_L, 160)
    ellipse(560, 776, 70, 14, (196, 140, 96), 170)   # shine
    for (x, y, r) in [(408, 828, 14), (452, 764, 10), (852, 828, 16),
                      (816, 724, 9), (486, 850, 9), (700, 852, 12)]:
        ellipse(x, y, r, r * 0.55, COFFEE)
    # splash droplets still in the air
    for (x, y, r) in [(742, 640, 9), (790, 596, 7), (700, 600, 6), (826, 656, 8)]:
        ellipse(x, y, r, r * 1.3, COFFEE_L)


def tipped_mug():
    # mug lying on its side, mouth facing left, coffee pouring out
    mx, my = 736, 712
    poly([(mx - 78, my - 62), (mx + 66, my - 74), (mx + 66, my + 58),
          (mx - 78, my + 66)], MUG)
    ellipse(mx - 78, my + 2, 26, 64, MUG_D)          # open mouth rim
    ellipse(mx - 82, my + 2, 17, 52, (30, 20, 16))  # dark inside
    ellipse(mx + 66, my - 8, 16, 66, MUG_D)          # base
    # handle sticking up
    arc(mx + 10, my - 84, 40, math.pi * 1.02, math.pi * 1.98, 11, MUG)
    # white stripe + heart on the mug
    rect(mx - 30, my - 68, mx - 6, my + 62, CREAM)
    ellipse(mx + 28, my - 14, 15, 14, (240, 92, 110))
    ellipse(mx + 50, my - 14, 15, 14, (240, 92, 110))
    poly([(mx + 14, my - 6), (mx + 64, my - 6), (mx + 39, my + 34)], (240, 92, 110))
    # coffee stream from mouth to puddle
    poly([(mx - 96, my + 18), (mx - 70, my + 26), (mx - 88, my + 76),
          (mx - 120, my + 76)], COFFEE)


def cat():
    cx = 330
    # tail curled around the side, tip striped
    arc(cx - 150, 740, 96, math.pi * 0.55, math.pi * 1.75, 30, CAT)
    arc(cx - 150, 740, 96, math.pi * 1.45, math.pi * 1.75, 30, CAT_D)
    # sitting body (pear shape from stacked ellipses)
    ellipse(cx, 700, 168, 128, CAT)
    ellipse(cx, 606, 138, 128, CAT)
    ellipse(cx, 668, 92, 108, CAT_L)                # chest/belly
    # haunches
    ellipse(cx - 138, 756, 66, 56, CAT)
    ellipse(cx + 138, 756, 66, 56, CAT)
    # front legs straight down, paws together and spotless
    line(cx - 44, 664, cx - 44, 796, 30, CAT)
    line(cx + 44, 664, cx + 44, 796, 30, CAT)
    ellipse(cx - 46, 806, 40, 22, CREAM)
    ellipse(cx + 46, 806, 40, 22, CREAM)
    for dx in (-14, 0, 14):                          # toe lines
        line(cx - 46 + dx, 794, cx - 46 + dx, 814, 2, CAT_D)
        line(cx + 46 + dx, 794, cx + 46 + dx, 814, 2, CAT_D)
    # head
    hx, hy = cx, 392
    poly([(hx - 118, hy - 66), (hx - 142, hy - 196), (hx - 34, hy - 122)], CAT)
    poly([(hx - 104, hy - 92), (hx - 118, hy - 168), (hx - 56, hy - 116)], PINK)
    poly([(hx + 118, hy - 66), (hx + 142, hy - 196), (hx + 34, hy - 122)], CAT)
    poly([(hx + 104, hy - 92), (hx + 118, hy - 168), (hx + 56, hy - 116)], PINK)
    ellipse(hx, hy, 152, 132, CAT)
    ellipse(hx, hy + 62, 88, 62, CAT_L)              # muzzle
    # tabby stripes on forehead
    for dx in (-52, 0, 52):
        line(hx + dx, hy - 126, hx + dx, hy - 84, 8, CAT_D)
    # huge innocent eyes, pupils looking up and AWAY from the mug (to the left)
    for ex in (hx - 62, hx + 62):
        ellipse(ex, hy - 14, 40, 46, CREAM)
        ellipse(ex - 16, hy - 30, 22, 28, GREEN)
        ellipse(ex - 16, hy - 30, 10, 20, DARK)
        ellipse(ex - 22, hy - 42, 7, 7, CREAM)
    # raised "who, me?" brows
    arc(hx - 62, hy - 66, 34, math.pi * 1.15, math.pi * 1.85, 5, CAT_D)
    arc(hx + 62, hy - 66, 34, math.pi * 1.15, math.pi * 1.85, 5, CAT_D)
    # nose + tiny innocent mouth
    poly([(hx - 14, hy + 38), (hx + 14, hy + 38), (hx, hy + 54)], PINK)
    arc(hx - 16, hy + 52, 16, math.pi * 0.15, math.pi * 0.95, 4, DARK)
    arc(hx + 16, hy + 52, 16, math.pi * 0.05, math.pi * 0.85, 4, DARK)
    # blush + whiskers
    ellipse(hx - 104, hy + 44, 24, 14, PINK, 150)
    ellipse(hx + 104, hy + 44, 24, 14, PINK, 150)
    for s in (-1, 1):
        for dy, tilt in ((-6, -14), (10, 0), (26, 14)):
            line(hx + s * 66, hy + 44 + dy, hx + s * 168, hy + 40 + dy + tilt,
                 3, (255, 255, 255), 210)
    # halo of innocence (Revised: flattened ellipse so it reads as a halo, not a ring)
    prev = None
    for i in range(61):
        t = i / 60 * 2 * math.pi
        p = (hx + 66 * math.cos(t), hy - 214 + 18 * math.sin(t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], 6, (252, 214, 92), 230)
        prev = p


def draw():
    background()
    coffee_spill()
    cat()
    tipped_mug()


def save_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    save_png(path)
    print("wrote", path, W, "x", H)


if __name__ == "__main__":
    main()
