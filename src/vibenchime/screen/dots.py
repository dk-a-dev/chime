"""Fast dots, big words and sound waves for the terminal."""
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from rich.cells import cell_len
from rich.color import Color
from rich.segment import Segment
from rich.style import Style
from rich.text import Text
from textual.strip import Strip
from textual.widget import Widget
from textual.widgets import Static

BACK = "#0d1017"  # the colour behind all
FONTS = (
    "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)


def rgb(code):
    return tuple(int(code[i : i + 2], 16) for i in (1, 3, 5))


@lru_cache(4096)
def ink(color):
    return Style(color=Color.from_rgb(*color), bgcolor=BACK)


@lru_cache(64)
def word(text, tall, wide):
    """The text as a (height, width) picture of 0..1, as large as the space allows."""
    font = next((f for f in FONTS if Path(f).exists()), None)
    for size in range(max(10, tall), 9, -1):
        face = ImageFont.truetype(font, size) if font else ImageFont.load_default(size)
        x0, y0, x1, y1 = (int(v) for v in face.getbbox(text))
        if x1 - x0 <= wide:
            break
    picture = Image.new("L", (min(wide, x1 - x0) + 4, y1 - y0 + 4))
    ImageDraw.Draw(picture).text((2 - x0, 2 - y0), text, 255, font=face)
    return np.asarray(picture, np.float32) / 255


@lru_cache(8)
def loudness(path, bars):
    """The real sound as (bars, seconds): how loud each part is, 0..1."""
    try:
        with wave.open(path) as f:
            samples = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32)
            seconds = f.getnframes() / f.getframerate()
        parts = np.array([p.mean() if len(p) else 0 for p in np.array_split(np.abs(samples), bars)])
        return (parts / max(1, parts.max())) ** 0.7, seconds
    except (OSError, EOFError, wave.Error):  # for example an mp3 of the user: show a pretty shape
        n = np.arange(bars)
        return np.abs(np.sin(n * 0.37) * np.sin(n * 0.11 + 1)) * 0.8 + 0.1, 4.0


def difference(old, codes, colors, x0, y0):
    """The shortest text that turns the old dots into the new ones: move, colour, dots. Only the cells that changed."""
    changed = old[0] != codes
    changed |= (old[1] != colors).any(2) & (codes > 0)
    ys, xs = np.nonzero(changed)
    out, at, color = [], None, None
    for y, x, code, tone in zip(ys.tolist(), xs.tolist(), codes[ys, xs].tolist(), colors[ys, xs].tolist()):
        if at != (y, x):
            same_row = at and at[0] == y
            out.append(f"\x1b[{x - at[1]}C" if same_row else f"\x1b[{y0 + y + 1};{x0 + x + 1}H")
        if code and tone != color:
            out.append("\x1b[38;2;%d;%d;%dm" % tuple(tone))
            color = tone
        out.append(chr(0x2800 + code) if code else " ")
        at = (y, x + 1)
    return "".join(out)


class Dots(Widget):
    """Braille dots. Only the cells that changed go to the terminal, without the work of a full repaint."""

    codes = colors = where = None

    def show(self, codes, colors):
        old, moved = (self.codes, self.colors), self.where != self.region
        self.codes, self.colors, self.where = codes, colors, self.region
        if old[0] is None or old[0].shape != codes.shape or moved:
            return self.refresh()
        text = difference(old, codes, colors, *self.region.offset)
        if text:
            # straight to the terminal; Textual draws the same dots with render_line when it repaints this place
            back = ";".join(map(str, rgb(BACK)))
            self.app._driver.write(f"\x1b[?2026h\x1b[0;48;2;{back}m{text}\x1b[0m\x1b[?2026l")
            self.app._driver.flush()

    def render_line(self, y):
        empty = Style(bgcolor=BACK)
        if self.codes is None or y >= len(self.codes):
            return Strip.blank(self.size.width, empty)
        codes, colors = self.codes[y], self.colors[y]
        cuts = np.flatnonzero((colors[1:] != colors[:-1]).any(1)) + 1
        edges = [0, *cuts.tolist(), len(codes)]
        text = "".join(chr(0x2800 + c) if c else " " for c in codes.tolist())
        parts = [Segment(text[a:b], ink(tuple(colors[a].tolist()))) for a, b in zip(edges, edges[1:])]
        return Strip(parts).adjust_cell_length(self.size.width, empty)


class Board(Static):
    """Lines of (text, style, key). A click on a part does the same as its key."""

    lines = None

    def put(self, lines):
        if lines != self.lines:
            self.lines = lines
            rows = [Text.assemble(*[(t, s) for t, s, _ in line], no_wrap=True, overflow="crop") for line in lines]
            self.update(Text("\n").join(rows))

    def on_click(self, event):
        at = event.get_content_offset(self)
        if at and at.y < len(self.lines):
            x = 0
            for text, _, key in self.lines[at.y]:
                x += cell_len(text)
                if at.x < x:
                    return key and self.app.do(key)
