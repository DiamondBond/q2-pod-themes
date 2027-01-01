# The theme format

A theme is a folder: `themes/<id>/` in this repo, `Q2Pod/themes/<id>/` on the card. It holds `theme.txt` and, where it needs them, files with fixed names: two fonts and nine pictures. A [bundle](#level-6) also has a `dark` and a `light` folder. No line of `theme.txt` names a file, so a theme can't make the firmware open a path of its own choosing.

`theme.txt` is Q2 Pod's card theme format, `q2theme 1`, the format of Q2 Theme Studio's `/Q2Pod/theme.txt`, with the lines below. A theme from this repo works as that file too, for the lines the firmware reads there.

## The id

The id names the theme's folder on the card and its zip, `<id>.zip`. Use up to 15 bytes of lower-case ASCII letters and digits, in words joined by single hyphens. Examples include `paper`, `neon-night` and `big-type`.

The firmware reserves `coverflow`, `downpic`, `q2`, `sldp` and `tidal` for card folders and `art-file`, `bt`, `log`, `player`, `playing` and `scan-file` for temporary files (see `CARD_RESERVED` in `patch/peq.h`). Avoid `photos` for compatibility with older firmware.

## The folder

| File | Level | What it is |
|---|---|---|
| `theme.txt` | 1 | The lines [below](#themetxt). Required. |
| `regular.ttf`, `bold.ttf` | 3 | The fonts: [Level 3](#level-3). |
| `bar.png`, `select.png`, `select2.png`, `playing.png`, `motion.png`, `backdrop.png`, `mask.png`, `overlay.png`, `marks.png` | 4 | The pictures: [Level 4](#level-4). |
| `LICENSE.txt` | | The licences of what the theme copies or is rebuilt from: UTF-8 text, at most 32,768 bytes, no NUL. Required when the theme holds a font, as the OFL and DejaVu's licence ask that their text goes with the font. A theme rebuilt from a Y2 Reborn skin carries Y2 Reborn's MIT notice. |

Only `theme.txt` is required, with a palette for each mode in a bundle. Use at most eight files and 1 MiB in the folder. A [collection](#level-5) can also have a `variants` folder. A [bundle](#level-6) has `dark` and `light` folders and can include variants. Keep review screenshots in `screenshots/` so the ZIP holds only what the card needs.

## theme.txt

- UTF-8 text, at most 16,384 bytes, with no NUL. A UTF-8 byte order mark at the start is skipped.
- The first line is exactly `q2theme 1`.
- The last line is `end`. Only empty lines may follow it.
- A line ends with an LF, or a CR and its LF.
- One setting a line: words with one space between them. No tab, and no space at the start or the end of a line.
- Hex colours are `#rrggbb`, in either case.

The firmware refuses a file whole when it is longer, holds a NUL, or doesn't start or end as above, so a file cut short by a pulled card is not read as a shorter theme.

It skips a line it doesn't know, and a line it knows written another way (a tab, two spaces, a space at either end, a value out of shape). So a firmware reads the lines it knows from a newer theme and skips the rest. Where a setting is given twice, the last line wins.

`tools/check.py` is stricter: it fails a theme with a line it doesn't know, a known line written another way, a setting given twice, a rule the firmware's reader doesn't take, and a file that breaks the rules of its level.

## Levels

Each theme uses the highest level it needs. Level 1 covers colours and rules, level 2 text and selection colours, level 3 fonts, level 4 pictures and motion, level 5 collections with variants and level 6 bundled light and dark modes. The App Store hides a theme whose level is above the firmware's, so a theme never half-applies.

### Level 1

| Line | What it does |
|---|---|
| `name NAME` | The theme's row in System settings → Appearance → Theme and on the App Store's Themes tab. Words with single spaces, at most 24 characters and 27 bytes. |
| `version N` | A whole number, in digits with no leading zero, at most 7 bytes. It is the same, byte for byte, as the version column of `themes.list`: the App Store shows UPDATE when the installed theme's version differs from the list's. The line, with its line end, lies in the first 510 bytes of the file, as the App Store reads no more of it to tell INSTALLED from UPDATE. |
| `author NAME` | Who made it, for people and the website. The firmware doesn't read it. |
| `base minimal`, `base modern`, `base compact` | Required. The built-in look the theme draws on: Minimal, Modern, or `compact`, Classic's 32 px rows with a flat selection and a flat bar. Matched without case. `compact` is not offered in the picker by itself. A theme keeps its base for life: the Q2 loses a picked theme whose update changes it, so `tools/check.py` fails a `version` that differs from the last commit's with another `base`. |
| `pair ID` | The folder id of the other half of a [light and dark pair](#light-and-dark-pairs). |
| `caps bar` | Capitals for the status bar's title. |
| `caps home` | Capitals for Home's rows. Each of the two is a line of its own; a theme gives either, both or neither. |
| `accent #rrggbb` | The accent: the selection and the theme's marks. |
| `accent #rrggbb NAME` | One of the theme's own accents, a line each, 16 at most: [below](#a-themes-own-accents). |
| `corners R X Y` | The selected row's shape under Rounded Corners: its corners R px (2 to 32), the bar X px in from the row's sides (0 to 32) and Y px in from its top and bottom (0 to 8): [below](#the-selected-rows-corners). |
| `color bg #rrggbb` | The page colour. |
| `battery icon`, `percent`, `both` or `inside` | The battery in the status bar: the icon, the percentage, both, or the percentage inside the icon. It applies under every base. |
| `home split`, `home full` | Home's layout, chosen with the theme: Split, the menu beside the playing song's art, or Full, the menu across the screen. |
| `playing left`, `playing centred`, `playing centred 1.x` | On Q2 Pod 2.0.6 and later, choose the initial Now Playing layout. The listener can change it in **Appearance**. The 1.x preset starts centred with the status bar visible, a plain background and fixed buttons. |
| `playing lock left`, `playing lock centred` | On Q2 Pod 2.0.7 and later, keep Now Playing in this layout while the theme is active. The user's saved layout stays intact. The status bar, button fade and background remain adjustable where available. |
| `playing bar on`, `playing bar off` | On Q2 Pod 2.1.0 and later, show or hide the status bar on Now Playing in both layouts while the theme is active. The user's saved choice stays intact. |
| `playing icons keep` | On Q2 Pod 2.0.8 and later, keep Return, More, the heart and play mode in place on all four Now Playing pages. |
| `playing icons slide` | On Q2 Pod 2.1.7 and later, add this to `playing icons keep` on Centred to keep Return and More in place while the heart and play mode slide with the art. The title and artist also follow the art if their boxes fit inside the sliding page. Older players ignore this line. |
| `playing state off`, `playing state on` | On Q2 Pod 2.1.5 and later, hide or show the play and pause symbol over the cover. Tapping the cover still toggles playback. |
| `volume beside` | On Q2 Pod 2.0.9 and later, show speakers in place of the times and a percentage in place of the page dots while the wheel changes the volume. Both times must sit level with the progress bar. |
| `volume font N` | On Q2 Pod 2.0.9 and later, set the size of Now Playing's volume number from 8 to 28 px. 0 hides the number and keeps the bar. From Q2 Pod 2.1.2 the number takes the colour of `color label_playtime`. |
| `home mark dot`, `home mark chevron`, `home mark none` | The mark on Home's selected row: a dot, a chevron or neither. A dot or a chevron may take a colour: `home mark dot #rrggbb`. Q2 Pod 2.0.3 and later; an older one skips the line. |
| `home mark prompt` | Draw a 10 × 16 px `>` in the selected text colour on the left of Home’s main menu. It replaces `select.png` there alone. Submenus and other lists keep their usual selection. Earlier builds skip this line. |
| `list mark none` | Hide the right-hand arrows on Home and in lists. Leave out `home mark` to let `select.png` mark the current row on Home too. Older firmware keeps the arrows. |
| `album art inset` | On Compact, centre a 44 px cover and its playing indicator in the 52 px album row. The text and tap area stay put. Older firmware keeps the full-size cover. |
| `album header` | On Compact, show the cover, artist, year when available and song count above Play All on a single album. Song rows use the track number or the row number. Independent of `album art inset` and Blur. |
| `blur on` | Start with **Appearance → Blur** on. The playing cover colours the Split Home pane, Now Playing and its visualizer. The listener can change this. |
| `blur dim N` | On Q2 Pod 2.1.5 and later, set the tint at the top of blurred album art on Split Home, Now Playing and Cover Flow. Use one to three digits from 0 to 90. Lower values show more of the cover and can make text harder to read. The tint increases by two percentage points per grid row up to 100%. This leaves popup and lock screen backgrounds and the listener’s blur switches alone. Put this line before `blur on` so older firmware keeps blur enabled. |
| `full cover on`, `full cover off` | Offer **Appearance → Home Screen → Full Cover** and start with it on or off. Album art fills the right side of Split Home without captions. The switch appears only with this line, while Blur is on or with `material glass`, and leaves Now Playing unchanged. Older firmware skips this line. |
| `popup blur on` | Start with **Popup Blur** on. **Appearance → Blur** shows this choice while enabled and keeps it when switched off. |
| `coverflow blur on` | Start with **Cover Flow → Blurred Background** on. The background follows the selected album independently of **Blur**. |
| `icon color`, `icon mono`, `icon #rrggbb` | Show icons in colour, in grey or with a tint. Q2 Pod 2.0.3 and later read this line. Older versions keep the base theme's icons. |
| `boot dark` | Use the dark built-in startup logo while this theme is selected, even during Light Mode or Auto. A custom logo takes priority. Q2 Pod 2.0.5 and later read this line. |
| `clock on`, `clock off` | Time in Title, chosen with the theme: on, the status bar shows the time; off, it names the page in front. |
| `page`, `hide`, `move`, `size`, `font`, `text` | The rules: [below](#rules). |

A theme has no `homeart` line, and none naming a font or a picture (`font regular FILE`, `font bold FILE`, `image ...`): Home's pictures are the Studio's own files on the card, not the theme's, and the fonts and pictures are the folder's fixed names. `tools/check.py` refuses these lines.

The accent, the page colour and the rules apply under a base that takes a card theme's colours: Minimal, Modern and the 32 px base.

**Home and the clock** are chosen when the theme is picked, as a built-in theme chooses its own settings: the Q2 saves its base's choices, then the theme's lines over them, and the owner can change either afterwards in Appearance. A theme without the line keeps what its base's choice left. From a theme that shares the base's settings, the same base or Modern to `compact`, the base changes nothing, so the setting stays as it was, even as an earlier theme's line set it: a theme whose look needs Split, or the clock off, says so. The lines are read only at the pick: not in Q2 Theme Studio's file, and not when the App Store updates the picked theme.

**The accent** is darkened, 1/16 a step toward black, until white text on it reads at 3:1. Its lighter tones are 12% toward white.

### A theme's own accents

A theme may bring a list of accents for its owner to pick among, each a line of its own:

```
accent #5a96de Blue
accent #d65152 Deep Red
```

- The name is words with single spaces, at most 15 bytes, shown as written. A theme lists at most 16, and no name twice.
- With a list, **Appearance → Accent** is the owner's: it reads the picked accent's name instead of **Accent: Theme**, and opens the list, each name beside its colour. The theme starts on the first line's accent, and a pick is kept across restarts.
- By default the Q2 darkens bright accents until white text is readable. `color raw` preserves the colours as written.
- A plain `accent #rrggbb` line beside the list is the accent on a Q2 Pod that reads no list: it skips a line with a name. A theme with a list keeps one, the colour of its first accent.
- The selection follows the pick when the theme states no `color select` and has no `select.png`: those are one fixed colour.
- The Q2 chooses the selected text colour for each accent unless you set `color select-text`. With `color raw`, that text colour stays fixed while the highlight follows the accent. Check the contrast on every colour. A `home mark` without a colour follows the selected text.
- For Quick Settings to follow the accent, omit `panel tile-on` and `panel accent`.
- In a [pair](#light-and-dark-pairs), both themes list the same names in the same order, each with its own colours: one pick is both halves'.

Q2 Pod 2.0.5 and later read these lines. An older one skips them and keeps the plain `accent` line's colour.

### The selected row's corners

`corners R X Y` shapes the selected row's bar while **Appearance → Rounded Corners** is on: the bar sits X px in from the row's sides and Y px in from its top and bottom, and its corners are R px, a pill's at most. `corners 8 8 2` is a bar with 8 px corners that leaves 2 px between itself and the rows above and below.

- Picking the theme turns Rounded Corners on, as its `home` and `clock` lines choose those settings; the owner can turn it off again, and the bar is then the row's full width and square.
- Without the line the bar is 6 px in from the sides and a pill, as the base draws it.
- It shapes the base's own selection, not a `select.png`.

Q2 Pod 2.0.5 and later read this line. An older one skips it and keeps the base's square selection.

**The page colour** picks the light or the dark half. A single theme with a page colour keeps that half whatever Light Mode says. A light page (0.299 R + 0.587 G + 0.114 B at 125 or more) takes the light half with dark text; a dark page takes the dark half with white text. A dark page is deepened, and a light one paled, until the half's quiet grey reads at 3:1 on it.

Contrast is WCAG's: the ratio of the two colours' relative luminance, each plus 0.05.

#### Light and dark pairs

For new listings, use a [level 6 bundle](#level-6). Older pairs keep two complete themes, each with its own folder and listing. For example, put `pair ink` in `themes/paper/theme.txt` and `pair paper` in `themes/ink/theme.txt`, each on a line before `end`. Give both the same `base` and a `color bg`, one light and one dark by the rule above.

Keep the layout, fonts, motion and slide rules the same. The Q2 keeps those from the theme you pick and switches the colours, icons, Home mark and PNGs together. Use the same dimensions and frame layout for corresponding pictures.

Install both, pick either and restart. **Appearance → Light Mode** selects the light version on **On**, the dark version on **Off**, or follows **Auto From** and **Auto Until** on **Auto**. Picking a theme keeps Auto if it was already set. Otherwise it selects the half you picked. A theme installed alone works as before. Firmware through 2.0.4 skips the `pair` line.

#### Rules

A rule changes one widget of one page. The rules after a `page` line are that page's:

- `page playing_page` controls Now Playing. Most rules apply to Left. See [Now Playing in both layouts](#now-playing-in-both-layouts) for the rules Centred also uses.
- `page saverscreen_page`: the lock screen, except under At a Glance.
- `page home_page`: Home's main list.

A `page` line naming another page names none, and the rules under it are skipped. So is a rule before any `page` line.

| Rule | What it does |
|---|---|
| `hide W` | Hides widget W and its taps. |
| `move W X Y` | Moves W's top left to X, Y, counted from the top left of W's box ([below](#the-boxes)), not the screen's, and held so W stays inside the box: X from 0 to the box's width less W's, Y from 0 to its height less W's. |
| `size W WIDTH HEIGHT` | Sizes W from its top left, held to its box: the cover a square of the smaller of WIDTH and HEIGHT, from 40 px; text from 12 px. W is then held inside the box as a move is. On a widget that moves but keeps its own size, the WIDTH x HEIGHT area at its top left that it is centred in. |
| `color W #rrggbb` | Set the text colour of widget W on Now Playing. This is a [level 2](#level-2) rule. |
| `font W PX` | W's text size, held to 8 to 120 px and to W's height. 0, or W's own size, clears it. |
| `align W left`, `align W center`, `align W right` | Aligns the text of a Now Playing label that takes a `font` rule. Q2 Pod 2.0.9 and later. |
| `text W WORDS` | A Home row's words in place of its name. At most 24 characters and 40 bytes, with single ASCII spaces, no other space and no control character; other words give the row none. |

Numbers are whole numbers, `-` allowed, held to ±30,000. For each widget the last rule of a kind wins, and a hide stays. The rules apply once as the page opens, and Home's at each layout.

The widgets, as Q2 Theme Studio names them (Q2 Pod's `patch/card_widgets.inc`):

| Page | Widgets | Rules |
|---|---|---|
| Now Playing | `img_cover` | hide, move, size |
| | `scrlabel_title`, `scrlabel_artist`, `label_ipod_album`, `label_ipod_pos` | hide, move, size, font, color |
| | `img_playmode` | hide, move |
| | `img_fav` | move |
| | `label_ipod_quality` | move, size, font, color |
| | `label_playtime`, `label_ipod_remain` | hide, move, size, font, color |
| | `slider_play` | hide, move, size |
| | `slider_vol` | move, size |
| | `slide_indicator1` | hide on Left, move and color on either layout |
| | `scroll_lrc`, `view_info`, `visualizer` | move, size, color |
| Lock screen | `view_timeinfo`, `view_playinfo`, `img_slide` | hide, move |
| | `clock_time`, `clock_date`, `label_battery`, `img_battery`, `scrlabel_title`, `scrlabel_artist` | hide |
| Home | `btn_playing`, `btn_localmusic`, `btn_coverflow`, `btn_folder`, `btn_stream` | hide, font, text |
| | `btn_rockbox` (the Shortcut row) | hide, font |
| | `btn_settings` | font, text |

For movable icons with a fixed size, `size` centres the widget in the specified area. The page dots use only their `move` coordinates. The volume bar follows the progress bar’s thickness even when `size slider_vol` sets its width.

On Q2 Pod 2.1.4 and later, a thin `slider_play` takes taps and drags above and below the line. For the usual 44 px touch area, leave 22 px above and below the centre of the track. The player adds equal space on both sides without moving or thickening the line. A track below the sliding pages leaves their swipe area clear.

For example, Luminous 3 used `move slider_play 33 252` and `size slider_play 309 4`. Counting from the top of the Now Playing window, the line occupies rows 252–255 and touches work on rows 232–275. On earlier firmware only the four rows of the line respond.

`font btn_settings N` also sizes the Settings page's two rows, Playback and System, which an older firmware leaves at 20 px.

`label_ipod_quality` is Q2 Pod's own, not one of Q2 Theme Studio's: the song's quality in one line, its format, then its bit depth for a lossless PCM format (FLAC, ALAC, APE, WAV, AIFF, TAK) or else its bitrate, then its sample rate, such as `FLAC · 24-bit · 96 kHz` or `MP3 · 320 kbps · 44.1 kHz`, leaving out what the Q2 doesn't know. It is 18 px, in the album's colour, and hidden until a `move` or `size` places it; it takes no `hide`.

`regular` and `bold` are never widget names.

##### Now Playing in both layouts

On Q2 Pod 2.0.7 and later, the following rules work in both Left and Centred. Put them under `page playing_page` in `theme.txt`.

- `move slide_indicator1 X Y` places the page dots. X is their horizontal centre and Y is the top of their 10 px strip. Measure from the top left of the sliding pages.
- `scroll_lrc` sets the lyrics area. Lyrics wrap to fit. Full-screen lyrics keep their usual margins and colours.
- `view_info` sets the track details area. The player keeps all nine rows visible and wraps the file location.
- `visualizer` moves the drawing and the Halo cover together. The drawing stays 186 px high and at least 225 px wide. Its colour rule applies to captions and meter labels.

For the last three widgets, `size` alone centres the area horizontally. Use `move` to set its left and top edges. The Q2 trims the other edges to fit.

This example puts the dots on the right and gives the lyrics 24 px margins on both sides. The light text suits a dark background.

```text
page playing_page
move slide_indicator1 310 172
size scroll_lrc 327 160
color scroll_lrc #f2f3f5
move view_info 24 8
size view_info 327 170
color view_info #f2f3f5
size visualizer 327 186
color visualizer #f2f3f5
```

##### The boxes

A widget's box is the part of its page a rule keeps it in. The table gives screen coordinates (x, y, width x height) and the widget's default position inside the box. The Now Playing coordinates assume Left with the status bar visible.

| Widget | Box on `minimal` and `modern` | Box on `compact` | Its own place in the box |
|---|---|---|---|
| `img_cover` | 0, 70, 375 x 186 | 0, 66, 375 x 186 | 16, 2, 166 x 166 |
| `scrlabel_title` | 0, 70, 375 x 186 | 0, 66, 375 x 186 | 194, 18, 165 x 28 |
| `scrlabel_artist` | 0, 70, 375 x 186 | 0, 66, 375 x 186 | 194, 52, 165 x 22 |
| `label_ipod_album` | 0, 70, 375 x 186 | 0, 66, 375 x 186 | 194, 80, 165 x 22 |
| `label_ipod_quality` | 0, 70, 375 x 186 | 0, 66, 375 x 186 | 194, 108, 165 x 22, hidden until a move or size |
| `img_playmode` | 0, 70, 375 x 186 | 0, 66, 375 x 186 | 247, 133, 50 x 50; 244, 133 on `compact` |
| `img_fav` | 0, 70, 375 x 186 | 0, 66, 375 x 186 | 303, 133, 50 x 50; 300, 133 on `compact` |
| `label_ipod_pos` | 0, 30, 303 x 40 | 0, 26, 300 x 40 | 22, 0, 281 x 40; 278 wide on `compact` |
| `view_timeinfo`, `view_playinfo`, `img_slide` | 0, 0, 375 x 320 | 0, 0, 375 x 320 | stock's |

So a widget's top left on the screen is its box's plus X, Y: `move img_cover 16 10` puts the cover at 16, 80 on `minimal` and 16, 76 on `compact`. Now Playing's box is the page under its 40 px top row, which starts under the status bar: nothing in it goes higher. `label_ipod_pos` stays in the top row, and ends where More begins. The lock screen's box is the screen.

### Level 2

| Line | What it does |
|---|---|
| `color text #rrggbb` | The text. |
| `color raw` | Keep the supplied text and accent colours. Check their contrast against each background. |
| `panel minimal`, `panel modern` | Choose the Quick Settings layout. |
| `panel bg #rrggbb`, `panel tile #rrggbb`, `panel tile-on #rrggbb`, `panel text #rrggbb`, `panel accent #rrggbb` | Set the panel background, inactive and active tiles, lettering and accent individually. |
| `color W #rrggbb` | Under `page playing_page`, set the final text colour of a [widget](#rules). This colour stays the same in Light Mode. |
| `color muted #rrggbb` | The quieter text: details, counts, times. |
| `color select #rrggbb` | The selected row. |
| `color select-text #rrggbb` | The selected row's text. |
| `material glass` | Give the selection and controls translucent faces and a bevel. Pressing reverses the edge and strengthens the fill. Active controls take the accent and disabled controls are muted. Reduce Motion keeps instant press feedback and skips the glide, compression and pulse. Include `controls raised` for older players. |
| `transitions classic` | Use Classic Modern’s page, list, wheel and Cover Flow motion. The selection moves directly to the next row. Keep the base theme’s layout and colours. Older firmware skips this line. |
| `coverflow popup` | Turn a cover over to Classic Modern’s compact track panel with its fonts and row spacing. Combine with `transitions classic` for the animation to Now Playing and back when the artwork fits. Reduce Motion opens and closes the panel immediately. Older firmware skips this line. |
| `controls raised` | Use rounded tiles and a slider thumb in Modern Quick Settings, outlined dialogs and menus, bold Home labels, a rounded battery and a larger Halo cover. Halo is the initial visualizer until the listener picks one. |
| `switch stock` | Keep the switch's usual knob and track colours on the selected row. Each half of a pair can choose separately. Older firmware skips this line. |
| `color bar #rrggbb` | The status bar. |
| `color bar-text #rrggbb` | The status bar's text and icons. |
| `color line #rrggbb` | The separators. |

By default the Q2 adjusts the palette for 3:1 text contrast. A widget's own colour overrides the palette, so check its contrast against both light and dark backgrounds.

### Level 3

| File | What it draws |
|---|---|
| `regular.ttf` | Every text stock draws in its default face. |
| `bold.ttf` | Titles and the status bar. |

A theme with only `regular.ttf` draws all its text in it.

Each font is a TrueType font with TrueType outlines (a `glyf` table: CFF and OpenType-CFF fonts are refused), at most 131,072 bytes, whose `hhea` ascent over its ascent minus its descent is from 0.74 to 0.80. Stock's face is 0.769: the text of a theme sits on stock's baseline. A font collection (`.ttc`) is refused.

The firmware draws text with stb_truetype, which checks little of a font. `tools/check.py` draws every glyph of each font with stb_truetype at three sizes, so a glyph that makes the library fault is found before a Q2 meets it.

### Level 4

| File | Size | What it is |
|---|---|---|
| `bar.png` | 375 wide, 26 high on `compact`, 30 on `minimal` and `modern` | The status bar's picture. |
| `select.png` | 3 to 128 wide; 3 to 32 high on `compact`, 3 to 64 on `minimal` and `modern` | A nine-slice tile behind the selected row: [below](#the-selection-tile). |
| `playing.png` | At most 375 x 320, or 375 x 294 before Q2 Pod 2.0.8 | Now Playing's picture, drawn under the widgets on the art page. It may have alpha. Use `playing slide` to keep part of it on every page. |
| `backdrop.png` | 375 x 320 | A picture under the lists. It is opaque: no alpha channel, or every alpha 255. |
| `select2.png` | `select.png`'s size, at most 65,536 bytes | `select.png` without its mark, drawn in its place in a blink's off half: [Motion](#motion). |
| `mask.png` | At most 256 x 256, RGBA | The alpha channel gives the album cover its shape. |
| `overlay.png` | At most 256 x 256 | A stationary picture centred over the cover. |
| `marks.png` | Eight square cells in one row, up to 48 px each and 65,536 bytes total | More, More pressed, favourite, unfavourited, in order, shuffle, repeat and repeat one. |
| `motion.png` | At most 256 x 128, RGBA, at most 65,536 bytes | Now Playing's moving parts, in square frames: [Motion](#motion). |

Each picture is a PNG of at most 131,072 bytes (65,536 for `select2.png`, `motion.png` and `marks.png`), 8 bits a channel, RGB or RGBA, not interlaced. A palette (indexed) PNG is refused. The firmware decodes a picture with stb_image, and `tools/check.py` decodes each picture with it. `tools/check.py` enforces each size above.

#### The selection tile

The firmware draws `select.png` with stock's nine-patch: the tile is cut in thirds across and down, and each corner is one third of the smaller of the tile and the row, in that direction. No margins can be given. The corners keep their size, and the edges and the middle stretch to fill the row.

- Put art that must keep its size in the outer thirds, and what may stretch in the middle third. A tile 12 x 32 with a 4 px tab in its left third and the rest flat draws that tab at the left of every row.
- Make the tile as wide as three of its widest corner, so each outer third holds what its corner needs, and fill the rest of a third with the colour the middle has beside it.
- Make the tile no taller than the shortest row it is drawn on, which is why a `compact` tile is at most 32 px high: its corners are then the same on every row. On a row shorter than the tile, the corners shrink to a third of the row.
- A mark in the middle third, such as a pointer or a `>`, grows with the row: the middle of a tile 32 px high is stretched 2.7 times on a Songs row of 52 px. A mark that must keep its size on rows of every height can't be drawn.

#### Menu backgrounds

On Q2 Pod 2.0.8 and later, add `backdrop menus` to keep `backdrop.png` on Home and the Library menu.
Settings, including the Playback and System choices on Home, uses the solid page colour.
Songs and folders keep the page colour too. Now Playing still draws `playing.png`.
Builds before [menu background support](https://github.com/DiamondBond/q2-pod/commit/73df12b7a36d54fbdae0b7b49d73084a71fce3ca) ignore the line and show the picture behind all lists.

#### Motion

These lines move a theme's pictures and its selection. A firmware without them skips the lines and shows the theme still, so they keep a theme at its level.

| Line | Level | What it does |
|---|---|---|
| `playing slide X Y W H` | 4 | A rectangle inside `playing.png`, measured in pixels from its top left, with positive width and height. It slides with the art page, along with any frame whose top left falls inside it. The rest of the picture stays in place on every page. |
| `cover spin [MS]` | 4 | Rotate the cover by two degrees per step during playback. Each step takes 25 to 400 ms, with a default of 33 ms. |
| `motion cell N` | 4 | The side of `motion.png`'s square frames: 8 to 48 px. |
| `motion R loop N X Y [X Y]` | 4 | Row R of `motion.png` (0 to 3, from the top): its first N frames from the left (2 to 16), drawn over `playing.png` with the frame's top left at X, Y in `playing.png`'s pixels, and at a second X, Y if given. While a song plays the row steps a frame each 80 ms, round and round. On Pause it stops on the frame it is on. |
| `motion R state 2 X Y [X Y]` | 4 | Show the second frame during playback and the first while paused or stopped. |
| `motion R once N X Y [X Y]` | 4 | As `loop`, but N is 2 to 9 and frame 0 is the row at rest. The `once` rows take turns, in row order: while a song plays, one starts each second, shows frames 1 to N-1 for 120 ms each, then rests on frame 0. On Pause a run that has started finishes, and no new one starts. |
| `blink MS` | 4 | The selection tile blinks: `select2.png` in place of `select.png` every other MS, 200 to 2000. It stays `select.png` while the wheel turns or a key is pressed and for MS after, and from 15 s after the last one. |
| `fade MS` | 2 | At each wheel step, the selected row's text fades from its colour to `color select-text` in MS, 40 to 200, and the row it left fades back. |
| `grow PX` | 2 | Home's selected row's text is PX px bigger than its `font` line, 1 to 16, held to the row's height. With a `fade` line it grows over the fade's MS and the row it left shrinks back; without one it changes at once. |

- A frame is drawn on Now Playing's art page, over `playing.png` and under its widgets, and each row always shows its current frame. Frame 0 drawn over the picture should look as the picture does, so that a Q2 without motion shows the same theme. To hide a part of the picture, a frame paints it in the page colour: the firmware never changes `playing.png`.
- Each frame lies inside `playing.png`: X plus the cell at most its width, Y plus the cell at most its height. Each row lies inside `motion.png`: (R + 1) x the cell at most its height, N x the cell at most its width.
- `motion.png` needs `playing.png`, a `motion cell` line and a `motion` row. `select2.png` needs `select.png`, at its size, and a `blink` line. `fade` needs `color text` and `color select-text`. `grow` needs a `font` line on each Home row it grows (under `page home_page`): a row without one keeps its size.
- The cover and frames move only on Now Playing’s art page with the screen on. In Centred, the theme needs `playing lock centred` or `playing icons keep` to draw its pictures. Home's rows fade and grow on `compact` and `modern`; on `minimal` only the lists fade.
- The lines are read from an installed theme. Q2 Theme Studio's file takes `fade` and `grow` too.

### Level 5

Q2 Pod 2.0.8 can install a collection in one download. Use one folder, one `themes.list` row and one version for the whole collection. Earlier App Stores skip the row.

List two to sixteen looks in the root `theme.txt` in the order you want them to appear under **Appearance → Variant**. The first is the default.

```
variant day Day
variant ink India Ink
```

- Each variant has a unique [id](#the-id) and a unique display name with the same limits as a theme name. Keep ids stable across updates so the player can restore the selected look.
- Put shared files in the root and each look’s changes in `variants/<id>/`. A missing file inherits the root file of the same name. The default can use the root alone. Every other variant needs at least one file of its own.
- A variant’s optional `theme.txt` is a fragment of settings without the header or final `end`. It can override a root setting once. Keep `name`, `version`, `author`, `base`, `pair` and the variant list in the root. The combined text, including the player’s `variant-id <id>` line, must fit in 16,384 bytes.
- Each look including inherited files must fit the same eight files and 1 MiB as a single theme. Include the licence for every font. The Store accepts at most 136 files and 17 MiB for the root and all sixteen folders together.
- Use `screenshots/<id>.png` for the default and `screenshots/<id>/<variant>.png` for other looks. Each preview places Home and Now Playing side by side with an 8 px gap.

### Level 6

A bundle has one id, folder, version, catalogue row and download. **Appearance → Light Mode** changes palettes and pictures in place. Off selects `dark`, On selects `light` and Auto uses the player’s schedule. Choosing a bundle leaves that setting alone.

For example, a theme in `themes/slate/` can use this root `theme.txt`.

```text
q2theme 1
name Slate
version 2
base compact
bundle slate
home split
end
```

| Path under the theme folder | Contents |
|---|---|
| `theme.txt` | Shared identity, base, layout, motion, fonts and optional variant declarations. `bundle` must match the folder id. Omit `pair` and `boot`. |
| `dark/theme.txt` | Required palette fragment. For example, `color bg #10131A` followed by `accent #427CD0 Blue` on a new line. |
| `light/theme.txt` | Required palette fragment. For example, `color bg #F2F4FA` followed by `accent #0053BC Blue` on a new line. |
| `dark/*.png`, `light/*.png` | Optional [pictures](#level-4) for each mode. Shared pictures, fonts and licences go in the root. |
| `variants/<id>/` | Optional [variant](#level-5) files applied to both modes. A variant can change the selection while leaving the playback accent independent, as Wine does in Cupertino Compact. |

- Write each palette without a header or final `end`. Include exactly one `color bg` in the correct [half](#light-and-dark-pairs). Use only colour settings for text, selections, the bar, separators, panels, icons and the Home mark, plus accents. List the same accent names in the same order. The colours can differ.
- The player combines the root, then the mode, then the chosen variant. A picture comes from the variant first, then the mode, then the root. Keep the dimensions and frame layout compatible. Use one shared layout, font set and variant list. Keep each merged text within 16,384 bytes including the saved variant id.
- To combine a published pair, keep one of the ids and increase its version. Take the other id out of `themes.list`. Someone who uses that half keeps it until they choose the combined theme.
- Keep each folder and each merged look within eight files and 1 MiB. `tools/pack.py` refuses a folder or a file over its limit, as the player doesn't check them. With both modes and sixteen variants, the archive can hold at most 152 files and 19 MiB unpacked. Earlier firmware skips level 6 rows.
- Use `screenshots/<id>.png` for dark and `screenshots/<id>/light.png` for light. Include previews of additional variants as for level 5.

## themes.list

The catalogue. Only firmware with the Themes tab fetches it. A line starting with `#` is a comment, and an empty line is skipped. Each other line is a theme:

```
# id  version  level  Name
paper  1  4  Paper
```

Fields are separated by two or more spaces, never a tab, so a name can hold single spaces. The id is the theme's folder, at most 15 bytes; the version, the level and the name are its `version` (at most 7 bytes), its level and its `name` (at most 27 bytes). Use the theme’s [level](#levels), including level 5 for collections and level 6 for bundles with or without variants. An id is listed once. The list holds at most 32 themes.

A theme's version is a release of this repo: tag `<id>-<version>`, asset `<id>.zip`. The firmware fixes both addresses: it fetches `themes.list` from `https://raw.githubusercontent.com/DiamondBond/q2-pod-themes/main/themes.list` and builds the zip's address, `https://github.com/DiamondBond/q2-pod-themes/releases/download/<id>-<version>/<id>.zip`, from the list line.

A rule that changes nothing fails the check: a `font` at the widget's own size.

## The zip

`tools/pack.py` packs a theme as `<id>.zip`: every file of its folder, under `Q2Pod/themes/<id>/`. The App Store unpacks that folder to the card. A theme is installed when `Q2Pod/themes/<id>/theme.txt` is on the card, by the App Store or copied by hand.
