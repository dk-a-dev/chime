"""Small drawing helpers for the scenes. `art` is always the picture that the scene paints."""

import numpy as np


def rgb(*color):
    return np.array(color, np.float32)


def rect(art, x0, x1, y0, y1, c, a=1.0):
    x0, x1, y0, y1 = (max(0, int(round(v))) for v in (x0, x1, y0, y1))
    if x0 < min(x1, art.w) and y0 < min(y1, art.h):
        art.p[y0:y1, x0:x1] = art.p[y0:y1, x0:x1] * (1 - a) + rgb(*c) * a


def dome(art, x, y, r, rx, c):
    at = art.area(x - r * rx, x + r * rx, y - r, y)
    if at:
        art.blend(at, np.clip(r + 0.5 - np.hypot((art.x[at] - x) / rx, art.y[at] - y), 0, 1) * (art.y[at] <= y), c, 1)


def rain(art, share, slope, color, alpha):
    n = int(art.w * share)
    if not hasattr(art, "drops"):
        art.drops = art.r.random((n, 3)) * (1.3, 1, 1)
    d = art.drops
    y = (d[:, 1] + art.t * (1.1 + d[:, 2])) % 1.1 * art.h
    x = d[:, 0] * art.w - y * slope
    for j in range(5):
        art.dots(x + j * 0.45 * slope * art.k, y - j * 0.45 * art.k, color, alpha * (1 - j / 6) * (0.4 + 0.6 * d[:, 2]))


def steam(art, x, y, tall, n=6, alpha=0.4):
    for j in range(n):
        q = (art.t * 0.28 + j / n) % 1
        art.mist(
            x + np.sin(art.t * 1.3 + j * 2 + q * 4) * 1.4 * art.k * q,
            y - q * tall,
            (0.6 + 1.5 * q) * art.k,
            (235, 230, 240),
            alpha * (1 - q),
        )


def cloud(h, w, seed, rough=0.55, first=3):
    """Soft noise like gas: random grids of more and more detail, added. 0..1"""
    r, out, total, power, n = np.random.default_rng(seed), np.zeros((h, w), np.float32), 0, 1.0, first
    while n < h:
        g = r.random((n + 2, int(n * w / h) + 3)).astype(np.float32)
        y, x = np.linspace(0, n, h), np.linspace(0, n * w / h, w)
        yi, xi = y.astype(int), x.astype(int)
        fy, fx = y - yi, x - xi
        fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None, :]
        out += power * (
            (g[yi][:, xi] * (1 - fx) + g[yi][:, xi + 1] * fx) * (1 - fy)
            + (g[yi + 1][:, xi] * (1 - fx) + g[yi + 1][:, xi + 1] * fx) * fy
        )
        total += power
        power *= rough
        n *= 2
    out /= total
    return ((out - out.min()) / (out.max() - out.min())).astype(np.float32)


def spike(art, x, y, size, color, power=1.0):
    """A bright star with six long rays, as a space telescope sees it."""
    k = art.k
    art.add(x, y, color, size * 0.5 * k, 0.9 * power)
    for i in range(3):
        a = np.pi / 2 + i * np.pi / 3
        for q, al in ((1, 0.4), (0.6, 0.7), (0.3, 1)):
            art.line(
                x - np.cos(a) * size * q * k,
                y - np.sin(a) * size * q * k,
                x + np.cos(a) * size * q * k,
                y + np.sin(a) * size * q * k,
                (255, 250, 240),
                0.16,
                al * power,
            )
    art.line(x - size * 0.5 * k, y, x + size * 0.5 * k, y, (255, 250, 240), 0.14, 0.6 * power)
    art.ball((x, y, 0.11 * size * k), (255, 255, 255))


def starfield(art, slow=1.0):
    if not hasattr(art, "deep"):
        art.deep = art.r.random((int(art.w * 1.3), 4))
    f = art.deep
    x = (f[:, 0] * art.w - art.t * (0.4 + 3 * f[:, 2] ** 2) * slow * art.k) % art.w
    art.dots(
        x,
        f[:, 1] * art.h,
        np.array(((255, 255, 255), (170, 205, 255), (255, 206, 160)), np.float32)[(f[:, 3] * 3).astype(int)],
        (0.3 + 0.7 * f[:, 2]) * (0.7 + 0.3 * np.sin(art.t * 3 + f[:, 3] * 40)),
    )


def pixels(art, rows, x, y, size, color):
    for j, row in enumerate(rows):
        for i, on in enumerate(row):
            if on == "1":
                rect(art, x + i * size, x + (i + 1) * size, y + j * size, y + (j + 1) * size, color)


def crowd(art, top, field, cols, joy, thick=1.1):
    w, k, t = art.w, art.k, art.t
    if not hasattr(art, "fans"):
        n = int(w * (field - top) / k / k / thick)
        art.fans = np.column_stack([art.r.random((n, 3)), art.r.integers(0, len(cols), n)])
    c = art.fans
    art.dots(
        c[:, 0] * w,
        top + k + c[:, 1] * (field - top - 2 * k) - joy * abs(np.sin(t * 9 + c[:, 2] * 6)) * 1.2 * k,
        np.array(cols, np.float32)[c[:, 3].astype(int)],
        0.7 + 0.3 * joy * c[:, 2],
    )


def palm(art, x, foot, size, lean, c, leaf):
    k, t = art.k * size, art.t
    P = [(x + lean * (i / 6) ** 1.8 * 5 * k, foot - i / 6 * 17 * k) for i in range(7)]
    for a, b in zip(P, P[1:]):
        art.line(*a, *b, c, 0.75 * size)
    hx, hy = P[-1]
    for i in range(7):
        a = -3.0 + i * 0.98 / 1.0 * 0.97
        px, py = hx, hy
        for j in range(1, 6):
            q = j / 5
            nx, ny = (
                hx + np.cos(a) * q * 9 * k,
                hy + np.sin(a) * q * 6 * k + q * q * 6 * k + np.sin(t * 1.7 + i) * q * k,
            )
            art.line(px, py, nx, ny, leaf, 0.95 * size * (1.15 - q * 0.8))
            px, py = nx, ny
    for d in (-0.9, 0.9):
        art.ball((hx + d * k, hy + 1.2 * k, 0.9 * k), (150, 90, 50))


def tree(art, x, foot, size, trunk, cols, seed=5):
    k, r = art.k * size, np.random.default_rng(seed)
    art.line(x, foot, x + 0.6 * k, foot - 10 * k, trunk, 1.3 * size)
    for d, y0, y1 in ((-6, 7, 14), (6.4, 8, 15), (-2.6, 10, 18), (3, 10, 19)):
        art.line(x + 0.3 * k, foot - y0 * k, x + d * k, foot - y1 * k, trunk, 0.6 * size)
    for i in range(30):
        a, q = r.random() * 6.283, r.random() ** 0.5
        art.ball(
            (
                x + np.cos(a) * q * 10.5 * k + np.sin(art.t * 1.1 + i) * 0.35 * k,
                foot - 17 * k + np.sin(a) * q * 6.2 * k,
                (1.6 + r.random() * 1.7) * k,
            ),
            cols[i % len(cols)],
            0.92,
        )


def fall(art, n, cols, size, speed):
    if not hasattr(art, "leaf"):
        art.leaf = art.r.random((n, 4))
    f = art.leaf
    y = (f[:, 1] + art.t * speed * (0.5 + f[:, 2])) % 1.05
    x = (f[:, 0] + art.t * 0.03 + np.sin(art.t * 1.6 + f[:, 3] * 6.3 + y * 9) * 0.02) % 1
    for i in range(n):
        art.ball(
            (x[i] * art.w, y[i] * art.h, size * art.k * (0.7 + 0.6 * f[i, 2]), 0.5 + abs(np.sin(art.t * 3 + i)) * 1.1),
            cols[i % len(cols)],
        )
