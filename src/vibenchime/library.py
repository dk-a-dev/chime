"""Everything that a person can customise: tags, themes, voices, sounds and the calendar.

Each kind has a file that comes with chime (DATA) and one of the user (HOME). The user's file adds to it or changes it."""
import re
from datetime import date

from . import config
from .config import DATA, read_json, write_json

NAME = re.compile(r"[a-z][a-z0-9_-]{0,23}")
SOUND = re.compile(r"[\w-][\w.-]{0,80}")  # a plain name: no folder, no wildcard
CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028-\u202e\u2066-\u2069]")  # could change the terminal of the reader
AUDIO = (".wav", ".mp3", ".m4a", ".aac", ".aif", ".aiff", ".flac", ".ogg")
COLOR = re.compile(r"#[0-9a-fA-F]{6}")
MOODS = {"good": "#8ddb8c", "bad": "#ff7a70", "ask": "#ffc145", "info": "#8fb0ff"}  # the colour in the log
MOOD_SOUND = {"good": "chime", "bad": "womp", "ask": "bell", "info": "knock"}
SCREEN_KEYS = "azhgvwjkq"  # letters with another job on the screen
FALLBACK = "funny"  # the theme for all that another theme does not have


# tags


def tags():
    """name -> {key, word, say, mood, urgent, sounds}"""
    found = {t["name"]: t for t in read_json(DATA / "tags.json", [])}
    for t in read_json(config.HOME / "tags.json", []):
        found[t["name"]] = {**found.get(t["name"], {}), **t}
    out = {}
    for name, t in found.items():
        if not t.get("hidden"):
            words = name.replace("-", " ").replace("_", " ")
            out[name] = {"key": "", "word": words.upper(), "say": words.capitalize() + ".", "mood": "good", "urgent": False, "sounds": [], **t}
    return out


def change_tag(name, **change):
    """Add a tag, or change one. Only the difference to the built-in tag goes into the user's file."""
    rows = read_json(config.HOME / "tags.json", [])
    row = next((r for r in rows if r["name"] == name), None)
    if row is None:
        rows.append(row := {"name": name})
    row.update(change)
    write_json(config.HOME / "tags.json", rows)


def remove_tag(name):
    """Forget the user's changes. A built-in tag gets its first form back."""
    rows = read_json(config.HOME / "tags.json", [])
    write_json(config.HOME / "tags.json", [r for r in rows if r["name"] != name])


def free_key(wanted=""):
    used = {t["key"] for t in tags().values()} | set(SCREEN_KEYS)
    return next((k for k in wanted + "eisuy123456789" if k not in used), "")


# themes


def themes(adult=True):
    """name -> theme. A user's theme with a built-in name changes only what it names."""
    found = {p.stem: read_json(p, {}) for p in sorted((DATA / "themes").glob("*.json"))}
    for p in sorted((config.HOME / "themes").glob("*/theme.json")):
        mine, base = read_json(p, {}), found.get(p.parent.name, {})
        found[p.parent.name] = {**base, **mine, "lines": {**base.get("lines", {}), **mine.get("lines", {})}}
    order = {"day": 0, "festival": 1, "season": 2, "sport": 3, "pack": 4}
    names = sorted(found, key=lambda n: (order.get(found[n].get("group"), 5), found[n].get("order", 99), n))
    return {n: {"title": n.capitalize(), "group": "mine", "scene": n, **found[n]} for n in names if adult or not found[n].get("adult")}


def plain(text, longest=200):
    return isinstance(text, str) and len(text) <= longest and not CONTROL.search(text)


THEME_FIELDS = {"title": plain, "group": plain, "scene": plain, "accent": plain, "lines": lambda v: isinstance(v, dict),
                "order": lambda v: type(v) is int, "silent": lambda v: type(v) is bool, "adult": lambda v: type(v) is bool,
                "sky": lambda v: isinstance(v, list) and len(v) == 2 and all(plain(c) and COLOR.fullmatch(c) for c in v)}  # fmt: skip


def check_theme(theme, scenes):
    """The problems of a theme file, as text for its author."""
    bad = [f"{k!r} is not a field, or its value is wrong" for k, v in theme.items() if k not in THEME_FIELDS or not THEME_FIELDS[k](v)] if isinstance(theme, dict) else []
    if not isinstance(theme, dict) or not isinstance(theme.get("lines", {}), dict):
        return ["the file must be an object with 'lines': {tag: [line, ...]}"]
    if "scene" in theme and theme["scene"] not in scenes:
        bad.append(f"no scene {theme['scene']!r}. Scenes: {', '.join(sorted(scenes))}")
    if "accent" in theme and not COLOR.fullmatch(str(theme["accent"])):
        bad.append("'accent' must look like #ff8800")
    for tag, lines in theme.get("lines", {}).items():
        if not NAME.fullmatch(tag):
            bad.append(f"{tag!r} cannot be the name of a tag")
        for line in lines if isinstance(lines, list) else [None]:
            if not isinstance(line, dict) or not (line.get("say") or line.get("sound")):
                bad.append(f"{tag}: a line needs 'say', 'sound' or both")
            elif not plain(line.get("say", "")):
                bad.append(f"{tag}: 'say' must be one line of text, not longer than 200 characters")
            elif "sound" in line and not SOUND.fullmatch(str(line["sound"])):
                bad.append(f"{tag}: the sound {line['sound']!r} must be a plain name")
            elif "voice" in line and not re.fullmatch(r"[a-z][\w-]*(\+[a-z]+)?", str(line["voice"])):
                bad.append(f"{tag}: the voice {line['voice']!r} must be a name")
    return bad


def lines(tag, theme):
    """The lines that can play for the tag, each as {say, voice, sound}."""
    all_themes, row = themes(), tags()[tag]
    own = [{"sound": s} for s in row["sounds"]]
    for name in (theme, FALLBACK):
        if found := all_themes.get(name, {}).get("lines", {}).get(tag):
            return found + own
    return own or [{"say": row["word"].capitalize(), "sound": MOOD_SOUND.get(row["mood"], "chime")}]


# the calendar


def calendar():
    return read_json(config.HOME / "calendar.json", []) + read_json(DATA / "calendar.json", [])


def festival(day):
    """The row of the calendar for the day; the first match wins. A date without a year is the same each year."""
    for row in calendar():
        text = f"{day:%Y-%m-%d}"[-len(row["from"]) :]
        if row["from"] <= text <= row.get("to", row["from"]):
            return row


def theme_now(c, day=None):
    """The name of the theme that plays with these settings."""
    known = themes(adult=bool(c["adult"]))
    if c["theme"] in known:
        return c["theme"]
    row = festival(day or date.today()) if c["theme"] == "auto" else None
    return row["theme"] if row and row["theme"] in known else FALLBACK


# voices and sounds


def voices():
    """nickname -> 'speaker' or 'speaker+effect'"""
    return {**read_json(DATA / "voices.json", {}), **read_json(config.HOME / "voices.json", {})}


def sound_file(name, theme=""):
    """The file of a sound. The theme's own folder wins, then the user's sounds, then the built-in ones."""
    for folder in (config.HOME / "themes" / theme / "sounds", config.HOME / "sounds", DATA / "sounds"):
        for p in sorted(folder.glob(f"{name}.*")) if SOUND.fullmatch(name) else ():
            if p.suffix.lower() in AUDIO:
                return p
