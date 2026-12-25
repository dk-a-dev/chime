"""Spring, summer, monsoon, autumn and winter."""

import numpy as np

from ..engine import scene
from ..tools import dome, fall, palm, rain, rect, rgb, steam, tree


@scene(sky=((60, 60, 120), (150, 110, 150)), accent="#ff9fc8")
def spring(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    at = slice(0, int(h * 0.8))
    d = np.hypot((art.x[at] - w * 0.55) / 1.25, art.y[at] - h * 0.92) / k
    for i, c in enumerate(
        ((255, 80, 90), (255, 170, 60), (255, 236, 90), (90, 220, 120), (90, 170, 255), (180, 110, 255))
    ):
        art.blend(at, np.exp(-(((d - 29 + i * 1.5) / 0.8) ** 2)), c, 0.75)
    art.add(w * 0.86, h * 0.16, (255, 226, 130), 9 * k, 0.8)
    art.ball((w * 0.86, h * 0.16, 4 * k), (255, 240, 160))
    for i in range(3):
        x = (w * (0.3 + i * 0.37) + t * 1.5 * k) % (w * 1.2) - 0.1 * w
        for a, b, r in ((-3.4, 0.4, 1.8), (0, -0.6, 2.6), (3.6, 0.4, 2)):
            art.ball((x + a * k, h * (0.17 + 0.08 * (i % 2)) + b * k, r * k, 1.3), (255, 255, 255), 0.95)
    art.land(0, 0.78, 0.1, (70, 150, 110))
    art.land(1, 0.86, 0.05, (86, 200, 100))
    pinks = ((255, 150, 190), (255, 190, 214), (255, 120, 170), (255, 226, 236))
    tree(art, w * 0.2, h * 0.93, 1.4, (150, 96, 90), pinks)
    tree(art, w * 0.95, h * 0.92, 1, (150, 96, 90), pinks[::-1], 9)
    for n in range(int(w / (4.2 * k)) + 1):  # flowers that open
        x = n * 4.2 * k + (n * 7 % 3) * k
        tall = (3 + n * 5 % 4) * k
        y = h * 0.985
        o = 0.6 + 0.4 * np.sin(t * 0.8 + n)
        sway = np.sin(t * 1.5 + n * 0.6) * 0.8 * k
        art.line(x, y, x + sway, y - tall, (50, 170, 80), 0.35)
        c = ((255, 90, 130), (255, 214, 70), (190, 120, 255), (255, 255, 255), (255, 140, 60))[n % 5]
        for j in range(5):
            a = j * 1.257 + n
            art.ball((x + sway + np.cos(a) * 1.1 * k * o, y - tall + np.sin(a) * 1.1 * k * o, 0.8 * k), c)
        art.ball((x + sway, y - tall, 0.6 * k), (255, 230, 90) if n % 5 != 1 else (230, 110, 40))
    for i in range(5):  # butterflies
        x, y = w * (0.5 + 0.4 * np.sin(t * 0.23 + i * 1.9)), h * (0.6 + 0.16 * np.sin(t * 0.6 + i * 2.3))
        f = 0.25 + abs(np.sin(t * 8 + i))
        c = ((255, 160, 50), (110, 190, 255), (255, 110, 200), (255, 230, 90), (170, 130, 255))[i]
        for d in (-1, 1):
            art.ball((x + d * 1.3 * k * f, y - 0.7 * k, 1.3 * k, f), c)
            art.ball((x + d * 1 * k * f, y + 0.8 * k, 0.9 * k, f), c)
        art.line(x, y - 1.4 * k, x, y + 1.4 * k, (50, 30, 60), 0.3)
    q = np.sin(t * 1.4) * 0.5
    bx = w * 0.27 + np.sin(q) * 9 * k
    by = h * 0.93 - 14 * k + np.cos(q) * 9.5 * k  # a swing under the tree
    for d in (-1.6, 1.6):
        art.line(w * 0.27 + d * k, h * 0.93 - 15 * k, bx + d * k, by, (240, 220, 190), 0.22)
    art.line(bx - 2 * k, by, bx + 2 * k, by, (190, 110, 70), 0.5)
    art.line(bx, by - 0.6 * k, bx + 0.5 * k, by - 4 * k, (90, 120, 240), 1.1)
    art.ball((bx + 0.7 * k, by - 5.8 * k, 1.3 * k), (255, 214, 180))
    art.line(bx, by, bx + (2.8 + q * 2) * k, by + 0.8 * k, (90, 120, 240), 0.6)
    fall(art, max(20, int(w / k / 4)), pinks, 0.6, 0.09)


@scene(sky=((36, 26, 92), (190, 74, 80)), accent="#ffd34d")
def summer(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    sea = h * 0.56
    sx = w * 0.54
    art.add(sx, sea - 6 * k, (255, 170, 70), 22 * k, 0.75)
    art.ball((sx, sea - 5 * k, 8.5 * k), (255, 232, 120))
    for i in range(14):
        a = i * 0.4488 + t * 0.2
        art.line(
            sx + np.cos(a) * 10.4 * k,
            sea - 5 * k + np.sin(a) * 10.4 * k,
            sx + np.cos(a) * (13.5 + (i % 2) * 2) * k,
            sea - 5 * k + np.sin(a) * (13.5 + (i % 2) * 2) * k,
            (255, 220, 110),
            0.5,
            0.9,
        )
    for i in range(5):
        q = (t * 0.03 + i * 0.23) % 1.1
        x, y = w * q - 4 * k, h * (0.12 + 0.06 * (i % 3)) + np.sin(t + i) * k
        f = np.sin(t * 6 + i) * 1.3 * k
        art.line(x, y, x - 2.4 * k, y - k - f, (255, 255, 255), 0.35)
        art.line(x, y, x + 2.4 * k, y - k - f, (255, 255, 255), 0.35)
    art.water(sea, (20, 170, 200), 0.5)
    q = np.sin(t * 0.5)
    bx, by = w * 0.73 + q * 6 * k, sea + (3 + 0.5 * np.sin(t * 1.8)) * k  # a sail boat
    art.cone((bx, by - 12 * k, by - 2 * k, 4 * k), (255, 255, 255))
    art.cone((bx + 2.4 * k, by - 9 * k, by - 2 * k, 2 * k), (255, 90, 110))
    art.ball((bx, by - 1.6 * k, 2.4 * k, 2.4), (170, 80, 60), below=by - 1.6 * k)
    for r in range(3):
        x = art.x[0] / k
        line = h * (0.71 + 0.035 * r) + (np.sin(x / 6 + t * 1.6 + r * 2) * 0.8 + np.sin(t * 0.9 + r) * 1.2) * k
        art.dots(art.x[0], line, (255, 255, 255), 0.9 - 0.2 * r)
    sand = h * 0.84 + (np.sin(art.x[0] / (13 * k)) * 1 + np.sin(t * 0.9) * 0.8) * k
    low = slice(int(sand.min()) - 1, h)
    art.blend(low, np.clip(art.y[low] - sand[None, :] + 0.5, 0, 1), (246, 204, 132), 1)
    palm(art, w * 0.09, h * 0.93, 1.35, 1, (150, 96, 60), (60, 190, 100))
    palm(art, w * 0.94, h * 0.95, 1.15, -1, (150, 96, 60), (40, 170, 96))
    ux = w * 0.3  # sunshade, chair, cold drink
    art.line(ux, h * 0.95, ux + 2 * k, h * 0.62, (255, 255, 255), 0.4)
    for d in (0,):
        dome(
            art,
            ux + (2 + d * 1.9) * k,
            h * 0.64,
            (6.6 - abs(d) * 0.35) * k,
            1.5 - 0.22 * abs(d),
            (255, 80, 100) if d % 2 == 0 else (255, 250, 240),
        )
    for d in (-6, -2, 2, 6):
        art.line(ux + 2 * k, h * 0.64 - 6.4 * k, ux + (2 + d * 1.35) * k, h * 0.64, (255, 250, 240), 0.5)
    art.line(ux + 5 * k, h * 0.93, ux + 14 * k, h * 0.93, (90, 200, 220), 0.9)
    art.line(ux + 5 * k, h * 0.93, ux + 2.4 * k, h * 0.82, (90, 200, 220), 0.9)
    art.line(ux + 5.4 * k, h * 0.9, ux + 12.5 * k, h * 0.905, (200, 120, 80), 1)
    art.line(ux + 5.2 * k, h * 0.9, ux + 3.6 * k, h * 0.83, (255, 120, 60), 1.2)
    art.ball((ux + 3.2 * k, h * 0.79, 1.5 * k), (200, 120, 80))
    rect(art, ux + 2.6 * k, ux + 5 * k, h * 0.782, h * 0.797, (20, 20, 40))
    art.ball((w * 0.6, h * 0.91 - abs(np.sin(t * 2.6)) * 9 * k, 2.3 * k), (255, 255, 255))
    art.ball(
        (w * 0.6 + np.cos(t * 3) * k, h * 0.91 - abs(np.sin(t * 2.6)) * 9 * k + np.sin(t * 3) * k, 1.2 * k),
        (255, 70, 110),
    )
    c = w * 0.78 + np.sin(t * 0.7) * 5 * k
    art.ball((c, h * 0.94, 1.4 * k, 1.6), (255, 90, 60))
    for d in (-1, 1):
        art.ball((c + d * 3 * k, h * 0.94 - (1.8 + np.sin(t * 7) * 0.5) * k, 0.9 * k), (255, 90, 60))


@scene(sky=((10, 16, 34), (38, 56, 82)), accent="#8cc4ff")
def monsoon(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    flash = max(0, 1 - ((t + 1.2) % 5.2) * 3.5)
    art.p += rgb(120, 140, 190) * flash
    if flash > 0.2:
        x, y = w * 0.66, 0
        for i in range(8):
            x2, y2 = x + np.sin(i * 9.1 + int(t / 5.2)) * 4 * k, y + h * 0.075
            art.line(x, y, x2, y2, (240, 244, 255), 0.45)
            x, y = x2, y2
    road = h * 0.8
    for n in range(int(w / (11 * k)) + 1):  # houses with windows
        tall = (13 + (n * 37 % 9)) * k
        x = n * 11 * k
        rect(art, x, x + 10.4 * k, road - tall, road, (24 + n % 3 * 6, 32 + n % 3 * 5, 56))
        for a in range(3):
            for b in range(int(tall / (4 * k))):
                if (n * 7 + a * 5 + b * 3) % 4 < 2:
                    rect(
                        art,
                        x + (1.4 + a * 3) * k,
                        x + (3 + a * 3) * k,
                        road - tall + (1.6 + b * 4) * k,
                        road - tall + (3.8 + b * 4) * k,
                        (255, 200, 110),
                        0.75,
                    )
    ax = (t * 12 * k) % (w + 40 * k) - 20 * k  # the auto rickshaw
    sx = w * 0.22  # the tea stall
    art.add(sx, road - 9 * k, (255, 170, 70), 13 * k, 0.7)
    rect(art, sx - 8 * k, sx + 8 * k, road - 5 * k, road, (150, 84, 46))
    rect(art, sx - 8.6 * k, sx + 8.6 * k, road - 5.8 * k, road - 4.8 * k, (206, 130, 70))
    for d in (-7.6, 7.6):
        art.box(sx + d * k, 0.35 * k, road - 15 * k, road, (130, 80, 50))
    for i in range(9):
        rect(
            art,
            sx + (i * 2 - 9) * k,
            sx + (i * 2 - 7) * k,
            road - (16.5 + 0.3 * np.sin(i + t)) * k,
            road - 13.6 * k,
            (236, 70, 60) if i % 2 else (250, 240, 220),
        )
    art.ball((sx + 5.6 * k, road - 11.6 * k, 0.9 * k), (255, 246, 200))
    art.add(sx + 5.6 * k, road - 11.6 * k, (255, 200, 110), 4 * k, 0.8)
    art.person(sx - 1 * k, road - 5 * k, 1.05, rgb(60, 150, 130), 1 + 0.4 * np.sin(t * 2))
    art.ball((sx + 3 * k, road - 6.8 * k, 1.5 * k), (200, 206, 220))
    art.line(sx + 4.2 * k, road - 7 * k, sx + 5.6 * k, road - 8 * k, (200, 206, 220), 0.35)
    steam(art, sx + 3 * k, road - 8 * k, 9 * k)
    px = w * 0.52  # a person with an umbrella
    art.person(px, road + 2 * k, 1.25, rgb(240, 200, 60), 0.3)
    art.line(px + 1.8 * k, road - 4 * k, px + 1.8 * k, road - 13 * k, (220, 220, 230), 0.3)
    dome(art, px + 1.8 * k, road - 10 * k, 5 * k, 1.5, (255, 80, 120))
    for d in (-1, 0, 1):
        dome(art, px + (1.8 + d * 5) * k, road - 9.9 * k, 1.5 * k, 1.6, (255, 190, 205))
    foot = road + 3 * k
    art.add(ax + 11 * k, foot - 3 * k, (255, 240, 170), 6 * k, 0.9)
    art.ball((ax, foot - 7 * k, 4.6 * k, 1.5), (30, 34, 40), below=foot - 12 * k)
    rect(art, ax - 7 * k, ax + 7 * k, foot - 6 * k, foot - 1.4 * k, (28, 150, 80))
    rect(art, ax - 7 * k, ax + 7 * k, foot - 7.2 * k, foot - 5.6 * k, (255, 206, 40))
    rect(art, ax - 2.4 * k, ax + 4.6 * k, foot - 10 * k, foot - 7.2 * k, (150, 190, 220))
    art.ball((ax + 7.6 * k, foot - 3.4 * k, 0.9 * k), (255, 252, 214))
    for d in (-4.4, 4.8):
        art.ball((ax + d * k, foot - 0.6 * k, 1.5 * k), (14, 14, 20))
        art.ball((ax + d * k, foot - 0.6 * k, 0.6 * k), (170, 176, 190))
    art.water(int(h * 0.9), (84, 124, 186), 0.62)
    rain(art, 1.7, 0.22, (170, 205, 255), 1.0)
    r = art.r.random((int(w / k / 3), 2))
    art.dots(r[:, 0] * w, h * (0.89 + 0.1 * r[:, 1]), (220, 234, 255), 0.8)


@scene(sky=((40, 20, 44), (150, 74, 40)), accent="#ff9440")
def autumn(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.moon(w * 0.74, h * 0.3, 6.6 * k, (255, 214, 130), (230, 120, 50))
    art.land(0, 0.72, 0.12, (96, 46, 58))
    art.land(1, 0.82, 0.08, (150, 72, 44))
    for i in range(7):
        x = w * (0.4 + 0.5 * ((i * 0.618) % 1)) + np.sin(t * 0.3) * 9 * k
        y = h * (0.16 + 0.1 * ((i * 0.37) % 1))
        f = np.sin(t * 5 + i)
        art.line(x, y, x - 1.7 * k, y - f * k, (255, 230, 190), 0.3)
        art.line(x, y, x + 1.7 * k, y - f * k, (255, 230, 190), 0.3)
    ground = h * 0.9
    low = slice(int(ground), h)
    art.p[low] = rgb(170, 84, 34)
    r = np.random.default_rng(3).random((int(w / k * 2.4), 3))
    art.dots(
        r[:, 0] * w,
        ground + (r[:, 1] - 0.12) * (h - ground),
        np.array(((255, 150, 40), (240, 80, 40), (255, 206, 70)), np.float32)[(r[:, 2] * 3).astype(int)],
        1,
    )
    cols = ((255, 130, 30), (235, 66, 40), (255, 196, 50), (214, 92, 30))
    tree(art, w * 0.2, ground + k, 1.35, (130, 84, 66), cols)
    tree(art, w * 0.93, ground, 0.95, (130, 84, 66), cols[::-1], 8)
    b = w * 0.46  # a bench, a person with a hot cup, a fox
    for y in (5.4, 7.4, 3.6):
        art.line(b - 7 * k, ground - y * k, b + 7 * k, ground - y * k, (190, 120, 76), 0.45)
    for d in (-5.6, 5.6):
        art.line(b + d * k, ground - 3.6 * k, b + d * k, ground, (150, 160, 180), 0.45)
    art.line(b - 2 * k, ground - 8.8 * k, b - 2 * k, ground - 4.4 * k, (60, 150, 170), 1.8)
    art.ball((b - 2 * k, ground - 11.4 * k, 1.8 * k), (255, 214, 180))
    dome(art, b - 2 * k, ground - 11.8 * k, 2 * k, 1.1, (230, 70, 70))
    art.line(b - 3.4 * k, ground - 9.4 * k, b - 0.4 * k, ground - 9.4 * k, (255, 206, 80), 0.7)
    art.line(b - 1.4 * k, ground - 4.4 * k, b + 2.4 * k, ground - 4.2 * k, (70, 80, 140), 0.9)
    art.line(b + 2.4 * k, ground - 4.2 * k, b + 2.6 * k, ground, (70, 80, 140), 0.8)
    art.line(b - 1.6 * k, ground - 8 * k, b + 1.6 * k, ground - 7.4 * k, (60, 150, 170), 0.7)
    rect(art, b + 1.4 * k, b + 3 * k, ground - 8.8 * k, ground - 6.8 * k, (255, 255, 255))
    steam(art, b + 2.2 * k, ground - 9.4 * k, 6 * k, 5)
    fx = (t * 9 * k) % (w * 1.3) - w * 0.1
    hop = abs(np.sin(t * 7)) * 1.5 * k
    y = ground - 2.4 * k - hop
    art.ball((fx, y, 1.5 * k, 2.3), (255, 120, 40))
    art.ball((fx + 4 * k, y - 1.5 * k, 1.4 * k), (255, 120, 40))
    art.ball((fx + 5.4 * k, y - 1 * k, 0.7 * k), (255, 255, 255))
    for d in (-0.3, 1):
        art.cone((fx + (3.6 + d) * k, y - 4.4 * k, y - 2.2 * k, 0.6 * k), (255, 120, 40))
    art.line(fx - 3 * k, y, fx - 7 * k, y - 2.4 * k, (255, 120, 40), 1.1)
    art.ball((fx - 7.2 * k, y - 2.6 * k, 0.9 * k), (255, 255, 255))
    for d in (-2.4, 2.4):
        art.line(fx + d * k, y + k, fx + (d + np.sin(t * 14 + d)) * k, ground, (120, 50, 40), 0.4)
    fall(art, max(24, int(w / k / 2.4)), cols, 0.85, 0.13)


@scene(sky=((8, 14, 40), (52, 74, 120)), accent="#8fe0ff")
def winter(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    for i, c in enumerate(((60, 255, 170), (150, 110, 255), (60, 190, 255))):
        x = art.x[0] / k
        mid = h * (0.14 + 0.07 * i) + np.sin(x / 15 + t * 0.5 + i * 2) * h * 0.07
        low = slice(0, int(h * 0.55))
        d = (art.y[low] - mid[None, :]) / k
        art.p[low] += (np.exp(np.minimum(d / 4.5, -d / 1.2)) * (0.26 + 0.24 * np.sin(x / 4 + t * 1.6 + i))[None, :])[
            ..., None
        ].astype(np.float32) * rgb(*c)
    art.night()
    for x, tall, half in ((0.12, 21, 22), (0.42, 16, 18), (0.72, 24, 25), (0.98, 17, 18)):  # mountains with white tops
        y = h * 0.74
        art.cone((x * w, y - tall * k, y, half * k), (34, 48, 92))
        art.cone((x * w, y - tall * k, y - tall * 0.58 * k, half * 0.42 * k), (240, 246, 255))
    art.land(1, 0.8, 0.05, (190, 208, 240))
    for n in range(int(w / (8 * k)) + 1):
        x, z = n * 8 * k + (n * 13 % 5) * k, (0.75 + (n * 7 % 4) / 9) * k
        y = h * 0.82
        if not 0.16 < x / w < 0.4:
            for a, b, c, col in (
                (13, 7, 2.6, (40, 120, 110)),
                (10, 3.6, 3.5, (34, 106, 100)),
                (6.6, 0, 4.3, (28, 92, 90)),
            ):
                art.cone((x, y - a * z, y - b * z, c * z), col)
            art.cone((x, y - 13 * z, y - 10.6 * z, 1.1 * z), (250, 252, 255))
    c, y = w * 0.28, h * 0.86  # the cabin
    art.add(c, y - 5 * k, (255, 150, 60), 14 * k, 0.6)
    rect(art, c - 9 * k, c + 9 * k, y - 8 * k, y, (150, 86, 56))
    for i in range(5):
        rect(art, c - 9 * k, c + 9 * k, y - (i * 1.8 + 0.4) * k, y - i * 1.8 * k, (104, 58, 44))
    rect(art, c + 4 * k, c + 6.6 * k, y - 18 * k, y - 11 * k, (170, 90, 80))
    art.cone((c, y - 16.5 * k, y - 7.4 * k, 12 * k), (246, 250, 255))
    glow = 1 + 0.12 * np.sin(t * 9)
    for d in (-7.2, 3.6):
        rect(art, c + d * k, c + (d + 3.6) * k, y - 6.4 * k, y - 2.8 * k, (255, 200 * min(1, glow), 90))
    rect(art, c - 1.6 * k, c + 1.6 * k, y - 6 * k, y, (220, 70, 60))
    for j in range(6):
        q = (t * 0.17 + j / 6) % 1
        art.mist(
            c + 5.3 * k + q * 7 * k + np.sin(q * 6 + t) * k,
            y - 18.5 * k - q * 12 * k,
            (1 + 2.4 * q) * k,
            (220, 225, 240),
            0.6 * (1 - q),
        )
    low = slice(int(h * 0.86), h)
    art.p[low] = rgb(236, 243, 255)
    ice = art.area(w * 0.45, w * 0.97, h * 0.87, h * 0.985)
    e = np.hypot((art.x[ice] - w * 0.71) / (w * 0.25), (art.y[ice] - h * 0.928) / (h * 0.055))
    art.blend(ice, np.clip((1 - e) * 8, 0, 1), (110, 190, 240), 1)
    for i, col in enumerate(((255, 80, 100), (255, 206, 70), (120, 230, 150))):  # skaters
        a = t * 0.7 + i * 2.09
        x, y = w * 0.71 + np.cos(a) * w * 0.19, h * 0.935 + np.sin(a) * h * 0.03
        art.person(x, y, 1.05, rgb(*col), 1.2 + np.sin(t * 3 + i))
    m = w * 0.06
    for a, r in ((2, 3.2), (6.4, 2.4), (10, 1.8)):
        art.ball((m, h * 0.93 - a * k, r * k), (255, 255, 255))
    art.line(m, h * 0.93 - 10 * k, m + 2.6 * k, h * 0.93 - 9.6 * k, (255, 140, 40), 0.4)
    for d in (-0.4, 0.9):
        art.ball((m + d * k, h * 0.93 - 10.6 * k, 0.3 * k), (20, 20, 30))
    rect(art, m - 2 * k, m + 2 * k, h * 0.93 - 8.6 * k, h * 0.93 - 7.7 * k, (240, 70, 80))
    rect(art, m - 2.2 * k, m + 2.2 * k, h * 0.93 - 12 * k, h * 0.93 - 11.3 * k, (120, 130, 180))
    rect(art, m - 1.4 * k, m + 1.4 * k, h * 0.93 - 15 * k, h * 0.93 - 11.6 * k, (120, 130, 180))
    f = art.snow
    y = (f[:, 1] / h + t * (0.05 + 0.12 * f[:, 2])) % 1
    art.dots((f[:, 0] + np.sin(t * 0.8 + f[:, 3]) * 3 * k + t * 2 * k) % w, y * h, (255, 255, 255), 0.4 + 0.6 * f[:, 2])
