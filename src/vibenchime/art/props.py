"""Things that many scenes use: stars, the moon, lamps, people, water. Mixed into the Art class."""

import numpy as np


class Props:
    def night(self, color=(255, 255, 255)):
        s = self.stars
        self.dots(s[:, 0], s[:, 1], color, (0.35 + 0.65 * np.sin(self.t * (1 + s[:, 3]) + s[:, 2]) ** 2) * 0.8)

    def moon(self, x, y, r, color, glow):
        self.add(x, y, glow, r * 2.6, 0.55)
        self.ball((x, y, r), color)
        for dx, dy, q in ((-0.3, -0.2, 0.22), (0.25, 0.3, 0.28), (0.35, -0.35, 0.14)):
            self.ball((x + dx * r, y + dy * r, q * r), np.array(color) * 0.86)

    def lamp(self, x, y, s, n=0):
        """A clay lamp with a live flame."""
        k = self.k * s
        f = 0.8 + 0.2 * np.sin(self.t * 9 + n * 2.3) * np.sin(self.t * 6.1 + n)
        self.add(x, y - 2 * k, (255, 140, 30), 4.6 * k, 0.5 * f)
        self.ball((x, y - 0.2 * k, 1.5 * k, 1.7), (176, 78, 36), below=y)
        self.box(x, 2.5 * k, y - 0.3 * k, y + 0.1 * k, (222, 128, 60))
        sway = np.sin(self.t * 5 + n) * 0.25 * k
        self.cone((x + sway, y - 3.9 * k * f, y - 1.2 * k, 0.85 * k), (255, 150, 30))
        self.ball((x, y - 1.1 * k, 0.85 * k), (255, 190, 50))
        self.ball((x, y - 1.2 * k, 0.45 * k), (255, 250, 210))

    def garland(self, y=0.0, drop=3.0, gap=17.0):
        """Marigolds on a string, along the top."""
        k = self.k
        for n in range(int(self.w / (1.5 * k)) + 2):
            x = n * 1.5 * k
            yy = y + abs(np.sin(x / (gap * k) * np.pi)) * drop * k + np.sin(self.t + x / (9 * k)) * 0.2 * k
            self.ball((x, yy, 1.05 * k), ((255, 146, 20), (255, 202, 40))[n % 2])
            self.ball((x, yy, 0.4 * k), (214, 90, 10))

    def petals(self, colors, share=5, speed=1.0):
        s = self.snow[: max(10, len(self.snow) // share)]
        s[:, 1] = (s[:, 1] + (2.5 + 4 * s[:, 2]) * self.k * self.dt * speed) % self.h
        s[:, 0] = (s[:, 0] + np.sin(self.t * 1.3 + s[:, 3]) * 3 * self.k * self.dt) % self.w
        self.dots(s[:, 0], s[:, 1], np.array(colors, np.float32)[(s[:, 3] * 7).astype(int) % len(colors)], 0.9)

    def water(self, top, tint, keep=0.55):
        top = int(top)
        rows = np.arange(top, self.h)
        wave = (np.sin(rows * 1.7 / self.k + self.t * 2.6) * 0.8 * self.k).astype(int)
        src = np.clip(top - 1 - ((rows - top) * 1.6).astype(int), 0, self.h - 1)
        cols = (np.arange(self.w)[None, :] + wave[:, None]) % self.w
        self.p[top:] = self.p[src[:, None], cols] * keep + np.array(tint, np.float32) * (1 - keep)
        self.p[top:] += (
            np.sin(self.x[top:] / (3.1 * self.k) + self.t * 1.4)
            * np.sin(self.y[top:] * 2.3 / self.k - self.t * 2 + np.sin(self.x[top:] / (9 * self.k)) * 2)
            > 0.86
        )[..., None] * 22

    def rocket(self, every, y0=0.08, y1=0.42):
        if self.t > self.next:
            self.next = self.t + self.r.uniform(*every)
            c = ((255, 90, 80), (255, 206, 84), (120, 255, 170), (120, 190, 255), (255, 140, 240))[self.r.integers(5)]
            x, y, n = (
                self.r.uniform(0.06, 0.94) * self.w,
                self.r.uniform(y0, y1) * self.h,
                int(50 * min(2.2, self.k) + 20),
            )
            self.spark(x, y, n, 11, c, 1.8)
            self.spark(x, y, n // 3, 5, (255, 244, 214), 1.2)
            self.add(x, y, c, 5 * self.k, 0.6)

    def person(self, x, foot, s, color, arms=0.0, skirt=None, sticks=False):
        k = self.k * s
        self.ball((x, foot - 8.3 * k, 1.05 * k), color)
        if skirt:
            self.cone((x, foot - 5.4 * k, foot - 0.6 * k, 2.9 * k), skirt)
            self.box(x, 2.6 * k, foot - 1.4 * k, foot - 1.0 * k, (255, 214, 90))
        else:
            for d in (-0.7, 0.7):
                self.line(x, foot - 4 * k, x + d * k * 1.4, foot, color, 0.5 * s)
        self.line(x, foot - 7 * k, x, foot - 4 * k, skirt or color, 0.95 * s)
        for d in (-1, 1):
            hx, hy = x + d * 2.7 * k, foot - (6.6 + 3 * np.sin(arms + d * 0.7)) * k
            self.line(x, foot - 6.8 * k, hx, hy, color, 0.4 * s)
            if sticks:
                self.line(hx, hy, hx + d * 0.6 * k, hy - 2.6 * k, (255, 222, 120), 0.25 * s)

    def flower(self, x, y, r, layers, turn=0.0):
        """Rings of petals; layers = (radius share, petals, colour), from outside to inside."""
        at = self.area(x - r * 1.1, x + r * 1.1, y - r * 1.1, y + r * 1.1)
        if not at:
            return
        dx, dy = self.x[at] - x, self.y[at] - y
        d, a = np.hypot(dx, dy) / r, np.arctan2(dy, dx)
        for i, (share, n, c) in enumerate(layers):
            edge = share * (1 - 0.13 * (1 - np.abs(np.cos((a + turn * (1 if i % 2 else -1)) * n / 2)))) if n else share
            self.blend(at, np.clip((edge - d) * r + 0.5, 0, 1), c, 1)

    def lights(self, y, drop, seed):
        k, xs = self.k, np.arange(0, self.w, 3.2 * self.k)
        ys = y + np.abs(np.sin(xs / (26 * k) * np.pi + seed)) * drop * k
        for n, (x, yy) in enumerate(zip(xs, ys)):
            on = 0.45 + 0.55 * (np.sin(self.t * 3 + n * 1.7 + seed) > 0)
            c = ((255, 210, 90), (255, 90, 140), (110, 230, 255), (150, 255, 130))[(n + seed) % 4]
            self.add(x, yy, c, 1.5 * k, 0.7 * on)
            self.ball((x, yy, 0.5 * k), (255, 250, 230), on)
