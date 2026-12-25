"""chime: vibe n chime. Funny sounds and live scenes for your coding agents and long commands.

  chime                       open the screen
  chime TAG [note]            play a tag, for example: chime deployed   (the note goes only to the log)
  chime run COMMAND           run a command, then play done or failed:  chime run npm test
  chime 0 | chime 1           by exit code:  npm test; chime $?
  chime test [TAG] [--theme NAME]   play now, also when muted
  chime list                  all tags and themes
  chime agent                 how your coding agent can use chime (hooks and rules to copy)

make it yours
  chime tag add NAME [--say TEXT] [--word TEXT] [--mood good|bad|ask|info] [--key K] [--urgent]
  chime tag hide NAME         remove a tag that you do not need; chime tag show NAME brings it back
  chime tag remove NAME       delete your tag, or undo your changes of a built-in tag
  chime sound TAG FILE ...    add your own sounds to a tag
  chime theme new NAME [SCENE]    make your own theme file and show where it is
  chime pack add SOURCE       install themes, tags and sounds of someone else: a folder, a zip or a git address
  chime scenes                the live scenes that a theme can use

settings
  chime theme NAME            auto (the calendar), or one theme
  chime voice NAME            mix, off, or one voice for all; chime voice install gets the voices (190 MB)
  chime flirt WHO             women, men, both, robot: who speaks in themes for adults
  chime on | off | mute 30m | unmute | stop
  chime quiet 1-8 | quiet off     only urgent tags between these hours
  chime volume 0-100
  chime skip TAG | unskip TAG
  chime status | log [n]
"""
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import config, library, player

AGENT = """1. A sound when a Claude Code session waits for you. Add this to ~/.claude/settings.json:

  "hooks": {"Notification": [{"matcher": "permission_prompt|elicitation_dialog|agent_needs_input",
    "hooks": [{"type": "command", "command": "chime needs", "async": true}]}]}

2. Sounds for real results. Add this to ~/.claude/CLAUDE.md, AGENTS.md, or the rules file of your agent:

  When one of these things happens in your work, run the command once. It returns at once.
"""


def die(text):
    sys.exit(f"chime: {library.CONTROL.sub('?', text)}")  # the text can have names from a pack


def option(args, name, default=None):
    """Take '--name value' out of the arguments."""
    if name not in args:
        return default
    i = args.index(name)
    if i + 1 >= len(args):
        die(f"{name} needs a value")
    value = args[i + 1]
    del args[i : i + 2]
    return value


def known_tag(name):
    if name not in library.tags():
        die(f"no tag {name!r}. Tags: {', '.join(library.tags())}. Make it: chime tag add NAME")
    return name


def allowed(name):
    return bool(library.NAME.fullmatch(name)) and name not in COMMANDS and name not in ("auto", "new", "add")


def known_name(name):
    if not allowed(name):
        die(f"{name!r} cannot be a name. Use small letters, digits, - and _, and not a word that chime uses")
    return name


# play


def run(args):
    if not args:
        die("use for example: chime run npm test")
    start = time.time()
    try:
        code = subprocess.run(args).returncode
    except KeyboardInterrupt:
        sys.exit(130)  # you stopped it, so no sound
    except (FileNotFoundError, PermissionError) as error:
        die(f"{args[0]}: {error.strerror}")
    name = "failed" if code else "done"
    if name in library.tags():
        player.play(name, f"{Path(args[0]).name} {time.time() - start:.0f}s")
    sys.exit(code if code >= 0 else 128 - code)


def test(args):
    theme = option(args, "--theme") or library.theme_now(config.settings())
    name = known_tag(args[0]) if args else random.choice(list(library.tags()))
    print(f"{name} ({theme})", flush=True)
    player.play(name, "test", force=True, theme=theme)


def show_list(args):
    print("tags")
    for name, t in library.tags().items():
        print(f"  {t['key'] or ' '}  {name:14} {t['say']}{'  (urgent)' if t['urgent'] else ''}")
    print("\nthemes")
    groups = {}
    for name, t in library.themes(adult=bool(config.settings()["adult"])).items():
        groups.setdefault(t["group"], []).append(name)
    for group, names in groups.items():
        print(f"  {group:9} {', '.join(names)}")


def agent(args):
    print(AGENT)
    for name, t in library.tags().items():
        # an agent follows this text, so the words of a stranger do not go into it
        print(f"  - `chime {name}`: {'(from a pack: write here when to use it)' if t.get('pack') else t['say']}")
    print("\n  Only on a real change, not for each answer, and never two times for the same thing.")


# make it yours


def tag(args):
    action, name = (args + ["", ""])[:2]
    rest = args[2:]
    if action == "add":
        known_name(name)
        change = {k: v for k in ("say", "word", "mood", "key") if (v := option(rest, f"--{k}")) is not None}
        if "--urgent" in rest:
            rest.remove("--urgent")
            change["urgent"] = True
        if rest:
            die(f"I do not know {rest[0]!r}. See: chime help")
        if change.get("mood", "good") not in library.MOODS:
            die(f"moods: {', '.join(library.MOODS)}")
        now = library.tags().get(name, {}).get("key", "")
        if "key" in change:
            if len(change["key"]) != 1 or (change["key"] != now and library.free_key(change["key"]) != change["key"]):
                die(f"the key {change['key']!r} is not free. Free: {free_keys()}")
        elif not now:
            change["key"] = library.free_key(name)
        library.change_tag(name, hidden=False, **change, **({"pack": False} if "say" in change else {}))
        player.render_later()
        print(f"tag {name} is ready. Play it: chime {name}")
    elif action in ("hide", "show"):
        if action == "hide":
            known_tag(name)
        library.change_tag(name, hidden=action == "hide")
        print(f"{name}: {'hidden' if action == 'hide' else 'back'}")
    elif action == "remove":
        library.remove_tag(name)
        print(f"{name}: your changes are gone")
    else:
        die("use: chime tag add|hide|show|remove NAME")


def free_keys():
    used = {t["key"] for t in library.tags().values()} | set(library.SCREEN_KEYS)
    return " ".join(k for k in "abcdefghijklmnopqrstuvwxyz0123456789" if k not in used)


def sound(args):
    """Copy the files to the user's sounds. With ffmpeg they become short wav files, which every player knows."""
    if len(args) < 2:
        die("use: chime sound TAG FILE ...")
    name, stems = known_tag(args[0]), []
    folder = config.HOME / "sounds"
    folder.mkdir(parents=True, exist_ok=True)
    for source in (Path(a).expanduser() for a in args[1:]):
        if not source.is_file() or source.suffix.lower() not in library.AUDIO:
            die(f"{source}: use a file of the kind {', '.join(library.AUDIO)}")
        stem = re.sub(r"[^A-Za-z0-9_-]", "_", source.stem)
        convert = ["ffmpeg", "-v", "error", "-y", "-i", str(source), "-t", str(player.LONGEST), str(folder / f"{stem}.wav")]
        if not shutil.which("ffmpeg"):
            shutil.copy(source, folder / (stem + source.suffix.lower()))
        elif subprocess.run(convert).returncode:
            die(f"ffmpeg cannot read {source}")
        stems.append(stem)
    library.change_tag(name, sounds=sorted({*library.tags()[name]["sounds"], *stems}))
    print(f"{name} can now also play {', '.join(stems)}")


def theme(args):
    c = config.settings()
    if args[:1] == ["new"] and len(args) in (2, 3):
        return new_theme(known_name(args[1]), args[2] if len(args) == 3 else "lofi")
    names = ["auto", *library.themes(adult=bool(c["adult"]))]
    if len(args) != 1 or args[0] not in names:
        die(f"themes: {', '.join(names)}")
    config.settings(theme=args[0])
    status([])


def new_theme(name, scene):
    from .art import SCENES

    if scene not in SCENES:
        die(f"scenes: {', '.join(sorted(SCENES))}")
    path = config.HOME / "themes" / name / "theme.json"
    if path.exists():
        die(f"it exists: {path}")
    (path.parent / "sounds").mkdir(parents=True, exist_ok=True)
    line = lambda say, voice, sound: [{"say": say, "voice": voice, "sound": sound}]
    config.write_json(path, {
        "title": name.capitalize(),
        "group": "mine",
        "scene": scene,
        "accent": SCENES[scene][2],
        "lines": {
            "deployed": line("It is live. Change this line.", "hype", "fanfare"),
            "failed": line("It failed. Change this line too.", "deep", "womp"),
            "needs": line("Hello? I need you.", "robot", "bell"),
            "done": line("Done. Your theme works.", "butler", "chime"),
        },
    })
    print(f"edit {path}\nput your sounds in {path.parent / 'sounds'}\nuse it: chime theme {name}")


def pack(args):
    from .art import SCENES
    from .packs import PackError, install

    if args[:1] != ["add"] or len(args) != 2:
        die("use: chime pack add FOLDER, FILE.zip or GIT-ADDRESS")
    try:
        new = install(args[1], SCENES, allowed)
    except PackError as error:
        die(str(error))
    player.render_later()
    print(f"added: {', '.join(new)}. See: chime list")


def scenes(args):
    from .art import SCENES

    print(", ".join(sorted(SCENES)))


# settings


def switch(on):
    def change(args):
        config.settings(on=on)
        status([])

    return change


def mute(args):
    m = re.fullmatch(r"(\d+)([mh])", args[0] if args else "") or die("use for example: chime mute 30m")
    config.settings(muted_until=time.time() + int(m[1]) * (60 if m[2] == "m" else 3600))
    status([])


def unmute(args):
    config.settings(muted_until=0)
    status([])


def quiet(args):
    m = re.fullmatch(r"(\d{1,2})-(\d{1,2})", args[0] if args else "")
    if args != ["off"] and not (m and int(m[1]) < 24 and int(m[2]) < 24 and int(m[1]) != int(m[2])):
        die("use for example: chime quiet 1-8, or chime quiet off")
    config.settings(quiet=[int(m[1]), int(m[2])] if m else None)
    status([])


def volume(args):
    if not (args and args[0].isdigit() and int(args[0]) <= 100):
        die("use a number from 0 to 100")
    config.settings(volume=int(args[0]))
    status([])


def voice(args):
    if args == ["install"]:
        from . import voice as speech

        if text := speech.problem():
            die(text)
        speech.download()
        return speech.main()
    names = ["mix", "off", *library.voices()]
    if len(args) != 1 or args[0] not in names:
        die(f"voices: {', '.join(names)}")
    config.settings(voice=args[0])
    player.render_later()
    status([])


def flirt(args):
    if not config.settings()["adult"]:
        die("this is for adults. Run chime and answer the question first")
    if len(args) != 1 or args[0] not in player.FLIRT:
        die(f"use: chime flirt {'|'.join(player.FLIRT)}")
    config.settings(flirt=args[0])
    player.render_later()
    status([])


def skip(add):
    def change(args):
        name = known_tag(args[0] if args else "")
        now = set(config.settings()["skip"]) - {name}
        config.settings(skip=sorted(now | {name} if add else now))
        status([])

    return change


def status(args):
    c = config.settings()
    left = max(0, round((c["muted_until"] - time.time()) / 60))
    parts = [
        "on" if c["on"] else "OFF",
        f"theme {library.theme_now(c)}{' (auto)' if c['theme'] == 'auto' else ''}",
        f"voice {c['voice']}{'' if (config.HOME / 'models').exists() else ' (not installed: only sounds)'}",
        f"volume {c['volume']}",
        "quiet {}-{}".format(*c["quiet"]) if c["quiet"] else "quiet off",
        *([f"muted for {left} min"] if left else []),
        *([f"skips {', '.join(c['skip'])}"] if c["skip"] else []),
    ]
    print(" | ".join(parts))


def show_log(args):
    count = int(args[0]) if args and args[0].isdigit() else 10
    print("\n".join(config.LOG.read_text().splitlines()[-count:]) if config.LOG.exists() else "nothing yet")


COMMANDS = {
    "run": run, "test": test, "list": show_list, "agent": agent, "tag": tag, "sound": sound, "theme": theme, "pack": pack, "scenes": scenes,
    "on": switch(True), "off": switch(False), "mute": mute, "unmute": unmute, "quiet": quiet, "volume": volume, "voice": voice,
    "flirt": flirt, "skip": skip(True), "unskip": skip(False), "status": status, "log": show_log, "stop": lambda args: player.stop(),
    "help": lambda args: print(__doc__),
}  # fmt: skip


def main():
    args = sys.argv[1:]
    if not args and sys.stdin.isatty() and sys.stdout.isatty():
        from .screen import app

        return app.main()
    if not args or args[0] in ("-h", "--help"):
        return print(__doc__)
    name, rest = args[0], args[1:]
    if name in COMMANDS:
        return COMMANDS[name](rest)
    if name.isdigit():
        name = "done" if name == "0" else "failed"
    player.play(known_tag(name), " ".join(rest))


if __name__ == "__main__":
    main()
