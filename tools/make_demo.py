"""Make docs/demo.gif: six scenes with a tag in each. Needs ffmpeg.   python tools/make_demo.py"""
import subprocess
from pathlib import Path

import numpy as np

from vibenchime import library
from vibenchime.art import knit
from vibenchime.screen.stage import Stage

SHOW = (("space", "deployed"), ("cricket", "tests"), ("diwali", "merged"), ("heroes", "failed"), ("monsoon", "review"), ("lofi", "done"))
W, H, DOT, RATE, SECONDS = 216, 96, 4, 10, 2.6
BACK = np.array((13, 16, 23), np.uint8)


def picture(codes, colors):
    """The braille dots as pixels: each dot is 3 x 3 in a field of 4 x 4."""
    bits = np.array([[0x01, 0x08], [0x02, 0x10], [0x04, 0x20], [0x40, 0x80]])
    on = (codes[:, :, None, None] & bits > 0).transpose(0, 2, 1, 3).reshape(H, W)
    tone = colors.repeat(4, 0).repeat(2, 1)
    big = np.where(on[..., None], tone, BACK).repeat(DOT, 0).repeat(DOT, 1).astype(np.uint8)
    big[DOT - 1 :: DOT] = big[:, DOT - 1 :: DOT] = BACK
    return big


def main():
    out = Path(__file__).parents[1] / "docs/demo.gif"
    size = f"{W * DOT}x{H * DOT}"
    graph = "split[a][b];[a]palettegen=96:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle"
    command = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", size, "-r", str(RATE), "-i", "-", "-vf", graph, str(out)]
    themes, tags, stage = library.themes(), library.tags(), Stage()
    with subprocess.Popen(command, stdin=subprocess.PIPE) as film:
        now = 1000.0
        for name, tag in SHOW:
            start = now
            while now - start < SECONDS:
                hit = (tags[tag]["word"], start + 0.7, tags[tag]["mood"] == "bad") if now - start > 0.7 else None
                film.stdin.write(picture(*knit(*stage.picture({**themes[name], "name": name}, (W, H), now, 1 / RATE, hit))).tobytes())
                now += 1 / RATE
        film.stdin.close()
    print(f"{out} {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
