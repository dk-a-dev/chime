"""Drives the screen with keys and clicks."""
import asyncio
import time

import pytest

from vibenchime import config, library, player
from vibenchime.screen import app as screen

c = config.settings


@pytest.fixture
def asked(monkeypatch):
    out = []
    monkeypatch.setattr(player, "render_later", lambda: None)
    monkeypatch.setattr(screen.Screen, "play", lambda self, name, theme=None: out.append(theme or name))
    return out


def drive(steps, size=(120, 40)):
    async def go():
        async with screen.Screen().run_test(size=size) as pilot:
            await steps(pilot, pilot.app, lambda name: pilot.app.query_one(name).display)

    asyncio.run(go())


def test_the_question_about_the_age(asked):
    async def child(p, app, shown):
        await p.press("9", "enter")
        assert c()["adult"] is False and app.ask is None and "freaky" not in app.themes

    async def adult(p, app, shown):
        await p.press("d", "3", "0", "enter")
        assert c()["adult"] is True and app.ask == "flirt" and not asked
        await p.press("1")
        assert c()["flirt"] == "women" and app.ask is None and "freaky" in app.themes
        await p.press("g")
        assert c()["flirt"] == "men"

    drive(child)
    c(adult=None)
    drive(adult)


def test_keys(asked):
    c(adult=False)

    async def steps(p, app, shown):
        await p.press("d", "x")
        assert asked == ["deployed", "broken"]
        await p.press("D")
        assert c()["skip"] == ["deployed"]
        await p.press("D", "right")
        assert c()["skip"] == [] and c()["theme"] == list(library.themes())[0]
        await p.press("left", "v", "v")
        assert c()["theme"] == "auto" and c()["voice"] == "santa"
        await p.press("minus")
        assert c()["volume"] == 60
        await p.press("z")
        assert player.silent_reason(c(), "needs", True) == "muted"
        await p.press("z", "z", "z", "z", "h", "a")
        assert c()["muted_until"] == 0 and c()["quiet"] == [0, 8] and c()["on"] is False
        assert shown("#deck") and not shown("#panels")
        await p.press("tab")
        assert c()["layout"] == "cockpit" and shown("#panels") and not shown("#deck")
        await p.press("j", "j", "k", "enter")
        assert asked[-1] == "built"
        await p.pause(0.2)
        await p.click("#tags", offset=(5, 4))
        assert asked[-1] == "pr"
        await p.press("w")
        assert not shown("#panels") and not shown("#foot")
        await p.press("w", "?")
        assert shown("#picker")
        await p.press("?")
        assert not shown("#picker") and shown("#panels")

    drive(steps)


def test_find_a_theme(asked):
    c(adult=False)

    async def steps(p, app, shown):
        await p.press("/", "d", "i", "w")
        assert app.look["name"] == "diwali" and c()["theme"] == "auto" and shown("#picker")
        await p.press("space")
        assert asked[-1] == "diwali"
        await p.press("escape")
        assert app.look["name"] == library.theme_now(c())
        await p.press("/", "h", "o", "l", "enter")
        assert c()["theme"] == "holi"

    drive(steps)


def test_a_tag_from_another_program_and_own_tags(asked, home):
    c(adult=False, layout="cockpit")
    for i in range(9):  # more tags than keys and more than the panel shows
        library.change_tag(f"mine{i}", key=library.free_key())

    async def steps(p, app, shown):
        config.write_json(config.LAST, {"recent": [{"tag": "failed", "file": str(library.sound_file("womp")), "text": "Bruh.", "at": time.time()}]})
        await p.pause(0.6)
        assert app.hit()["tag"] == "failed" and "Bruh." in str(app.query_one("#log").render())
        await p.press("k", "enter")
        assert asked == ["mine8"]
        app.do("play mine7")
        assert asked[-1] == "mine7"

    drive(steps)


@pytest.mark.parametrize("size", [(40, 14), (80, 24), (230, 65)])
def test_sizes(asked, size):
    c(adult=True)

    async def steps(p, app, shown):
        await p.pause(0.4)
        await p.press("tab", "/")
        await p.pause(0.3)
        await p.press("escape")
        assert app.stage.scene or size[1] < 20

    drive(steps, size)
