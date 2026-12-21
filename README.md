# Q2 Pod Themes

Themes for [Q2 Pod](https://github.com/DiamondBond/q2-pod), the firmware for the Shanling Q2. A theme is data on the card: a text file, and a font and pictures where it needs them. It is never a program. [FORMAT.md](FORMAT.md) says what a theme is.

## Putting a theme on a Q2

1. **Library → App Store → Themes**: install the theme.
2. Open **System settings → Appearance → Theme** and choose the theme by name. The Q2 restarts in it.

On Q2 Pod 2.0.6 and earlier, find **Appearance** under **System settings → Display**. Press **Now Playing** to cycle through layouts. **Battery** is on the Appearance page.

The Themes tab needs Q2 Pod 2.0 or later. A theme's folder copied by hand to `Q2Pod/themes/<id>/` on the card is installed too.

## Themes

| Screenshot | Theme | Level | From |
|---|---|---|---|
| <img src="screenshots/paper.png" width="380" alt="Paper: Home and Now Playing"> | Paper | 4 | Y2 Reborn's Paper |
| <img src="screenshots/walkman.png" width="380" alt="Walkman: Home and Now Playing"> | Walkman | 4 | Y2 Reborn's Walkman |
| <img src="screenshots/zune.png" width="380" alt="Zune: Home and Now Playing"> | Zune | 3 | Y2 Reborn's Zune |
| <img src="screenshots/cassette.png" width="380" alt="Cassette: Home and Now Playing"> | Cassette | 4 | Y2 Reborn's Cassette |
| <img src="screenshots/bunny-bow.png" width="380" alt="Bunny Bow: Home and Now Playing"> | Bunny Bow | 4 | Y2 Reborn's Bunny Bow |
| <img src="screenshots/winamp.png" width="380" alt="Winamp: Home and Now Playing"> | Winamp | 4 | Y2 Reborn's Winamp |
| <img src="screenshots/luna-xp.png" width="380" alt="Luna XP: Home and Now Playing"> | Luna XP | 3 | Y2 Reborn's Luna XP, by eNKay |
| <img src="screenshots/dial.png" width="380" alt="Dial: Home and Now Playing"> | Dial | 4 | Inspired by BasilSkyWalk's [NeoDial](https://github.com/BasilSkyWalk/NeoDial) |
| <img src="screenshots/dial-ink.png" width="380" alt="Dial Ink: Home and Now Playing"> | Dial Ink | 4 | Inspired by BasilSkyWalk's [NeoDial](https://github.com/BasilSkyWalk/NeoDial) |
| <img src="screenshots/terminus.png" width="380" alt="Terminus Home and Now Playing"> | Terminus | 4 | Q2 Pod, with pixel lettering based on Terminus Font |
| <img src="screenshots/oled.png" width="380" alt="OLED Home and Now Playing"> | OLED | 3 | Q2 Pod, with typography inspired by [q2-coda](https://github.com/312-dev/q2-coda/blob/main/docs/oled-design.md) |
| <img src="screenshots/neo.png" width="380" alt="Neo: Home and Now Playing"> | Neo | 4 | The look of jackngzx's [Q2 Neo](https://github.com/jackngzx/q2-neo) |
| <img src="screenshots/neo-light.png" width="380" alt="Neo Light: Home and Now Playing"> | Neo Light | 4 | Neo's light half |
| <img src="screenshots/cd-noir.png" width="380" alt="CD Noir: Home and Now Playing"> | CD Noir | 4 | Dark gunmetal CD player, by wansimon91-eng |
| <img src="screenshots/cd-discman.png" width="380" alt="CD Discman: Home and Now Playing"> | CD Discman | 4 | Warm cream Discman light half of CD Noir |
| <img src="screenshots/vinyl-strobe.png" width="380" alt="Vinyl Strobe: Home and Now Playing"> | Vinyl Strobe | 4 | Inspired by FiiO Music App, by wansimon91-eng |
| <img src="screenshots/vinyl-light.png" width="380" alt="Vinyl Light: Home and Now Playing"> | Vinyl Light | 4 | Warm ivory light half of Vinyl Strobe, inspired by FiiO Music App |

On Q2 Pod 2.0.5 and later, **CD Noir** and **CD Discman** spin the album cover like a CD. **Vinyl Strobe** and **Vinyl Light** spin it as the label on a record. Set **Appearance → Now Playing → Layout** to **Left** to see the artwork. Install both halves of a pair and select either one to switch between them with **Appearance → Light Mode**.

Terminus and OLED put the song details on the left and the cover on the right. For this layout, choose **Appearance → Now Playing → Layout → Left**. The quality line shows the audio details the player can read from the track.

OLED 3 and Terminus 3 use the dark startup logo on Q2 Pod 2.0.5 and later, including when Light Mode is on or set to Auto. Your custom boot logo still takes priority.

Install both **Neo** and **Neo Light** to switch between them with **Appearance → Light Mode**. On Q2 Pod 2.0.5 and later, either theme turns on rounded selections and adds thirteen colours to **Accent**. Earlier versions use blue and square corners.

Choose **Appearance → Now Playing → Layout → Left** to see the file format, bit depth and sample rate below the album. For MP3 and AAC, the player shows bitrate in place of bit depth. It skips details it can't read. Version 2 gives this line more room in both themes.

The Neo previews use QEMU with the sample FLAC's audio details supplied to the player because the emulator can't play the file.

OLED has a plain black status bar. Terminus keeps the thin line beneath it. Both follow your choice in **Appearance → Status Bar → Battery**. Q2 Pod 2.0.4 makes the delete mark visible on the white selection in Search history for both themes.

## Credit

The first themes are rebuilt from the skins of [Y2 Reborn](https://github.com/SchulzCode/Y2Reborn), the music player for the Innioasis Y2, and keep their names. Their colours come from each skin's `skin.json`, and Y2 Reborn's files are copied where that helps. Y2 Reborn is under the MIT licence: [LICENSES/Y2Reborn-MIT.txt](LICENSES/Y2Reborn-MIT.txt).

## Licences

[LICENSES/](LICENSES) holds Y2 Reborn's MIT notice and the font licences. Noto, Pixelify Sans, Inter and Q2 Grid use the SIL Open Font License. DejaVu has its own licence. Each theme carries the licences of what it copies in `LICENSE.txt`.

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
