"""The show on top of a scene: big words, a shake when something failed, and the change of the scene."""
import numpy as np

from .dots import rgb, word

GOOD, BAD = (255, 255, 255), (255, 100, 90)
AROUND = ((0, 0), (0, 2), (0, -2), (2, 0), (-2, 0), (1, 1), (-1, -1), (1, -1), (-1, 1))


def write(p, on, text, y, tall, color, alpha):
    """Write a big word with an empty edge into the picture p and its dots on."""
    h, w = on.shape
    letters = word(text, tall, w - 8)
    edge = np.maximum.reduce([np.roll(letters, move, (0, 1)) for move in AROUND])
    x, y = max(0, (w - letters.shape[1]) // 2), int(y)
    top, low = max(0, y), max(0, min(h, y + letters.shape[0]))
    for mask, light in ((edge, 0), (letters, 1)):
        m = mask[top - y : low - y, : w - x] * alpha
        if m.size:
            at = slice(top, low), slice(x, x + m.shape[1])
            on[at] = on[at] * (1 - m) + light * m
            if light:
                p[at] = np.where((m > 0.3)[..., None], color, p[at])


def shake(p, on, age):
    """The picture shakes and turns red."""
    push = 1 - age / 1.4
    move = int(np.sin(age * 61) * 5 * push), int(np.sin(age * 47) * 8 * push)
    p, on = np.roll(p, move, (0, 1)), np.roll(on, move, (0, 1))
    return p * (1 - 0.7 * push) + np.array((255, 40, 40)) * 0.7 * push, on


def tag_word(p, on, text, age, bad):
    """The word of a tag falls in, swings and goes away."""
    h = on.shape[0]
    drop = 1 - min(1, age / 0.4)
    swing = np.exp(-age * 3) * np.cos(age * 13) * h * 0.14 if not drop else 0
    write(p, on, text, h * 0.28 - drop * h * 0.8 + swing, int(h * 0.42), BAD if bad else GOOD, min(1, (3.6 - age) * 2))


def title(p, on, text, age, accent):
    """The name of a theme when it starts."""
    h = on.shape[0]
    rise = (1 - min(1, age / 0.5)) ** 3
    write(p, on, text, h * 0.3 - rise * h * 0.5, int(h * 0.34), rgb(accent), min(1, (2.6 - age) * 1.6))


def melt(old, p, on, age):
    """The old picture melts away and shows the new one."""
    h, w = on.shape
    start = (np.sin(np.arange(w) * 0.35) + np.sin(np.arange(w) * 0.12 + 1) + 2) * 0.09
    rows = np.arange(h)[:, None] - (np.clip(age - start, 0, 1) ** 1.6 * 2.2 * h).astype(int)[None, :]
    from_row, x = np.clip(rows, 0, h - 1), np.arange(w)[None, :]
    return np.where((rows >= 0)[..., None], old[0][from_row, x], p), np.where(rows >= 0, old[1][from_row, x], on)
