"""Heroes, Bollywood, arcade and a lo-fi night."""

import numpy as np

from ..engine import scene
from ..tools import dome, pixels, rain, rect, rgb, steam

BUGS = (
    ("0100010", "0011100", "0110110", "1111111", "1011101", "0100010"),
    ("0011100", "1111111", "1101011", "1111111", "0101010", "1010101"),
    ("1000001", "0111110", "1101011", "1111111", "0100010", "1100011"),
)


@scene(sky=((10, 12, 36), (96, 44, 66)), accent="#7fb6ff")
def heroes(art):
    """Six heroes of our own on a roof, a portal over the city, and lightning."""
    w, h, k, t = art.w, art.h, art.k, art.t
    px, py = w * 0.5, h * 0.2
    art.add(px, py, (60, 130, 255), 13 * k, 0.6)
    for j in range(5):  # the portal turns
        r = (9 - j * 1.6) * k
        a = np.linspace(0, 6.283, int(r * 5)) + t * (1 + j * 0.4)
        art.dots(
            px + np.cos(a) * r * 1.9,
            py + np.sin(a) * r * 0.62,
            ((120, 200, 255), (200, 235, 255), (90, 130, 255), (170, 120, 255), (255, 255, 255))[j],
            0.55 + 0.45 * np.sin(a * 5 + j),
        )
    for i in range(7):  # ships that fall out of it
        q = (t * 0.16 + i * 0.143) % 1
        d = (i - 3) / 3
        x, y, z = px + d * q * w * 0.46, py + q * h * 0.34, (0.4 + q) * k
        art.line(x - 1.7 * z, y - 0.5 * z, x + 1.7 * z, y - 0.5 * z, (190, 120, 255), 0.35, min(1, q * 4))
        art.ball((x, y, 0.8 * z), (240, 190, 255), min(1, q * 4))
        if q > 0.93:
            art.spark(x, y, 6, 9, (255, 180, 80), 0.8)
    base = h * 0.84
    for n in range(int(w / (7 * k)) + 1):  # the city
        tall, x = (10 + n * 37 % 13) * k, n * 7 * k
        rect(art, x, x + 6.4 * k, base - tall, base + 3 * k, (26, 24, 58))
        for a in range(2):
            for b in range(int(tall / (3 * k))):
                if (n * 5 + a * 3 + b * 7) % 5 < 2:
                    rect(
                        art,
                        x + (1 + a * 2.6) * k,
                        x + (2.4 + a * 2.6) * k,
                        base - tall + (1 + b * 3) * k,
                        base - tall + (2.4 + b * 3) * k,
                        (255, 196, 110),
                        0.7,
                    )
    rect(art, 0, w, base + 1.5 * k, h, (58, 54, 86))
    rect(art, 0, w, base + 1.5 * k, base + 2.3 * k, (200, 190, 220))
    foot = base + 2 * k
    gap = 14.5 * k
    X = [px + (i - 2.5) * gap for i in range(6)]

    # 1: the juggler, with three balls of light
    art.person(X[0], foot, 1.45, rgb(130, 90, 210), 1.4)
    for j in range(3):
        a = t * 3 + j * 2.094
        x, y = X[0] + np.cos(a) * 4.4 * k, foot - (13.5 + np.sin(a) * 3.2) * k
        c = ((255, 210, 120), (120, 240, 255), (255, 130, 190))[j]
        art.add(x, y, c, 2.2 * k, 0.7)
        art.ball((x, y, 0.8 * k), c)
    # 2: Big rock, a giant of grey stone that beats the roof
    up, x, stone = max(0, np.sin(t * 5)), X[1], (150, 146, 160)
    for d in (-1, 1):
        rect(art, x + d * 1.9 * k - 1.2 * k, x + d * 1.9 * k + 1.2 * k, foot - 4 * k, foot, (104, 100, 118))
        art.line(x + d * 3 * k, foot - 9.6 * k, x + d * 5.6 * k, foot - (3 + 11 * up) * k, stone, 1.25)
        rect(art, x + (d * 5.6 - 1.6) * k, x + (d * 5.6 + 1.6) * k, foot - (4.6 + 11 * up) * k, foot - (1.6 + 11 * up) * k, stone)
    rect(art, x - 3.8 * k, x + 3.8 * k, foot - 11 * k, foot - 3.6 * k, stone)
    rect(art, x - 1.9 * k, x + 1.9 * k, foot - 14.6 * k, foot - 11.4 * k, (176, 172, 186))
    for d in (-0.9, 0.9):
        art.ball((x + d * k, foot - 13 * k, 0.5 * k), (255, 190, 80))
    # 3: the one with the umbrella
    x = X[2]
    art.person(x, foot, 1.6, rgb(60, 200, 190), 1.6)
    art.line(x + 4 * k, foot - 9 * k, x + 4 * k, foot - 19 * k, (200, 200, 215), 0.35)
    dome(art, x + 4 * k, foot - 15.5 * k, 4.4 * k, 1.3, (255, 200, 70))
    # 4: the electrician: the lightning comes to the big spanner
    x = X[3]
    art.person(x, foot, 1.6, rgb(255, 150, 60), 1.5)
    hx, hy = x + 4.3 * k, foot - 17.5 * k
    art.line(hx, hy, hx, hy + 6 * k, (190, 200, 215), 0.7)
    for d in (-1, 1):
        art.line(hx, hy, hx + d * 1.7 * k, hy - 1.2 * k, (225, 232, 245), 0.7)
        art.line(hx + d * 1.7 * k, hy - 1.2 * k, hx + d * 1.5 * k, hy - 3 * k, (225, 232, 245), 0.7)
    on = max(0, 1 - (t % 2.5) * 3.2)
    if on > 0:
        art.p += rgb(16, 22, 40) * on
        r = np.random.default_rng(int(t / 2.5))
        for b in range(3):
            x0, y0 = hx + (b - 1) * 6 * k, 0
            for i in range(6):
                x1 = hx if i == 5 else x0 + (hx - x0) * 0.3 + r.normal() * 2.6 * k
                y1 = (hy - 2 * k) * (i + 1) / 6
                art.line(x0, y0, x1, y1, (220, 240, 255), 0.4, min(1, on * 1.6))
                x0, y0 = x1, y1
        art.add(hx, hy, (150, 200, 255), 5 * k, on * 0.8)
        art.spark(hx, hy, 3, 9, (190, 225, 255), 0.5)
    # 5: the dancer with two ribbons
    art.person(X[4], foot, 1.4, rgb(255, 120, 180), 1 + np.sin(t * 3))
    for d in (-1, 1):
        q = np.linspace(0, 1, int(26 * k))
        x, y = X[4] + d * (3.6 + q * 4) * k, foot - (9 + q * 7 + np.sin(q * 9 - t * 6) * 1.6) * k
        art.dots(x, y, (255, 230, 130) if d > 0 else (130, 240, 255), 1)
    # 6: the rocket cat
    x, y, fur = X[5] + 3 * k + np.sin(t * 0.9) * 2 * k, foot - (9 + 1.6 * np.sin(t * 1.6)) * k, (250, 240, 225)
    art.ball((x, y - 3.4 * k, 3 * k, 1.3), fur)
    art.ball((x, y - 8.2 * k, 2.5 * k), fur)
    for d in (-1, 1):
        art.line(x + d * 1.7 * k, y - 9.6 * k, x + d * 2.1 * k, y - 11.6 * k, fur, 0.8)
        art.ball((x + d * 0.95 * k, y - 8.4 * k, 0.5 * k), (40, 40, 70))
        art.line(x + d * 2.4 * k, y - 5 * k, x + d * 4.4 * k, y - (6 + np.sin(t * 5)) * k, fur, 0.6)
        art.add(x + d * 2.2 * k, y + 1 * k, (255, 170, 80), 2.4 * k, 0.9)
        art.spark(x + d * 2.2 * k, y + k, 1, 2, (255, 210, 120), 0.5)
    art.line(x - 2.4 * k, y - 1.6 * k, x - (5.6 + np.sin(t * 4)) * k, y - 4.6 * k, fur, 0.5)
    art.sparkle(4, 0.96)


@scene(sky=((34, 4, 30), (120, 16, 52)), accent="#ff6fa0")
def bollywood(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    floor = h * 0.8
    cx = w / 2
    art.add(cx, h * 0.42, (255, 130, 40), 20 * k, 0.7)
    art.ball((cx, h * 0.42, 11 * k), (255, 176, 62))
    for i in range(20):  # sun rays that turn
        a = i * 0.314 + t * 0.25
        art.line(
            cx + np.cos(a) * 12.5 * k,
            h * 0.42 + np.sin(a) * 12.5 * k,
            cx + np.cos(a) * (17 + 2 * (i % 2)) * k,
            h * 0.42 + np.sin(a) * (17 + 2 * (i % 2)) * k,
            (255, 206, 90),
            0.5,
            0.85,
        )
    low = slice(0, int(floor))
    for i, c in enumerate(((255, 80, 170), (90, 190, 255), (255, 220, 110), (170, 110, 255))):
        x0, a = w * (0.2 + 0.2 * i), np.sin(t * 0.8 + i * 1.7) * 0.55
        off = (art.x[low] - x0 - np.tan(a) * art.y[low]) / (k + art.y[low] * 0.13)
        art.p[low] += (np.exp(-off * off) * 0.34)[..., None].astype(np.float32) * rgb(*c)
    at = slice(int(floor), h)
    art.p[at] = rgb(110, 20, 60) + ((np.floor((art.x[at] - cx) / (5 * k) / (1 + (art.y[at] - floor) / (8 * k)))) % 2)[
        ..., None
    ] * rgb(60, 24, 30)
    cols = ((255, 60, 130), (255, 170, 30), (60, 200, 160), (150, 90, 255), (60, 150, 255))
    step = np.sin(t * 5)
    n = max(2, int(w / k / 20))
    for i in range(-n, n + 1):
        if i:  # the chorus, all in one move
            art.person(
                cx + i * 9.5 * k + step * 1.6 * k,
                floor + 1.5 * k - abs(step) * 1.2 * k,
                1.1,
                rgb(*cols[i % 5]),
                1.7 + step * 1.1,
                cols[(i + 2) % 5],
            )
    art.person(
        cx - 5 * k + np.sin(t * 2.5) * k,
        floor + 4.5 * k - abs(np.cos(t * 5)) * 1.4 * k,
        1.75,
        rgb(250, 250, 255),
        2.2 - step * 0.8,
    )
    art.person(
        cx + 5 * k - np.sin(t * 2.5) * k,
        floor + 4.5 * k - abs(step) * 1.4 * k,
        1.75,
        rgb(255, 40, 80),
        2.2 + step * 0.8,
        (255, 50, 90),
    )
    for side in (0, 1):  # curtains
        d = art.x if side == 0 else w - 1 - art.x
        edge = (10 + 5 * (1 - art.y / h) ** 2 * 2 + 0.8 * np.sin(art.y / (5 * k) + t)) * k
        fold = 0.55 + 0.45 * np.sin(d / (1.1 * k) + np.sin(t + art.y / (9 * k)) * 0.5)
        m = np.clip(edge - d + 0.5, 0, 1)[..., None]
        art.p = art.p * (1 - m) + (rgb(190, 14, 44) * fold[..., None]) * m
    x = art.x[0]
    drop = (4.5 + 2.4 * np.abs(np.sin(x / (9 * k)))) * k
    m = np.clip(drop[None, :] - art.y + 0.5, 0, 1)[..., None]
    art.p = art.p * (1 - m) + (rgb(214, 24, 52) * (0.7 + 0.3 * np.sin(art.x / (1.4 * k)))[..., None]) * m
    for i in range(int(w / (3.2 * k)) + 1):  # bulbs that run
        x0 = i * 3.2 * k
        y0 = (4.9 + 2.4 * abs(np.sin(x0 / (9 * k)))) * k
        on = (i + int(t * 5)) % 3 == 0
        art.add(x0, y0, (255, 210, 100), 1.6 * k, 0.9 if on else 0.25)
        art.ball((x0, y0, 0.55 * k), (255, 246, 200) if on else (190, 130, 60))
    art.petals(((255, 70, 110), (255, 190, 40), (255, 240, 230)))
    art.p = art.p.astype(np.float32)


@scene(sky=((14, 4, 40), (120, 20, 110)), accent="#ff6fd0")
def arcade(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.night((200, 220, 255))
    line = h * 0.66
    art.add(w / 2, line - 8 * k, (255, 60, 150), 20 * k, 0.6)
    at = art.area(w / 2 - 13 * k, w / 2 + 13 * k, line - 21 * k, line)
    q = (art.y[at] - line + 21 * k) / (21 * k)
    m = (
        np.clip(12.5 * k - np.hypot(art.x[at] - w / 2, art.y[at] - line + 8.5 * k) + 0.5, 0, 1)
        * ((q < 0.42) | (((art.y[at] + t * 1.6 * k) / (2.6 * k)) % 1 > 0.34))
        * (art.y[at] < line)
    )
    art.blend(at, m, rgb(255, 226, 90) * (1 - q[..., None]) + rgb(255, 40, 140) * q[..., None], 1)
    x = art.x[0] / k
    peak = line - (2 + 5 * np.abs(((x / 13) % 2) - 1) + 3 * np.abs(((x / 5.3) % 2) - 1)) * k * np.clip(
        np.abs(art.x[0] - w / 2) / (w * 0.3), 0, 1.3
    )
    d = art.y - peak[None, :]
    low = slice(0, int(line))
    art.blend(low, np.clip(d[low] + 0.5, 0, 1), (34, 8, 62), 1)
    art.blend(low, np.clip(1 - np.abs(d[low]) / (0.45 * k), 0, 1), (80, 230, 255), 0.95)
    at = slice(int(line), h)
    far = (art.y[at] - line + 0.3 * k) / (h - line)
    grid = np.maximum(
        np.clip(1 - np.abs((((art.x[at] - w / 2) / (far * 13 * k) + 0.5) % 1) - 0.5) * far * 13 * k / (0.5 * k), 0, 1),
        np.clip(1 - np.abs(((1.4 / far + t * 1.5) % 1) - 0.5) * far * far * 14, 0, 1) * (far > 0.1),
    )
    art.p[at] = rgb(22, 6, 48) * (1 - grid[..., None]) + rgb(255, 60, 190) * grid[..., None]
    rect(art, 0, w, line - 0.3 * k, line + 0.4 * k, (255, 190, 240))
    size, hop = 0.72 * k, int(t * 2.2)
    side = abs(hop % 12 - 6) * 1.4 * k
    n = max(4, int(w / k / 10) - 1)
    shot = (t * 0.8) % 1
    target = (int(t * 0.8) * 3) % n
    for r in range(3):
        for i in range(n):
            c = ((120, 255, 150), (90, 220, 255), (255, 220, 90))[r]
            x0, y0 = 5 * k + i * 10 * k + side + (hop % 2) * 0.3 * k, h * 0.07 + r * 6.4 * k
            if r == 2 and i == target and shot > 0.72:
                if shot < 0.78:
                    art.spark(x0 + 2.5 * k, y0 + 2 * k, 14, 12, (255, 200, 90), 0.7)
                continue
            pixels(art, BUGS[r], x0, y0, size, c)
    ship = 7.5 * k + target * 10 * k + side
    pixels(
        art,
        ("0001000", "0011100", "0111110", "1111111", "1101011"),
        ship - 2.6 * k,
        h * 0.86,
        0.85 * k,
        (255, 255, 255),
    )
    art.add(ship, h * 0.985, (90, 200, 255), 3 * k, 1)
    if shot < 0.72:
        y = h * 0.84 - (h * 0.84 - h * 0.07 - 16 * k) * shot / 0.72
        rect(art, ship - 0.3 * k, ship + 0.4 * k, y - 2.2 * k, y, (255, 255, 160))
        art.add(ship, y - k, (255, 230, 90), 2 * k, 0.7)
    art.sparkle(0, 0.95)


@scene(sky=((26, 16, 44), (58, 34, 66)), accent="#ffb08a")
def lofi(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    desk = h * 0.8
    x0, x1, y0, y1 = w * 0.3, w * 0.74, h * 0.08, h * 0.64
    at = (slice(int(y0), int(y1)), slice(int(x0), int(x1)))
    q = (art.y[at] - y0) / (y1 - y0)
    art.p[at] = rgb(16, 26, 74) * (1 - q[..., None]) + rgb(96, 66, 140) * q[..., None]
    art.moon(w * 0.64, h * 0.2, 2.6 * k, (255, 244, 214), (110, 110, 170))
    for n in range(int((x1 - x0) / (5 * k)) + 1):
        tall, x = (5 + n * 31 % 9) * k, x0 + n * 5 * k
        rect(art, x, min(x + 4.6 * k, x1), y1 - tall, y1, (22, 22, 54))
        for b in range(int(tall / (2.2 * k))):
            for a in range(2):
                if (n * 5 + a * 3 + b * 7 + int(t * 0.4 + n)) % 3:
                    rect(
                        art,
                        x + (0.8 + a * 1.9) * k,
                        min(x + (1.8 + a * 1.9) * k, x1),
                        y1 - tall + (0.8 + b * 2.2) * k,
                        y1 - tall + (1.9 + b * 2.2) * k,
                        (255, 206, 120),
                        0.85,
                    )
    keep = art.p.copy()
    rain(art, 0.55, 0.1, (190, 206, 255), 0.6)
    new = art.p[at].copy()
    art.p = keep
    art.p[at] = new
    for x in (x0, (x0 + x1) / 2, x1):
        rect(art, x - 0.6 * k, x + 0.6 * k, y0, y1, (150, 96, 88))
    for y in (y0, y1):
        rect(art, x0 - 0.6 * k, x1 + 0.6 * k, y - 0.6 * k, y + 0.6 * k, (170, 110, 96))
    rect(art, x0 - 2 * k, x1 + 2 * k, y1, y1 + 1.4 * k, (196, 132, 108))
    cx, cy = w * 0.37, y1  # the cat
    dark = (240, 150, 70)
    art.ball((cx, cy - 2.6 * k, 2.9 * k, 1.15), dark)
    art.ball((cx + 2.2 * k, cy - 6 * k + np.sin(t * 1.5) * 0.2 * k, 2 * k), dark)
    for d in (-1.2, 1.2):
        art.cone((cx + (2.2 + d) * k, cy - 9 * k, cy - 6.8 * k, 0.9 * k), dark)
    if t % 3.4 > 0.22:
        for d in (-0.8, 0.8):
            art.ball((cx + (2.2 + d) * k, cy - 6.1 * k, 0.42 * k), (30, 24, 40))
    tail = np.linspace(0, 1, int(16 * k))
    art.dots(cx - 3 * k - tail * 5 * k, cy - k + np.sin(tail * 3 + t * 1.8) * 2.2 * k * tail + tail * 3 * k, dark, 1)
    art.dots(
        cx - 3 * k - tail * 5 * k, cy - 0.4 * k + np.sin(tail * 3 + t * 1.8) * 2.2 * k * tail + tail * 3 * k, dark, 1
    )
    for i in range(int(w / (6 * k)) + 1):  # small lights on the wall
        x, y = i * 6 * k, (2 + 2.2 * abs(np.sin(i * 0.9))) * k
        art.add(
            x, y, ((255, 170, 90), (255, 120, 170), (140, 190, 255))[i % 3], 1.7 * k, 0.55 + 0.35 * np.sin(t * 1.6 + i)
        )
    rect(art, 0, w, desk, h, (112, 62, 58))
    rect(art, 0, w, desk, desk + 1 * k, (190, 118, 92))
    lx = w * 0.14  # the lamp
    art.add(lx + 5 * k, desk - 6 * k, (255, 170, 80), 11 * k, 0.75)
    art.line(lx, desk, lx - 2 * k, desk - 9 * k, (90, 190, 180), 0.5)
    art.line(lx - 2 * k, desk - 9 * k, lx + 4 * k, desk - 14 * k, (90, 190, 180), 0.5)
    art.box(lx, 3 * k, desk - 1 * k, desk, (90, 190, 180))
    art.cone((lx + 5 * k, desk - 15.5 * k, desk - 11 * k, 4 * k), (110, 214, 200))
    art.ball((lx + 5 * k, desk - 10.8 * k, 1.2 * k), (255, 244, 200))
    m = w * 0.52  # the laptop, with code that writes itself
    rect(art, m - 8 * k, m + 8 * k, desk - 10.5 * k, desk - 0.6 * k, (70, 72, 98))
    rect(art, m - 7.3 * k, m + 7.3 * k, desk - 9.8 * k, desk - 1.4 * k, (16, 18, 34))
    rect(art, m - 9.6 * k, m + 9.6 * k, desk - 0.6 * k, desk + 0.6 * k, (150, 154, 180))
    done = t * 9
    for r in range(6):
        size = 4 + (r * 5 % 8)
        left = r % 3
        rect(
            art,
            m + (left - 6.5) * k,
            m + (left - 6.5 + np.clip((done % 56) - r * 8, 0, size)) * k,
            desk - (9 - r * 1.3) * k,
            desk - (8.3 - r * 1.3) * k,
            ((255, 120, 170), (120, 220, 200), (255, 206, 110))[r % 3],
        )
    art.add(m, desk - 5 * k, (110, 130, 220), 10 * k, 0.22)
    u = w * 0.69
    rect(art, u - 2 * k, u + 2 * k, desk - 4.4 * k, desk, (255, 128, 110))
    art.ball((u + 2.4 * k, desk - 2.3 * k, 1.3 * k), (255, 128, 110))
    rect(art, u - 1.6 * k, u + 1.6 * k, desk - 4.4 * k, desk - 3.8 * k, (70, 36, 34))
    steam(art, u, desk - 5 * k, 11 * k)
    v = w * 0.87  # the record player
    rect(art, v - 9 * k, v + 9 * k, desk - 4 * k, desk, (170, 92, 62))
    art.ball((v - 1.5 * k, desk - 5.2 * k, 2.2 * k, 3.1), (20, 18, 28))
    for i in range(3):
        a = t * 3 + i * 2.09
        art.ball((v - 1.5 * k + np.cos(a) * 4.6 * k, desk - 5.2 * k + np.sin(a) * 1.4 * k, 0.4 * k), (150, 150, 176))
    art.ball((v - 1.5 * k, desk - 5.2 * k, 0.7 * k, 2.4), (255, 190, 90))
    art.line(v + 7 * k, desk - 7.6 * k, v + 1.6 * k, desk - 5.8 * k, (214, 218, 230), 0.3)
    for i in range(4):  # notes
        q = (t * 0.16 + i / 4) % 1
        x, y = v + np.sin(q * 7 + i) * 3 * k + (i - 1.5) * 2 * k, desk - 10 * k - q * h * 0.5
        c = ((255, 150, 190), (150, 220, 255), (255, 220, 130))[i % 3]
        art.ball((x, y, 0.95 * k, 1.2), c, 1 - q)
        art.line(x + 0.9 * k, y, x + 0.9 * k, y - 4 * k, c, 0.25, 1 - q)
        art.line(x + 0.9 * k, y - 4 * k, x + 2.4 * k, y - 3 * k, c, 0.35, 1 - q)
