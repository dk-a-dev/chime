# Make a pack

A pack is a folder. Everything in it is optional, but it needs `tags.json` or at least one theme.

```
my-pack/
  tags.json                 more tags
  sounds/                   the sounds of these tags
  space-cats/theme.json     one folder for each theme
  space-cats/sounds/        its sounds
  LICENSE                   what others can do with it
```

The fields are the same as in [customise.md](customise.md). Copy [examples/coffee-shop](../examples/coffee-shop) to start.

```sh
chime pack add ./my-pack                             # test the folder
chime pack add my-pack.zip                           # a zip file of it
chime pack add https://github.com/you/my-pack        # a public git repository
```

## What chime does with a pack

- It checks all files first. If one is wrong, nothing is installed, and you see the reason.
- It never replaces a theme or a tag that is there. Delete `~/.config/chime/themes/NAME` to install a theme again.
- If the key of a tag is not free, the tag gets another key.
- It refuses links, control characters, folders in sound names, and packs that are too large.
- It copies only theme files, tags and sound files (less than 10 MB each). It never runs anything from a pack.
- `chime agent` does not repeat the text of a pack, because an agent could follow it as an instruction.
- A pack can use a scene, but it cannot bring a new one, because a scene is code. Send new scenes as a pull request.

## Share it or sell it

Put the folder in a public git repository, or sell the zip file where you like. You need the rights to each sound:
make it yourself, or take a CC0 sound. Clips from films, songs and TV belong to someone else. Leave them out.
