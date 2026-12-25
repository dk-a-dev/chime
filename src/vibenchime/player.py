"""Decide if a tag plays, choose its sound and play it. Only the standard library, so that `chime TAG` starts fast."""
import fcntl
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import time
from datetime import datetime

from . import config, library

REPEAT_SECONDS = 60  # the same tag again within this time plays once
STALE_SECONDS = 45  # a tag that waited longer than this behind others is dropped, unless it is urgent
LONGEST = 9  # seconds of one sound
KEEP = 30  # tags that the screen can show
FLIRT = {"women": ["babe"], "men": ["hunk"], "both": ["babe", "hunk"], "robot": ["robot"]}


def in_quiet(quiet, hour):
    if not quiet:
        return False
    a, b = quiet
    return a <= hour < b if a < b else hour >= a or hour < b


def silent_reason(c, name, urgent, now=None):
    """Why the tag makes no sound now, or None."""
    now = now or time.time()
    if not c["on"]:
        return "off"
    if now < c["muted_until"]:
        return "muted"
    if name in c["skip"]:
        return "skipped"
    if not urgent and in_quiet(c["quiet"], datetime.fromtimestamp(now).hour):
        return "quiet hours"
    return None


def speakers(line, theme, c):
    """The voices that can say the line: 'speaker+effect'. Empty = only the sound."""
    if not line.get("say") or c["voice"] == "off" or theme.get("silent"):
        return []
    if c["voice"] != "mix":
        names = [c["voice"]]
    else:
        names = FLIRT[c["flirt"]] if theme.get("adult") else [line.get("voice", "hype")]
    known = library.voices()
    return [known.get(n, n) for n in names]


def spoken_file(line, speaker, fact, sound):
    """Where the rendered voice of a line is. Another text, voice or sound gives another name."""
    stamp = [sound.name, sound.stat().st_size] if sound else None
    key = json.dumps([line["say"], speaker, fact, stamp], ensure_ascii=False)
    return config.HOME / "spoken" / f"{hashlib.sha1(key.encode()).hexdigest()[:16]}.wav"


def choices(name, theme_name, c):
    """All (file, text) that can play now: the spoken line, or its plain sound while no voice is rendered."""
    theme, fact, out = library.themes().get(theme_name, {}), library.tags()[name]["say"], []
    for line in library.lines(name, theme_name):
        sound = library.sound_file(line.get("sound", ""), theme_name)
        spoken = [p for s in speakers(line, theme, c) if (p := spoken_file(line, s, fact, sound)).exists()]
        out += [(p, line["say"]) for p in spoken] or ([(sound, line.get("say") or line["sound"])] if sound else [])
    return out


def play_command(path, volume):
    """The first program of this computer that can play the file."""
    if shutil.which("afplay"):
        return ["afplay", "-v", str(volume / 100), "-t", str(LONGEST), str(path)]
    if shutil.which("ffplay"):
        return ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", "-volume", str(volume), "-t", str(LONGEST), str(path)]
    if shutil.which("paplay"):
        return ["paplay", f"--volume={int(volume / 100 * 65536)}", str(path)]
    if shutil.which("aplay"):
        return ["aplay", "-q", str(path)]
    return None


def log(name, note, result):
    with config.LOG.open("a") as f:
        f.write(f"{datetime.now():%d %b %H:%M:%S}  {name:12} {result:12} {note}\n")


def last():
    return config.read_json(config.LAST, {})


def detach():
    """Go on in the background, so that the caller never waits for a sound. False in the caller."""
    if os.fork():
        return False
    os.setsid()
    null = os.open(os.devnull, os.O_RDWR)
    for stream in (0, 1, 2):
        os.dup2(null, stream)
    return True


def play(name, note="", force=False, theme=None):
    """Play a tag. force: also when muted, and more than once. theme: only for this time."""
    c, urgent = config.settings(), library.tags()[name]["urgent"]
    config.HOME.mkdir(parents=True, exist_ok=True)
    if reason := None if force else silent_reason(c, name, urgent):
        return log(name, note, reason)
    if not detach():
        return
    asked = time.time()
    with config.LOCK.open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)  # one tag at a time, for all programs
        before = last()
        if not force and asked - before.get("played", {}).get(name, 0) < REPEAT_SECONDS:
            return log(name, note, "repeat")
        if not force and not urgent and time.time() - asked > STALE_SECONDS:
            return log(name, note, "too late")
        found = choices(name, theme or library.theme_now(c), c)
        if not found:
            return log(name, note, "no sound")
        path, text = random.choice(found)
        command = play_command(path, c["volume"])
        now = time.time()
        recent = [*before.get("recent", []), {"tag": name, "file": str(path), "text": text, "at": now}][-KEEP:]
        config.write_json(config.LAST, {"played": {**before.get("played", {}), name: now}, "recent": recent})
        log(name, note, "played" if command else "no player")
        if command:
            process = subprocess.Popen(command)
            (config.HOME / "playing").write_text(str(process.pid))
            process.wait()
            (config.HOME / "playing").unlink(missing_ok=True)


def stop():
    """Stop the tag that plays now."""
    try:
        os.kill(int((config.HOME / "playing").read_text()), 15)
    except (OSError, ValueError):
        pass


def start(module, *args, out=subprocess.DEVNULL, before=()):
    """Start a module of chime in the background. Python loads modules from the current folder first, and that can be
    the project of a stranger. So the process starts in the user's chime folder, which has no Python files."""
    config.HOME.mkdir(parents=True, exist_ok=True)
    subprocess.Popen([*before, sys.executable, "-m", module, *args], stdout=out, stderr=out, cwd=config.HOME, start_new_session=True)


def render_later():
    """Render missing voices in the background. Until then the plain sounds play."""
    if (config.HOME / "models/kokoro.onnx").exists():
        with (config.HOME / "voices.log").open("w") as out:
            start("vibenchime.voice", out=out, before=("nice", "-n", "10"))
