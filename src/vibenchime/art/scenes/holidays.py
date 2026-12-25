"""Christmas, Halloween and New Year."""

import numpy as np

from ..engine import scene


@scene(sky=((6, 12, 38), (46, 74, 128)), accent="#ff6b62")
def christmas(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    for i, c in enumerate(((40, 220, 150), (90, 130, 255))):  # northern lights
        mid = (
            h * (0.2 + 0.08 * i)
            + np.sin(art.x[0] / (17 * k) + t * 0.5 + i * 2) * h * 0.07
            + np.sin(art.x[0] / (7 * k) - t * 0.3) * h * 0.03
        )
        low = int(h * 0.56)
        d = (art.y[:low] - mid[None, :]).astype(np.float32) / k
        band = np.exp(np.minimum(d / 6, -d / 1.6)) * (0.28 + 0.16 * np.sin(art.x[0] / (5 * k) + t * 1.3 + i))[None, :]
        art.p[:low] += band.astype(np.float32)[..., None] * np.array(c, np.float32)
    art.night()
    art.moon(w * 0.82, h * 0.22, 3.6 * k, (255, 250, 225), (120, 130, 170))
    art.land(0, 0.74, 0.1, (52, 78, 126))
    sx = (t * 15 * k) % (w * 1.9) - 26 * k  # the sleigh, in front of the moon
    sy = h * 0.24 + np.sin(t * 1.4) * 1.6 * k
    dark = (22, 14, 26)
    for n in range(3):
        dx, up = sx + (13 + n * 5.4) * k, sy + np.sin(t * 9 + n * 2) * 0.5 * k - n * 0.5 * k
        art.ball((dx, up, 1.05 * k, 1.9), dark)
        art.ball((dx + 2.1 * k, up - 1.3 * k, 0.75 * k), dark)
        leg = np.sin(t * 9 + n) * 0.8 * k
        art.dots(
            np.array([dx - k + leg, dx + k - leg, dx + 2.4 * k, dx + 1.8 * k]),
            np.array([up + 1.7 * k, up + 1.7 * k, up - 2.6 * k, up - 2.7 * k]),
            dark,
            1,
        )
        if n == 2:
            art.add(dx + 3 * k, up - 1.1 * k, (255, 40, 30), 1.1 * k, 1.1)
    art.dots(
        np.linspace(sx + 3 * k, sx + 24 * k, int(24 * k) + 2),
        np.full(int(24 * k) + 2, sy - 0.6 * k),
        (150, 110, 60),
        0.55,
    )
    art.ball((sx, sy + 0.5 * k, 1.8 * k, 2.1), (190, 24, 36))
    art.ball((sx - 2.2 * k, sy - 1.2 * k, 1.5 * k), (120, 72, 30))
    art.ball((sx + 0.8 * k, sy - 1.9 * k, 1.2 * k), (225, 40, 45))
    art.ball((sx + 0.9 * k, sy - 3.2 * k, 0.7 * k), (255, 214, 180))
    art.ball((sx + 0.9 * k, sy - 2.5 * k, 0.6 * k), (255, 255, 255))
    if art.r.random() < 0.9:
        art.spark(sx - 3 * k, sy + 1.4 * k, 2, 2.2, (255, 214, 110), 1.2)
    art.land(1, 0.84, 0.07, (120, 150, 196))
    gap = 15 * k
    for n in range(int(w / gap) + 2):  # trees with lights
        x = n * gap + (n * 7919 % 7 - 3) * k
        size = (0.8 + (n * 31 % 5) / 9) * k
        foot = h * 0.9 + (n * 13 % 3) * k * 0.6
        for j, (a, b) in enumerate(((13, 6.5), (9.5, 3.4), (6, 0.2))):
            art.cone((x, foot - a * size, foot - b * size, (2.6 + j * 0.9) * size), (16 + j * 5, 74 + j * 8, 58))
            art.cone((x - 0.3 * size, foot - a * size, foot - (a - 1.8) * size, 1.0 * size), (236, 244, 255), 0.85)
        art.box(x, 0.6 * size, foot - 0.6 * size, foot + size, (70, 44, 30))
        art.add(x, foot - 13.3 * size, (255, 214, 90), 1.0 * size, 0.9 + 0.3 * np.sin(t * 3 + n))
        for j in range(7):
            on = 0.35 + 0.65 * (np.sin(t * 2.6 + j * 2.1 + n) > 0)
            ly = foot - (1.6 + j * 1.6) * size
            art.add(
                x + np.sin(j * 2.4 + n) * (2.9 - j * 0.36) * size,
                ly,
                ((255, 70, 60), (90, 200, 255), (255, 205, 70), (120, 255, 130))[(j + n) % 4],
                0.62 * size,
                on,
            )
    s = art.snow
    s[:, 1] += (5 + 13 * s[:, 2]) * k * art.dt
    s[:, 0] = (s[:, 0] + (np.sin(t * 0.9 + s[:, 3]) * 2.2 + 1.4) * k * art.dt * (0.5 + s[:, 2])) % w
    ground = h * 0.93 - art.hills[2] * h * 0.025 - art.pile
    xi = s[:, 0].astype(int) % w
    hit = s[:, 1] >= ground[xi]
    np.add.at(art.pile, xi[hit], 0.3 * k)
    art.pile = (np.roll(art.pile, 1) + np.roll(art.pile, -1) + 2 * art.pile) / 4  # the snow finds its level
    if art.pile.mean() > h * 0.16:
        art.pile *= 0.985  # deep enough: it settles
    s[hit, 1] = art.r.random(hit.sum()) * -4
    at = slice(max(0, int(ground.min()) - 1), h), slice(0, w)
    deep = (art.y[at] - ground[None, :]).astype(np.float32)
    depth = np.clip(deep / (6 * k), 0, 1)[..., None]
    art.blend(
        at, np.clip(deep + 0.5, 0, 1), np.array((248, 251, 255)) * (1 - depth) + np.array((168, 192, 232)) * depth, 1
    )
    art.sparkle()
    art.dots(s[:, 0], s[:, 1], (255, 255, 255), 0.3 + 0.7 * s[:, 2])


@scene(sky=((14, 5, 28), (122, 46, 30)), accent="#ff9a3c")
def halloween(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.night((255, 220, 190))
    art.moon(w * 0.68, h * 0.36, 9 * k, (255, 196, 106), (190, 84, 24))
    for i in range(3):  # clouds before the moon
        cx = (t * (2 + i) * k + i * w * 0.37) % (w * 1.4) - w * 0.2
        for j in range(4):
            art.ball((cx + j * 4 * k, h * (0.24 + 0.1 * i) + (j % 2) * k, 1.9 * k, 2.6), (38, 16, 42), 0.45)
    art.land(0, 0.78, 0.08, (34, 14, 40))
    hx, foot, dark = w * 0.3, h * 0.82, (15, 7, 22)  # the house
    for x, a, b in ((0, 15, 4.6), (-6, 10.5, 3), (6.2, 19, 2.6)):
        art.box(hx + x * k, b * k, foot - a * k, foot + 3 * k, dark)
        art.cone((hx + x * k, foot - (a + b * 1.7) * k, foot - a * k + 1, (b + 0.9) * k), dark)
    flick = 0.75 + 0.25 * np.sin(t * 11) * np.sin(t * 7.3)
    for x, y in ((-2, 11), (2, 11), (-2, 5.5), (2, 5.5), (-6, 7), (6.2, 15), (6.2, 9)):
        lit = flick if (x + y) % 2 else 1
        art.box(hx + x * k, 0.7 * k, foot - (y + 1.1) * k, foot - (y - 1.1) * k, (255, 176, 46), lit)
        art.add(hx + x * k, foot - y * k, (255, 120, 20), 1.7 * k, 0.35 * lit)
    art.land(1, 0.88, 0.04, (18, 8, 24))
    for n in range(max(4, int(w / k / 20))):  # bats
        bx = (t * (7 + n % 4 * 2) * k + n * 37.7 * k) % (w + 12 * k) - 6 * k
        by = h * (0.12 + 0.4 * ((n * 0.618) % 1)) + np.sin(t * 2 + n) * 2.4 * k
        flap = np.sin(t * 13 + n * 2)
        span = np.linspace(-2.8, 2.8, int(9 * k) + 3)
        art.ball((bx, by, 0.62 * k), (8, 3, 12))
        for thick in (0, 0.6):
            art.dots(bx + span * k, by - np.abs(span) * flap * 0.62 * k + thick * k, (8, 3, 12), 1)
    gx, gy = w * (0.5 + 0.36 * np.sin(t * 0.23)), h * 0.56 + np.sin(t * 1.5) * 1.8 * k  # the ghost
    art.add(gx, gy, (90, 130, 170), 5 * k, 0.45)
    body = np.maximum(
        art.disc(gx, gy, 3 * k),
        (np.abs(art.x - gx) < 3 * k) & (art.y > gy) & (art.y < gy + (4.4 + 0.8 * np.sin(art.x * 2.1 / k + t * 5)) * k),
    )
    art.fill(body, (232, 240, 255), 0.82)
    look = np.sin(t * 0.8) * 0.5 * k
    for e in (-1.1, 1.1):
        art.ball((gx + e * k + look, gy - 0.2 * k, 0.62 * k), (20, 12, 40))
    art.ball((gx + look, gy + 1.7 * k, 0.7 * k), (20, 12, 40))
    for n in range(int(w / (24 * k)) + 1):  # pumpkins
        px, py, glow = (9 + n * 24) * k, h - 4.2 * k, 0.7 + 0.3 * np.sin(t * 8 + n * 3) * np.sin(t * 5.1 + n)
        art.add(px, py, (255, 110, 10), 6 * k, 0.5 * glow)
        for dx in (-1.9, 1.9, 0):
            art.ball((px + dx * k, py, 2.9 * k, 0.9), (236 - abs(dx) * 22, 112 - abs(dx) * 14, 22))
        art.box(px, 0.5 * k, py - 4.2 * k, py - 2.6 * k, (72, 112, 46))
        for dx in (-1.6, 1.6):
            art.cone((px + dx * k, py - 1.7 * k, py - 0.1 * k, k), (255, 226, 110), glow)
        art.ball((px, py + 0.7 * k, 1.5 * k, 1.8), (255, 226, 110), glow, below=py + 0.8 * k)
    fog = np.sin(art.x / (13 * k) + t * 0.5) + np.sin(art.x / (6 * k) - t * 0.8 + art.y / (3 * k))
    art.fill(np.clip((art.y / h - 0.7) * 2.4, 0, 1) * (0.24 + 0.11 * fog), (150, 116, 176))


@scene(sky=((5, 6, 28), (96, 48, 128)), accent="#ffd166")
def newyear(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.night()
    if t > art.next:
        art.next = t + art.r.uniform(0.25, 1.1)
        c = ((255, 80, 90), (255, 206, 84), (110, 255, 170), (110, 190, 255), (255, 130, 240), (255, 255, 255))[
            art.r.integers(6)
        ]
        x, y, n = art.r.uniform(0.06, 0.94) * w, art.r.uniform(0.12, 0.5) * h, int(70 * min(2.2, k) + 25)
        art.spark(x, y, n, 13, c, 2.0)
        art.spark(x, y, n // 3, 6, (255, 244, 214), 1.3)
        art.add(x, y, c, 5 * k, 0.6)
    cell = max(1, round(k * 0.8))
    for i, (base, tall, shade) in enumerate(
        ((0.74, 0.34, (44, 30, 84)), (0.84, 0.3, (14, 12, 36)))
    ):  # the city and its windows
        bw = int((6 + i * 2.5) * k) + 2
        n = art.x.astype(int) // bw
        lx, ly = (art.x.astype(int) % bw) // cell, art.y.astype(int) // cell
        top = h * base - ((n * (37 + i * 6) % 11) / 11) * h * tall
        wall = (art.y > top) & (art.x.astype(int) % bw < bw - max(1, k * 0.5 * i))
        art.fill(wall, shade)
        art.fill(
            wall & (art.y < top + max(1, k * 0.3)), ((92, 70, 170), (150, 110, 255))[i]
        )  # a line of light on each roof
        lamp = (
            wall
            & (art.y > top + 1.5 * cell)
            & (lx % 2 == 1)
            & (ly % 3 == 1)
            & ((n * 13 + lx * 7 + ly * 5) % 10 + np.sin(t * 0.4 + n) > 4)
        )
        art.fill(lamp & (art.y < h * 0.9), (255, 206, 120), 1 if i else 0.5)
    art.sparkle(4.5, 0.95)
    top = int(h * 0.9)  # the water shows the sky
    rows = np.arange(top, h)
    src = np.clip(top - (rows - top) * 4 - 1, 0, h - 1)
    art.p[top:] = art.p[src] * 0.5 + np.array((8, 12, 34))
    art.p[top:] += (
        np.sin(art.x[top:] / (3.1 * k) + t * 1.4)
        * np.sin(art.y[top:] * 2.3 / k - t * 2 + np.sin(art.x[top:] / (9 * k)) * 2)
        > 0.86
    )[..., None] * 26
