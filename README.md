# Q2 Pod Themes

Themes for [Q2 Pod](https://github.com/DiamondBond/q2-pod), the firmware for the Shanling Q2. A theme is data on the card: a text file, and a font and pictures where it needs them. It is never a program. [FORMAT.md](FORMAT.md) says what a theme is.

## Putting a theme on a Q2

1. **Library → App Store → Themes**: install the theme.
2. **System settings → Display → Appearance → Theme**: pick it by its name. The Q2 restarts in it.

The Themes tab needs Q2 Pod 2.0 or later. A theme's folder copied by hand to `Q2Pod/themes/<id>/` on the card is installed too.

## Themes

| Screenshot | Theme | Level | From |
|---|---|---|---|
| <img src="screenshots/paper.png" width="380" alt="Paper: Home and Now Playing"> | Paper | 4 | Y2 Reborn's Paper |
| <img src="screenshots/walkman.png" width="380" alt="Walkman: Home and Now Playing"> | Walkman | 4 | Y2 Reborn's Walkman |
| <img src="screenshots/zune.png" width="380" alt="Zune: Home and Now Playing"> | Zune | 3 | Y2 Reborn's Zune |
| <img src="screenshots/terminal.png" width="380" alt="Terminal: Home and Now Playing"> | Terminal | 4 | Y2 Reborn's Terminal |
| <img src="screenshots/cassette.png" width="380" alt="Cassette: Home and Now Playing"> | Cassette | 4 | Y2 Reborn's Cassette |
| <img src="screenshots/bunny-bow.png" width="380" alt="Bunny Bow: Home and Now Playing"> | Bunny Bow | 4 | Y2 Reborn's Bunny Bow |
| <img src="screenshots/winamp.png" width="380" alt="Winamp: Home and Now Playing"> | Winamp | 4 | Y2 Reborn's Winamp |
| <img src="screenshots/luna-xp.png" width="380" alt="Luna XP: Home and Now Playing"> | Luna XP | 3 | Y2 Reborn's Luna XP, by eNKay |
| <img src="screenshots/rose-noir.png" width="380" alt="Rose Noir: Home and Now Playing"> | Rose Noir | 4 | Original, by wansimon91-eng |
| <img src="screenshots/pitch-black.png" width="380" alt="Pitch Black: Home and Now Playing"> | Pitch Black | 4 | Original, by wansimon91-eng |
| <img src="screenshots/noir-mono.png" width="380" alt="Noir Mono: Home and Now Playing"> | Noir Mono | 4 | Original, by wansimon91-eng |
| <img src="screenshots/porcelain-white.png" width="380" alt="Porcelain White: Home and Now Playing"> | Porcelain White | 4 | Original, by wansimon91-eng |
| <img src="screenshots/sunlit-gold.png" width="380" alt="Sunlit Gold: Home and Now Playing"> | Sunlit Gold | 4 | Original, by wansimon91-eng |
| <img src="screenshots/molten-orange.png" width="380" alt="Molten Orange: Home and Now Playing"> | Molten Orange | 4 | Original, by wansimon91-eng |
| <img src="screenshots/solar-tangerine.png" width="380" alt="Solar Tangerine: Home and Now Playing"> | Solar Tangerine | 4 | Original, by wansimon91-eng |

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
