"""The festivals of India: lamps, colours, food and places, never a god or a holy person."""

import numpy as np

from ..engine import scene


@scene(sky=((38, 132, 220), (255, 214, 150)), accent="#ffd23f")
def sankranti(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.add(w * 0.8, h * 0.3, (255, 200, 90), 11 * k, 0.5)
    art.ball((w * 0.8, h * 0.3, 4 * k), (255, 244, 190))
    for i in range(4):
        cx = (t * (1 + i * 0.4) * k + i * w * 0.31) % (w * 1.3) - w * 0.15
        for j in range(4):
            art.mist(cx + j * 3 * k, h * (0.16 + 0.1 * (i % 3)) + (j % 2) * k, 2.4 * k, (255, 255, 255), 0.45)
    roof = h * 0.88
    for n in range(int(w / (13 * k)) + 1):
        art.box(
            (n * 13 + 6) * k,
            6 * k,
            roof - (n * 5 % 3) * 1.6 * k,
            h,
            ((150, 78, 70), (176, 100, 74), (128, 66, 84))[n % 3],
        )
        art.box(
            (n * 13 + 6) * k,
            6.4 * k,
            roof - (n * 5 % 3) * 1.6 * k - 0.5 * k,
            roof - (n * 5 % 3) * 1.6 * k + 0.2 * k,
            (236, 180, 120),
        )
    cols = ((236, 50, 70), (255, 206, 40), (40, 180, 110), (150, 70, 220), (255, 120, 30), (30, 90, 220))
    for n in range(max(5, int(w / k / 13))):
        x = (n + 0.5) * w / max(5, int(w / k / 13)) + np.sin(t * 0.7 + n * 1.9) * 4 * k
        y = h * (0.2 + 0.36 * ((n * 0.618) % 1)) + np.sin(t * 1.3 + n) * 2.2 * k
        s, tilt = (2.5 + n % 3 * 0.7) * k, np.sin(t * 1.6 + n) * 0.35
        gx = (n * 13 % int(w / k + 1)) * k
        art.line(x, y, gx * 0.25 + x * 0.75, roof, (255, 255, 255), 0.12, 0.5)
        at = art.area(x - 2 * s, x + 2 * s, y - 2 * s, y + 2 * s)
        if at:
            dx, dy = art.x[at] - x, art.y[at] - y
            u, v = dx * np.cos(tilt) + dy * np.sin(tilt), dy * np.cos(tilt) - dx * np.sin(tilt)
            art.blend(at, np.clip(s * 1.25 - np.abs(u) - np.abs(v) + 0.5, 0, 1), cols[n % 6], 1)
            art.blend(at, np.clip(s * 1.25 - np.abs(u) - np.abs(v) + 0.5, 0, 1) * (u * v > 0), cols[(n + 1) % 6], 1)
        for j in range(4):
            art.ball(
                (x + np.sin(t * 5 + j + n) * 0.8 * k - tilt * s, y + s * 1.3 + j * 1.2 * k, 0.5 * k), cols[(n + 1) % 6]
            )
        if n % 2 == 0:
            art.person(gx * 0.25 + x * 0.75, roof + k, 0.7, (60, 30, 50), 2 + np.sin(t * 3 + n) * 0.5)


@scene(sky=((8, 8, 30), (70, 30, 40)), accent="#ff9447")
def lohri(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.night()
    art.land(0, 0.8, 0.05, (26, 16, 34))
    fx, foot = w / 2, h * 0.88
    art.add(fx, foot - 6 * k, (255, 110, 20), 16 * k, 0.75 + 0.08 * np.sin(t * 9))
    for n in range(int(w / (9 * k))):
        x = (n + 0.5) * 9 * k
        if abs(x - fx) > 10 * k:
            art.person(
                x,
                h * 0.93 + np.abs(np.sin(t * 5 + n)) * -1.2 * k,
                1.1,
                (50, 22, 36),
                t * 5 + n,
                ((176, 40, 80), None, (210, 130, 30), None)[n % 4],
            )
    for a, b in ((-5, 4), (5, -4), (-3, 6), (3, -6)):
        art.line(fx + a * k, foot + k, fx + b * 0.3 * k, foot - 3 * k, (92, 48, 24), 0.9)
    for c, r0, top in (((255, 90, 16), 4.6, 17), ((255, 160, 30), 3.2, 12), ((255, 236, 130), 1.8, 7)):
        for j in range(7):
            q = (t * 1.5 + j / 7) % 1
            art.mist(
                fx + np.sin(t * 4 + j * 2 + q * 5) * r0 * 0.5 * k * (1 - q * 0.4),
                foot - q * top * k,
                r0 * k * (1 - q) + 0.5 * k,
                c,
                0.85,
            )
    art.spark(fx, foot - 9 * k, 2, 8, (255, 190, 80), 1.6)
    art.sparkle(-5, 0.97)


@scene(sky=((255, 240, 214), (255, 206, 160)), accent="#ff5fa2")
def holi(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    cols = ((255, 30, 120), (255, 196, 0), (0, 190, 120), (120, 50, 230), (0, 160, 255), (255, 104, 20))
    for n in range(10):  # clouds of colour that open and fade
        age = (t * 0.32 + n * 0.377) % 1
        turn = int(t * 0.32 + n * 0.377)
        x, y = ((n * 0.618 + turn * 0.37) % 1) * w, h * (0.2 + 0.5 * ((n * 0.381 + turn * 0.21) % 1))
        for j in range(6):
            a = j * 1.05 + n
            d = 7 * k * age**0.4
            art.mist(
                x + np.cos(a) * d * 1.3,
                y + np.sin(a) * d * 0.8 - age * 3 * k,
                (2 + 5 * age**0.5) * k,
                cols[(n + turn) % 6],
                0.62 * (1 - age) ** 0.7,
            )
    for n in range(int(w / (8 * k)) + 1):
        art.person(
            (n * 8 + 3) * k,
            h * 0.99 - abs(np.sin(t * 4.5 + n * 1.3)) * 2 * k,
            1.35,
            np.array(((70, 26, 80), (90, 30, 60), (40, 40, 100))[n % 3]),
            1.5 + np.sin(t * 4 + n) * 0.8,
            cols[n % 6] if n % 2 else None,
        )
        if art.r.random() < 0.05:
            art.spark((n * 8 + 3) * k, h * 0.6, int(12 + 8 * min(k, 3)), 15, cols[art.r.integers(6)], 1.3)
    art.sparkle(9, 0.97)


@scene(sky=((6, 22, 46), (24, 96, 104)), accent="#7fe3d0")
def eid(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.night((255, 240, 200))
    mx, my = w * 0.76, h * 0.26
    art.add(mx, my, (150, 170, 120), 12 * k, 0.5)
    at = art.area(mx - 7 * k, mx + 7 * k, my - 7 * k, my + 7 * k)
    if at:
        a = np.clip(5.4 * k - np.hypot(art.x[at] - mx, art.y[at] - my) + 0.5, 0, 1) * np.clip(
            np.hypot(art.x[at] - mx - 2.2 * k, art.y[at] - my + 1.1 * k) - 4.6 * k + 0.5, 0, 1
        )
        art.blend(at, a, (255, 240, 190), 1)
    for far, col, off in ((0.8, (18, 74, 88), 25), (1.15, (8, 34, 50), 0)):
        foot = h * 0.95
        for n in range(int(w / (38 * k)) + 2):
            x, q = (n * 38 + 12 + off) * k, k * far
            art.box(x, 9 * q, foot - 8 * q, foot + 5 * k, col)
            art.ball((x, foot - 9.5 * q, 5.2 * q), col)
            art.cone((x, foot - 18 * q, foot - 13.6 * q, 1.2 * q), col)
            for d in (-12, 12):
                art.box(x + d * q, 1.1 * q, foot - 17 * q, foot + 5 * k, col)
                art.box(x + d * q, 1.7 * q, foot - 14 * q, foot - 13.2 * q, col)
                art.ball((x + d * q, foot - 17.4 * q, 1.5 * q), col)
                art.cone((x + d * q, foot - 21 * q, foot - 18 * q, 0.7 * q), col)
            if far > 1:
                for d in (-6, -2, 2, 6):
                    art.box(x + d * q, 0.9 * q, foot - 4.6 * q, foot - 1.5 * q, (255, 204, 110))
                    art.ball((x + d * q, foot - 4.6 * q, 0.9 * q), (255, 204, 110))
    for n in range(int(w / (15 * k)) + 1):  # lanterns
        sw = np.sin(t * 1.1 + n * 1.7) * 1.1 * k
        x, y, c = (n * 15 + 5) * k + sw, (6 + n * 5 % 7) * k, ((255, 176, 60), (255, 110, 120), (110, 230, 210))[n % 3]
        art.line(x - sw, 0, x, y - 2.4 * k, (210, 180, 120), 0.15)
        art.add(x, y, c, 4.4 * k, 0.5 + 0.1 * np.sin(t * 3 + n))
        art.ball((x, y, 1.9 * k, 0.85), c)
        art.ball((x, y, 0.9 * k), (255, 250, 220))
        art.cone((x, y - 3 * k, y - 1.4 * k, 1.5 * k), (190, 140, 60))
        art.box(x, 1.0 * k, y + 1.6 * k, y + 2.2 * k, (190, 140, 60))


@scene(sky=((255, 150, 70), (255, 226, 140)), accent="#ffc857")
def baisakhi(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.add(w * 0.5, h * 0.48, (255, 190, 60), 16 * k, 0.5)
    art.ball((w * 0.5, h * 0.48, 6 * k), (255, 246, 196))
    art.land(0, 0.66, 0.08, (226, 150, 60))
    art.land(1, 0.74, 0.05, (206, 134, 40))
    for n in range(int(w / (17 * k)) + 1):
        art.person(
            (n * 17 + 6) * k,
            h * 0.84 - abs(np.sin(t * 4.4 + n)) * 2.2 * k,
            1.2,
            (96, 40, 30),
            1.7 + np.sin(t * 4.4 + n) * 0.9,
            ((214, 40, 70), None, (30, 120, 170))[n % 3],
        )
    for row in range(3):  # wheat in the wind
        gap = (1.5 - row * 0.1) * k
        foot = h * (1.02 + row * 0.05)
        for n in range(int(w / gap) + 2):
            lean = (np.sin(t * 1.8 - n * 0.16 + row) + 0.4 * np.sin(t * 3.1 + n)) * 1.3 * k
            top = foot - (9.5 - row * 0.9 + (n * 7 % 5) * 0.35) * k
            art.line(n * gap, foot, n * gap + lean, top, (190 - row * 14, 130 - row * 12, 30), 0.22)
            art.ball((n * gap + lean, top, 1.25 * k, 0.42), (255 - row * 16, 206 - row * 20, 84 - row * 14))


@scene(sky=((74, 140, 214), (255, 226, 196)), accent="#ffb057")
def tricolour(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    for i, c in enumerate(((255, 153, 51), (255, 255, 255), (19, 136, 8))):  # smoke of three planes
        head = (t * 13 * k) % (w * 1.7) - w * 0.1
        y = h * (0.12 + i * 0.075)
        for j in range(16):
            art.mist(
                head - (3 + j * 4) * k, y + np.sin(j * 0.7 + t) * 0.6 * k, (1.1 + j * 0.12) * k, c, 0.75 * (1 - j / 17)
            )
        art.ball((head, y, 0.6 * k, 2.6), (50, 60, 84))
        art.cone((head - 0.6 * k, y - 1.5 * k, y + 0.2 * k, 1.1 * k), (50, 60, 84))
    art.land(0, 0.86, 0.05, (92, 142, 92))
    art.land(1, 0.93, 0.03, (56, 104, 70))
    fh = 17 * k
    fw, x0, y0 = fh * 1.5, w / 2 - fh * 0.75, h * 0.36
    art.box(x0 - 0.5 * k, 0.45 * k, y0 - 2 * k, h * 0.97, (196, 200, 210))
    art.ball((x0 - 0.5 * k, y0 - 2.3 * k, 0.9 * k), (255, 214, 90))
    at = art.area(x0, x0 + fw, y0 - 3 * k, y0 + fh + 3 * k)
    if at:
        u = (art.x[at] - x0) / fw
        wave = np.sin(u * 8 - t * 4.4) * 1.2 * k * np.clip(u * 2, 0, 1)
        v = (art.y[at] - y0 - wave) / fh
        shade = 1 - 0.16 * (np.cos(u * 8 - t * 4.4) + 1) / 2
        band = np.where(
            (v < 1 / 3)[..., None], (255, 153, 51), np.where((v < 2 / 3)[..., None], (255, 255, 255), (19, 136, 8))
        )
        cx, cy = (u - 0.5) * fw, (v - 0.5) * fh
        d, a, big = np.hypot(cx, cy), np.arctan2(cy, cx), fh / 6 * 0.92
        wheel = (
            (np.abs(d - big * 0.93) < max(0.45, big * 0.08))
            | (d < big * 0.16)
            | ((d < big) & (np.abs(np.sin(a * 12)) * d < max(0.18, big * 0.06) * 6) & (k > 3))
        )
        band = np.where(wheel[..., None], (0, 0, 136), band)
        m = ((v >= 0) & (v <= 1) & (u >= 0) & (u <= 1))[..., None]
        art.p[at] = np.where(m, band * shade[..., None], art.p[at])
    art.petals(((255, 153, 51), (255, 255, 255), (19, 160, 30)), 7)


@scene(sky=((122, 20, 66), (226, 78, 72)), accent="#ffc93c")
def rakhi(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    for i in range(5):
        art.add(w * (i + 0.5) / 5, h * (0.5 + 0.3 * np.sin(t * 0.5 + i * 2)), (255, 120, 60), 9 * k, 0.22)
    y, xs = h * 0.5, np.arange(0, art.w, max(1, k * 0.5))
    for i, c in enumerate(((255, 200, 60), (230, 30, 60), (255, 230, 150))):
        yy = y + np.sin(xs / (5 * k) + i * 2.1 + t * 1.2) * 1.4 * k
        for a in (-0.4, 0, 0.4):
            art.dots(xs, yy + a * k, c, 0.95)
    for x, s in ((w * 0.5, 1), (w * 0.17, 0.55), (w * 0.83, 0.55)):
        r = 12 * k * s
        art.add(x, y, (255, 190, 70), r * 1.1, 0.4)
        art.flower(
            x,
            y,
            r,
            (
                (1, 24, (255, 186, 30)),
                (0.86, 24, (200, 16, 60)),
                (0.7, 16, (255, 220, 110)),
                (0.58, 12, (20, 130, 120)),
                (0.44, 12, (255, 246, 220)),
                (0.32, 8, (214, 30, 80)),
                (0.17, 0, (255, 214, 70)),
            ),
            t * 0.35,
        )
        for j in range(12):
            a = j * np.pi / 6 + t * 0.35
            art.ball(
                (x + np.cos(a) * r * 0.78, y + np.sin(a) * r * 0.78, 0.6 * k * s),
                (255, 255, 255),
                0.6 + 0.4 * np.sin(t * 4 + j),
            )
    art.petals(((255, 200, 60), (255, 120, 140), (255, 240, 200)), 6)


@scene(sky=((10, 16, 62), (40, 74, 150)), accent="#8fb4ff")
def janmashtami(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.night()
    art.moon(w * 0.85, h * 0.24, 4 * k, (255, 250, 225), (90, 110, 190))
    art.garland(0, 2.4, 15)
    for n in range(max(3, int(w / (24 * k)))):  # pots of butter on ropes
        gap = w / max(3, int(w / (24 * k)))
        sw = np.sin(t * 1.4 + n * 1.3) * 1.6 * k
        x, y = (n + 0.5) * gap + sw, h * (0.44 + 0.1 * (n % 2))
        for d in (-1, 1):
            art.line(x - sw, 0, x + d * 2.2 * k, y - 3 * k, (222, 186, 120), 0.2)
        art.add(x, y, (255, 170, 70), 7 * k, 0.25)
        art.ball((x, y + 0.8 * k, 4.4 * k, 1.12), (186, 84, 40))
        art.box(x, 2.6 * k, y - 4.4 * k, y - 3 * k, (206, 104, 52))
        art.ball((x, y - 4.5 * k, 1.5 * k, 1.9), (255, 248, 226))
        for j in range(9):
            art.ball(
                (x + (j - 4) * 1.05 * k, y + (0.6 + 0.5 * (j % 2)) * k, 0.42 * k),
                ((255, 220, 90), (255, 255, 255))[j % 2],
            )
        drop = (t * 0.6 + n * 0.4) % 1
        art.ball((x + 2.4 * k, y - 3.6 * k + drop**2 * h * 0.5, 0.5 * k, 0.8), (255, 248, 226), 1 - drop * 0.5)
        fx, fy = x - 2 * k, y - 8.4 * k  # the peacock feather
        art.line(x - 0.4 * k, y - 4.4 * k, fx, fy, (90, 150, 70), 0.2)
        for r, c in ((2.5, (30, 130, 90)), (1.8, (190, 170, 50)), (1.25, (20, 160, 190)), (0.7, (20, 24, 110))):
            art.ball((fx, fy, r * k, 0.74), c)
    art.land(1, 0.92, 0.04, (14, 22, 66))
    for n in range(int(w / (10 * k)) + 1):
        art.lamp((n * 10 + 4) * k, h * 0.975, 0.62, n)


@scene(sky=((112, 14, 40), (232, 96, 34)), accent="#ffb347")
def ganesh(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    ang = np.arctan2(art.y - h * 0.5, art.x - w / 2) * 16 + t * 0.25
    art.fill(np.clip(np.sin(ang) * 3 + 0.5, 0, 1), (255, 170, 60), 0.13)
    art.add(w / 2, h * 0.5, (255, 190, 80), 15 * k, 0.55)
    for x in (w / 2 - 25 * k, w / 2 + 25 * k):  # drums
        hit = abs(np.sin(t * 6 + x))
        art.ball((x, h * 0.73, 4.6 * k, 1.35), (150, 50, 26))
        for d in (-1, 1):
            art.ball((x + d * 5.4 * k, h * 0.73, 3.9 * k, 0.34), (250, 232, 200))
        for d in (-3, -1, 1, 3):
            art.line(x + d * k, h * 0.73 - 4 * k, x + (d + 1) * k, h * 0.73 + 4 * k, (255, 206, 80), 0.2)
        art.line(x + 6.6 * k, h * 0.73 - (1 + 3 * hit) * k, x + 11 * k, h * 0.73 - 7 * k, (240, 200, 130), 0.35)
    py = h * 0.84  # sweets on a plate
    art.ball((w / 2, py, 3 * k, 4.6), (214, 160, 50), below=py)
    art.box(w / 2, 14 * k, py - 0.5 * k, py + 0.3 * k, (255, 214, 100))
    for row, count in enumerate((5, 4, 3, 2, 1)):
        for n in range(count):
            x, y = w / 2 + (n - (count - 1) / 2) * 4.5 * k, py - (1.9 + row * 3.1) * k
            art.ball((x, y, 2.1 * k), (255, 240, 210))
            art.cone((x, y - 3.7 * k, y - 0.8 * k, 1.8 * k), (255, 240, 210))
            for d in (-1, 0, 1):
                art.line(x + d * 1.1 * k, y + 1.2 * k, x, y - 3 * k, (226, 190, 140), 0.12, 0.8)
    art.garland(0, 4, 19)
    for n in range(int(w / (11 * k)) + 1):
        art.lamp((n * 11 + 4) * k, h * 0.985, 0.7, n)
    art.petals(((255, 70, 50), (255, 190, 40), (255, 240, 200)), 6)


@scene(sky=((255, 124, 84), (255, 218, 128)), accent="#ffd36e")
def onam(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.add(w * 0.7, h * 0.5, (255, 180, 80), 14 * k, 0.5)
    art.ball((w * 0.7, h * 0.5, 5.4 * k), (255, 240, 190))
    art.land(0, 0.62, 0.05, (210, 120, 84))
    for x, s in ((0.06, 1.1), (0.18, 0.8), (0.88, 0.9), (0.97, 1.15), (0.42, 0.55)):  # palms
        px, foot, top = x * w, h * 0.66, h * 0.66 - 19 * k * s
        tip = px + (3 + np.sin(t * 0.9 + x * 9)) * k * s * (1 if x < 0.5 else -1)
        art.line(px, foot, (px + tip) / 2, (foot + top) / 2, (70, 44, 40), 0.6 * s)
        art.line((px + tip) / 2, (foot + top) / 2, tip, top, (70, 44, 40), 0.5 * s)
        for j in range(9):
            a = j * np.pi / 8 + np.pi + np.sin(t * 1.2 + j) * 0.06
            mx, my = tip + np.cos(a) * 4.5 * k * s, top + np.sin(a) * 2.6 * k * s
            art.line(tip, top, mx, my, (24, 84, 60), 0.45 * s)
            art.line(mx, my, tip + np.cos(a) * 8 * k * s, my + 2.4 * k * s, (34, 104, 66), 0.35 * s)
    art.water(h * 0.66, (30, 104, 120), 0.5)
    bx, by = (t * 6 * k) % (w + 76 * k) - 38 * k, h * 0.84 + np.sin(t * 2) * 0.4 * k  # the snake boat
    at = art.area(bx - 32 * k, bx + 32 * k, by - 12 * k, by + 4 * k)
    if at:
        q = (art.x[at] - bx) / (30 * k)
        top = by - (np.abs(q) ** 3) * np.where(q < 0, 9, 3.6) * k
        art.blend(
            at,
            np.clip(art.y[at] - top, 0, 1)
            * np.clip(top + 2.2 * k * (1 - np.abs(q) ** 4) + 0.6 * k - art.y[at], 0, 1)
            * (np.abs(q) < 1),
            (52, 26, 26),
            1,
        )
        art.blend(
            at, np.clip(0.4 * k + 0.5 - np.abs(art.y[at] - top - 0.3 * k), 0, 1) * (np.abs(q) < 1), (255, 206, 90), 0.9
        )
    for n in range(14):
        x, pull = bx + (n * 3.3 - 21) * k, np.sin(t * 5)
        art.ball((x + pull * 0.7 * k, by - 3.6 * k, 0.85 * k), (110, 62, 44))
        art.line(x, by - 0.4 * k, x + pull * 0.7 * k, by - 2.8 * k, (255, 252, 240), 0.75)
        art.line(x + pull * k, by - 1.8 * k, x - (1.6 + pull * 1.6) * k, by + 3.2 * k, (240, 190, 110), 0.2)
    for d, c in ((-19, (255, 90, 70)), (4, (255, 200, 50)), (19, (255, 90, 70))):
        art.line(bx + d * k, by - k, bx + d * k, by - 9 * k, (120, 70, 50), 0.2)
        art.ball((bx + d * k, by - 8.4 * k, 2.8 * k, 1.25), c, below=by - 11.4 * k)
    for x, s in ((0.14, 1), (0.5, 1.15), (0.86, 1)):  # carpets of flowers
        art.flower(
            x * w,
            h * 0.99,
            6 * k * s,
            (
                (1, 20, (255, 240, 236)),
                (0.84, 20, (240, 60, 40)),
                (0.66, 14, (255, 196, 20)),
                (0.48, 12, (150, 40, 150)),
                (0.3, 8, (255, 130, 20)),
                (0.13, 0, (255, 250, 220)),
            ),
            t * 0.2,
        )


@scene(sky=((40, 8, 72), (170, 26, 98)), accent="#ff78c8")
def navratri(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    for i in range(4):
        a = np.sin(t * 0.6 + i * 1.6) * 16 * k
        spread = np.abs(art.x - (w * (i + 0.5) / 4 + a * art.y / h)) / (2 * k + art.y * 0.16)
        art.p += (np.exp(-(spread**2)) * (1 - art.y / h) * 0.4)[..., None] * np.array(
            ((255, 90, 180), (120, 120, 255), (255, 180, 60), (90, 230, 220))[i], np.float32
        )
    for i in range(3):
        art.lights((1 + i * 2) * k, 4 + i, i)
    art.fill(np.clip(art.y - h * 0.8, 0, 1), (70, 14, 62))
    ring = []
    count = max(8, int(w / k / 9))
    for n in range(count):  # the circle turns
        a = n / count * 6.283 + t * 0.55
        ring.append((np.sin(a), np.cos(a), n))
    for depth, side, n in sorted(ring):
        s = 1.0 + depth * 0.28
        skirt = ((235, 40, 90), (255, 170, 20), (20, 170, 130), (120, 60, 220), (0, 130, 220))[n % 5]
        foot = h * (0.87 + 0.09 * depth) - abs(np.sin(t * 5 + n)) * 1.2 * k
        art.ball((w / 2 + side * w * 0.44, h * (0.875 + 0.09 * depth), 0.5 * k, 5), (30, 4, 34), 0.5)
        art.person(
            w / 2 + side * w * 0.44, foot, s * 1.35, (92, 44, 50), 1.3 + np.sin(t * 5 + n * np.pi) * 0.9, skirt, True
        )


@scene(sky=((20, 8, 40), (150, 50, 30)), accent="#ffb03b")
def dussehra(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.night((255, 220, 190))
    art.land(0, 0.86, 0.04, (36, 14, 36))
    cycle = t % 11
    burn = np.clip((cycle - 3) / 3, 0, 1) * np.clip((11 - cycle) / 1.2, 0, 1)
    x, foot = w * 0.66, h * 0.92
    art.add(x, foot - 12 * k, (255, 100, 20), 16 * k, 0.25 + 0.6 * burn)
    gold, red = (255, 196, 60), (170, 30, 40)  # the ten-headed figure of paper and wood
    for d in (-1.6, 1.6):
        art.box(x + d * k, 1.1 * k, foot - 7 * k, foot, (60, 30, 90))
    art.cone((x, foot - 19 * k, foot - 5 * k, 5.6 * k), red)
    art.box(x, 3.6 * k, foot - 11.4 * k, foot - 10.4 * k, gold)
    for d in (-1, 1):
        art.line(x, foot - 16 * k, x + d * 8 * k, foot - 12 * k, red, 1.1)
        art.line(x + d * 8 * k, foot - 9 * k, x + d * 9.4 * k, foot - 19 * k, gold, 0.35)
    for j in (*range(-5, 0), *range(4, 0, -1), 0):
        hx, r = x + j * 2.7 * k, (1.7 if j else 2.5) * k
        art.cone((hx, foot - 21 * k - r * 2.3, foot - 20 * k - r * 0.4, r * 1.1), gold)
        art.ball((hx, foot - 20 * k, r), (214, 140, 80))
        for e in (-0.4, 0.4):
            art.ball((hx + e * r, foot - 20.2 * k, r * 0.22), (30, 10, 20))
        art.box(hx, r * 0.6, foot - 20 * k + r * 0.3, foot - 20 * k + r * 0.5, (40, 16, 20))
    if cycle < 3:  # the arrow of fire
        q = cycle / 3
        ax, ay = w * 0.04 + (x - w * 0.04) * q, h * 0.8 + (foot - 14 * k - h * 0.8) * q - np.sin(q * np.pi) * h * 0.4
        vy = (foot - 14 * k - h * 0.8) - np.cos(q * np.pi) * np.pi * h * 0.4
        n = np.hypot(x - w * 0.04, vy)
        art.line(ax - (x - w * 0.04) / n * 7 * k, ay - vy / n * 7 * k, ax, ay, (255, 230, 170), 0.4)
        art.add(ax, ay, (255, 140, 40), 3 * k, 1.1)
        art.spark(ax, ay, 2, 3, (255, 180, 70), 0.7)
    for j in range(int(26 * burn)):
        q = (t * 1.3 + j * 0.137) % 1
        art.mist(
            x + np.sin(j * 2.4) * 8 * k * (1 - q * 0.5) + np.sin(t * 5 + j) * k,
            foot - (j % 5) * 3 * k - q * 13 * k,
            (2.7 * (1 - q) + 0.5) * k,
            ((255, 90, 16), (255, 160, 30), (255, 230, 120))[j % 3],
            0.8 * burn,
        )
    if burn > 0.3:
        art.spark(x, foot - 16 * k, 3, 12, (255, 190, 90), 1.6)
        art.rocket((0.5, 1.4), 0.08, 0.3)
    for n in range(int(w / (6 * k)) + 1):
        if n * 6 * k < w * 0.5 or n * 6 * k > w * 0.84:
            art.person(
                (n * 6 + 2) * k,
                h * 1.02 - abs(np.sin(t * 4 + n)) * 0.9 * k * (1 + burn),
                0.85,
                (18, 6, 26),
                1.5 + np.sin(t * 4 + n * 2) * 0.6 if burn > 0.2 else 0.2,
            )
    art.sparkle(2.5, 0.96)


@scene(sky=((12, 8, 44), (84, 26, 84)), accent="#ffc145")
def diwali(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.night((255, 230, 200))
    art.rocket((0.35, 1.3))
    art.sparkle(4.5, 0.95)
    art.land(0, 0.72, 0.03, (36, 14, 58))
    for n in range(int(w / (16 * k)) + 1):  # homes with lamps on each roof
        x, top = (n * 16 + 7) * k, h * (0.62 + 0.05 * (n * 3 % 3))
        art.box(x, 7.4 * k, top, h, ((58, 24, 76), (72, 28, 70), (48, 22, 84))[n % 3])
        for d in (-4, 0, 4):
            art.box(x + d * k, 1.1 * k, top + 2.4 * k, top + 5.2 * k, (255, 186, 80), 0.9)
            art.ball((x + d * k, top + 2.4 * k, 1.1 * k), (255, 186, 80), 0.9)
        for j in range(6):
            f = 0.7 + 0.3 * np.sin(t * 8 + j * 2 + n)
            art.add(x + (j - 2.5) * 2.7 * k, top - 0.5 * k, (255, 170, 50), 1.1 * k, f)
    for n in range(max(2, int(w / (34 * k)))):  # sky lanterns with tails
        gap = w / max(2, int(w / (34 * k)))
        sw = np.sin(t * 1.2 + n * 2) * 1.2 * k
        x, y, c = (n + 0.5) * gap + sw, 8 * k, ((255, 90, 60), (255, 190, 40), (230, 60, 160))[n % 3]
        art.line(x - sw, 0, x, y - 4 * k, (220, 190, 140), 0.15)
        art.add(x, y, c, 7 * k, 0.5)
        art.cone((x, y - 4.4 * k, y, 3.7 * k), c)
        at = art.area(x - 4 * k, x + 4 * k, y, y + 4.4 * k)
        if at:
            art.blend(
                at,
                np.clip(3.7 * k * (1 - (art.y[at] - y) / (4.4 * k)) + 0.5 - np.abs(art.x[at] - x), 0, 1)
                * (art.y[at] >= y),
                np.array(c) * 0.86,
                1,
            )
        art.ball((x, y, 1.6 * k), (255, 246, 200), 0.9)
        for j in range(-2, 3):
            art.line(
                x + j * 0.5 * k,
                y + 3.6 * k,
                x + (j * 0.8 + np.sin(t * 3 + j) * 0.5) * k,
                y + 8.4 * k,
                (255, 220, 120),
                0.2,
            )
    art.fill(np.clip(art.y - h * 0.84, 0, 1), (54, 18, 50))
    art.flower(
        w / 2,
        h * 0.985,
        8.6 * k,
        (
            (1, 24, (255, 60, 130)),
            (0.84, 24, (255, 206, 40)),
            (0.68, 16, (40, 180, 170)),
            (0.5, 12, (255, 255, 255)),
            (0.36, 8, (150, 60, 220)),
            (0.18, 0, (255, 150, 30)),
        ),
        t * 0.12,
    )
    for n in range(int(w / (9 * k)) + 1):
        x = (n * 9 + 4) * k
        if abs(x - w / 2) > 9 * k:
            art.lamp(x, h * (0.93 + 0.035 * (n % 2)), 0.92, n)


@scene(sky=((8, 14, 46), (40, 44, 110)), accent="#f6c453")
def gurpurab(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.night()
    art.moon(w * 0.86, h * 0.2, 3.6 * k, (255, 250, 225), (110, 120, 180))
    art.rocket((0.9, 2.4), 0.08, 0.3)
    art.sparkle(4, 0.95)
    base, x, gold = h * 0.72, w / 2, (246, 190, 60)
    for n in range(int(w / (12 * k)) + 1):
        art.box((n * 12 + 5) * k, 6.2 * k, base - 5 * k, base, (228, 220, 230), 0.8)
        art.box((n * 12 + 5) * k, 1.6 * k, base - 3.6 * k, base, (255, 206, 120))
        art.ball(((n * 12 + 5) * k, base - 5.4 * k, 1.4 * k), (240, 236, 240), 0.9)
    art.add(x, base - 8 * k, (255, 180, 60), 16 * k, 0.6)
    art.box(x, 10 * k, base - 8 * k, base, (250, 244, 236))
    art.box(x, 10.6 * k, base - 13 * k, base - 7.6 * k, gold)
    art.box(x, 7 * k, base - 16 * k, base - 13 * k, (232, 172, 46))
    for d in (-7.5, -2.5, 2.5, 7.5):
        art.box(x + d * k, 1.3 * k, base - 5.4 * k, base, (190, 120, 50))
        art.ball((x + d * k, base - 5.4 * k, 1.3 * k), (190, 120, 50))
        art.box(x + d * k, 1.2 * k, base - 11.6 * k, base - 9 * k, (150, 92, 26))
    art.ball((x, base - 17.6 * k, 4.4 * k, 1.05), gold)
    art.ball((x - 1.4 * k, base - 19 * k, 1.2 * k), (255, 240, 170), 0.7)
    art.cone((x, base - 25 * k, base - 21.4 * k, 0.7 * k), gold)
    for d in (-9.4, 9.4):
        art.ball((x + d * k, base - 14 * k, 1.6 * k), gold)
        art.cone((x + d * k, base - 18 * k, base - 15.2 * k, 0.5 * k), gold)
    art.lights(base - 5.6 * k, 0, 0)
    art.water(base, (14, 24, 70), 0.62)
    for n in range(int(w / (11 * k)) + 1):
        art.lamp(
            ((n * 11 + t * 0.8) % (w / k + 8) - 4) * k,
            h * (0.86 + 0.1 * (n * 2 % 3) / 2) + np.sin(t * 1.5 + n) * 0.3 * k,
            0.5 + 0.1 * (n * 2 % 3),
            n,
        )


@scene(sky=((14, 14, 54), (150, 82, 110)), accent="#ffb0ce")
def lamps(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.night()
    art.moon(w * 0.5, h * 0.27, 5.4 * k, (255, 248, 220), (190, 140, 120))
    for i, (base, tall, c) in enumerate(
        ((0.6, 0.26, (96, 74, 126)), (0.62, 0.14, (58, 42, 92)))
    ):  # mountains with snow
        for n in range(int(w / (26 * k)) + 2):
            x, up = (n * 26 - i * 13) * k, h * tall * (0.7 + 0.3 * ((n * 7 + i) % 3) / 2)
            art.cone((x, h * base - up, h * base, 17 * k), c)
            art.cone((x, h * base - up, h * base - up * 0.72, 17 * 0.28 * k), (236, 232, 250), 0.85 - i * 0.35)
    art.water(h * 0.6, (24, 26, 80), 0.6)
    for n in range(3):  # lotus
        x, y = w * (0.2 + 0.3 * n), h * (0.9 + 0.04 * (n % 2)) + np.sin(t + n) * 0.3 * k
        art.ball((x, y + 1.3 * k, 1.1 * k, 5), (28, 96, 84))
        for a in (-1.15, 1.15, -0.75, 0.75, -0.38, 0.38, 0):
            art.ball(
                (x + a * 2.9 * k, y - (1.6 - abs(a) * 1.1) * k, 1.9 * k, 0.6),
                (255, 176 - abs(a) * 60, 206 - abs(a) * 30),
            )
    for n in range(max(8, int(w / k / 7))):
        far = (n * 0.618) % 1
        x = ((n * 17.3 + t * (0.6 + far)) % (w / k + 8) - 4) * k
        art.lamp(x, h * (0.66 + 0.28 * far) + np.sin(t * 1.4 + n) * 0.3 * k, 0.32 + 0.5 * far, n)
