"""The stage: the live scene with the show on top. It knows nothing of keys or settings."""
import numpy as np

from ..art import Art
from . import show
from .dots import rgb

WORD_SECONDS, TITLE_SECONDS, MELT_SECONDS = 3.6, 2.6, 1.0


class Stage:
    def __init__(self):
        self.scene = self.shape = self.last = self.old = None
        self.started = self.changed = 0

    def picture(self, theme, size, now, gap, hit=None, title=None):
        """(colours, dots) of the next picture. hit = (word, start, bad) of the tag that plays; title = the name of the theme."""
        shape = (theme["name"], theme["scene"], *size)
        if shape != self.shape:
            if self.scene and shape[:2] != self.shape[:2]:
                self.old, self.changed, self.started = self.last, now, now
            sky = [rgb(c) for c in theme["sky"]] if theme.get("sky") else None
            self.shape, self.scene, self.started = shape, Art(theme["scene"], *size, sky=sky), self.started or now
        self.scene.frame(gap)
        self.last = self.effects(theme["accent"], now, gap, hit, title)
        return self.last

    def effects(self, accent, now, gap, hit, title):
        p, on = self.scene.p.copy(), self.scene.ink()
        h, w = on.shape
        if hit:
            text, start, bad = hit
            age = now - start
            if bad and age < 1.4:
                p, on = show.shake(p, on, age)
            elif not bad and age < 2.4 and int(age * 3) != int((age - gap) * 3):
                r = np.random.default_rng()
                color = rgb(accent) if r.random() < 0.5 else (255, 214, 90)
                self.scene.celebrate(r.uniform(0.1, 0.9) * w, r.uniform(0.15, 0.6) * h, color)
            if age < WORD_SECONDS:
                show.tag_word(p, on, text, age, bad)
        elif title and now - self.started < TITLE_SECONDS:
            show.title(p, on, title, now - self.started, accent)
        if self.old and now - self.changed < MELT_SECONDS and self.old[1].shape == on.shape:
            p, on = show.melt(self.old, p, on, now - self.changed)
        return p, on


def sound_wave(loud, played, now, size, accent):
    """The sound as dots: (codes, colours). played = the part that was heard already, or None when nothing plays."""
    from ..art import BITS

    w, h = size[0], size[1] * 4
    beat = 1 if played is None else 1 + 0.25 * np.sin(np.arange(w) * 1.7 + now * 14)
    tall = np.maximum(1, np.round(loud * (h / 2 - 0.5) * beat)).clip(1, h // 2)
    y = np.abs(np.arange(h) - h / 2 + 0.5)[:, None]
    on = np.zeros((h, w * 2), bool)
    on[:, ::2] = y < tall[None, :]
    codes = (on.reshape(h // 4, 4, w, 2) * BITS[None, :, None, :]).sum((1, 3))
    heard = np.arange(w) < (played or 0) * w
    colors = np.where(heard[None, :, None], rgb(accent), (74, 83, 100))
    return codes, np.broadcast_to(colors, (h // 4, w, 3)).astype(np.uint8)
