"""Make all built-in sounds from pure maths, so that they are free for everybody (CC0).

    python tools/make_sounds.py [NAME ...]      writes src/vibenchime/data/sounds/NAME.wav

A sound is a function that returns samples from -1 to 1. Add a function with @sound and it becomes a new sound."""
import sys
import wave
from pathlib import Path

import numpy as np

RATE = 24000
OUT = Path(__file__).resolve().parents[1] / "src/vibenchime/data/sounds"
SOUNDS = {}
NOTE = {n: i for i, n in enumerate(("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"))}


def sound(function):
    SOUNDS[function.__name__] = function
    return function


# the building blocks


def time(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def hz(note):
    """'A4' -> 440"""
    return 440 * 2 ** ((NOTE[note[:-1]] - 9) / 12 + int(note[-1]) - 4)


def wavef(phase, shape):
    x = phase % 1
    return {"sine": np.sin(2 * np.pi * x), "saw": 2 * x - 1, "square": np.where(x < 0.5, 1.0, -1.0), "tri": 4 * abs(x - 0.5) - 1}[shape]


def tone(freq, seconds, shape="sine", attack=0.005, decay=None, vibrato=0.0, end=None):
    """One note. freq can slide to `end`. decay = the time to become quiet; None = hold, then release."""
    t = time(seconds)
    f = np.full(len(t), float(freq)) if end is None else np.geomspace(freq, end, len(t))
    f = f * (1 + vibrato * np.sin(2 * np.pi * 5.5 * t))
    loud = np.minimum(1, t / attack) * (np.exp(-t / decay) if decay else np.minimum(1, (seconds - t) / 0.04).clip(0))
    return wavef(np.cumsum(f) / RATE, shape) * loud


def bell(freq, seconds=1.2, decay=0.35):
    return sum(tone(freq * m, seconds, decay=decay / (1 + i * 0.7)) * a for i, (m, a) in enumerate(((1, 1), (2.0, 0.5), (3.01, 0.28), (4.17, 0.16), (5.43, 0.1))))


def brass(freq, seconds, **more):
    return soft(tone(freq, seconds, "saw", attack=0.03, vibrato=0.004, **more) + tone(freq * 1.004, seconds, "saw", attack=0.04, **more), 3200)


def noise(seconds, low=20, high=11000, seed=1):
    n = int(seconds * RATE)
    spectrum = np.fft.rfft(np.random.default_rng(seed).normal(size=n))
    f = np.fft.rfftfreq(n, 1 / RATE)
    out = np.fft.irfft(spectrum * ((f > low) & (f < high)), n)
    return out / (abs(out).max() + 1e-9)


def soft(x, high):
    """Take away what is above `high`."""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (f / high) ** 4), len(x))


def fade(x, seconds):
    """Loud at the start, then quiet."""
    return x * np.exp(-np.arange(len(x)) / RATE / seconds)


def mix(*parts):
    """(start in seconds, samples, loudness) ... -> one sound"""
    out = np.zeros(max(int(at * RATE) + len(x) for at, x, _ in parts))
    for at, x, loud in parts:
        i = int(at * RATE)
        out[i : i + len(x)] += x * loud
    return out


def melody(notes, beat, play):
    """'C4 E4:2 -' -> each note with its length in beats; '-' is a rest."""
    at, parts = 0.0, []
    for item in notes.split():
        note, _, beats = item.partition(":")
        size = float(beats or 1) * beat
        if note != "-":
            parts.append((at, play(hz(note), size), 1))
        at += size
    return mix(*parts)


def pluck(freq, seconds=1.0, bright=0.5):
    """A string (Karplus-Strong)."""
    size = int(RATE / freq)
    line, out = np.random.default_rng(3).uniform(-1, 1, size), np.empty(int(seconds * RATE))
    for start in range(0, len(out), size):
        part = out[start : start + size]
        part[:] = line[: len(part)]
        line = 0.996 * (bright * line + (1 - bright) * np.roll(line, 1))
    return out


def drum(freq, seconds=0.35, slap=0.3):
    return mix((0, tone(freq * 1.9, seconds, decay=seconds / 3, end=freq), 1), (0, fade(noise(0.05, 900, 6000), 0.012), slap))


# signature


@sound
def chime():
    """The sound of the project: four bells that rise."""
    return mix(*[(i * 0.11, bell(hz(n), 1.5, 0.45), 0.8 + i * 0.1) for i, n in enumerate(("E5", "G#5", "B5", "E6"))])


# good news


@sound
def fanfare():
    return melody("C4:.5 C4:.5 C4:.5 G4:1.5 E4:.5 G4:3", 0.2, lambda f, s: brass(f, s) + brass(f * 1.5, s) * 0.5)


@sound
def tada():
    return mix((0, brass(hz("G4"), 0.14), 1), *[(0.17, brass(hz(n), 1.1), 0.7) for n in ("C4", "E4", "G4", "C5")])


@sound
def airhorn():
    blast = lambda s: soft(sum(tone(f, s, "saw", attack=0.01) for f in (466, 470, 588, 699)), 4500)
    return mix((0, blast(0.13), 1), (0.17, blast(0.13), 1), (0.34, blast(0.95), 1))


@sound
def applause():
    r, parts = np.random.default_rng(5), []
    for _ in range(330):
        at = r.random() ** 0.8 * 2.1
        parts.append((at, fade(noise(0.03, 700, 5000, int(r.integers(40))), 0.006), (1 - at / 2.6) * r.uniform(0.3, 1)))
    return mix(*parts)


@sound
def crowd():
    t = time(2.6)
    roar = noise(2.6, 300, 2600, 7) * np.minimum(1, t / 0.35) * np.minimum(1, (2.6 - t) / 0.9)
    return mix((0, roar, 1), *[(0.2 + i * 0.21, tone(900 + 170 * (i % 4), 0.5, attack=0.1, end=1500, decay=0.2), 0.1) for i in range(8)])


@sound
def drumroll():
    hits = [(i * 0.042, drum(190, 0.09, 1.6), 0.25 + i / 60) for i in range(34)]
    return mix(*hits, (1.45, fade(noise(1.1, 2500, 11000), 0.3), 1), (1.45, drum(70, 0.4), 1))


@sound
def level_up():
    return melody("C5 E5 G5 C6 E6 G6:3", 0.075, lambda f, s: tone(f, s + 0.05, "square", decay=0.2) + tone(f / 2, s + 0.05, "tri", decay=0.2))


@sound
def coin():
    return mix((0, tone(hz("B5"), 0.08, "square"), 0.6), (0.08, tone(hz("E6"), 0.6, "square", decay=0.18), 0.6))


@sound
def badum():
    return mix((0, drum(170), 1), (0.17, drum(120), 1), (0.42, fade(noise(0.9, 3000, 11000), 0.2), 0.8), (0.42, drum(75), 0.7))


@sound
def cash():
    ring = mix((0, bell(2100, 0.7, 0.15), 1), (0.07, bell(2650, 0.9, 0.25), 1))
    return mix((0, fade(noise(0.09, 1500, 7000), 0.02), 0.9), (0.1, fade(noise(0.12, 800, 5000), 0.03), 0.8), (0.24, ring, 0.8))


@sound
def sax():
    reed = lambda f, s: soft(tone(f, s + 0.03, "saw", attack=0.05, vibrato=0.012) + 0.4 * tone(f, s + 0.03, "square", attack=0.06), 1500)
    return melody("E4:.7 G4:.7 A4:1.4 C5:.7 A4:.7 G4:2.2", 0.27, reed)


@sound
def jazz():
    keys = lambda f, s: soft(tone(f, s + 0.4, "tri", decay=0.35) + 0.4 * tone(2 * f, s + 0.4, decay=0.2), 2600)
    return melody("D4:.7 F4:.3 A4:.7 C5:.3 B4:1 G4:.7 E4:.3 C4:2", 0.3, keys)


# bad news


@sound
def womp():
    horn = lambda f, s: soft(tone(f, s, "saw", attack=0.04, vibrato=0.02), 1300)
    return mix(*[(i * 0.36, horn(hz(n), 0.33), 1) for i, n in enumerate(("A#3", "A3", "G#3"))], (1.08, soft(tone(hz("G3"), 1.1, "saw", attack=0.04, vibrato=0.05, end=hz("F3")), 1300), 1))


@sound
def boom():
    return mix((0, tone(120, 1.6, decay=0.5, end=28), 1), (0, fade(noise(1.4, 20, 900), 0.28), 0.8))


@sound
def crash():
    glass = [(0.03 + i * 0.037, bell(1900 + 571 * (i * 7 % 6), 0.5, 0.09), 0.25) for i in range(14)]
    return mix((0, fade(noise(0.8, 1500, 11000), 0.12), 1), *glass)


@sound
def buzzer():
    return soft(tone(110, 0.75, "square") + tone(116, 0.75, "saw"), 2400)


@sound
def error():
    return mix((0, soft(tone(hz("E4"), 0.16, "square"), 3000), 1), (0.2, soft(tone(hz("C4"), 0.5, "square", decay=0.3), 3000), 1))


@sound
def boing():
    t = time(0.9)
    f = 190 + 130 * np.exp(-t * 3) * np.sin(2 * np.pi * (9 + 5 * t) * t) + 160 * t
    return fade(wavef(np.cumsum(f) / RATE, "tri"), 0.35)


@sound
def scratch():
    t = time(0.55)
    return noise(0.55, 500, 6000) * abs(np.sin(2 * np.pi * (3 + 6 * t) * t)) + 0.4 * tone(900, 0.55, "saw", end=180)


@sound
def violin():
    bow = lambda f, s: soft(tone(f, s + 0.05, "saw", attack=0.09, vibrato=0.014), 2300)
    return melody("A4:1.5 G4:.5 F4:1 E4:1 D4:3", 0.34, bow)


@sound
def organ():
    chord = lambda notes, s: sum(tone(hz(n) * m, s, attack=0.03) / m for n in notes for m in (1, 2, 3))
    return mix((0, chord(("D3", "A3", "D4"), 0.25), 1), (0.3, chord(("C3", "G3", "C4"), 0.16), 1), (0.5, chord(("D3", "G#3", "B3", "F4"), 1.7), 1))


@sound
def evil_laugh():
    voice = lambda f, s: soft(tone(f, s, "saw", attack=0.02, vibrato=0.02, end=f * 0.72), 900) + 0.2 * noise(s, 300, 1500)[: int(s * RATE)]
    return mix(*[(i * 0.23, voice(150 - i * 7, 0.17), 1 - i * 0.06) for i in range(7)], (1.62, voice(105, 0.6), 0.9))


# somebody calls you


@sound
def bell_():
    return mix((0, bell(hz("A5"), 1.0), 1), (0.24, bell(hz("F5"), 1.5, 0.5), 1))


@sound
def knock():
    hit = lambda f: mix((0, tone(f, 0.12, decay=0.03), 1), (0, fade(noise(0.06, 200, 1800), 0.01), 0.8))
    return mix((0, hit(230), 1), (0.17, hit(215), 1), (0.34, hit(245), 1))


@sound
def car_horn():
    beep = lambda s: soft(tone(410, s, "saw") + tone(515, s, "saw"), 2600)
    return mix((0, beep(0.17), 1), (0.25, beep(0.7), 1))


@sound
def quack():
    one = lambda: soft(tone(330, 0.2, "saw", end=230) * (0.6 + 0.4 * np.sin(2 * np.pi * 62 * time(0.2))), 2600)
    return mix((0, one(), 1), (0.27, one(), 1))


@sound
def whistle():
    t = time(0.75)
    trill = np.sin(2 * np.pi * np.cumsum(2850 + 170 * np.sign(np.sin(2 * np.pi * 34 * t))) / RATE)
    return mix((0, trill[:3600], 1), (0.24, trill * np.minimum(1, (0.75 - t) / 0.08), 1))


@sound
def wolf_whistle():
    return mix((0, tone(850, 0.35, attack=0.05, end=2500), 1), (0.45, tone(950, 0.28, attack=0.05, end=1900), 1), (0.72, tone(1900, 0.42, attack=0.02, end=720), 1))


@sound
def alarm():
    return mix(*[(i * 0.24, soft(tone(880 if i % 2 else 660, 0.22, "square"), 3500), 1) for i in range(6)])


@sound
def dialup():
    keys = [(i * 0.09, tone(a, 0.07) + tone(b, 0.07), 0.5) for i, (a, b) in enumerate(((697, 1209), (770, 1336), (852, 1477), (941, 1336), (697, 1477), (770, 1209)))]
    return mix(*keys, (0.65, tone(2100, 0.4), 0.5), (1.05, tone(1200, 0.5, "square") * np.sign(np.sin(2 * np.pi * 45 * time(0.5))), 0.4), (1.5, noise(0.8, 600, 3400), 0.5))


@sound
def kiss():
    return mix((0, tone(500, 0.16, attack=0.08, end=1500), 0.25), (0.16, fade(noise(0.08, 1200, 7000), 0.014), 1), (0.16, tone(1300, 0.1, decay=0.02, end=2600), 0.7))


# festivals


@sound
def sleigh_bells():
    return mix(*[(i * 0.19, fade(noise(0.18, 5000, 11500, i), 0.05), 1 if i % 2 == 0 else 0.55) for i in range(12)], *[(i * 0.38, bell(2637, 0.4, 0.08), 0.2) for i in range(6)])


@sound
def jingle():
    """Jingle Bells, 1857: free for everybody."""
    return mix((0, melody("E5 E5 E5:2 E5 E5 E5:2 E5 G5 C5:1.5 D5:.5 E5:3", 0.17, lambda f, s: bell(f, s + 0.4, 0.2)), 1), (0, sleigh_bells(), 0.3))


@sound
def firework():
    r = np.random.default_rng(2)
    sparks = [(0.75 + r.random() ** 1.5 * 1.3, fade(noise(0.03, 2500, 11000, i), 0.005), r.uniform(0.2, 0.7)) for i in range(70)]
    return mix((0, tone(500, 0.68, attack=0.1, end=2700), 0.25), (0.7, boom()[: int(1.3 * RATE)], 1), *sparks)


@sound
def party_horn():
    return soft(tone(390, 0.8, "saw", attack=0.03, vibrato=0.03, end=520) * (0.75 + 0.25 * np.sin(2 * np.pi * 31 * time(0.8))), 2800)


def beat(pattern, step, low, high):
    """x = the deep side, o = the sharp side, X = both"""
    parts = []
    for i, c in enumerate(pattern):
        if c in "xX":
            parts.append((i * step, drum(low, 0.4, 0.2), 1))
        if c in "oX":
            parts.append((i * step, drum(high, 0.16, 0.9), 0.75))
    return mix(*parts)


@sound
def dhol():
    return beat("X.ox.oX.ox.oXoXo", 0.115, 75, 330)


@sound
def dholak():
    return beat("x.oox.o.x.ooX", 0.135, 110, 420)


@sound
def tabla():
    return beat("X.oxo.xoX.ooX", 0.12, 95, 560) + 0


@sound
def shehnai():
    pipe = lambda f, s: soft(tone(f, s + 0.02, "saw", attack=0.03, vibrato=0.018) + 0.5 * tone(2 * f, s + 0.02, "square", attack=0.03), 3300)
    return mix((0, melody("G4:.5 A4:.5 B4:1 D5:1 B4:.5 A4:.5 G4:2", 0.26, pipe), 0.8), (0, beat("X..oX.oX..oX", 0.13, 90, 360), 0.8))


@sound
def sitar():
    return melody("D4:.5 E4:.5 G4:1 A4:.5 B4:.5 D5:3", 0.24, lambda f, s: pluck(f, s + 0.5, 0.5) + 0.4 * pluck(f * 2.003, s + 0.5, 0.6))


# seasons and nature


@sound
def thunder():
    t = time(2.6)
    return mix((0, fade(noise(0.5, 300, 6000), 0.06), 0.8), (0.05, noise(2.6, 20, 260, 4) * np.exp(-t / 0.9) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.2 * t)), 1.2))


@sound
def rain():
    r, t = np.random.default_rng(8), time(2.6)
    drops = [(r.random() * 2.4, tone(r.uniform(900, 2600), 0.05, decay=0.01), r.uniform(0.1, 0.35)) for _ in range(90)]
    return mix((0, noise(2.6, 900, 9000, 6) * np.minimum(1, t / 0.4) * np.minimum(1, (2.6 - t) / 0.5), 0.4), *drops, (1.0, thunder()[: int(1.6 * RATE)], 0.8))


@sound
def birds():
    r, parts = np.random.default_rng(12), []
    for i in range(13):
        f = r.uniform(2400, 4300)
        parts += [(i * 0.17 + j * 0.055, tone(f, 0.05, attack=0.01, end=f * r.uniform(0.75, 1.4)), 0.6) for j in range(int(r.integers(1, 4)))]
    return mix(*parts)


@sound
def seagull():
    cry = lambda f, s: soft(tone(f, s, "saw", attack=0.05, end=f * 0.62) + 0.3 * tone(f * 2, s, attack=0.05, end=f * 1.2), 4000)
    return mix((0, cry(1500, 0.5), 1), (0.6, cry(1650, 0.32), 0.9), (0.98, cry(1600, 0.3), 0.8), (1.33, cry(1500, 0.3), 0.7))


@sound
def ice_cream():
    """Pop Goes the Weasel, 1853: free for everybody."""
    return melody("C5 D5 - E5:.7 F5:.7 G5 E5 C5:2 A5:1.5 D5:.7 F5 E5 C5:2", 0.17, lambda f, s: bell(f * 2, s + 0.25, 0.12))


@sound
def wind():
    t = time(2.6)
    parts = [noise(2.6, f, f * 1.5, i) * (0.5 + 0.5 * np.sin(2 * np.pi * (0.4 + i * 0.13) * t + i * 2)) for i, f in enumerate((260, 480, 860))]
    return sum(parts) * np.minimum(1, t / 0.5) * np.minimum(1, (2.6 - t) / 0.7)


@sound
def snow_steps():
    step = lambda seed: noise(0.2, 1200, 7500, seed) * np.sin(np.pi * np.arange(int(0.2 * RATE)) / (0.2 * RATE)) * (0.5 + 0.5 * np.sin(2 * np.pi * 70 * time(0.2)))
    return mix(*[(i * 0.45, step(i), 1) for i in range(5)])


@sound
def crickets():
    chirp = lambda: tone(4300, 0.17) * (np.sin(2 * np.pi * 52 * time(0.17)) > 0)
    return mix(*[(at, chirp(), 0.8) for at in (0, 0.24, 0.48, 1.25, 1.49, 1.73)])


@sound
def purr():
    t = time(2.2)
    return soft(noise(2.2, 40, 900, 3) * (0.5 + 0.5 * np.sin(2 * np.pi * 25 * t)) ** 2, 420) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.75 * t))


@sound
def meow():
    t = time(0.75)
    f = 480 + 330 * np.sin(np.pi * (t / 0.75) ** 0.7)
    return soft(wavef(np.cumsum(f) / RATE, "saw"), 1700) * np.sin(np.pi * t / 0.75) ** 0.6


@sound
def wolf():
    t = time(2.2)
    f = 330 + 260 * np.minimum(1, t / 0.6) - 150 * np.maximum(0, t - 1.2) + 7 * np.sin(2 * np.pi * 5 * t)
    return soft(wavef(np.cumsum(f) / RATE, "tri"), 1500) * np.minimum(1, t / 0.2) * np.minimum(1, (2.2 - t) / 0.7)


# packs


@sound
def lofi():
    keys = lambda notes, at: [(at + i * 0.025, soft(tone(hz(n), 1.5, "tri", decay=0.6), 1400), 0.4) for i, n in enumerate(notes)]
    drums = [(i * 0.36, drum(65, 0.25, 0.1), 0.8) for i in (0, 3, 4)] + [(i * 0.36, fade(noise(0.15, 1500, 7000), 0.04), 0.35) for i in (2, 6)]
    return mix(*keys(("F3", "A3", "C4", "E4"), 0), *keys(("E3", "G3", "B3", "D4"), 1.44), *drums, (0, noise(2.7, 2500, 9000), 0.02))


@sound
def explosion_8bit():
    n = np.random.default_rng(6).uniform(-1, 1, 400)
    steps = np.repeat(n, np.linspace(8, 90, 400).astype(int))
    return fade(steps, 0.3)


@sound
def game_over():
    return melody("C5 G4 E4 A4:.7 B4:.7 A4:.7 G#4 A#4 G#4 G4:3", 0.15, lambda f, s: tone(f, s, "square", decay=0.3))


@sound
def laser():
    return mix(*[(i * 0.16, tone(2600, 0.15, "square", decay=0.07, end=240), 0.8) for i in range(3)])


@sound
def rocket():
    t = time(2.6)
    beeps = [(i * 0.28, tone(1000, 0.1), 0.35) for i in range(3)]
    return mix(*beeps, (0.6, noise(2.0, 30, 1400, 9) * np.minimum(1, time(2.0) / 0.5) * np.minimum(1, (2.0 - time(2.0)) / 0.5), 1), (0.6, tone(50, 2.0, attack=0.5, end=130), 0.5)) + 0 * t[0]


@sound
def space():
    return mix(*[(i * 0.42, tone(hz(n), 2.1 - i * 0.25, attack=0.5, vibrato=0.004) + 0.3 * tone(2 * hz(n), 2.1 - i * 0.25, attack=0.6), 0.6) for i, n in enumerate(("A2", "E3", "B3", "E4", "G#4"))])


@sound
def ufo():
    t = time(2.2)
    return np.sin(2 * np.pi * np.cumsum(620 + 230 * np.sin(2 * np.pi * 3.2 * t)) / RATE) * np.sin(np.pi * t / 2.2)


@sound
def hero():
    return melody("D3:.5 D3:.5 A3:1 D4:1 F4:.7 E4:.3 D4:.5 A4:3", 0.2, lambda f, s: brass(f, s) + brass(f * 2, s) * 0.4)


@sound
def hammer():
    metal = sum(tone(f, 1.5, decay=d) * a for f, d, a in ((410, 0.5, 1), (1130, 0.35, 0.7), (2210, 0.2, 0.5), (3470, 0.12, 0.4)))
    return mix((0, fade(noise(0.08, 500, 8000), 0.015), 1), (0, metal, 0.6), (0.1, thunder(), 0.6))


@sound
def suit_up():
    clicks = [(i * 0.13, fade(noise(0.04, 1500, 8000, i), 0.008), 0.7) for i in range(7)]
    return mix(*clicks, (0.1, tone(180, 0.9, "saw", attack=0.1, end=900), 0.18), (1.0, bell(hz("A5"), 0.9, 0.2), 0.7))


@sound
def stadium():
    """An organ that calls, and the answer of the crowd."""
    call = melody("G4:.5 C5:.5 E5:.5 G5:1 E5:.5 G5:2", 0.19, lambda f, s: sum(tone(f * m, s, "square") / m for m in (1, 2)))
    return mix((0, soft(call, 3000), 0.6), (1.0, crowd()[: int(1.6 * RATE)], 0.9))


@sound
def bat():
    return mix((0, fade(noise(0.05, 400, 5000), 0.008), 1), (0, tone(620, 0.14, decay=0.03, end=420), 0.9), (0.15, crowd()[: int(1.7 * RATE)], 0.5))


@sound
def stumps():
    return mix(*[(at, tone(f, 0.13, decay=0.025) + 0.5 * fade(noise(0.13, 900, 5000), 0.01), 1) for at, f in ((0, 900), (0.05, 1150), (0.13, 780), (0.2, 990))])


@sound
def post():
    return sum(tone(f, 1.6, decay=d) * a for f, d, a in ((720, 0.5, 1), (1890, 0.3, 0.5), (3010, 0.15, 0.3)))


@sound
def goal():
    return mix((0, car_horn()[int(0.25 * RATE) :], 0.5), (0.1, crowd(), 1), *[(0.9 + i * 0.24, drum(85, 0.3), 0.7) for i in (0, 1, 2, 2.5, 3, 4)])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[1:] or SOUNDS:
        x = SOUNDS[name.replace("bell", "bell_") if name == "bell" else name]()
        x = np.tanh(1.4 * x / abs(x).max()) * 0.85  # the same loudness for all, without hard edges
        x[-240:] *= np.linspace(1, 0, 240)
        with wave.open(str(OUT / f"{name.rstrip('_')}.wav"), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes((x * 32767).astype("<i2").tobytes())
    print(f"{len(list(OUT.glob('*.wav')))} sounds in {OUT}")


if __name__ == "__main__":
    main()
