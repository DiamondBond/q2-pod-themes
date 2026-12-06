# Q2 Pod Themes

Themes for [Q2 Pod](https://github.com/DiamondBond/q2-pod), the firmware for the Shanling Q2. A theme is data on the card: a text file, and a font and pictures where it needs them. It is never a program. [FORMAT.md](FORMAT.md) says what a theme is.

## Putting a theme on a Q2

1. **Library → App Store → Themes**: install the theme.
2. **System settings → Display → Appearance → Theme**: pick it by its name. The Q2 restarts in it.

The Themes tab needs Q2 Pod 2.0 or later. A theme's folder copied by hand to `Q2Pod/themes/<id>/` on the card is installed too.

## Themes

| Theme | Level | From |
|---|---|---|
| Paper | 4 | Y2 Reborn's Paper |
| Neon Night | 4 | Y2 Reborn's Neon |
| Walkman | 4 | Y2 Reborn's Walkman |
| Zune | 3 | Y2 Reborn's Zune |
| Big Type | 4 | Y2 Reborn's Big Type |
| Terminal | 4 | Y2 Reborn's Terminal |
| Cassette | 4 | Y2 Reborn's Cassette |
| Bunny Bow | 4 | Y2 Reborn's Bunny Bow |
| Winamp | 4 | Y2 Reborn's Winamp |
| Pixel Quest | 4 | Y2 Reborn's Pixel Quest |
| Gilded Grove | 4 | Y2 Reborn's Gilded Grove |
| Luna XP | 3 | Y2 Reborn's Luna XP, by eNKay |

## Credit

The first themes are rebuilt from the skins of [Y2 Reborn](https://github.com/SchulzCode/Y2Reborn), the music player for the Innioasis Y2, and keep their names. Their colours come from each skin's `skin.json`, and Y2 Reborn's files are copied where that helps. Y2 Reborn is under the MIT licence: [LICENSES/Y2Reborn-MIT.txt](LICENSES/Y2Reborn-MIT.txt).

## Licences

[LICENSES/](LICENSES) holds Y2 Reborn's MIT notice, which covers the themes rebuilt from its skins, and the licences of the fonts they use: Noto and Pixelify Sans under the SIL Open Font License, DejaVu under its own. A theme's folder carries the licences of what it copies, as its `LICENSE.txt`.

Walkman, Zune, Winamp and Windows XP are trademarks of their owners. These themes are not made or endorsed by them.

## Sending a theme

Send a pull request to this repo with:

- the theme's folder, `themes/<id>/`, as [FORMAT.md](FORMAT.md) says;
- its line in `themes.list`;
- its `LICENSE.txt`, in its folder, if it copies files from another project (Y2 Reborn's files, a font);
- a screenshot, `screenshots/<id>.png`, which the review looks at and `tools/check.py` does not.

`python3 tools/check.py` must pass. Themes in other people's own repositories are not listed: a theme here is reviewed, and it can't change after the review.

## Tools

- `python3 tools/check.py [--firmware PATH]` checks every theme and `themes.list`: it runs the firmware's own reader on each `theme.txt`, draws every glyph of each font with stb_truetype and decodes each picture with stb_image. PATH is a Q2 Pod checkout, by default `../q2-pod`. The reader is built for this machine as the firmware's host tests build it, and `tools/stbcheck.c` with the headers in `tools/stb`, so it needs a C compiler, binutils and fontTools. `--selftest` checks the checker.
- `python3 tools/pack.py [ID ...]` writes `dist/<id>.zip` for each theme named, or for every theme.
