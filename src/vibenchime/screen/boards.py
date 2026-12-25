"""All text of the screen. Each function returns lines of (text, style, key); a click on a part sends its key."""
import time
from datetime import date, datetime, timedelta

from rich.cells import cell_len

from .. import library, player
from .dots import BACK

INK, DIM, LINE, OFF = "#d7dce5", "#8790a0", "#2b3240", "#4a5364"
ROWS = 12  # tags that the cockpit shows at once
HELP = [
    ("d b t p ...", "play a tag"), ("D B T P ...", "switch a tag on or off"), ("\u2190 \u2192", "theme"), ("/", "find a theme"),
    ("v V", "voice"), ("+ -", "volume"), ("a", "all sound on or off"), ("z", "mute for a time"), ("h", "quiet hours"),
    ("g", "who speaks in themes for adults"), ("space", "stop the sound"), ("tab", "deck or cockpit"), ("w", "only the scene"),
    ("j k", "select in the cockpit"), ("enter", "play the selected tag"), ("q", "close"),
]  # fmt: skip


def ago(then, short=False):
    m = int((time.time() - then) / 60)
    if m < 1:
        return "now" if short else "just now"
    text = f"{m}m" if m < 60 else f"{m // 60}h" if m < 1440 else f"{m // 1440}d"
    return text if short else f"{text} ago"


def minutes_muted(c):
    return max(0, round((c["muted_until"] - time.time()) / 60))


def short_date(day):
    return f"{day.day} {day:%b}"


def coming(day):
    """The festivals of the next year: [(name, date)], each one once."""
    out, now = {}, library.festival(day)
    for n in range(1, 366):
        row = library.festival(day + timedelta(n))
        if row and row != now:
            out.setdefault(row["name"].split(" and ")[0], short_date(day + timedelta(n)))
    return list(out.items())


def hot(accent, *pairs):
    """The keys at the bottom: ('/', 'theme'), ..."""
    return [part for key, text in pairs for part in ((key, accent, key.split()[0]), (f" {text}  ", DIM, key.split()[0]))]


def play_key(name, tag):
    return tag["key"] or f"play {name}"


def head(c, theme, row, preview, width):
    """The name of the day at the left, the state of the sound at the right."""
    a, left = theme["accent"], minutes_muted(c)
    state = "sound is OFF" if not c["on"] else f"muted for {left} min" if left else "\u25cf listening"
    until = ""
    if row and "to" in row:
        until = " until " + short_date(date.fromisoformat(row["to"] if len(row["to"]) > 5 else f"{date.today().year}-{row['to']}"))
    name, script = (row["name"], row.get("script", "")) if row else (theme["title"], "")
    title = [(name, f"bold {a}", "/"), (f" {script}" if script else "", a, "/"), (" preview" if preview else until, DIM, "/")]
    gap = max(1, width - sum(cell_len(t) for t, _, _ in title) - cell_len(state))
    return [[*title, (" " * gap, "", None), (state, DIM if c["on"] and not left else f"bold {a}", "z" if left else "a")]]


def volume(c, accent):
    full = round(c["volume"] / 10)
    return [("\u2501" * full, accent, "+"), ("\u2500" * (10 - full), OFF, "-"), (f" {c['volume']}", INK, "+")]


def voice(c, theme):
    if theme.get("silent"):
        return "off"
    return f"flirt: {c['flirt']}" if theme.get("adult") and c["voice"] == "mix" else c["voice"]


def quiet(c):
    return "{} to {}".format(*c["quiet"]) if c["quiet"] else "off"


def theme_name(c, theme):
    return "auto" if c["theme"] == "auto" else theme["name"]


def say(last, playing, accent):
    if not last:
        return [[], [("Press a key to play its tag", DIM, None)], [("", INK, None)]]
    style = f"bold {accent}" if playing else INK
    return [[], [(f"{last['tag']}, {ago(last['at'])}", DIM, None)], [(last["text"], style, None)]]


def keys(tags, playing, c, accent, width):
    """The deck: all tags with their keys."""
    across = 6 if width >= 78 else 4 if width >= 50 else 3
    wide, cells = width // across, []
    for name, tag in tags.items():
        off, base = name in c["skip"], f"bold {BACK} on {accent}" if name == playing else ""
        text = f"{(name + (' off' if off else ''))[: wide - 4]:{wide - 3}}"
        key = play_key(name, tag)
        cells.append([(f" {tag['key'] or '.'} ", base or f"bold {accent}", key), (text, base or (f"strike {DIM}" if off else INK), key)])
    return [sum(cells[i : i + across], []) for i in range(0, len(cells), across)]


def state(c, theme, days):
    a = theme["accent"]
    return [[
        ("theme ", DIM, "/"), (theme_name(c, theme) + "   ", INK, "/"), ("voice ", DIM, "v"), (voice(c, theme) + "   ", INK, "v"),
        ("volume ", DIM, "+"), *volume(c, a), ("   quiet ", DIM, "h"), (quiet(c) + "   ", INK, "h"),
        ("next ", DIM, None), (", ".join(f"{n} {d}" for n, d in days[:2]), DIM, None),
    ]]  # fmt: skip


def tag_list(tags, playing, c, accent, at, recent):
    """The cockpit: the tags as a list, with the time of the last use."""
    when, names = {r["tag"]: r["at"] for r in recent}, list(tags)
    first = min(max(0, at - ROWS + 1), max(0, len(names) - ROWS))
    rows = []
    for i, name in list(enumerate(names))[first : first + ROWS]:
        tag, off = tags[name], name in c["skip"]
        key = play_key(name, tag)
        lit = f"bold {BACK} on {accent}" if name == playing else ""
        back = f"on {LINE}" if i == at else ""
        used = ago(when[name], True) if name in when else ""
        rows.append([
            (f" {tag['key'] or '.'} ", lit or f"bold {accent} {back}", key),
            (f"{name[:11]:11}", lit or f"{f'strike {DIM}' if off else INK} {back}", key),
            (f"{used:>7} ", lit or f"{DIM} {back}", key),
        ])  # fmt: skip
    return rows


def log(recent, tags):
    rows = []
    for r in recent[::-1][:ROWS]:
        key = play_key(r["tag"], tags[r["tag"]])
        color = library.MOODS.get(tags[r["tag"]]["mood"], INK)
        rows.append([(f"{datetime.fromtimestamp(r['at']):%H:%M}  ", DIM, key), (f"{r['tag'][:10]:11}", color, key), (r["text"], INK, key)])
    return rows or [[("No tags yet. Press a key.", DIM, None)]]


def sound(c, theme):
    left, name = minutes_muted(c), theme["name"]
    return [
        [("theme   ", DIM, "/"), (f"auto, {name}" if c["theme"] == "auto" else name, INK, "/")],
        [("voice   ", DIM, "v"), (voice(c, theme), INK, "v")],
        [("volume  ", DIM, "+"), *volume(c, theme["accent"])],
        [("mute    ", DIM, "z"), (f"{left} min left" if left else "off", INK, "z")],
        [("quiet   ", DIM, "h"), (quiet(c), INK, "h")],
        [("sound   ", DIM, "a"), ("on" if c["on"] else "OFF", INK, "a")],
    ]


def next_days(days):
    return [[(f"{n[:22]:23}", INK, None), (f"{d:>7}", DIM, None)] for n, d in days[:3]]


def columns(width):
    return max(1, min(3, width // 34))


def picker(themes, found, typed, pick, accent, width, rows=9):
    """The list of themes, with the date or the group of each."""
    hints = {n: t["group"] for n, t in themes.items()} | {"auto": "the festival of today"}
    for row in reversed(library.calendar()):
        hints[row["theme"]] = short_date(datetime.strptime(f"2028-{row['from'][-5:]}", "%Y-%m-%d"))
    across = columns(width)
    one, lines = width // across, [found[i : i + across] for i in range(0, len(found), across)]
    at = next((i for i, line in enumerate(lines) if pick in line), 0)
    first = min(max(0, at - rows + 1), max(0, len(lines) - rows))
    cell = lambda n: (f" {n[:13]:14}{hints.get(n, '')[: one - 17]:<{one - 16}} ", f"bold {BACK} on {accent}" if n == pick else INK, f"pick {n}")
    hint = "" if typed else "  type to find, or festival, season, sport, pack, mine"
    return [[("theme ", accent, None), (typed + "\u2588", INK, None), (hint, DIM, None)], *[[cell(n) for n in line] for line in lines[first : first + rows]]]


def help_lines(accent):
    return [[(f"{k:14}", f"bold {accent}", None), (t, INK, None)] for k, t in HELP]


def ask_age(typed, accent):
    return [
        [("Welcome to chime.", f"bold {accent}", None)],
        [("How old are you? ", INK, None), (typed + "\u2588", f"bold {accent}", None)],
        [],
        [("It decides if you get the theme for adults. You can answer only once.", DIM, None)],
        [("Only yes or no (18 or older) stays, on this computer.", DIM, None)],
    ]


def ask_flirt(accent):
    rows = [[(f" {i} ", f"bold {accent}", str(i)), (who, INK, str(i))] for i, who in enumerate(player.FLIRT, 1)]
    return [
        [("Who speaks to you in the theme for adults?", f"bold {accent}", None)],
        *rows,
        [("You can change this at any time with the key g.", DIM, None)],
    ]
