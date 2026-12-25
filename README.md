# chime

**vibe n chime.** Your coding agent finished. Your build broke. Your deployment is live. Hear it, and see it.

![Six live scenes of chime in a terminal](docs/demo.gif)

chime plays a funny sound when something real happens, and it draws a live scene in your terminal. It works with
Claude Code, with any other agent that can run a command, and with your own scripts.

- **32 themes** with a live scene each: 18 festivals that start on their own date, 5 seasons, cricket, football, space, lo-fi and more. One more is for adults, and only after a question.
- **67 sounds**, all made with code, free for everybody.
- **13 voices** that say the jokes, on your computer. No account, no cloud.
- **All of it is yours to change**: tags, sounds, lines, voices, themes and the calendar.

## Install

You need Python 3.10 or newer, and macOS or Linux. With [uv](https://docs.astral.sh/uv/):

```sh
uv tool install git+https://github.com/dk-a-dev/chime
chime test deployed     # hear it
chime                   # open the screen
```

`pipx install git+https://github.com/dk-a-dev/chime` works too. The package `chime` on PyPI is a different project.

**Voices** are optional. Without them you hear only the sounds. They need [ffmpeg](https://ffmpeg.org) and about 190 MB for the model:

```sh
uv tool install --force "vibe-n-chime[voice] @ git+https://github.com/dk-a-dev/chime"
chime voice install     # downloads the model, then makes all lines; you can use chime while it works
```

On Linux, chime plays sounds with `ffplay`, `paplay` or `aplay`, the first one that it finds.

## Use it

```sh
chime run npm test            # runs the command, then plays done or failed
npm test; chime $?            # the same with an exit code
chime deployed "api 1.4"      # plays a tag; the note goes only to the log
```

**With a coding agent:** `chime agent` prints a hook for Claude Code and a rule that you can copy to `CLAUDE.md`, `AGENTS.md`
or the rules file of your agent.

**Not too much noise:** the same tag plays once in a minute, two tags never play at the same time, and `chime mute 30m`,
`chime quiet 1-8` and `chime skip TAG` do what they say. `chime help` shows all commands.

The tags are `deployed` `built` `tests` `pr` `merged` `review` `failed` `broken` `needs` `money` `login` `done`.

## Make it yours

```sh
chime tag add coffee --say "The coffee is ready." --mood info    # a new tag, with its own key on the screen
chime tag hide money                                             # remove a tag that you do not need
chime sound coffee ~/Downloads/espresso.mp3                      # your own sound
chime theme new office lofi                                      # your own theme, on the scene of lofi
```

Your files live in `~/.config/chime`, and they win over the built-in ones. [docs/customise.md](docs/customise.md) shows each file.

## Packs

A pack is a bundle of themes, tags and sounds. These come with chime:

| Pack | Themes | You hear |
|---|---|---|
| **Festivals** | christmas, halloween, newyear, sankranti, lohri, holi, eid, baisakhi, tricolour, rakhi, janmashtami, ganesh, onam, navratri, dussehra, diwali, gurpurab, lamps | dhol, shehnai, fireworks, sleigh bells |
| **Stadium** | cricket, football | bat, stumps, whistle, the crowd |
| **Four seasons and a monsoon** | spring, summer, monsoon, autumn, winter | birds, seagulls, thunder, jazz, snow |
| **Late night** | lofi, space | soft chords, a purring cat, rockets |
| **Main character** | heroes, bollywood, arcade | brass, tabla, lasers, coins |

`chime theme cricket` keeps one. `chime theme auto` follows the calendar.

Get a pack from someone else, as a folder, a zip file or a git address:

```sh
curl -LO https://github.com/dk-a-dev/chime/releases/latest/download/coffee-shop.zip
chime pack add coffee-shop.zip
chime theme cafe
```

A pack is only data, and chime never runs code from it. To make your own, copy [examples/coffee-shop](examples/coffee-shop)
and read [docs/packs.md](docs/packs.md). You can share your pack, or sell it, if you have the rights to its sounds.

## More free sounds

| Where | Good for | Licence |
|---|---|---|
| [Kenney: Music Jingles](https://kenney.nl/assets/music-jingles) | `deployed`, `built`, `done` | CC0 |
| [Kenney: Interface Sounds](https://kenney.nl/assets/interface-sounds) | `pr`, `review`, `needs` | CC0 |
| [Kenney: Impact Sounds](https://kenney.nl/assets/impact-sounds) | `failed`, `broken` | CC0 |
| [Freesound](https://freesound.org) | everything; needs a free account | different for each sound: choose "Creative Commons 0" in the filter |
| [OpenGameArt](https://opengameart.org) | game sounds | different for each file: look for CC0 |
| [Mixkit](https://mixkit.co/free-sound-effects/) | short effects | its own licence: read it first, and do not put these in a pack |

**Download, add, listen**, for example with Music Jingles:

1. Open the page, select **Download**, and open the zip file.
2. Add one sound, or many: `chime sound deployed ~/Downloads/kenney_music-jingles/Audio/*/*01.ogg`
3. Listen: `chime test deployed`. Each time, chime chooses one of the lines and sounds of the tag.

With ffmpeg, chime reads mp3, m4a, ogg, flac, wav and aiff, and keeps the first 9 seconds. Without ffmpeg, the player of your
computer must know the format.

CC0 means that you can use, change, share and sell a sound without a name. For your own ears, use what you like. For a pack
that others get, use only sounds that you made or that are CC0.

## Reuse

The code has the [MIT licence](LICENSE), and our sounds are [CC0](src/vibenchime/data/sounds/LICENSE). Take what you need.
The voices come from [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0); the model is not part of this repository.

New scenes, jokes and sounds are welcome: [CONTRIBUTING.md](CONTRIBUTING.md).
