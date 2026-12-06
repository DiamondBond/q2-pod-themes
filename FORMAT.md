# The theme format

A theme is a folder: `themes/<id>/` in this repo, `Q2Pod/themes/<id>/` on the card. It holds `theme.txt` and the files its lines name. It may also hold licence files (`.txt`) and `screenshot.png`, and nothing else: no other file, no folder inside it.

The file is Q2 Pod's card theme format, `q2theme 1`, the format of Q2 Theme Studio's `/Q2Pod/theme.txt`. A theme from this repo works as that file too, for the lines the firmware reads there.

## The id

The id is the folder's name. It is lower-case ASCII letters and digits, in words joined by single hyphens: `paper`, `neon-night`, `big-type`. It names the theme's folder on the card and its zip, `<id>.zip`.

## theme.txt

- UTF-8 text, at most 16,384 bytes, with no NUL. A UTF-8 byte order mark at the start is skipped.
- The first line is exactly `q2theme 1`.
- The last line is `end`. Only empty lines may follow it.
- A line ends with an LF, or a CR and its LF.
- One setting a line: words with one space between them. No tab, and no space at the start or the end of a line.
- Hex colours are `#rrggbb`, in either case.

The firmware refuses a file whole when it is longer, holds a NUL, or doesn't start or end as above, so a file cut short by a pulled card is not read as a shorter theme.

It skips a line it doesn't know, and a line it knows written another way (a tab, two spaces, a space at either end, a value out of shape). So a firmware reads the lines it knows from a newer theme and skips the rest. Where a setting is given twice, the last line wins.

`tools/check.py` is stricter: it fails a theme with a line it doesn't know, a known line written another way, a setting given twice, or a rule the firmware's reader doesn't take.

## Levels

Each line has a level: 1 colours and rules, 2 text and selection colours, 3 a font, 4 pictures. A theme's level is the highest level of any line it uses. The App Store hides a theme whose level is above the firmware's, so a theme never half-applies.

### Level 1

| Line | What it does |
|---|---|
| `name NAME` | The theme's row in Settings → Display → Appearance → Theme and on the App Store's Themes tab. Words with single spaces. |
| `version N` | A whole number, in digits with no leading zero. The App Store shows UPDATE when the installed theme's version differs from `themes.list`'s. |
| `author NAME` | Who made it. |
| `base minimal`, `base modern`, `base compact` | The built-in look the theme draws on: Minimal, Modern, or `compact`, Classic's 32 px rows with a flat selection and a flat bar. `compact` is not offered in the picker by itself. |
| `caps on` | Capitals for the bar title and Home. |
| `accent #rrggbb` | The accent: the selection and the theme's marks. |
| `color bg #rrggbb` | The page colour. |
| `battery icon`, `percent`, `both` or `inside` | The battery in the status bar: the icon, the percentage, both, or the percentage inside the icon. It applies under every base. |
| `page`, `hide`, `move`, `size`, `font`, `text` | The rules: [below](#rules). |
| `homeart SECONDS KINDS` | Home's pictures: [below](#homes-pictures). |

The accent, the page colour, the rules and Home's pictures apply under a base that takes a card theme's colours: Minimal, Modern and the 32 px base.

**The accent** is darkened, 1/16 a step toward black, until white text on it reads at 3:1. Its lighter tones are 12% toward white.

**The page colour** picks the light or the dark half, whatever Light Mode says. A light page (0.299 R + 0.587 G + 0.114 B at 125 or more) takes the light half with dark text; a dark page takes the dark half with white text. A dark page is deepened, and a light one paled, until the half's quiet grey reads at 3:1 on it.

Contrast is WCAG's: the ratio of the two colours' relative luminance, each plus 0.05.

#### Rules

A rule changes one widget of one page. The rules after a `page` line are that page's:

- `page playing_page`: Now Playing, in its iPod layout.
- `page saverscreen_page`: the lock screen, except under At a Glance.
- `page home_page`: Home's main list.

A `page` line naming another page names none, and the rules under it are skipped. So is a rule before any `page` line.

| Rule | What it does |
|---|---|
| `hide W` | Hides widget W and its taps. |
| `move W X Y` | Moves W to X, Y, held inside its box. |
| `size W WIDTH HEIGHT` | Sizes W, held to its box: the cover a square from 40 px, text from 12 px. On a widget that moves but keeps its own size, the box it is centred in. |
| `font W PX` | W's text size, held to 8 to 120 px and to W's height. 0, or W's own size, clears it. |
| `text W WORDS` | A Home row's words in place of its name. At most 24 characters and 40 bytes, with single ASCII spaces, no other space and no control character; other words give the row none. |

Numbers are whole numbers, `-` allowed, held to ±30,000. For each widget the last rule of a kind wins, and a hide stays. The rules apply once as the page opens, and Home's at each layout.

The widgets, as Q2 Theme Studio names them (Q2 Pod's `patch/card_widgets.inc`):

| Page | Widgets | Rules |
|---|---|---|
| Now Playing | `img_cover` | hide, move, size |
| | `scrlabel_title`, `scrlabel_artist`, `label_ipod_album`, `label_ipod_pos` | hide, move, size, font |
| | `img_playmode` | hide, move |
| | `img_fav` | move |
| | `label_playtime`, `label_ipod_remain` | hide, font |
| | `slider_play`, `slide_indicator1` | hide |
| Lock screen | `view_timeinfo`, `view_playinfo`, `img_slide` | hide, move |
| | `clock_time`, `clock_date`, `label_battery`, `img_battery`, `scrlabel_title`, `scrlabel_artist` | hide |
| Home | `btn_playing`, `btn_localmusic`, `btn_coverflow`, `btn_folder`, `btn_stream` | hide, font, text |
| | `btn_rockbox` (the Shortcut row) | hide, font |
| | `btn_settings` | font, text |

A row with `move` also takes `size`, which centres the widget in its box.

`regular` and `bold` are never widget names: `font regular FILE` and `font bold FILE` are level 3's.

#### Home's pictures

`homeart SECONDS KINDS`, on any page, turns Home's picture in Split. SECONDS is a turn, held to 3 to 600. KINDS is 1 to 24 letters, each `j` (a JPEG) or `g` (a GIF): picture _i_ is the card's `/Q2Pod/images/artNN.jpg`, NN being _i_ in two digits. The turns go over the `j` letters; a GIF is never shown. A picture is shown only when it is a JPEG at most 1024 px a side and 1 MB. The pictures are the card's, not the theme's folder's.

### Level 2

| Line | What it does |
|---|---|
| `color text #rrggbb` | The text. |
| `color muted #rrggbb` | The quieter text: details, counts, times. |
| `color select #rrggbb` | The selected row. |
| `color select-text #rrggbb` | The selected row's text. |
| `color bar #rrggbb` | The status bar. |
| `color bar-text #rrggbb` | The status bar's text and icons. |
| `color line #rrggbb` | The separators. |

A colour a theme states is clamped until its text reads at 3:1, as the page colour is.

### Level 3

| Line | What it does |
|---|---|
| `font regular FILE` | The regular face. |
| `font bold FILE` | The bold face. |

FILE is a TrueType font (`.ttf`) in the theme's folder.

### Level 4

| Line | What it does |
|---|---|
| `image backdrop FILE` | A picture under the lists. |
| `image bar FILE` | The status bar's picture. |
| `image select FILE L T R B` | The selected row's picture, in nine slices: L, T, R and B are its left, top, right and bottom edges in px, drawn at their size; the middle stretches. |
| `image playing FILE` | Now Playing's picture. |

FILE is a PNG (`.png`) or a JPEG (`.jpg`) in the theme's folder.

A FILE is a file's name with no `/` and no space. `tools/check.py` checks that it is in the folder and that its first bytes are a TrueType font's, a PNG's or a JPEG's. It reads no more of a file, and does not check the four edges of `image select` against the picture's size.

## themes.list

The catalogue. Only firmware with the Themes tab fetches it. A line starting with `#` is a comment, and an empty line is skipped. Each other line is a theme:

```
# id  version  level  Name
paper  1  1  Paper
```

Fields are separated by two or more spaces, never a tab, so a name can hold single spaces. The id is the theme's folder; the version, the level and the name are its `version`, its level and its `name`. An id is listed once. The list holds at most 32 themes. An id's length has no cap yet: the firmware fixes it.

A theme's version is a release of this repo: tag `<id>-<version>`, asset `<id>.zip`. The firmware builds the zip's address from the list line, and `themes.list` is fetched from `raw.githubusercontent.com`. The repo's public address is not fixed yet, so neither is the URL.

A rule that changes nothing fails the check: a `homeart` with no `j`, or a `font` at the widget's own size.

## The zip

`tools/pack.py` packs a theme as `<id>.zip`: its folder's files, but `screenshot.png`, under `Q2Pod/themes/<id>/`. The App Store unpacks that folder to the card. A theme is installed when `Q2Pod/themes/<id>/theme.txt` is on the card, by the App Store or copied by hand.
