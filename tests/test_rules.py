"""The rules: when a tag plays, which theme is on, and which voice speaks."""
import subprocess
import sys
import time
from datetime import date

import pytest

from vibenchime import config, library, player

C = config.DEFAULTS


def run(*args):
    return subprocess.run([sys.executable, "-m", "vibenchime", *args], capture_output=True, text=True)


def test_when_a_tag_is_silent():
    now, night = time.time(), time.mktime((2026, 1, 5, 3, 0, 0, 0, 0, -1))
    assert player.silent_reason(C, "built", False) is None
    assert player.silent_reason({**C, "on": False}, "failed", True) == "off"
    assert player.silent_reason({**C, "muted_until": now + 60}, "needs", True) == "muted"
    assert player.silent_reason({**C, "skip": ["pr"]}, "pr", False) == "skipped"
    assert player.silent_reason({**C, "quiet": [1, 8]}, "built", False, night) == "quiet hours"
    assert player.silent_reason({**C, "quiet": [1, 8]}, "needs", True, night) is None
    assert [player.in_quiet([22, 7], h) for h in (21, 22, 3, 7)] == [False, True, True, False]


@pytest.mark.parametrize("day, theme", [
    ((2026, 12, 19), "funny"), ((2026, 12, 20), "christmas"), ((2026, 12, 26), "christmas"), ((2026, 12, 27), "newyear"),
    ((2027, 1, 2), "newyear"), ((2027, 1, 3), "funny"), ((2028, 1, 26), "tricolour"), ((2027, 3, 23), "holi"),
    ((2028, 3, 22), "funny"), ((2027, 9, 12), "onam"), ((2027, 9, 13), "ganesh"), ((2027, 10, 26), "halloween"), ((2027, 10, 29), "diwali"),
])  # fmt: skip
def test_the_calendar_chooses_the_theme(day, theme):
    assert library.theme_now(C, date(*day)) == theme


def test_the_calendar_of_the_user_wins(home):
    config.write_json(home / "calendar.json", [{"from": "12-25", "name": "My birthday", "theme": "cricket"}])
    assert library.theme_now(C, date(2030, 12, 25)) == "cricket"


def test_themes_for_adults_need_the_answer():
    c = {**C, "theme": "freaky"}
    assert "freaky" not in library.themes(adult=False)
    assert library.theme_now(c) != "freaky" and library.theme_now({**c, "adult": True}) == "freaky"
    theme, line = library.themes()["freaky"], {"say": "x", "voice": "hype"}
    assert player.speakers(line, theme, {**C, "flirt": "men"}) == ["am_michael"]
    assert player.speakers(line, {}, {**C, "flirt": "men"}) == ["am_puck"]


def test_a_run_command_keeps_its_exit_code():
    run("off")
    ok, bad = run("run", "echo", "hello world"), run("run", "sh", "-c", "exit 3")
    assert (ok.returncode, ok.stdout, bad.returncode) == (0, "hello world\n", 3)
    run("0"), run("7")
    assert [line.split()[3] for line in run("log").stdout.splitlines()] == ["done", "failed", "done", "failed"]


def test_a_repeated_tag_plays_once(monkeypatch):
    played = []
    monkeypatch.setattr(player, "detach", lambda: True)
    monkeypatch.setattr(player, "play_command", lambda path, volume: played.append(path) or ["true"])
    player.play("built")
    player.play("built")
    player.play("built", force=True)
    assert len(played) == 2 and "repeat" in config.LOG.read_text()
    assert [r["tag"] for r in player.last()["recent"]] == ["built", "built"]
