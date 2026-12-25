"""Where chime keeps its files, and the settings of the user."""
import json
import os
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"  # what comes with chime
HOME = Path(os.environ.get("CHIME_HOME", Path.home() / ".config/chime")).absolute()  # what belongs to the user
CONFIG, LOG, LOCK, LAST = (HOME / name for name in ("config.json", "log.txt", "lock", "last.json"))

DEFAULTS = {
    "on": True,
    "muted_until": 0,
    "quiet": None,  # [from hour, to hour]
    "volume": 70,
    "theme": "auto",
    "voice": "mix",
    "skip": [],  # tags that never play
    "layout": "deck",
    "adult": None,  # None = not asked yet
    "flirt": "both",  # who speaks in themes for adults
}


def read_json(path, default):
    try:
        return json.loads(Path(path).read_text())
    except FileNotFoundError:
        return default
    except ValueError as error:
        raise SystemExit(f"chime: {path} is not correct JSON: {error}") from None


def write_json(path, value):
    """Write to a second file first, so that a reader never sees half a file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_name(f"{path.name}.{os.getpid()}")
    part.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n")
    part.replace(path)


def settings(**change):
    """All settings. With arguments: save these changes first."""
    now = {**DEFAULTS, **read_json(CONFIG, {})}
    if change:
        now.update(change)
        write_json(CONFIG, now)
    return now
