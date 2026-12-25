# Help with chime

```sh
git clone https://github.com/dk-a-dev/chime && cd chime
uv venv && uv pip install -e . pytest ruff
.venv/bin/pytest && .venv/bin/ruff check .
CHIME_HOME=/tmp/chime .venv/bin/chime       # try it without your own settings
```

## Where things are

```
src/vibenchime/
  cli.py          all commands
  config.py       folders and settings
  library.py      tags, themes, voices, sounds, calendar: the built-in ones and those of the user
  player.py       when a tag plays, and which sound
  packs.py        installs a pack
  voice.py        makes the voices
  art/            engine.py paints, props.py and tools.py draw things, scenes/ has one function for each scene
  screen/         app.py has the keys, boards.py the text, stage.py the scene, show.py the big words, dots.py the terminal
  data/           tags.json, voices.json, calendar.json, themes/, sounds/
tools/            make_sounds.py makes all sounds, make_demo.py makes the picture of the README
```

`chime TAG` must stay fast, so `cli.py`, `config.py`, `library.py` and `player.py` use only the standard library.

## Add a joke or a theme

Change or add a file in `data/themes`. The tests check it.

## Add a sound

Write a function with `@sound` in `tools/make_sounds.py`, then run `python tools/make_sounds.py NAME`.
We take only sounds from code, so that everybody can use them.

## Add a scene

Write a function in `art/scenes`. It paints one frame, and `art.t` is the time in seconds:

```python
@scene(sky=((10, 20, 60), (90, 60, 120)), accent="#ffc145")
def desert(art):
    art.night()
    art.moon(art.w * 0.8, art.h * 0.2, 5 * art.k, (255, 240, 210), (255, 200, 120))
    art.land(0, 0.8, 0.1, (200, 150, 90))
```

Multiply each size with `art.k`, so that the scene looks the same in each terminal.

## What we do not take

Clips from films, songs, TV or memes; the voice, name or picture of a real person; jokes that make a group of people small;
a god or a holy person in a festival scene. Show the lamps, the colours, the food and the places.
