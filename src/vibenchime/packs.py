"""Install a pack: a folder, a zip file or a git repository with themes, tags and sounds.

    my-pack/
      tags.json                 (optional) more tags
      sounds/                   (optional) sounds for these tags
      space-cats/theme.json     one folder for each theme
      space-cats/sounds/        its sounds

A folder that has theme.json itself is a pack with one theme. A pack is only data: nothing of it is executed."""
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

from . import config, library

BIGGEST = 10_000_000  # bytes of one sound
BIGGEST_TEXT = 1_000_000  # bytes of one JSON file
BIGGEST_PACK, MOST_FILES = 200_000_000, 1000  # of a zip file, when it is open


class PackError(Exception):
    pass


def install(source, scenes, allowed):
    """Check the whole pack first, then copy it. Returns the names of what is new. allowed(name) says if a name is possible."""
    with tempfile.TemporaryDirectory() as folder:
        root = fetch(source, Path(folder) / "pack")
        plan, label = [], re.sub(r"\.(git|zip)$", "", Path(source.rstrip("/")).name).lower()
        for p in root.rglob("*"):
            if p.is_symlink():
                raise PackError(f"{p.name} is a link. A pack must have only real files")
        files = [root / "theme.json"] if (root / "theme.json").is_file() else sorted(root.glob("*/theme.json"))
        for file in files:
            name, theme = label if file.parent == root else file.parent.name, read(file)
            target = config.HOME / "themes" / name
            if not allowed(name):
                raise PackError(f"{name!r} cannot be the name of a theme")
            if target.exists():
                raise PackError(f"you have a theme {name}. Delete {target} first")
            if bad := library.check_theme(theme, scenes):
                raise PackError(f"{name}: " + "; ".join(bad))
            plan.append((name, theme, file.parent / "sounds", target))
        tags = check_tags(read(root / "tags.json"), allowed) if (root / "tags.json").is_file() else []
        if not plan and not tags:
            raise PackError(f"there is no theme.json and no tags.json in {source}")
        for _, theme, sounds, target in plan:
            config.write_json(target / "theme.json", theme)
            copy_sounds(sounds, target / "sounds")
        if tags:
            if files != [root / "theme.json"]:
                copy_sounds(root / "sounds", config.HOME / "sounds")
            for row in tags:
                key = row.pop("key", "")
                library.change_tag(row.pop("name"), key=library.free_key(key), **row)
        return [f"theme {name}" for name, *_ in plan] + [f"{len(tags)} tags"] * bool(tags)


def fetch(source, target):
    if re.match(r"(https://|git@|ssh://)", source):
        if subprocess.run(["git", "clone", "-q", "--depth", "1", "--", source, str(target)]).returncode:
            raise PackError("git could not get it")
        return target
    path = Path(source).expanduser()
    if path.is_dir():
        return path
    if not zipfile.is_zipfile(path):
        raise PackError(f"{source} is not a folder, a zip file or a git address")
    with zipfile.ZipFile(path) as z:
        if len(z.infolist()) > MOST_FILES or sum(i.file_size for i in z.infolist()) > BIGGEST_PACK:
            raise PackError("the zip file is too large")
        useful = [i for i in z.infolist() if i.filename.lower().endswith((".json", *library.AUDIO))]
        z.extractall(target, useful)  # Python keeps all files inside the target folder
    # a zip of a folder has only that folder inside
    inside = [p for p in target.iterdir() if p.name != "__MACOSX"]
    if len(inside) == 1 and inside[0].is_dir() and not (inside[0] / "theme.json").exists():
        return inside[0]
    return target


def read(path):
    if path.stat().st_size > BIGGEST_TEXT:
        raise PackError(f"{path.name} is too large")
    try:
        return config.read_json(path, None)
    except SystemExit as error:
        raise PackError(str(error)) from None


def check_tags(rows, allowed):
    """Only new tags, and only fields that chime knows."""
    known, out = library.tags(), []
    for row in rows if isinstance(rows, list) else [None]:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str) or not allowed(row["name"]):
            raise PackError("tags.json must be a list of {name, word, say, mood, urgent, sounds}, with possible names")
        if row.get("mood", "good") not in library.MOODS:
            raise PackError(f"{row['name']}: moods are {', '.join(library.MOODS)}")
        texts, sounds = [row.get(k, "") for k in ("key", "word", "say")], row.get("sounds", [])
        if not all(map(library.plain, texts)) or not isinstance(sounds, list) or not all(isinstance(s, str) and library.SOUND.fullmatch(s) for s in sounds):
            raise PackError(f"{row['name']}: use one line of text for each field, and plain names for the sounds")
        if row["name"] not in known:
            kinds = {"name": str, "key": str, "word": str, "say": str, "mood": str, "urgent": bool, "sounds": list}
            out.append({k: row[k] for k, kind in kinds.items() if isinstance(row.get(k), kind)} | {"pack": True})
    return out


def copy_sounds(source, target):
    target.mkdir(parents=True, exist_ok=True)
    for p in sorted(source.glob("*")):
        good = p.is_file() and not p.is_symlink() and p.suffix.lower() in library.AUDIO and p.stat().st_size < BIGGEST
        if good and not (target / p.name).exists():
            shutil.copy(p, target / p.name)
