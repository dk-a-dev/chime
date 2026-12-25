# Make chime yours

All your files are in `~/.config/chime` (or in the folder of the variable `CHIME_HOME`). None of them must exist.
A file of yours adds to the built-in data, or changes it. Delete the file, and the built-in form is back.

| File | What it changes |
|---|---|
| `tags.json` | the tags |
| `themes/NAME/theme.json` | the lines, the scene and the colours of a theme |
| `themes/NAME/sounds/` | sounds only for this theme |
| `sounds/` | sounds for all themes; a file with a built-in name replaces that sound |
| `voices.json` | more voices |
| `calendar.json` | which theme starts on which day |
| `scenes/*.py` | scenes that you draw yourself |

## Tags

`chime tag add` writes this file for you.

```json
[
 {"name": "coffee", "key": "e", "word": "COFFEE!", "say": "The coffee is ready.", "mood": "info", "urgent": false, "sounds": ["cup"]},
 {"name": "built", "say": "Cooked."},
 {"name": "money", "hidden": true}
]
```

- `word` is the big word on the screen. `say` is the plain fact after the joke.
- `mood` is `good`, `bad`, `ask` or `info`. It gives the colour, and the sound of a tag that has no line. A `bad` tag shakes the screen.
- An `urgent` tag plays also in quiet hours.
- `sounds` are names of files in `sounds/`, without the ending.
- `key` is one character. The screen itself uses `a z h g v w j k q`.

A tag needs no line in a theme. chime looks in the theme, then in the theme `funny`, and then it plays the sound of the tag.

## Themes

`chime theme new office lofi` makes `themes/office/theme.json`:

```json
{
 "title": "Office",
 "group": "mine",
 "scene": "lofi",
 "accent": "#e8b27d",
 "sky": ["#1c1020", "#6b3a2e"],
 "lines": {
  "deployed": [
   {"say": "It is live. Tell nobody.", "voice": "butler", "sound": "fanfare"},
   {"say": "Shipped before lunch!", "voice": "hype", "sound": "tada"}
  ]
 }
}
```

- `scene` is one of `chime scenes`. `sky` (top and bottom) and `accent` are optional and change its colours.
- For each tag, chime chooses one of the lines by chance. A line needs `say`, `sound` or both.
- To change a built-in theme, make a folder with its name and write only what is different.

After a change, `chime voice mix` makes the missing voices in the background. Until they are ready, you hear the plain sound.

## Voices

`voices.json` gives a name to a Kokoro voice, with or without an effect. The effects are `chipmunk`, `demon`, `radio` and `robot`.

```json
{"grandma": "bf_emma", "dragon": "am_fenrir+demon"}
```

Use the name in a line, or for all lines: `chime voice grandma`. The [list of Kokoro voices](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md) has 54 of them.

## Calendar

```json
[
 {"from": "03-14", "name": "Pi day", "theme": "arcade"},
 {"from": "2027-06-01", "to": "2027-06-14", "name": "Holiday", "theme": "summer"}
]
```

A date without a year is the same each year. Your rows win over the built-in calendar. The built-in dates of festivals that
follow the moon can be one day different where you live.

## Scenes

A Python file in `scenes/` adds a scene. Then write its name in the field `scene` of a theme. chime runs this file, so use only
files that you trust. A pack can never bring one.

```python
from vibenchime.art import scene


@scene(sky=((10, 20, 60), (90, 60, 120)), accent="#ffc145")
def desert(art):
    art.night()
    art.land(0, 0.8, 0.1, (200, 150, 90))
```

[CONTRIBUTING.md](../CONTRIBUTING.md) shows how a scene works.
