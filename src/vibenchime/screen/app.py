"""The screen of chime: a live scene, one key for one action, and the tags that any program plays. Tab changes the layout."""
import subprocess
import sys
import time
from datetime import date

from textual.app import App
from textual.binding import Binding
from textual.containers import Horizontal, Vertical

from .. import config, library, player
from ..art import knit
from . import boards
from .boards import DIM, INK, LINE, hot
from .dots import BACK, Board, Dots, loudness
from .stage import Stage, sound_wave

QUIET = [None, [0, 8], [1, 8], [22, 8], [23, 7]]
MUTE = [0, 15, 30, 60, 120]
PICTURES = 14  # pictures in a second, on a computer with time


def step(values, now, by=1):
    return values[((values.index(now) if now in values else 0) + by) % len(values)]


class Screen(App):
    TITLE = "chime"
    ENABLE_COMMAND_PALETTE = False
    CSS = f"""
    Screen {{background: {BACK}; color: {INK}; overflow: hidden; padding: 0 1;}}
    Board {{background: {BACK}; height: auto;}}
    #art {{height: 1fr; min-height: 3;}} #wave {{height: 3;}} #deck {{height: auto;}}
    #now {{height: 3;}} #say {{width: 1fr; height: 3;}} #deck #wave {{width: 50%;}}
    #keys {{border-top: solid {LINE}; border-bottom: solid {LINE};}}
    #panels {{height: {boards.ROWS + 2};}} .panel {{border: round {LINE}; border-title-color: {DIM}; padding: 0 1; height: 100%;}}
    #tags {{width: 26;}} #log {{width: 1fr; margin: 0 1;}} #side {{width: 34;}} #sound {{height: 9;}} #next {{height: 5;}}
    #picker {{display: none; border-top: solid {LINE};}}
    """
    BINDINGS = [Binding("tab", "do('tab')", priority=True)]

    def compose(self):
        yield Board(id="head")
        yield Dots(id="art")
        with Vertical(id="deck"):
            with Horizontal(id="now"):
                yield Board(id="say")
                yield Dots(id="wave")
            yield Board(id="keys")
            yield Board(id="state")
        with Horizontal(id="panels"):
            yield Board(id="tags", classes="panel")
            yield Board(id="log", classes="panel")
            with Vertical(id="side"):
                yield Board(id="sound", classes="panel")
                yield Board(id="next", classes="panel")
        yield Board(id="picker")
        yield Board(id="foot")

    def on_mount(self):
        for name in ("tags", "log", "sound", "next"):
            self.query_one(f"#{name}").border_title = name
        self.stage, self.recent, self.read = Stage(), [], 0
        self.ask = "age" if config.settings()["adult"] is None else None  # once, at the first start
        self.typed = self.preview = self.pick = self.painted = self.days = None  # typed: the search for a theme is open
        self.age, self.at, self.only_scene, self.help = "", 0, False, False
        self.started = self.clock = time.time()
        self.cost = 0.02
        self.paint()
        self.draw()

    # what plays now

    def hit(self):
        """The tag that plays now, or None."""
        if self.recent and self.recent[-1]["at"] > self.started - 1:
            last = self.recent[-1]
            if time.time() - last["at"] < min(player.LONGEST, loudness(last["file"], 60)[1]) + 0.5:
                return last

    def listen(self):
        """Read the tags that this screen or any other program played."""
        try:
            changed = config.LAST.stat().st_mtime_ns
        except OSError:
            return
        if changed != self.read:
            self.read = changed
            self.recent = [r for r in player.last().get("recent", []) if r["tag"] in library.tags()]
            self.paint()

    # text

    def paint(self):
        """All text, from the settings. Cheap: a board that did not change sends nothing."""
        c, today = config.settings(), date.today()
        self.c, self.tags, self.themes = c, library.tags(), library.themes(adult=bool(c["adult"]))
        name = self.preview or library.theme_now(c)
        self.look = theme = {**self.themes[name], "name": name, "accent": self.themes[name].get("accent", "#8fb0ff")}
        if not self.days or self.days[0] != today:
            self.days = today, boards.coming(today)
        row = library.festival(today)
        self.festival = row if row and row["theme"] == name else None
        hit, accent, width, days = self.hit(), theme["accent"], self.size.width - 2, self.days[1]
        last, playing = (self.recent[-1] if self.recent else None), hit and hit["tag"]
        self.at = min(self.at, len(self.tags) - 1)

        put = lambda board, lines: self.query_one(f"#{board}", Board).put(lines)
        put("head", boards.head(c, theme, self.festival, self.preview, width))
        put("say", boards.say(last, bool(hit), accent))
        put("keys", boards.keys(self.tags, playing, c, accent, width))
        put("state", boards.state(c, theme, days))
        put("tags", boards.tag_list(self.tags, playing, c, accent, self.at, self.recent))
        put("log", boards.log(self.recent, self.tags))
        put("sound", boards.sound(c, theme))
        put("next", boards.next_days(days))
        over, foot = self.overlay(accent, width)
        if over:
            put("picker", over)
        put("foot", [hot(accent, *foot)])
        shown = {"head": True, "deck": not over and c["layout"] == "deck", "panels": not over and c["layout"] != "deck", "picker": bool(over), "foot": True}
        for board, yes in shown.items():
            self.query_one(f"#{board}").display = yes and not self.only_scene
        self.query_one("#tags").styles.border = ("round", accent)

    def overlay(self, accent, width):
        """(the lines that cover the panels or None, the keys at the bottom)"""
        if self.ask == "age":
            return boards.ask_age(self.age, accent), [("enter", "answer"), ("esc", "ask me the next time")]
        if self.ask == "flirt":
            return boards.ask_flirt(accent), [("1 2 3 4", "choose")]
        if self.typed is not None:
            lines = boards.picker(self.themes, self.found(), self.typed, self.pick, accent, width)
            return lines, [("arrows", "see it live"), ("enter", "keep it"), ("space", "hear it"), ("esc", "back")]
        if self.help:
            return boards.help_lines(accent), [("?", "back")]
        other = "cockpit" if self.c["layout"] == "deck" else "deck"
        return None, [("/", "theme"), ("v", "voice"), ("+", "louder"), ("-", "softer"), ("z", "mute"), ("space", "stop"), ("tab", other), ("w", "only scene"), ("?", "all keys"), ("q", "close")]

    def found(self):
        """The themes for the typed text. The name of a group gives the whole group."""
        text = self.typed
        group = [n for n, t in self.themes.items() if len(text) > 2 and t["group"].startswith(text.rstrip("s"))]
        return group or [n for n in ["auto", *self.themes] if text in n] or ["auto"]

    # pictures

    def draw(self):
        if not self.query("#art"):  # the screen closes
            return
        now = time.time()
        gap, self.clock = min(0.25, now - self.clock), now
        self.listen()
        hit = self.hit()
        state = bool(hit), int(now / 20), self.size
        if state != self.painted:
            self.painted = state
            self.paint()
        box = self.query_one("#art", Dots)
        size = box.size.width * 2, box.size.height * 4
        if size[0] > 20 and size[1] >= 8:
            tag = hit and self.tags[hit["tag"]]
            shout = hit and (tag["word"], hit["at"], tag["mood"] == "bad")
            title = None if self.preview else self.festival["name"] if self.festival else self.look["title"]
            picture = self.stage.picture(self.look, size, now, gap, shout, title)
            box.show(*knit(*picture, None if box.codes is None else (box.codes, box.colors)))
        wave = self.query_one("#wave", Dots)
        if self.recent and wave.size.width and wave.size.height:
            last = self.recent[-1]
            loud, seconds = loudness(last["file"], wave.size.width)
            wave.show(*sound_wave(loud, (now - last["at"]) / seconds if hit else None, now, wave.size, self.look["accent"]))
        self.cost = self.cost * 0.8 + (time.time() - now) * 0.2
        self.set_timer(max(1 / PICTURES - self.cost, self.cost, 0.02), self.draw)  # a busy computer gets fewer pictures

    # keys

    def on_key(self, event):
        event.stop()
        printable = event.character and event.character.isprintable() and event.character != " "
        self.do(event.character if printable else event.key)

    def action_do(self, key):
        self.do(key)

    def do(self, key):
        """One key, one action. A click on the screen sends the same keys."""
        if self.ask:
            self.answer(key)
        elif self.typed is not None:
            self.choose(key)
        elif self.help or (self.only_scene and key != "q"):
            self.help = self.only_scene = False
        elif key in ("q", "escape"):
            return self.exit()
        else:
            self.act(key)
        self.paint()

    def act(self, key):
        c, keys = self.c, {t["key"]: name for name, t in self.tags.items() if t["key"]}
        change = {}
        if key in keys:
            self.play(keys[key])
        elif key.startswith("play "):
            self.play(key[5:])
        elif len(key) == 1 and key.lower() in keys:
            change = {"skip": sorted(set(c["skip"]) ^ {keys[key.lower()]})}
        elif key in ("left", "right"):
            change = {"theme": step(["auto", *self.themes], c["theme"], 1 if key == "right" else -1)}
        elif key == "/":
            self.typed, self.pick = "", c["theme"]
        elif key in ("v", "V"):
            change = {"voice": step(["mix", "off", *library.voices()], c["voice"], 1 if key == "v" else -1)}
        elif key in ("+", "=", "-"):
            change = {"volume": min(100, max(0, c["volume"] // 10 * 10 + (-10 if key == "-" else 10)))}
        elif key == "a":
            change = {"on": not c["on"]}
        elif key == "z":
            left = boards.minutes_muted(c)
            minutes = step(MUTE, min(MUTE, key=lambda m: abs(m - left)))
            change = {"muted_until": time.time() + minutes * 60 if minutes else 0}
        elif key == "h":
            change = {"quiet": step(QUIET, c["quiet"])}
        elif key == "g" and c["adult"]:
            change = {"flirt": step(list(player.FLIRT), c["flirt"])}
        elif key == "space":
            player.stop()
        elif key == "tab":
            change = {"layout": "cockpit" if c["layout"] == "deck" else "deck"}
        elif key == "w":
            self.only_scene = True
        elif key == "?":
            self.help = True
        elif key in ("j", "k", "up", "down"):
            self.at = (self.at + (1 if key in ("j", "down") else -1)) % len(self.tags)
        elif key == "enter":
            self.play(list(self.tags)[self.at])
        if change:
            config.settings(**change)

    def answer(self, key):
        """The questions of the first start. The answer about the age is final; who speaks can change later."""
        if self.ask == "flirt":
            if key in ("1", "2", "3", "4"):
                config.settings(flirt=list(player.FLIRT)[int(key) - 1])
                self.ask = None
        elif key in ("escape", "esc"):
            self.ask = None
        elif key == "backspace":
            self.age = self.age[:-1]
        elif key.isdecimal() and len(self.age) < 3:
            self.age += key
        elif key == "enter" and self.age and 1 <= int(self.age) <= 120:
            adult = int(self.age) >= 18
            config.settings(adult=adult)
            self.ask = "flirt" if adult else None

    def choose(self, key):
        """The theme list: the scene above follows the selection at once; only Enter saves it."""
        found = self.found()
        if key.startswith("pick "):
            name = key[5:]
            key, self.pick = ("enter" if name == self.pick else ""), name
        elif key in ("left", "right", "up", "down", "tab"):
            across = boards.columns(self.size.width - 2)
            by = {"left": -1, "right": 1, "tab": 1, "up": -across, "down": across}[key]
            at = found.index(self.pick) if self.pick in found else 0
            self.pick = found[min(len(found) - 1, max(0, at + by))]
        elif key == "backspace":
            self.typed = self.typed[:-1]
        elif len(key) == 1 and (key.isalnum() or key in "-_"):
            self.typed += key.lower()
            self.pick = self.found()[0]
        if key == "enter":
            config.settings(theme=self.pick)
        if key in ("enter", "escape", "esc"):
            self.typed = self.preview = None
            return
        self.preview = library.theme_now({**self.c, "theme": self.pick})
        if key == "space":
            player.stop()
            self.play(next(iter(self.tags)), self.preview)

    def play(self, name, theme=None):
        more = ["--theme", theme] if theme else []
        command = [sys.executable, "-m", "vibenchime", "test", name, *more]
        subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def on_unmount(self):
        player.render_later()  # once, for the voice that the user kept


def main():
    config.HOME.mkdir(parents=True, exist_ok=True)
    Screen().run()
