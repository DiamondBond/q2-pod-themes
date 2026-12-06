# Q2 Pod Themes

Themes for [Q2 Pod](https://github.com/DiamondBond/q2-pod), the firmware for the Shanling Q2. A theme is data on the card: a text file, and a font and pictures where it needs them. It is never a program. [FORMAT.md](FORMAT.md) says what a theme is.

## Putting a theme on a Q2

1. **Library → App Store → Themes**: install the theme.
2. **Settings → Display → Appearance → Theme**: pick it by its name. The Q2 restarts in it.

The Themes tab needs Q2 Pod 2.0 or later. A theme's folder copied by hand to `Q2Pod/themes/<id>/` on the card is installed too.

## Themes

| Theme | Level | From |
|---|---|---|
| Paper | 1 | Y2 Reborn's Paper |

## Credit

The first themes are rebuilt from the skins of [Y2 Reborn](https://github.com/SchulzCode/Y2Reborn), the music player for the Innioasis Y2, and keep their names. Their colours come from each skin's `skin.json`, and Y2 Reborn's files are copied where that helps. Y2 Reborn is under the MIT licence: [LICENSES/Y2Reborn-MIT.txt](LICENSES/Y2Reborn-MIT.txt).

## Licences

[LICENSES/](LICENSES) holds Y2 Reborn's MIT notice, which covers the themes rebuilt from its skins, and each font's licence, added with the theme that brings the font. Any other theme's licence file is in its folder.

## Sending a theme

Send a pull request to this repo with:

- the theme's folder, `themes/<id>/`, as [FORMAT.md](FORMAT.md) says;
- its line in `themes.list`;
- its licence file, in its folder, if it copies files from another project (Y2 Reborn's files, a font);
- a screenshot, `themes/<id>/screenshot.png`, which the review looks at and `tools/check.py` does not.

`python3 tools/check.py` must pass. Themes in other people's own repositories are not listed: a theme here is reviewed, and it can't change after the review.

## Tools

- `python3 tools/check.py [--firmware PATH]` checks every theme and `themes.list`, and runs the firmware's own reader on each `theme.txt`. PATH is a Q2 Pod checkout, by default `../q2-pod`. The reader is built for this machine as the firmware's host tests build it, so it needs a C compiler, binutils and fontTools. `--selftest` checks the checker.
- `python3 tools/pack.py [ID ...]` writes `dist/<id>.zip` for each theme named, or for every theme.
