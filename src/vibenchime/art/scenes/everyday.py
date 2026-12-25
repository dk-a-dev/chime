"""The scenes for days without a festival."""

import numpy as np

from ..engine import scene


@scene(sky=((255, 94, 148), (255, 196, 87)), accent="#ffe066")
def funny(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    ang = np.arctan2(art.y - h * 1.05, art.x - w / 2) * 9 + t * 0.8
    art.fill(np.clip(np.sin(ang) * 4 + 0.5, 0, 1), (255, 236, 150), 0.3)
    b, floor = art.balls, h * 0.95
    g = 62 * k
    b[:, 3] += g * art.dt
    b[:, 0] += b[:, 2] * k * art.dt
    b[:, 1] += b[:, 3] * art.dt
    size = (2.9 + 1.9 * b[:, 5]) * k
    low = b[:, 1] > floor - size
    b[low, 1], b[low, 3] = (floor - size)[low], -np.sqrt(2 * g * h * (0.42 + 0.3 * b[low, 5]))
    side = (b[:, 0] < size) | (b[:, 0] > w - size)
    b[side, 2] = np.abs(b[side, 2]) * np.where(b[side, 0] < w / 2, 1, -1)
    colors = ((255, 221, 64), (110, 230, 255), (170, 255, 120), (255, 150, 220), (190, 150, 255))
    for n, (x, y, _, _, ph, _) in enumerate(b):
        r = size[n]
        q = 1 + 0.32 * np.exp(-max(0, floor - r - y) / (1.6 * k))  # flat for a moment when it lands
        yy = y + r * (1 - 1 / q)
        art.ball((x, floor + 0.3 * k, 0.9 * k, 3.2 * r / k / 3.4), (150, 40, 90), 0.35)
        d = np.hypot((art.x - x) / q, (art.y - yy) * q)
        c = np.array(colors[n % 5], np.float32)
        art.fill(np.clip(r + 0.5 - d, 0, 1), c)
        art.ball((x - r * 0.35, yy - r * 0.5, r * 0.22), (255, 255, 255), 0.7)
        for e in (-1, 1):
            big = r * (0.34 if (n + e) % 3 else 0.46)
            art.ball((x + e * r * 0.38, yy - r * 0.16, big), (255, 255, 255))
            art.ball(
                (
                    x + e * r * 0.38 + np.sin(t * 5 + ph + e) * big * 0.45,
                    yy - r * 0.16 + np.cos(t * 6 + ph) * big * 0.45,
                    big * 0.5,
                ),
                (30, 20, 50),
            )
        art.ball((x, yy + r * 0.42, r * 0.36, 1.2), (130, 20, 60), below=yy + r * 0.42)
        art.ball((x + r * 0.1, yy + r * 0.7, r * 0.18), (255, 110, 140), below=yy + r * 0.58)
    art.fill(art.y > floor, (214, 62, 122))


@scene(sky=((10, 12, 24), (24, 30, 58)), accent="#8fb0ff")
def normal(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    for i, c in enumerate(((60, 90, 255), (150, 70, 255), (20, 200, 220))):
        art.add(w * (0.5 + 0.36 * np.sin(t * 0.21 + i * 2.1)), h * (0.4 + 0.2 * np.cos(t * 0.27 + i)), c, 13 * k, 0.26)
    for i, (c, speed, tall) in enumerate(
        (((122, 162, 247), 1.1, 0.2), ((187, 154, 247), 0.8, 0.15), ((125, 207, 255), 1.5, 0.1))
    ):
        swell = 0.55 + 0.45 * np.sin(t * 0.7 + i)
        line = h * 0.52 + np.sin(art.x[0] / (9 * k) + t * speed + i) * np.sin(
            art.x[0] / (31 * k) - t * 0.4
        ) * h * tall * (0.6 + swell)
        d = np.abs(art.y - line[None, :])
        art.p += (np.exp(-((d / (0.8 * k)) ** 2)) * 0.62 + np.exp(-d / (3.2 * k)) * 0.2)[..., None] * np.array(
            c, np.float32
        )
    s = art.snow[: len(art.snow) // 5]
    s[:, 1] = (s[:, 1] - (1 + 3 * s[:, 2]) * k * art.dt) % h
    art.dots(s[:, 0], s[:, 1], (200, 215, 255), 0.15 + 0.4 * s[:, 2] * np.sin(t + s[:, 3]) ** 2)


@scene(sky=((14, 4, 26), (64, 8, 62)), accent="#ff5fd2")
def freaky(art):
    """A neon club, late at night."""
    w, h, k, t = art.w, art.h, art.k, art.t
    neon = ((255, 50, 170), (150, 70, 255), (0, 220, 255), (255, 120, 40))
    bx, by, r = w / 2, h * 0.23, 5.2 * k
    low = slice(int(by), h)
    bx32, down = (art.x[low] - bx).astype(np.float32), (art.y[low] - by).astype(np.float32)
    wide, fade = 1.2 * k + np.maximum(0, down) * 0.11, (down > 0) * (1 - art.y[low] / h).astype(np.float32) * 0.5
    for i in range(6):  # beams of light from the ball
        a = np.sin(t * 0.5 + i * 1.05) * 1.1 + (i - 2.5) * 0.3
        off = (bx32 - np.float32(np.tan(np.clip(a, -1.3, 1.3))) * down) / wide
        art.p[low] += (np.exp(-off * off) * fade).astype(np.float32)[..., None] * np.array(neon[i % 4], np.float32)
    for n in range(max(10, int(w / k / 5))):  # spots that run over the wall
        art.ball(
            (
                (n * 11.7 * k + t * 7 * k) % (w + 6 * k) - 3 * k,
                h * (0.08 + 0.5 * ((n * 0.618) % 1)) + np.sin(t + n) * k,
                0.7 * k,
                1.6,
            ),
            neon[n % 4],
            0.55,
        )
    art.line(bx, 0, bx, by - r, (170, 160, 190), 0.25)
    art.add(bx, by, (190, 150, 255), 8 * k, 0.5)
    at = art.area(bx - r, bx + r, by - r, by + r)
    if at:  # the ball, made of small mirrors
        u, v = (art.x[at] - bx) / r, (art.y[at] - by) / r
        depth = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
        tile = np.floor(np.arctan2(u, depth) * 4 + t * 1.6) * 7.3 + np.floor(np.arcsin(np.clip(v, -1, 1)) * 5) * 3.1
        art.blend(at, np.clip((1 - np.hypot(u, v)) * r + 0.5, 0, 1), 1, 1)
        m = (np.hypot(u, v) < 1)[..., None]
        art.p[at] = np.where(m, np.stack([np.sin(tile * f + t * 3) * 70 + 175 for f in (1, 1.7, 2.3)], -1), art.p[at])
    floor = h * 0.8
    for n in range(max(2, int(w / k / 34)) * 2):  # lava lamps at both sides of the floor
        side = -1 if n % 2 else 1
        x = bx + side * (20 + n // 2 * 15) * k
        c, top = neon[(n // 2 + (n % 2)) % 4], floor - 21 * k
        art.add(x, floor - 10 * k, c, 7 * k, 0.35)
        art.box(x, 3.4 * k, top, floor - 3 * k, np.array(c) * 0.32)
        for j in range(5):
            q = (np.sin(t * (0.35 + j * 0.09) + j * 2.1 + n) + 1) / 2
            size = (1.1 + 0.5 * (j % 3)) * k
            art.ball(
                (
                    x + np.sin(t * 0.8 + j * 1.9) * 1.3 * k,
                    floor - 5 * k - q * 13.5 * k,
                    size,
                    0.9 + 0.2 * np.sin(t + j),
                ),
                c,
            )
        art.box(x, 2.6 * k, top - 1.6 * k, top, (190, 170, 210))
        art.box(x, 4 * k, floor - 3 * k, floor, (190, 170, 210))
    cell = 6 * k
    low = slice(int(floor) + 1, h)
    far = np.maximum(art.y[low] - floor, 0.01) / (h - floor)  # the dance floor
    col, row = np.floor((art.x[low] - bx) / (cell * (0.55 + far))), np.floor(far * 3)
    beat = np.sin(col * 2.4 + row * 4.1 + np.floor(t * 2.2) * 1.9)
    art.p[low] = np.array(neon, np.float32)[((col + row * 3) % 4).astype(int)] * (0.35 + 0.5 * (beat > 0.1))[..., None]
    fx, fy, fr = bx + np.sin(t * 0.9) * 5 * k, h * 0.66 - abs(np.sin(t * 2.4)) * 3 * k, 6 * k  # a face that winks
    art.ball((fx, fy, fr), (255, 206, 60))
    for d in (-1, 1):
        art.ball((fx + d * 3.7 * k, fy + 1.1 * k, 1.1 * k, 1.2), (255, 120, 110), 0.7)
    if t % 2.6 < 1.3:
        art.line(fx - 3.3 * k, fy - 1.3 * k, fx - 1.3 * k, fy - 1.7 * k, (70, 30, 40), 0.4)
    else:
        art.ball((fx - 2.2 * k, fy - 1.4 * k, 1 * k), (70, 30, 40))
    art.ball((fx + 2.2 * k, fy - 1.4 * k, 1 * k), (70, 30, 40))
    art.line(fx + 1 * k, fy - 3.7 * k, fx + 3.6 * k, fy - 4.2 * k, (70, 30, 40), 0.3)
    art.ball((fx + 0.8 * k, fy + 1.6 * k, 2.6 * k, 1.1), (110, 20, 50), below=fy + 1.6 * k)
    art.ball((fx + 1.4 * k, fy + 3.3 * k, 1.2 * k), (255, 90, 130), below=fy + 2.3 * k)
    for n in range(max(5, int(w / k / 13))):  # hearts
        q = (t * 0.11 + n * 0.377) % 1
        x, y, s = ((n * 0.618) % 1) * w + np.sin(t * 1.4 + n) * 2 * k, h * (0.85 - q * 0.9), (1 + (n % 3) * 0.35) * k
        for d in (-0.75, 0.75):
            art.ball((x + d * s, y, 1 * s), (255, 60, 120), 1 - q)
        at = art.area(x - 2 * s, x + 2 * s, y, y + 2.4 * s)
        if at:
            art.blend(
                at,
                np.clip(1.7 * s - (art.y[at] - y) * 0.85 - np.abs(art.x[at] - x) + 0.5, 0, 1) * (art.y[at] >= y),
                (255, 60, 120),
                1 - q,
            )
