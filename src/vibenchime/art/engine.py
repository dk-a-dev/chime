"""The painter: a picture in full colour that turns into braille dots. A scene is a function that paints one frame.

A text cell holds 2 x 4 dots and one colour. `art.k` is the size of things: 1 in a picture of 36 pixels high, so each
scene looks the same in a small and in a large terminal."""

import numpy as np

from .props import Props

SCENES = {}  # name -> (function, sky, accent)


def scene(sky, accent):
    """Register a scene. sky = the colours at the top and at the bottom; accent = the colour of the text next to it."""

    def register(function):
        SCENES[function.__name__] = (function, sky, accent)
        return function

    return register


class Art(Props):
    def __init__(self, name, w, h, seed=None, sky=None):
        self.name, self.w, self.h, self.t = name, w, h, 0.0
        self.paint, own_sky, _ = SCENES[name]
        self.r = np.random.default_rng(seed)
        self.y, self.x = np.mgrid[0:h, 0:w].astype(np.float32)
        a, b = (np.array(c, np.float32) for c in sky or own_sky)
        k = (self.y / max(1, h - 1))[..., None]
        self.sky = a + (b - a) * k**1.4
        self.k = h / 36  # the size of things: 1 in a 36 pixel high scene
        size = w * h / self.k**2
        self.stars = self.r.random((max(6, int(size / 90)), 4)) * (w, h * 0.6, 6.28, 1)
        self.snow = self.r.random((max(30, int(size / 24)), 4)) * (w, h, 1, 6.28)
        self.pile = np.zeros(w, np.float32)
        self.sparks = np.zeros((0, 8), np.float32)  # x y vx vy life r g b
        self.party = self.sparks
        self.hills = [self._hill(s) for s in (3, 11, 29)]
        self.balls = self.r.random((max(5, int(w / self.k / 15)), 6)) * (w, h * 0.7, 1, 1, 6.28, 1)
        self.balls[:, 2] = (self.balls[:, 2] - 0.5) * 26
        self.next = 0.0

    def _hill(self, seed):
        x = np.arange(self.w) / 36 / max(0.6, self.k)
        return np.sin(x * 1.1 + seed) * 0.5 + np.sin(x * 2.3 + seed * 2) * 0.25 + np.sin(x * 5.1 + seed) * 0.08

    def add(self, x, y, color, radius, power=1.0):
        """A soft light."""
        r = int(radius * 2.6) + 1
        x0, x1, y0, y1 = (
            max(0, int(x) - r),
            min(self.w, int(x) + r + 1),
            max(0, int(y) - r),
            min(self.h, int(y) + r + 1),
        )
        if x0 < x1 and y0 < y1:
            self.p[y0:y1, x0:x1] += self.bell(x, y, radius, (slice(y0, y1), slice(x0, x1)))[..., None] * (
                np.array(color, np.float32) * np.float32(power)
            )

    def bell(self, x, y, radius, at):
        """A round, soft spot. One row times one column gives the same as each pixel alone, with much less work."""
        r = radius * radius + 0.01
        return np.exp(-((self.y[at[0], :1] - np.float32(y)) ** 2) / np.float32(r)) * np.exp(
            -((self.x[:1, at[1]] - np.float32(x)) ** 2) / np.float32(r)
        )

    def fill(self, mask, color, alpha=1.0):
        a = (np.clip(mask, 0, 1) * alpha)[..., None].astype(np.float32)
        self.p = self.p * (1 - a) + np.array(color, np.float32) * a

    def area(self, x0, x1, y0, y1):
        """The part of the picture that a shape can touch, or None."""
        x0, x1, y0, y1 = max(0, int(x0) - 1), min(self.w, int(x1) + 2), max(0, int(y0) - 1), min(self.h, int(y1) + 2)
        return (slice(y0, y1), slice(x0, x1)) if x0 < x1 and y0 < y1 else None

    def blend(self, at, mask, color, alpha):
        a = (mask * alpha).astype(np.float32)[..., None]
        change = np.array(color, np.float32) - self.p[at]
        change *= a
        self.p[at] += change

    def ball(self, shape, color, alpha=1.0, below=None):
        x, y, r, rx = (*shape, 1.0)[:4]
        at = self.area(x - (r + 1) * rx, x + (r + 1) * rx, y - r - 1 if below is None else below, y + r + 1)
        if at:
            self.blend(at, np.clip(r + 0.5 - np.hypot((self.x[at] - x) / rx, self.y[at] - y), 0, 1), color, alpha)

    def cone(self, shape, color, alpha=1.0):
        x, top, bottom, half = shape
        at = self.area(x - half - 1, x + half + 1, top, bottom)
        if at:
            k = (self.y[at] - top) / max(1, bottom - top)
            self.blend(
                at,
                np.where((k >= 0) & (k <= 1), np.clip(half * k + 0.5 - np.abs(self.x[at] - x), 0, 1), 0),
                color,
                alpha,
            )

    def box(self, x, half, top, bottom, color, alpha=1.0):
        at = self.area(x - half, x + half, top, bottom)
        if at:
            self.blend(
                at,
                np.clip(half + 0.5 - np.abs(self.x[at] - x), 0, 1)
                * np.clip(np.minimum(self.y[at] - top, bottom - self.y[at]) + 0.5, 0, 1),
                color,
                alpha,
            )

    def mist(self, x, y, r, color, alpha):
        """Soft powder or smoke that covers what is behind it."""
        at = self.area(x - 2 * r, x + 2 * r, y - 2 * r, y + 2 * r)
        if at:
            self.blend(at, self.bell(x, y, r, at), color, alpha)

    def line(self, x0, y0, x1, y1, color, thick=0.4, alpha=1.0):
        t = thick * self.k
        at = self.area(min(x0, x1) - t, max(x0, x1) + t, min(y0, y1) - t, max(y0, y1) + t)
        if at:
            dx, dy = x1 - x0, y1 - y0
            q = np.clip(((self.x[at] - x0) * dx + (self.y[at] - y0) * dy) / (dx * dx + dy * dy + 0.01), 0, 1)
            self.blend(
                at,
                np.clip(max(t, 0.4) + 0.5 - np.hypot(self.x[at] - x0 - q * dx, self.y[at] - y0 - q * dy), 0, 1),
                color,
                alpha,
            )

    def disc(self, x, y, r, rx=1.0):
        return np.clip(r + 0.5 - np.hypot((self.x - x) / rx, self.y - y), 0, 1)

    def dots(self, xs, ys, color, alpha):
        n = max(1, round(self.k / 3.2))
        alpha, color = (
            np.broadcast_to(np.asarray(alpha, np.float32), xs.shape),
            np.broadcast_to(np.asarray(color, np.float32), (len(xs), 3)),
        )
        for ox in range(n):
            for oy in range(n):
                xi, yi = xs.astype(int) + ox, ys.astype(int) + oy
                ok = (xi >= 0) & (xi < self.w) & (yi >= 0) & (yi < self.h)
                a = alpha[ok][:, None] * (0.55 if n > 2 and ox in (0, n - 1) and oy in (0, n - 1) else 1)
                self.p[yi[ok], xi[ok]] = self.p[yi[ok], xi[ok]] * (1 - a) + color[ok] * a

    def land(self, i, base, tall, color):
        line = self.h * base - self.hills[i] * self.h * tall
        at = slice(max(0, int(line.min()) - 1), self.h), slice(0, self.w)  # only the rows that the land touches
        self.blend(at, np.clip(self.y[at] - line[None, :] + 0.5, 0, 1), color, 1)
        return line

    def frame(self, dt=0.08):
        self.t += dt
        self.dt = dt
        self.p = self.sky.copy()
        self.paint(self)
        own, self.sparks = self.sparks, self.party  # sparks of a tag that plays, on top of each scene
        self.sparkle(5, 0.95)
        self.party, self.sparks = self.sparks, own
        return np.clip(self.p, 0, 255).astype(np.uint8)

    def spark(self, x, y, n, speed, color, life):
        a = self.r.random(n) * 6.283
        v = speed * self.k * (0.3 + self.r.random(n) ** 0.5) * 1.0
        new = np.column_stack(
            [
                np.full(n, x),
                np.full(n, y),
                np.cos(a) * v,
                np.sin(a) * v,
                np.full(n, life) * (0.6 + 0.4 * self.r.random(n)),
                np.tile(color, (n, 1)),
            ]
        )
        self.sparks = np.vstack([self.sparks, new]).astype(np.float32)[-1500:]

    def celebrate(self, x, y, color):
        own, self.sparks = self.sparks, self.party
        self.spark(x, y, int(60 * min(2, self.k) + 30), 14, color, 1.9)
        self.spark(x, y, 30, 7, (255, 250, 225), 1.2)
        self.party, self.sparks = self.sparks, own

    def sparkle(self, gravity=3.0, drag=0.96):
        s = self.sparks
        if len(s):
            s[:, 3] += gravity * self.k * self.dt
            s[:, 2:4] *= drag
            s[:, :2] += s[:, 2:4] * self.dt
            s[:, 4] -= self.dt
            self.sparks = s = s[s[:, 4] > 0]
            self.dots(s[:, 0], s[:, 1], s[:, 5:8], np.clip(s[:, 4] * 1.3, 0, 1))
            self.dots(s[:, 0] - s[:, 2] * 0.09, s[:, 1] - s[:, 3] * 0.09, s[:, 5:8], np.clip(s[:, 4] * 0.6, 0, 0.5))

    def ink(self):
        """How much each pixel differs from the sky: (height, width, 0..1). The sky itself stays empty."""
        p, sky = np.clip(self.p, 0, 255), self.sky
        ink = np.clip((np.abs(p - sky).max(2) - 14) / 120, 0, 1) ** 0.8
        if sky.mean() < 110:  # at night dark walls stay faint and lamps stand out
            ink = np.where(p.max(2) < sky.max(2), ink * 0.4, ink)
        return ink


ORDER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16
BITS = np.array([[0x01, 0x08], [0x02, 0x10], [0x04, 0x20], [0x40, 0x80]])


def knit(p, ink, last=None):
    """The picture as braille dots: (rows, columns) codes and their colours. One cell has 2 x 4 dots and one colour.
    last = the picture before: a dot or colour that changed only a little stays, so calm parts send nothing to the terminal."""
    rows, cols = p.shape[0] // 4, p.shape[1] // 2
    p, ink = np.clip(p[: rows * 4, : cols * 2], 0, 255), ink[: rows * 4, : cols * 2]
    order = np.tile(ORDER, (rows, cols // 2 + 1))[:, : cols * 2]
    if last is not None and last[0].shape != (rows, cols):
        last = None
    if last is not None:
        order = order + np.where(
            (np.repeat(np.repeat(last[0], 4, 0), 2, 1) & np.tile(BITS, (rows, cols))) > 0, -0.07, 0.07
        )
    on = ink > order
    cells = lambda z: z.reshape(rows, 4, cols, 2, *z.shape[2:])
    codes = (cells(on) * BITS[None, :, None, :]).sum((1, 3))
    c = cells(p * on[..., None]).sum((1, 3)) / np.maximum(cells(on).sum((1, 3)), 1)[..., None]
    c = c * np.maximum(1, 150 / np.maximum(c.max(2, keepdims=True), 30))  # dark things show as soft lines
    c = (np.clip(c, 0, 255).astype(np.uint8) & 0xE0) + np.uint8(16)
    if last is not None:
        c = np.where((np.abs(c.astype(np.int16) - last[1]).max(2) <= 32)[..., None], last[1], c)
    at = np.maximum.accumulate(
        np.where(codes > 0, np.arange(cols), 0), 1
    )  # an empty cell takes the colour on its left: longer runs
    return codes, c[np.arange(rows)[:, None], at]
