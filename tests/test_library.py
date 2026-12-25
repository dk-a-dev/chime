"""Tags, themes, sounds and packs that a person adds."""
import os
import shutil
import zipfile
from pathlib import Path

import pytest

from vibenchime import cli, config, library, packs, player
from vibenchime.art import SCENES

EXAMPLE = Path(__file__).parents[1] / "examples/coffee-shop"


def tag(*args):
    cli.tag(list(args))


def test_all_built_in_data_fits_together():
    voices, tags = library.voices(), library.tags()
    keys = [t["key"] for t in tags.values()]
    assert len(set(keys)) == len(keys) and not set(keys) & set(library.SCREEN_KEYS)
    for name, theme in library.themes().items():
        assert library.check_theme(theme, SCENES) == []
        for line in sum(theme["lines"].values(), []):
            assert library.sound_file(line["sound"]) and line["voice"] in voices, (name, line)
        for t in tags:
            assert player.choices(t, name, config.DEFAULTS), (name, t)  # each tag has a sound without any voice
    assert {row["theme"] for row in library.calendar()} <= set(library.themes())


def test_add_change_hide_and_remove_a_tag():
    tag("add", "coffee", "--say", "Coffee is ready.", "--mood", "info", "--key", "e", "--urgent")
    t = library.tags()["coffee"]
    assert (t["say"], t["mood"], t["key"], t["urgent"], t["word"]) == ("Coffee is ready.", "info", "e", True, "COFFEE")
    assert player.choices("coffee", "christmas", config.DEFAULTS)  # a new tag plays at once, in each theme
    tag("add", "built", "--say", "Cooked.")
    assert library.tags()["built"]["say"] == "Cooked." and library.tags()["built"]["key"] == "b"
    tag("hide", "money")
    assert "money" not in library.tags()
    tag("show", "money")
    tag("remove", "built")
    tag("remove", "coffee")
    assert library.tags()["built"]["say"] == "Build passed." and "coffee" not in library.tags() and "money" in library.tags()


@pytest.mark.parametrize("args", [("add", "run"), ("add", "Bad Name"), ("add", "../x"), ("add", "tea", "--key", "d"), ("add", "tea", "--key", "z"), ("add", "tea", "--mood", "sad"), ("add", "tea", "--what"), ("hide", "nothing")])
def test_wrong_tags_are_refused(args):
    with pytest.raises(SystemExit):
        tag(*args)
    assert library.tags().keys() == {t["name"] for t in config.read_json(config.DATA / "tags.json", [])}


def test_a_sound_of_the_user(home):
    cli.sound(["built", str(EXAMPLE / "sounds/cup.wav")])
    assert library.lines("built", "christmas")[-1] == {"sound": "cup"}
    assert library.sound_file("cup").parent == home / "sounds"
    shutil.copy(EXAMPLE / "sounds/cup.wav", home / "sounds/airhorn.wav")  # the same name replaces a built-in sound
    assert library.sound_file("airhorn").parent == home / "sounds"


def test_a_theme_of_the_user(home):
    cli.theme(["new", "office", "summer"])
    assert library.themes()["office"]["scene"] == "summer"
    assert library.lines("done", "office")[0]["say"] == "Done. Your theme works."
    assert library.lines("money", "office") == library.lines("money", "funny")
    config.write_json(home / "themes/diwali/theme.json", {"lines": {"done": [{"say": "Mine."}]}})
    diwali = library.themes()["diwali"]
    assert diwali["scene"] == "diwali" and diwali["lines"]["done"] == [{"say": "Mine."}] and "deployed" in diwali["lines"]


@pytest.mark.parametrize("kind", ["folder", "zip"])
def test_install_a_pack(home, tmp_path_factory, kind):
    source = EXAMPLE
    if kind == "zip":
        source = shutil.make_archive(str(tmp_path_factory.mktemp("zip") / "coffee"), "zip", EXAMPLE.parent, EXAMPLE.name)
    cli.pack(["add", str(source)])
    tags = library.tags()
    assert {"coffee", "standup"} <= tags.keys() and tags["coffee"]["key"] and tags["standup"]["urgent"]
    assert library.themes()["cafe"]["title"] == "Coffee shop" and library.sound_file("cup").parent == home / "sounds"
    with pytest.raises(SystemExit):  # never over a theme that is there
        cli.pack(["add", str(source)])


def bad_pack(folder, theme='{"lines": {}}', name="nice"):
    (folder / name / "sounds").mkdir(parents=True)
    (folder / name / "theme.json").write_text(theme)
    return folder


@pytest.mark.parametrize("theme", ["[]", "{", '{"scene": "os.system"}', '{"lines": {"done": [{"sound": "../../x"}]}}', '{"lines": {"done": ["x"]}}', '{"accent": "red"}'])
def test_a_bad_pack_changes_nothing(home, tmp_path_factory, theme):
    source = bad_pack(tmp_path_factory.mktemp("bad"), theme)
    with pytest.raises(packs.PackError):
        packs.install(str(source), SCENES, cli.allowed)
    assert not (home / "themes").exists()


def test_a_pack_brings_only_sound_files(home, tmp_path_factory):
    source = bad_pack(tmp_path_factory.mktemp("odd"))
    (source / "nice/sounds/run.sh").write_text("echo")
    os.symlink("/etc/hosts", source / "nice/sounds/link.wav")
    (source / "nice/sounds/ok.wav").write_bytes(b"x")
    packs.install(str(source), SCENES, cli.allowed)
    assert [p.name for p in (home / "themes/nice/sounds").iterdir()] == ["ok.wav"]


def test_a_zip_cannot_write_outside(home, tmp_path_factory):
    path = tmp_path_factory.mktemp("zip") / "evil.zip"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("../../escaped.txt", "x")
        z.writestr("nice/theme.json", "{}")
    try:
        packs.install(str(path), SCENES, cli.allowed)
    except packs.PackError:
        pass
    assert not list(path.parents[1].glob("**/escaped.txt")) and not (home.parent / "escaped.txt").exists()
