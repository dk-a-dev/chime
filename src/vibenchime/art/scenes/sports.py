"""Cricket and football."""

import numpy as np

from ..engine import scene
from ..tools import crowd, pixels, rect, rgb

FONT = {
    "G": ("01111", "10000", "10111", "10001", "01111"),
    "O": ("01110", "10001", "10001", "10001", "01110"),
    "A": ("01110", "10001", "11111", "10001", "10001"),
    "L": ("10000", "10000", "10000", "10000", "11111"),
    "!": ("1", "1", "1", "0", "1"),
}


@scene(sky=((6, 12, 34), (30, 60, 96)), accent="#ffd65c")
def cricket(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    art.night()
    top, field = h * 0.3, h * 0.62
    rect(art, 0, w, top, field, (22, 26, 48))
    if not hasattr(art, "crowd"):
        n = int(w * (field - top) / k / k / 1.1)
        art.crowd = np.column_stack([art.r.random((n, 3)), art.r.integers(0, 6, n)])
    c = art.crowd
    cols = np.array(
        ((255, 150, 40), (60, 130, 255), (255, 255, 255), (255, 214, 60), (90, 210, 130), (240, 70, 90)), np.float32
    )
    turn = (t % 4.2) / 4.2
    wave = np.exp(-(((c[:, 0] - (t * 0.22) % 1.3 + 0.15) * 9) ** 2))
    joy = (turn > 0.62) * abs(np.sin(t * 9 + c[:, 2] * 6))
    art.dots(
        c[:, 0] * w,
        top + k + c[:, 1] * (field - top - 2 * k) - (wave * 1.6 + joy) * k,
        cols[c[:, 3].astype(int)],
        np.clip(0.7 + 0.3 * wave + 0.3 * joy, 0, 1),
    )
    for i in range(1, 3):
        rect(art, 0, w, top + (field - top) * i / 3, top + (field - top) * i / 3 + 0.5 * k, (60, 70, 104))
    for x in (0.08, 0.36, 0.64, 0.92):  # floodlights
        art.box(x * w, 0.35 * k, h * 0.08, top, (90, 100, 130))
        rect(art, x * w - 4 * k, x * w + 4 * k, h * 0.04, h * 0.15, (70, 80, 110))
        for i in range(8):
            art.ball((x * w + (i % 4 - 1.5) * 1.9 * k, h * 0.065 + (i // 4) * 2 * k, 0.8 * k), (255, 252, 226))
        art.add(x * w, h * 0.09, (150, 170, 210), 8 * k, 0.6)
    low = slice(int(field), h)
    far = (art.y[low] - field) / (h - field)
    stripe = np.floor((art.x[low] - w / 2) / ((9 + 12 * far) * k)) % 2
    art.p[low] = (rgb(24, 128, 62) + stripe[..., None] * rgb(20, 34, 16)) * (0.75 + 0.35 * far[..., None])
    art.blend(
        low, np.clip((far > 0.3) * (far < 0.82) * (np.abs(art.x[low] - w * 0.47) < 37 * k), 0, 1), (206, 172, 112), 0.92
    )
    foot = h * 0.9
    bx, bo = w * 0.24, w * 0.72
    for x in (bx - 4 * k, bo + 2 * k):
        for d in (-1, 0, 1):
            art.box(x + d * 0.95 * k, 0.3 * k, foot - 6 * k, foot, (255, 240, 200))
        art.box(x, 1.4 * k, foot - 6.6 * k, foot - 6 * k, (255, 90, 70))
    run = min(turn / 0.16, 1)
    art.person(
        bo + (1 - run) * 14 * k,
        foot - abs(np.sin(t * 10)) * k * (run < 1),
        1.25,
        rgb(255, 196, 50),
        1.6 if run < 1 else 0.3,
    )
    art.person(bx, foot, 1.35, rgb(50, 120, 245), 0.5)
    swing = np.clip((turn - 0.27) / 0.1, 0, 1)
    a = 2.3 - 3.1 * swing
    art.line(
        bx + 1.6 * k,
        foot - 5 * k,
        bx + 1.6 * k + np.cos(a) * 6 * k,
        foot - 5 * k + np.sin(a) * 5 * k,
        (240, 196, 120),
        0.75,
    )
    if 0.16 < turn < 0.3:
        q = (turn - 0.16) / 0.14
        x, y = bo + (bx + 5 * k - bo) * q, foot - 7 * k + abs(q - 0.62) * 6 * k
    elif turn < 0.16:
        x = y = None
    else:
        q = min((turn - 0.3) / 0.34, 1)
        x, y = bx + 5 * k + (w * 0.84 - bx) * q, foot - 5 * k - np.sin(q * 2.35) * h * 0.8 + q * h * 0.16
    if x is not None and turn < 0.64:
        art.add(x, y, (255, 120, 90), 2.4 * k, 0.8)
        art.ball((x, y, 0.95 * k), (255, 70, 60))
        art.spark(x, y, 1, 0.8, (255, 190, 120), 0.6)
    elif turn >= 0.64 and turn < 0.67:
        art.spark(w * 0.86, h * 0.36, 40, 16, (255, 214, 90), 1.4)
    if turn > 0.64:  # the big 6
        for x0, x1, y0, y1 in ((0, 7, 0, 2), (0, 2, 0, 12), (0, 7, 5, 7), (0, 7, 10, 12), (5, 7, 5, 12)):
            rect(
                art,
                w / 2 + (x0 - 3.5) * k,
                w / 2 + (x1 - 3.5) * k,
                h * 0.3 + y0 * k,
                h * 0.3 + y1 * k,
                (255, 224, 90) if int(t * 6) % 2 else (255, 255, 255),
            )
    art.sparkle(6, 0.96)


@scene(sky=((6, 10, 30), (24, 52, 80)), accent="#ff6a78")
def football(art):
    w, h, k, t = art.w, art.h, art.k, art.t
    turn = (t % 5) / 5
    goal = turn > 0.46
    top, field = h * 0.24, h * 0.56
    art.night()
    rect(art, 0, w, top, field, (20, 24, 48))
    crowd(art, top, field, ((255, 70, 80), (255, 255, 255), (90, 160, 255), (255, 214, 70)), float(goal))
    for x in (0.05, 0.5):
        art.add(x * w, h * 0.05, (170, 190, 230), 9 * k, 0.6)
        for i in range(5):
            art.ball((x * w + (i - 2) * 1.9 * k, h * 0.05, 0.8 * k), (255, 253, 230))
    for i, (x, c) in enumerate(((0.14, (255, 60, 60)), (0.4, (90, 150, 255)), (0.62, (255, 60, 60)))):  # flares
        for j in range(5):
            q = (t * 0.3 + j / 5) % 1
            art.mist(
                x * w + np.sin(q * 5 + i) * 2 * k + q * 3 * k,
                field - 3 * k - q * 11 * k,
                (1.2 + 3 * q) * k,
                c,
                0.7 * (1 - q),
            )
        art.ball((x * w, field - 2.6 * k, 0.7 * k), (255, 240, 200))
    low = slice(int(field), h)
    far = (art.y[low] - field) / (h - field)
    art.p[low] = (
        rgb(20, 120, 58) + (np.floor((art.x[low] - w / 2) / ((11 + 9 * far) * k)) % 2)[..., None] * rgb(22, 38, 18)
    ) * (0.78 + 0.3 * far[..., None])
    rect(art, 0, w, field, field + 0.5 * k, (230, 255, 230))
    art.line(w * 0.58, h, w * 0.7, field, (230, 255, 230), 0.35)
    foot = h * 0.9
    gx0, gx1, gy = w * 0.79, w * 0.97, h * 0.42  # the goal
    bulge = np.exp(-max(0, turn - 0.46) * 9) * 2.4 * k if goal else 0
    for i in range(10):
        x = gx0 + (gx1 - gx0) * i / 9
        art.line(x, gy, x + bulge, foot, (190, 200, 220), 0.16, 0.6)
    for i in range(8):
        y = gy + (foot - gy) * i / 7
        art.line(gx0, y, gx1 + bulge, y, (190, 200, 220), 0.16, 0.6)
    for x in (gx0, gx1):
        art.line(x, gy, x, foot, (255, 255, 255), 0.7)
    art.line(gx0, gy, gx1, gy, (255, 255, 255), 0.7)
    q = np.clip((turn - 0.32) / 0.14, 0, 1)  # the keeper dives, too late
    kx, ky = w * 0.87 - q * 7 * k, foot - 2 * k - np.sin(q * 2.6) * 6 * k
    if q == 0:
        art.person(w * 0.87 + np.sin(t * 6) * k, foot, 1.25, rgb(255, 230, 60), 1.2)
    else:
        art.line(kx + 5 * k, ky + k, kx - k, ky, (255, 230, 60), 1.3)
        art.ball((kx - 3 * k, ky - 0.4 * k, 1.4 * k), (255, 214, 180))
        art.line(kx - 1 * k, ky - k, kx - 5.4 * k, ky - 3.4 * k, (255, 230, 60), 0.6)
        art.line(kx + 5 * k, ky + k, kx + 9 * k, ky + 2.6 * k, (40, 50, 90), 0.7)
    sx = w * 0.36
    spin = np.clip((turn - 0.16) / 0.16, 0, 1)
    red = (250, 60, 80)
    if goal:  # the jump of joy
        q = (turn - 0.46) / 0.54
        y = foot - abs(np.sin(q * 9.4)) * 6 * k
        art.person(sx + q * 16 * k, y, 1.5, rgb(*red), 1.9 if np.sin(q * 9.4) > 0.3 else -1.4)
        for d in (-13, -22):
            art.person(sx + (d + q * 24) * k, foot - abs(np.sin(t * 7 + d)) * 2 * k, 1.3, rgb(*red), 2)
    elif spin > 0:  # the bicycle kick
        a = -spin * 4.4
        x, y = sx, foot - 4 * k - np.sin(spin * 3.1) * 9 * k
        p = lambda d, e: (x + (d * np.cos(a) - e * np.sin(a)) * k, y + (d * np.sin(a) + e * np.cos(a)) * k)
        art.line(*p(0, -3), *p(0, 2), red, 1.3)
        art.ball((*p(0, -5.2), 1.5 * k), (255, 214, 180))
        art.line(*p(0, 2), *p(3.4, 6), (245, 245, 255), 0.8)
        art.line(*p(0, 2), *p(-1.8, 5.6), (245, 245, 255), 0.8)
        art.line(*p(0, -2.4), *p(-3.6, -1), red, 0.55)
        art.line(*p(0, -2.4), *p(3.6, -3), red, 0.55)
    else:
        art.person(sx - (0.16 - turn) * 70 * k, foot - abs(np.sin(t * 10)) * k, 1.45, rgb(*red), 1.4)
    if turn < 0.26:
        q = turn / 0.26
        bx, by = w * 0.06 + (sx + 4 * k - w * 0.06) * q, h * 0.4 - np.sin(q * 3.1) * h * 0.3 + q * h * 0.12
    elif not goal:
        q = (turn - 0.26) / 0.2
        bx, by = sx + 4 * k + (w * 0.9 - sx - 4 * k) * q, h * 0.52 - np.sin(q * 3.1) * h * 0.2 - q * h * 0.02
        art.spark(bx, by, 4, 2, (255, 170, 60), 0.8)
        art.add(bx, by, (255, 150, 50), 3 * k, 0.9)
    else:
        bx, by = w * 0.9 + bulge, min(foot - k, h * 0.5 + (turn - 0.46) * h * 2)
    art.ball((bx, by, 1.6 * k), (255, 255, 255))
    art.ball((bx + np.cos(t * 9) * 0.7 * k, by + np.sin(t * 9) * 0.7 * k, 0.6 * k), (40, 40, 60))
    if goal:
        size = 1.35 * k
        x = w * 0.5 - 14.5 * size - 2 * k
        bounce = abs(np.sin(t * 6)) * 1.2 * k
        for i, ch in enumerate("GOOAL!"):
            c = ((255, 226, 80), (255, 255, 255), (255, 90, 110))[(i + int(t * 6)) % 3]
            pixels(art, FONT[ch], x, h * 0.1 - bounce * (i % 2), size, c)
            x += (len(FONT[ch][0]) + 1) * size
        if turn < 0.5:
            art.spark(
                w * (0.2 + 0.6 * art.r.random()),
                h * 0.2,
                22,
                15,
                ((255, 90, 110), (255, 226, 80), (120, 190, 255))[art.r.integers(3)],
                1.5,
            )
        art.petals(((255, 70, 90), (255, 255, 255), (255, 220, 80)))
    art.sparkle(5, 0.96)
