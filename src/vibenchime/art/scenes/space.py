"""A journey: black hole, galaxy, nebula."""

import numpy as np

from ..engine import scene
from ..tools import cloud, rgb, spike, starfield


def hole(art):
    """A black hole eats everything: stars, planets, and a cow that the UFO wanted."""
    w, h, k, t = art.w, art.h, art.k, art.t
    cx, cy, R = w * 0.6, h * 0.4, 6.2 * k
    for x, y, c, r in (
        (0.1, 0.2, (130, 30, 200), 17),
        (0.32, 0.5, (20, 110, 220), 14),
        (0.9, 0.2, (220, 40, 140), 15),
        (0.88, 0.75, (30, 160, 200), 14),
    ):
        art.add(x * w, y * h, c, r * k, 0.4 + 0.16 * np.sin(t * 0.8 + x * 9))
    if not hasattr(art, "far"):
        art.far = art.r.random((int(w * 0.9), 3))
    f = art.far
    q = (f[:, 0] + t * (0.05 + 0.1 * f[:, 2])) % 1
    r = (1 - q) ** 0.75 * w * 0.72 + R
    a = f[:, 1] * 6.283 + 14 * q**5 + t * 0.1
    for j in range(5):  # stars fall in, faster and faster
        z = r + j * (0.5 + 5 * q) * k * 0.5
        art.dots(
            cx + np.cos(a - j * 0.05 * q) * z,
            cy + np.sin(a - j * 0.05 * q) * z * 0.72,
            np.where((f[:, 2] > 0.6)[:, None], (255, 190, 140), (200, 225, 255)),
            np.clip((1 - j / 5.5) * (0.6 + 0.7 * q), 0, 1),
        )
    at = art.area(cx - 5 * R, cx + 5 * R, cy - 2.2 * R, cy + 2.2 * R)
    u, v = (art.x[at] - cx) / R, (art.y[at] - cy) / R
    u2, v2 = u * 0.966 + v * 0.259, v * 0.966 - u * 0.259
    rad, e = np.hypot(u, v), np.hypot(u2, v2 / 0.25)
    ang = np.arctan2(v2 / 0.25, u2)
    swirl = 0.62 + 0.38 * np.sin(ang * 3 - t * 5 + e * 5)
    disk = np.exp(-(((e - 2.5) / 0.85) ** 2)) * swirl
    hot = np.clip((3.4 - e) / 1.8, 0, 1)[..., None]
    col = (
        rgb(255, 70, 40) * (1 - hot)
        + rgb(255, 226, 150) * hot
        + rgb(-60, 10, 120) * (np.clip(-u2 / 3, 0, 1))[..., None]
    )
    art.blend(at, np.clip(disk * 1.3, 0, 1), col, 1)
    art.blend(
        at,
        np.exp(-(((rad - 1.42) / 0.2) ** 2)) * (0.7 + 0.3 * np.sin(np.arctan2(v, u) * 5 - t * 6)),
        (255, 200, 120),
        1,
    )
    art.blend(at, np.clip((1.12 - rad) * R, 0, 1), (2, 2, 8), 1)
    front = np.clip(disk * 1.4, 0, 1) * (v2 > 0.1)
    art.blend(at, front, col, 1)
    art.blend(at, np.exp(-(((rad - 1.13) / 0.06) ** 2)) * (v2 < 0.3), (255, 255, 240), 0.95)
    for i, (size, c) in enumerate(
        ((2.4, (90, 200, 255)), (1.8, (255, 120, 190)), (2, (140, 240, 140)))
    ):  # planets become noodles
        q = (t * 0.07 + i / 3) % 1
        pull = q**3
        for j in range(12):
            z = q + j * 0.008 * (1 + 7 * pull)
            rr = np.clip(1 - z, 0, 1) ** 0.8 * w * 0.5 + R * 1.1
            an = i * 2.1 + 9 * z**3
            art.ball(
                (
                    cx + np.cos(an) * rr,
                    cy + np.sin(an) * rr * 0.6,
                    size * k * (1 - 0.8 * pull) * (1 if j == 0 else (1 - j / 13) * pull * 1.6),
                ),
                c,
            )
    ground = h * 0.87 - art.hills[1] * h * 0.05
    low = slice(int(ground.min()) - 1, h)
    deep = art.y[low] - ground[None, :]
    art.blend(
        low,
        np.clip(deep + 0.5, 0, 1),
        rgb(150, 130, 210) - np.clip(deep / (5 * k), 0, 1)[..., None] * rgb(90, 80, 100),
        1,
    )
    ux, uy = w * 0.17 + np.sin(t * 0.8) * 2.5 * k, h * 0.25 + np.sin(t * 2.3) * 0.7 * k  # the UFO and its cow
    at = art.area(ux - 11 * k, ux + 11 * k, uy, h * 0.92)
    d = (art.y[at] - uy) / (h * 0.92 - uy)
    art.blend(
        at,
        np.clip((2.4 + 6.5 * d) * k - np.abs(art.x[at] - ux), 0, 1)
        * (0.5 - 0.3 * d + 0.2 * (((d * 7 - t * 2) % 1) < 0.35)),
        (130, 255, 150),
        1,
    )
    art.ball((ux, uy - 1.6 * k, 3.2 * k), (150, 235, 255))
    art.ball((ux, uy - 2 * k, 1.2 * k, 0.8), (90, 230, 100))
    art.ball((ux, uy + 0.4 * k, 2 * k, 4.2), (190, 196, 225))
    for i in range(7):
        art.ball(
            (ux + (i - 3) * 2.3 * k, uy + 0.8 * k, 0.55 * k),
            (255, 90, 90) if (i + int(t * 6)) % 3 == 0 else (255, 230, 120),
        )
    q = (t * 0.22) % 1
    mx, my, tw = ux + np.sin(t * 2) * k, h * 0.82 - q * h * 0.42, np.sin(t * 2.4) * 0.5
    pt = lambda a, b: (mx + (a * np.cos(tw) - b * np.sin(tw)) * k, my + (a * np.sin(tw) + b * np.cos(tw)) * k)
    art.line(*pt(-2.2, 0), *pt(2.2, 0), (250, 250, 250), 1.6)
    art.ball((*pt(-1, -0.4), 1 * k), (50, 40, 50))
    art.ball((*pt(1.4, 0.5), 0.8 * k), (50, 40, 50))
    art.ball((*pt(4.2, -1.2), 1.2 * k), (250, 250, 250))
    art.ball((*pt(5, -0.7), 0.7 * k), (255, 150, 160))
    for a in (-2.4, -1.2, 1.2, 2.4):
        art.line(*pt(a, 1.2), *pt(a + np.sin(t * 9 + a) * 0.7, 3.6), (250, 250, 250), 0.4)
    a = t * 0.55 + 2.4  # the astronaut rides a rocket round the hole
    x, y = cx + np.cos(a) * w * 0.33, cy + np.sin(a) * h * 0.3 + 1 * k
    dx, dy = -np.sin(a) * w * 0.33, np.cos(a) * h * 0.3
    n = np.hypot(dx, dy)
    c, z = dx / n, dy / n
    up = -1 if c > 0 else 1
    pt = lambda d, e: (x + d * k * c - e * up * k * z * -1, y + d * k * z + e * up * k * c * 1)
    art.add(*pt(-6, 0), (255, 140, 40), 4.5 * k, 1)
    art.spark(*pt(-7, 0), 5, 4, (255, 180, 80), 1.5)
    for j in range(5):
        art.ball(
            (*pt(-4.6 - j * 1.3, 0), (1.4 - j * 0.2) * k),
            ((255, 250, 210), (255, 220, 100), (255, 160, 50), (255, 100, 40), (200, 60, 60))[j],
        )
    art.line(*pt(-3.6, 0), *pt(3.2, 0), (240, 240, 255), 1.5)
    art.ball((*pt(4.6, 0), 1.2 * k), (255, 70, 90))
    art.line(*pt(0, 1.4), *pt(0.4, 4), (255, 206, 90), 1.1)
    art.ball((*pt(0.6, 6), 1.8 * k), (250, 250, 255))
    art.ball((*pt(1.2, 6), 1.1 * k), (40, 70, 150))
    art.line(*pt(0.4, 3.8), *pt(-1.6, 6.6 + np.sin(t * 8)), (255, 206, 90), 0.6)
    m = (t * 0.5) % 1
    if m < 0.3:
        q = m / 0.3
        art.line(
            w * (0.98 - 0.6 * q), h * 0.4 * q, w * (1.06 - 0.6 * q), h * (0.4 * q - 0.07), (255, 255, 255), 0.4, 1 - q
        )
    art.sparkle(0, 0.97)


def galaxy(art):
    """A spiral galaxy that turns, with a small one next to it."""
    w, h, k, t = art.w, art.h, art.k, art.t
    if not hasattr(art, "dust"):
        art.dust = cloud(h, w, 4)
    art.p += (np.clip(art.dust - 0.45, 0, 1) * 1.5)[..., None] * rgb(90, 40, 170)
    starfield(art)
    for cx, cy, R, tilt, flat, speed, arms in (
        (w * 0.5, h * 0.5, 21 * k, -0.3, 0.5, 0.55, 2),
        (w * 0.87, h * 0.2, 5.5 * k, 0.7, 0.42, -1.1, 2),
    ):
        at = art.area(cx - 2.2 * R, cx + 2.2 * R, cy - 1.7 * R, cy + 1.7 * R)
        x, y = (art.x[at] - cx) / R, (art.y[at] - cy) / R
        u, v = x * np.cos(tilt) + y * np.sin(tilt), (y * np.cos(tilt) - x * np.sin(tilt)) / flat
        r = np.hypot(u, v) + 0.001
        a = np.arctan2(v, u) + t * speed
        wind = a * arms + 6.6 * np.log(r)
        n = art.dust[at]
        arm = np.clip(np.cos(wind + (n - 0.5) * 3), 0, 1) ** 1.6
        lane = np.clip(np.cos(wind + 1.15), 0, 1) ** 6
        fade = np.exp(-((r / 1.15) ** 2)) * np.clip((2.0 - r) * 2, 0, 1)
        light = (arm * (1 - 0.75 * lane) * 2.3 + 0.2) * fade
        core = np.exp(-((r / 0.2) ** 1.3))
        knots = (np.sin(a * 17 + r * 31) * np.sin(r * 43 - a * 9) > 0.72) * arm * fade
        mix = np.clip(r * 1.25, 0, 1)[..., None]
        art.p[at] += (
            light[..., None] * (rgb(255, 190, 150) * (1 - mix) + rgb(90, 160, 255) * mix) * 1.35
            + core[..., None] * rgb(255, 226, 170) * 1.5
            + knots[..., None] * rgb(255, 70, 150)
        ).astype(np.float32)
        art.add(cx, cy, (255, 240, 200), R * 0.13, 1)
    spike(art, w * 0.13, h * 0.24, 6, (120, 170, 255), 0.9 + 0.1 * np.sin(t * 2))
    spike(art, w * 0.24, h * 0.8, 4, (255, 170, 110))
    spike(art, w * 0.8, h * 0.82, 5, (150, 200, 255))
    q = (t * 0.17) % 1
    x, y = w * (1.1 - 1.3 * q), h * (0.1 + 0.55 * q)  # a comet
    for j in range(14):
        art.mist(x + j * 1.9 * k, y - j * 0.8 * k, (1.3 + j * 0.13) * k, (150, 225, 255), 0.7 * (1 - j / 14))
    art.ball((x, y, 1.1 * k), (255, 255, 255))


def nebula(art):
    """Pillars of gas and dust where stars are born."""
    w, h, k, t = art.w, art.h, art.k, art.t
    if not hasattr(art, "gas"):
        art.gas, art.gas2 = cloud(h, w * 2, 11), cloud(h, w * 2, 12, 0.6)
        xs = np.arange(w, dtype=np.float32) / k
        edge = cloud(h, w, 21, 0.62, 4)
        depth = np.full((h, w), -9, np.float32)
        for x, top, wide, lean in (
            (w / k * 0.37, 3, 5.4, 0.16),
            (w / k * 0.54, 11, 4.2, 0.1),
            (w / k * 0.68, 18, 3.6, 0.02),
            (w / k * 0.2, 24, 4, -0.05),
        ):
            yy = art.y / k
            mid = x + (36 - yy) * lean + np.sin(yy * 0.34 + x) * 1.2
            half = wide * (0.62 + 0.022 * np.clip(yy - top, 0, 40)) * np.clip((yy - top + 1.5) / 4, 0, 1) ** 0.5 + (
                edge - 0.5
            ) * 6.5 * (yy > top - 1.5)
            depth = np.maximum(depth, np.where(yy > top - 1.5, half - np.abs(xs[None, :] - mid), -9))
        art.pillar = np.maximum(depth, (art.y / k - 33 + (edge - 0.5) * 9))
        art.edge = edge
    o = int(t * 2.2 * k) % w
    a, b = art.gas[:, o : o + w], art.gas2[:, w - o : 2 * w - o]
    up = 1 - art.y / h
    warm = np.clip(b * 1.7 - 0.62, 0, 1)
    cool = np.clip(a * 1.8 - 0.62, 0, 1) * (0.45 + 0.75 * up)
    art.p += (
        cool[..., None] * rgb(20, 150, 215)
        + (warm * (1.1 - 0.55 * up))[..., None] * rgb(240, 92, 50)
        + (np.clip(a * b * 3.4 - 1.1, 0, 1))[..., None] * rgb(150, 30, 150)
    )
    starfield(art, 0.6)
    inside = np.clip(art.pillar + 0.5, 0, 1)
    rim = np.exp(-np.abs(art.pillar - 0.25) / 0.75)
    fold = np.clip(art.edge * 1.7 - 0.45, 0, 1)
    art.blend(
        (slice(0, h), slice(0, w)),
        inside,
        rgb(58, 26, 22) + (fold * np.clip(1.5 - art.pillar / 5, 0.25, 1.4))[..., None] * rgb(170, 92, 44),
        1,
    )
    art.p += (rim * (0.75 + 0.25 * np.sin(t * 1.5 + art.y / (4 * k))) * (0.5 + 0.7 * up))[..., None].astype(
        np.float32
    ) * rgb(255, 190, 120)
    for i, (x, y, z, c) in enumerate(
        (
            (0.09, 0.2, 8, (120, 190, 255)),
            (0.8, 0.17, 10, (255, 180, 120)),
            (0.6, 0.12, 4.5, (150, 200, 255)),
            (0.93, 0.62, 6, (255, 150, 170)),
            (0.3, 0.55, 3.4, (255, 220, 160)),
            (0.47, 0.78, 3, (255, 160, 200)),
        )
    ):
        spike(art, w * x, h * y, z * (1 + 0.1 * np.sin(t * 2.4 + i * 2)), c)
    ax, ay = w * (0.86 - 0.05 * np.sin(t * 0.4)), h * 0.62 + np.sin(t * 0.9) * 1.4 * k
    z = 0.62 * k  # an astronaut, very small next to it
    art.line(ax, ay - z, ax, ay + 2.4 * z, (246, 248, 255), 1.3)
    art.ball((ax, ay - 4 * z, 2.7 * z), (250, 250, 255))
    art.ball((ax - 0.7 * z, ay - 4 * z, 1.7 * z), (40, 70, 140))
    for d in (-1, 1):
        art.line(ax, ay - 0.4 * z, ax + d * 4.6 * z, ay - (1.4 + np.sin(t * 2 + d)) * z, (246, 248, 255), 0.5)
        art.line(ax, ay + 2.4 * z, ax + d * 1.8 * z, ay + 6.6 * z, (246, 248, 255), 0.6)


@scene(sky=((4, 5, 18), (16, 14, 48)), accent="#ffb27a")
def space(art):
    """A journey: black hole, galaxy, nebula, with a warp jump between them."""
    w, h, k = art.w, art.h, art.k
    q = art.t / 6 % 3
    i = int(q)
    q -= i
    (hole, galaxy, nebula)[i](art)
    jump = max(0, 1 - q * 6 / 0.7, 1 - (1 - q) * 6 / 0.9)
    if jump > 0:
        art.p *= 1 - 0.75 * jump
        if not hasattr(art, "rays"):
            art.rays = art.r.random((int(max(70, w * 0.5)), 3))
        a, z = art.rays[:, 0] * 6.283, (art.rays[:, 1] + art.t * (1 + art.rays[:, 2])) % 1
        n = int(10 + 22 * jump)
        for j in range(n):
            r = (z**2 + j * 0.007 * (1 + 5 * z)) * w * 0.62 + 2 * k
            art.dots(
                w / 2 + np.cos(a) * r,
                h / 2 + np.sin(a) * r * 0.7,
                np.where((art.rays[:, 2] > 0.5)[:, None], (150, 200, 255), (255, 255, 255)),
                jump * (0.35 + 0.65 * j / n),
            )
        art.add(w / 2, h / 2, (170, 200, 255), (3 + 15 * jump**3) * k, jump)
