# Q2 Pod Themes

Themes for [Q2 Pod](https://github.com/DiamondBond/q2-pod), the firmware for the Shanling Q2. A theme is data on the card: a text file, and a font and pictures where it needs them. It is never a program. [FORMAT.md](FORMAT.md) says what a theme is.

## Putting a theme on a Q2

1. **Library → App Store → Themes**: install the theme.
2. Open **System settings → Appearance → Theme** and choose the theme by name. The Q2 restarts in it.

On Q2 Pod 2.0.6 and earlier, find **Appearance** under **System settings → Display**. Press **Now Playing** to cycle through layouts. **Battery** is on the Appearance page.

The Themes tab needs Q2 Pod 2.0 or later. A theme's folder copied by hand to `Q2Pod/themes/<id>/` on the card is installed too.

### One download for both modes

**Prism**, **Neo**, **Dial**, **CD Noir**, **Vinyl Strobe**, **Cupertino**, **Cupertino Compact**, **Monodeck**, **Liquid Disc**, **Core** and **Cassette Glass** each have one listing. Choose **Appearance → Light Mode → Off** for dark, **On** for light or **Auto** for the hours set under **Auto From** and **Auto Until**. The colours and pictures change immediately. Your accent, layout and variant stay selected. The built-in startup logo follows the mode too.

Upgrading from two folders? Install or update the single listing and restart once if the theme is active. If you use the half that is no longer listed, such as CD Discman, Dial Ink, Neo Light or Prism Light, choose the combined theme once. The old folder stays on the card and still works on its own. Firmware that reads up to level 5 skips the new listings.

## Themes

The catalogue has 30 themes. Where two previews share a row, the dark mode is above the light mode.

| Screenshot | Theme | Level | From |
|---|---|---|---|
| <img src="screenshots/paper.png" width="380" alt="Paper: Home and Now Playing"> | Paper | 4 | Y2 Reborn's Paper |
| <img src="screenshots/walkman.png" width="380" alt="Walkman: Home and Now Playing"> | Walkman | 4 | Y2 Reborn's Walkman |
| <img src="screenshots/zune.png" width="380" alt="Zune: Home and Now Playing"> | Zune | 3 | Y2 Reborn's Zune |
| <img src="screenshots/cassette.png" width="380" alt="Cassette: Home and Now Playing"> | Cassette | 4 | Y2 Reborn's Cassette |
| <img src="screenshots/bunny-bow.png" width="380" alt="Bunny Bow: Home and Now Playing"> | Bunny Bow | 4 | Y2 Reborn's Bunny Bow |
| <img src="screenshots/winamp.png" width="380" alt="Winamp: Home and Now Playing"> | Winamp | 4 | Y2 Reborn's Winamp |
| <img src="screenshots/luna-xp.png" width="380" alt="Luna XP: Home and Now Playing"> | Luna XP | 3 | Y2 Reborn's Luna XP, by eNKay |
| <img src="screenshots/dial.png" width="380" alt="Dial in dark mode, Home and Now Playing"><br><img src="screenshots/dial/light.png" width="380" alt="Dial in light mode, Home and Now Playing"> | Dial | 6 | Inspired by BasilSkyWalk's [NeoDial](https://github.com/BasilSkyWalk/NeoDial) |
| <img src="screenshots/terminus.png" width="380" alt="Terminus Home and Now Playing"> | Terminus | 4 | Q2 Pod, with pixel lettering based on Terminus Font |
| <img src="screenshots/oled.png" width="380" alt="OLED Home and Now Playing"> | OLED | 3 | Q2 Pod, with typography inspired by [q2-coda](https://github.com/312-dev/q2-coda/blob/main/docs/oled-design.md) |
| <img src="screenshots/neo.png" width="380" alt="Neo in dark mode, Home and Now Playing"><br><img src="screenshots/neo/light.png" width="380" alt="Neo in light mode, Home and Now Playing"> | Neo | 6 | The look of jackngzx's [Q2 Neo](https://github.com/jackngzx/q2-neo) |
| <img src="screenshots/cd-noir.png" width="380" alt="CD Noir in dark mode, Home and Now Playing"><br><img src="screenshots/cd-noir/light.png" width="380" alt="CD Noir in light mode, Home and Now Playing"> | CD Noir | 6 | CD player in gunmetal or cream, by wansimon91-eng |
| <img src="screenshots/vinyl-strobe.png" width="380" alt="Vinyl Strobe in dark mode, Home and Now Playing"><br><img src="screenshots/vinyl-strobe/light.png" width="380" alt="Vinyl Strobe in light mode, Home and Now Playing"> | Vinyl Strobe | 6 | Dark and ivory turntables inspired by FiiO Music App, by wansimon91-eng |
| <img src="screenshots/cupertino.png" width="380" alt="Cupertino in dark mode, Home and Now Playing"><br><img src="screenshots/cupertino/light.png" width="380" alt="Cupertino in light mode, Home and Now Playing"> | Cupertino | 6 | Q2 Pod, with Inter, 16 accents and centred artwork |
| <img src="screenshots/cupertino-32.png" width="380" alt="Cupertino Compact in dark mode, Home and Now Playing"><br><img src="screenshots/cupertino-32/light.png" width="380" alt="Cupertino Compact in light mode, Home and Now Playing"> | Cupertino Compact | 6 | Cupertino with Classic’s 32 px menu rows and [Follow Accent and Wine](#cupertino-compact) |
| <img src="screenshots/atelier.png" width="380" alt="Atelier Home and Now Playing"> | Atelier | 4 | Space Grotesk on warm paper with a vermilion tab and a geometric print |
| <img src="screenshots/marquee.png" width="380" alt="Marquee Home and Now Playing"> | Marquee | 4 | Large, high-contrast Atkinson Hyperlegible text with full-width song details in place of cover art |
| <img src="screenshots/carbon.png" width="380" alt="Carbon Home and Now Playing"> | Carbon | 4 | A dot matrix record, Doto titles and a red play or pause symbol |
| <img src="screenshots/after.png" width="380" alt="After Home and Now Playing"> | After | 4 | Inspired by [After’s music page](https://after.band/music/), with five photo portholes, torn paper and a brushed steel CD player |
| <img src="screenshots/q2-midnight.png" width="380" alt="Midnight with split Home and the cover on the left in Now Playing"> | Midnight | 2 | Inspired by Netrunner’s Q2 Core Neo. Twelve accents carry from the charcoal menus into Quick Settings. |
| <img src="screenshots/q2-prism.png" width="380" alt="Prism in dark mode, Home and Now Playing"><br><img src="screenshots/q2-prism/light.png" width="380" alt="Prism in light mode, Home and Now Playing"> | Prism | 6 | Split Home, twelve accents and [Classic Modern’s Cover Flow popup](#midnight-and-prism) |
| <img src="screenshots/monodeck.png" width="380" alt="Monodeck in dark mode, Home and Now Playing"><br><img src="screenshots/monodeck/light.png" width="380" alt="Monodeck in light mode, Home and Now Playing"> | Monodeck | 6 | Monochrome pixel player with Departure Mono, a spinning optical disc and an EQ L/R meter, by wansimon91-eng |
| <img src="screenshots/liquid-disc.png" width="380" alt="Liquid Disc in dark mode, Home and Now Playing"><br><img src="screenshots/liquid-disc/light.png" width="380" alt="Liquid Disc in light mode, Home and Now Playing"> | Liquid Disc | 6 | Translucent Liquid Glass rainbow CD with a clear polycarbonate hub, breathing light rim and 16 paired accents, by wansimon91-eng |
| <img src="screenshots/core.png" width="380" alt="Core in dark mode, Home and Now Playing"><br><img src="screenshots/core/light.png" width="380" alt="Core in light mode, Home and Now Playing"> | Core | 6 | Split Home, square artwork and [twelve colours](#core), by bryanmario |

### Core

On **Q2 Pod 2.1.3 or later**, install **Core** once and select it in **System settings → Appearance → Theme**. Blue is the default. Choose a colour in **Appearance → Variant** and confirm **Restart**. Switch between dark and light in **Appearance → Light Mode**. For the cover beside the song details, choose **Left** in **Appearance → Now Playing → Layout**.

[Preview all twelve colours](https://diamondbond.github.io/q2-pod/themes/?collection=core&screen=home).

### Midnight and Prism

On Split Home, Prism starts with album art filling the right side, and Midnight with a smaller cover above the song title and artist. Switch either one in **Appearance → Home Screen → Full Cover**. Midnight and Prism remember this separately. Midnight already fills the panel when **Blur** is off, so it hides the switch then.

Prism opens with the blue accent and the cover on the left. Choose another colour in **Appearance → Accent** or switch to **Centred** in **Now Playing**. Prism remembers those choices separately from Midnight.

Light mode uses deeper versions of the same twelve accents for white lettering. Active controls take the accent. Press a button to see the face sink and the edge reverse. Disabled controls stay visible with a muted face.

Both modes use Classic Modern’s transitions. In Cover Flow, tap the middle cover or press Centre to turn it over. Turn the wheel to choose a song, then press Centre to play it or Return to close the list.

![Prism’s album popup in dark and light modes](screenshots/q2-prism/coverflow.png)

![Prism Quick Settings in dark and light modes](screenshots/q2-prism/quick-settings.png)

**Blur** colours Home and Now Playing with the album art. **Popup Blur** uses the screen behind a menu, and **Cover Flow → Blurred Background** follows the album in front. With **Reduce Motion** on, pages and the track list open immediately. Buttons still respond to a press and the playhead stays steady.

### Sorbet

Sorbet includes five illustrated looks in one download for **Q2 Pod 2.0.8 or later**. Start with Peach, then choose **Appearance → Variant** to switch. Each illustration appears on Home and the Library menu. The song lists and Settings keep a solid background.

| Screenshot | Variant | Level | Design |
|---|---|---|---|
| <img src="screenshots/sorbet.png" width="380" alt="Peach Home and Now Playing"> | Peach | 5 | Apricot and cream with two peaches |
| <img src="screenshots/sorbet/pistachio.png" width="380" alt="Pistachio Home and Now Playing"> | Pistachio | 5 | A green sprig with orange berries |
| <img src="screenshots/sorbet/blueberry.png" width="380" alt="Blueberry Home and Now Playing"> | Blueberry | 5 | Blue fruit with star-shaped centres on ice blue |
| <img src="screenshots/sorbet/lavender.png" width="380" alt="Lavender Home and Now Playing"> | Lavender | 5 | Violet flower spikes on lilac |
| <img src="screenshots/sorbet/bubblegum.png" width="380" alt="Bubblegum Home and Now Playing"> | Bubblegum | 5 | Pink, cherry and purple bubbles with a smiling face |

### Luminous

By [wansimon91-eng](https://github.com/wansimon91-eng). On **Q2 Pod 2.0.8** or later, install **Luminous** once in **Library → App Store → Themes**. Select it in **Settings → System → Appearance → Theme**. Choose any of the seven looks in **Appearance → Variant**. Obsidian is the default.

| Screenshot | Variant | Level | Design |
|---|---|---|---|
| <img src="screenshots/luminous-var.png" width="380" alt="Obsidian Home and Now Playing"> | Obsidian | 5 | Silver lettering on black with a dark record and a fine silver rim |
| <img src="screenshots/luminous-var/rose.png" width="380" alt="Rose Home and Now Playing"> | Rose | 5 | Pale pink lettering and a rose-coloured record on burgundy |
| <img src="screenshots/luminous-var/stone.png" width="380" alt="Stone Home and Now Playing"> | Stone | 5 | Dark grey type and fine grooves on warm stone |
| <img src="screenshots/luminous-var/noir.png" width="380" alt="Graphite Home and Now Playing"> | Graphite | 5 | Silver lettering on charcoal with a cool grey record |
| <img src="screenshots/luminous-var/molten.png" width="380" alt="Molten Home and Now Playing"> | Molten | 5 | White lettering and a bright orange record on deep copper |
| <img src="screenshots/luminous-var/sunlit.png" width="380" alt="Gold Home and Now Playing"> | Gold | 5 | Brown lettering and gold accents on ivory |
| <img src="screenshots/luminous-var/solar.png" width="380" alt="Solar Home and Now Playing"> | Solar | 5 | Black lettering and a vivid yellow record on amber |

### Vinyl Shelf

By [wansimon91-eng](https://github.com/wansimon91-eng). On **Q2 Pod 2.1.0** or later, install **Vinyl Shelf** once in **Library → App Store → Themes**. Select it in **System settings → Appearance → Theme**, then switch among sixteen 3D shelf and wall looks in **Appearance → Variant**. Nordic Oak is the default. Now Playing stays **Centred** with the status bar hidden.

| Screenshot | Variant | Level | Design |
|---|---|---|---|
| <img src="screenshots/vinyl-shelf.png" width="380" alt="Nordic Oak Home and Now Playing"> | Nordic Oak | 5 | Warm linen wall, oak shelf and classic black vinyl |
| <img src="screenshots/vinyl-shelf/vienna.png" width="380" alt="Vienna Hall Home and Now Playing"> | Vienna Hall | 5 | Burgundy French moulding, brass shelf and champagne gold vinyl |
| <img src="screenshots/vinyl-shelf/bluenote.png" width="380" alt="Blue Note Home and Now Playing"> | Blue Note | 5 | Navy vertical slats, brass shelf and dark vinyl |
| <img src="screenshots/vinyl-shelf/sage.png" width="380" alt="Sage Cafe Home and Now Playing"> | Sage Cafe | 5 | Sage wainscoting, light oak shelf and cream vinyl |
| <img src="screenshots/vinyl-shelf/city.png" width="380" alt="City Pop Home and Now Playing"> | City Pop | 5 | Cream wall, teal shelf and mint vinyl |
| <img src="screenshots/vinyl-shelf/sakura.png" width="380" alt="Sakura Paper Home and Now Playing"> | Sakura Paper | 5 | Soft blush wall, dusty rose shelf and pink vinyl |
| <img src="screenshots/vinyl-shelf/chrome.png" width="380" alt="Y2K Chrome Home and Now Playing"> | Y2K Chrome | 5 | Aluminium panel wall, metal rail and ice-blue CD |
| <img src="screenshots/vinyl-shelf/walnut.png" width="380" alt="Showa Walnut Home and Now Playing"> | Showa Walnut | 5 | Walnut shiplap planks, dark wood shelf and amber vinyl |
| <img src="screenshots/vinyl-shelf/brick.png" width="380" alt="Brick Loft Home and Now Playing"> | Brick Loft | 5 | Dark running-bond brick wall, warm wood shelf and amber vinyl |
| <img src="screenshots/vinyl-shelf/rock.png" width="380" alt="Rock Steel Home and Now Playing"> | Rock Steel | 5 | Corrugated steel wall, L-beam shelf and vermilion vinyl |
| <img src="screenshots/vinyl-shelf/midnight.png" width="380" alt="Velvet Hex Home and Now Playing"> | Velvet Hex | 5 | Purple acoustic hex wall and magenta vinyl |
| <img src="screenshots/vinyl-shelf/acid.png" width="380" alt="Acid Club Home and Now Playing"> | Acid Club | 5 | Brutalist concrete slabs and acid-green vinyl |
| <img src="screenshots/vinyl-shelf/bauhaus.png" width="380" alt="Bauhaus Ochre Home and Now Playing"> | Bauhaus Ochre | 5 | Concrete grey wall, dark Quick Settings panel and ochre yellow vinyl |
| <img src="screenshots/vinyl-shelf/mist.png" width="380" alt="Glass Mist Home and Now Playing"> | Glass Mist | 5 | Ice-blue wall, frosted shelf and white vinyl |
| <img src="screenshots/vinyl-shelf/bamboo.png" width="380" alt="Zen Bamboo Home and Now Playing"> | Zen Bamboo | 5 | Ink-green shoji rails, bamboo shelf and jade vinyl |
| <img src="screenshots/vinyl-shelf/noir.png" width="380" alt="Cinema Noir Home and Now Playing"> | Cinema Noir | 5 | Venetian-blind slate wall and silver vinyl |

### Cassette Studio

By [wansimon91-eng](https://github.com/wansimon91-eng). On **Q2 Pod 2.1.2** or later, install **Cassette Studio** once in **Library → App Store → Themes**. Select it in **System settings → Appearance → Theme**, then switch among twelve opaque cassette editions in **Appearance → Variant**. Night Espresso is the default. Now Playing stays **Centred** with 90° recessed progress grooves and pure borderless backdrops shared across Home, Settings and Lyrics.

| Screenshot | Variant | Level | Design |
|---|---|---|---|
| <img src="screenshots/tape-studio.png" width="380" alt="Night Espresso Home and Now Playing"> | Night Espresso | 5 | Espresso suede shell, gold reels and amber progress |
| <img src="screenshots/tape-studio/studio.png" width="380" alt="Ivory Single Home and Now Playing"> | Ivory Single | 5 | Warm cream paper single with vermilion accents |
| <img src="screenshots/tape-studio/chrome.png" width="380" alt="Type-II Chrome Home and Now Playing"> | Type-II Chrome | 5 | Brushed steel deck pocket with a recessed chrome cassette |
| <img src="screenshots/tape-studio/sunset.png" width="380" alt="City Pop Sunset Home and Now Playing"> | City Pop Sunset | 5 | Deep dusk purple with a translucent neon acrylic cover holder |
| <img src="screenshots/tape-studio/lofi.png" width="380" alt="Lo-Fi Mixtape Home and Now Playing"> | Lo-Fi Mixtape | 5 | Kraft paperboard mixtape with taped label and warm brown tones |
| <img src="screenshots/tape-studio/cyber.png" width="380" alt="Cyber Datasette Home and Now Playing"> | Cyber Datasette | 5 | Dark titanium shell with cyan HUD details |
| <img src="screenshots/tape-studio/herb.png" width="380" alt="Botanical Herb Home and Now Playing"> | Botanical Herb | 5 | Olive botanical card with a scalloped postage-stamp album frame |
| <img src="screenshots/tape-studio/walkman.png" width="380" alt="Walkman Sports Home and Now Playing"> | Walkman Sports | 5 | Matte sports-yellow shell with dark charcoal accents |
| <img src="screenshots/tape-studio/dmg01.png" width="380" alt="DMG-01 Cartridge Home and Now Playing"> | DMG-01 Cartridge | 5 | Retro warm-grey shell with a dot-matrix olive LCD window |
| <img src="screenshots/tape-studio/braun.png" width="380" alt="Industrial Minimal Home and Now Playing"> | Industrial Minimal | 5 | Matte light-grey industrial shell with safety-orange accents |
| <img src="screenshots/tape-studio/blue.png" width="380" alt="Prussian Blueprint Home and Now Playing"> | Prussian Blueprint | 5 | Cyanotype paper with coordinate-locked CAD drafting lines on Now Playing only |
| <img src="screenshots/tape-studio/obi.png" width="380" alt="Showa Crimson Home and Now Playing"> | Showa Crimson | 5 | Dark lacquer shell with crimson obi accents |

### Cassette Glass

By [wansimon91-eng](https://github.com/wansimon91-eng). On **Q2 Pod 2.1.2** or later, install **Cassette Glass** once in **Library → App Store → Themes**. Select it in **System settings → Appearance → Theme**, then switch among six translucent glass and acrylic cassettes in **Appearance → Variant**. Smoked Glass is the default. Switch between night and day in **Appearance → Light Mode** (**Off**, **On** or **Auto**) with seven paired accents (**Ice**, **Sky**, **Mist**, **Lavender**, **Steel**, **Teal**, **Aqua**).

On Split Home, **Cassette Glass** starts with a smaller cover above the song title and artist (**Full Cover** off). Switch it in **Appearance → Home Screen → Full Cover** so album art fills the right side instead. Because **Cassette Glass** uses `material glass`, the **Full Cover** switch stays visible even when **Blur** is off, and remembers your choice separately from other themes.

It also uses **raised Liquid Glass controls**, **Classic Modern’s transitions** and **Cover Flow’s popup track panel**. In Cover Flow, tap the middle cover or press Centre to turn it over, then turn the wheel and press Centre to play or Return to close. Now Playing stays **Centred** so album art blur shows cleanly through each translucent shell.

| Screenshot | Variant | Level | Design |
|---|---|---|---|
| <img src="screenshots/tape-glass.png" width="380" alt="Smoked Glass in dark mode, Home and Now Playing"><br><img src="screenshots/tape-glass/light.png" width="380" alt="Smoked Glass in light mode, Home and Now Playing"> | Smoked Glass | 6 | Smoked charcoal translucent shell |
| <img src="screenshots/tape-glass/reeded.png" width="380" alt="Fluted Glass Home and Now Playing"> | Fluted Glass | 6 | Ribbed architectural glass shell |
| <img src="screenshots/tape-glass/y2k.png" width="380" alt="Y2K Crystal Home and Now Playing"> | Y2K Crystal | 6 | Crystal-clear acrylic Y2K shell |
| <img src="screenshots/tape-glass/skeleton.png" width="380" alt="Die-Cast Skeleton Home and Now Playing"> | Die-Cast Skeleton | 6 | Cutaway die-cast frame |
| <img src="screenshots/tape-glass/split.png" width="380" alt="Two-Tone Split Home and Now Playing"> | Two-Tone Split | 6 | Split translucent shell |
| <img src="screenshots/tape-glass/ceramic.png" width="380" alt="Ceramic Guide Home and Now Playing"> | Ceramic Guide | 6 | Precision ceramic-guide shell |

### Unix

On **Q2 Pod 2.0.8** or later, install **Unix** once. Choose **Unix** in **System settings → Appearance → Theme**, then use **Appearance → Variant** to switch between the eleven looks. Summer is the default. An update keeps the selected variant. Older versions of the App Store skip the collection.

| Screenshot | Variant | Level | Design |
|---|---|---|---|
| <img src="screenshots/unix.png" width="380" alt="Summer Home and Now Playing"> | Summer | 5 | Sage title bar, clay player and a miniature ASCII Q2 |
| <img src="screenshots/unix/cumulus.png" width="380" alt="Cumulus Home and Now Playing"> | Cumulus | 5 | Clouds and roses beside a pine-green terminal |
| <img src="screenshots/unix/shore.png" width="380" alt="Shore Home and Now Playing"> | Shore | 5 | Warm grey desktop with six muted colour swatches |
| <img src="screenshots/unix/cirrus.png" width="380" alt="Cirrus Home and Now Playing"> | Cirrus | 5 | Open sky and cyan text on blue charcoal |
| <img src="screenshots/unix/ice.png" width="380" alt="Ice Home and Now Playing"> | Ice | 5 | A tiny nested terminal on a powder-blue desktop |
| <img src="screenshots/unix/foam.png" width="380" alt="Foam Home and Now Playing"> | Foam | 5 | Slate title bar and a breaking wave |
| <img src="screenshots/unix/rose.png" width="380" alt="Rose Home and Now Playing"> | Rose | 5 | Rose-coloured prompt on a white terminal |
| <img src="screenshots/unix/pond.png" width="380" alt="Pond Home and Now Playing"> | Pond | 5 | A pink desktop with a black terminal |
| <img src="screenshots/unix/terrace.png" width="380" alt="Terrace Home and Now Playing"> | Terrace | 5 | Sand-coloured window over a tiled café roof |
| <img src="screenshots/unix/ivy.png" width="380" alt="Ivy Home and Now Playing"> | Ivy | 5 | Pale frames, brick and ivy |
| <img src="screenshots/unix/garden.png" width="380" alt="Garden Home and Now Playing"> | Garden | 5 | Garden wall and a small pastel level meter |

**Summer through Garden** use a single `>` to mark the selected row. The collection uses [a taller arrow on Home](https://github.com/DiamondBond/q2-pod/commit/d4e1ce2a0ac85d2a061b3514ec95c9c928d6b5b2) and keeps the original size in other menus. Older firmware keeps the smaller arrow on Home too. Home and the Library menu keep the wallpaper. Settings, song lists, folders and lyrics use the variant’s solid background colour. Builds before [Q2 Pod's menu background and list arrow options](https://github.com/DiamondBond/q2-pod/commit/73df12b7a36d54fbdae0b7b49d73084a71fce3ca) show right-hand arrows and put the wallpaper behind longer lists too.

For the Unix layout shown here, set **Appearance → Home Screen → Layout** to **Full**. The Q2 remembers the layout for each theme. The screenshots come from QEMU, where playback time stays at zero and audio details are unavailable.

### Cupertino Compact

Select **Cupertino Compact** in **Settings → System → Appearance → Theme**. Open **Appearance → Variant**, choose a look and confirm **Restart**. Both variants work in either mode. Switching Light Mode keeps the variant and needs no restart.

- **Follow Accent** is the default. The menu and Quick Settings use your choice of 16 colours in **Appearance → Accent**. **Accent → Wine** uses white text.
- **Wine** restores the original flat burgundy highlight with pale pink text and a matching arrow. The menu and Quick Settings stay Wine in either mode. **Accent** still changes playback progress and switches.

![Cupertino Compact in dark mode with the Wine variant and Rose progress bar](screenshots/cupertino-32/wine.png)

For earlier firmware, [version 4](https://github.com/DiamondBond/q2-pod-themes/releases/tag/cupertino-32d-4) has all 16 accents.

### Layouts and colours

**Atelier**, **Sorbet**, **Marquee**, **Carbon** and **After** keep Now Playing in the Left layout while selected. For the Home layouts shown here, use **Full**. After shows the track’s format, bit depth or bitrate and sample rate when the player has them. The emulator used for these captures leaves the audio details blank and playback time at zero.

**After** spins your album cover on the CD during playback. Turn on **Reduce Motion** to keep the cover upright. The five pictures on Home and the Library menu were generated for this theme. The headings use [After Serif](themes/after/LICENSE.txt), adapted from Liberation Serif.

**Cupertino Compact** opens Home in **Split**, with album art beside the menu. Its 32 px rows fit nine entries on the Library menu. **Time in Title** starts off. **Cupertino** opens Home at full width with taller rows.

**Appearance → Accent** offers 16 colours in both layouts. Rose (formerly Music), Blue, Indigo, Mint and Graphite keep their places. The other choices are Magenta, Red, Orange, Yellow, Green, Teal, Cyan, Purple, Pink, Wine and Grey. Your choice applies immediately to playback progress and system controls. The menu highlight and Quick Settings follow it unless you choose the [Wine variant](#cupertino-compact).

**Rose** is the default accent. **Accent → Wine** brings back the original burgundy highlight with white lettering. Choose **Magenta** for a stronger contrast between active controls and the dark background.

On first use, **Cupertino Compact** puts the artwork on the **Left** and shows the track number and queue length above it. **Cupertino** starts **Centred**. Updates keep your saved layout. To switch, choose **Appearance → Now Playing → Layout** and reopen Now Playing. For the centred previews, turn off **Coloured Background** and **Fade Buttons**.

**Dial** spins a round album cover inside the dial in **Appearance → Now Playing → Layout → Left**. Turn on **Reduce Motion** to keep the cover upright. **Appearance → Accent** offers Ember, Amber, Teal, Lime, Rose and Ice for bars, switches and sliders. The pointer stays orange.

**CD Noir** spins the album cover like a CD. Light mode has a cream player. **Vinyl Strobe** spins the cover as the label on a record, with an ivory finish in light mode. Set **Appearance → Now Playing → Layout** to **Left** to see the artwork.

**Liquid Disc** keeps the spinning cover centred. Choose from 16 colours in **Appearance → Accent**. Switching to another theme restores your saved Now Playing layout.

Terminus and OLED put the song details on the left and the cover on the right. For this layout, choose **Appearance → Now Playing → Layout → Left**. The quality line shows the audio details the player can read from the track.

OLED 3 and Terminus 3 use the dark startup logo on Q2 Pod 2.0.5 and later, including when Light Mode is on or set to Auto. Your custom boot logo still takes priority.

**Neo** turns on rounded selections and adds thirteen colours to **Accent**. Choose **Light Mode → On** for its light look.

Choose **Appearance → Now Playing → Layout → Left** to see the file format, bit depth and sample rate below the album. For MP3 and AAC, the player shows bitrate in place of bit depth. It skips details it can't read.

The Neo previews use QEMU with the sample FLAC's audio details supplied to the player because the emulator can't play the file.

**Monodeck** is a monochrome retro player, white on black or dark ink on a silver LCD. It has a stepped pixel cover mask, a spinning optical disc, an eight-band peak-hold L/R spectrum meter, [Departure Mono](themes/monodeck/LICENSE.txt) (SIL OFL 1.1) and a 52 px touch target on the progress bar. Switch looks with **Appearance → Light Mode**.

OLED has a plain black status bar. Terminus keeps the thin line beneath it. Both follow your choice in **Appearance → Status Bar → Battery**. Q2 Pod 2.0.4 makes the delete mark visible on the white selection in Search history for both themes.

## Credit

Summer through Garden take their colour palettes and window layouts from the Unix desktop screenshots of [Dylan Araps](https://github.com/dylanaraps/dotfiles). Their wallpapers were generated for the Q2. The player uses your album art.

The first themes are rebuilt from the skins of [Y2 Reborn](https://github.com/SchulzCode/Y2Reborn), the music player for the Innioasis Y2, and keep their names. Their colours come from each skin's `skin.json`, and Y2 Reborn's files are copied where that helps. Y2 Reborn is under the MIT licence: [LICENSES/Y2Reborn-MIT.txt](LICENSES/Y2Reborn-MIT.txt).

## Licences

[LICENSES/](LICENSES) holds Y2 Reborn's MIT notice and the font licences. Noto, Pixelify Sans, Inter, Q2 Grid and Q2 Mono use the SIL Open Font License. Q2 Fixed carries the Hack and Bitstream Vera terms. DejaVu has its own licence. Each theme carries the licences of what it copies in `LICENSE.txt`.

Walkman, Zune, Winamp and Windows XP are trademarks of their owners. These themes are not made or endorsed by them.

## Sending a theme

Send a pull request to this repo with:

- the theme's folder, `themes/<id>/`, as [FORMAT.md](FORMAT.md) says;
- its line in `themes.list`;
- its `LICENSE.txt`, in its folder, if it copies files from another project (Y2 Reborn's files, a font);
- a screenshot, `screenshots/<id>.png`, with a preview of each other [variant](FORMAT.md#level-5) and the [light mode](FORMAT.md#level-6) in `screenshots/<id>/`.

`python3 tools/check.py` must pass. Themes in other people's own repositories are not listed: a theme here is reviewed, and it can't change after the review.

## Tools

- `python3 tools/check.py [--firmware PATH]` checks every theme and `themes.list`: it runs the firmware's own reader on each `theme.txt`, draws every glyph of each font with stb_truetype and decodes each picture with stb_image. PATH is a Q2 Pod checkout, by default `../q2-pod`. The reader is built for this machine as the firmware's host tests build it, and `tools/stbcheck.c` with the headers in `tools/stb`, so it needs a C compiler, binutils and fontTools. `--selftest` checks the checker.
- `python3 tools/pack.py [ID ...]` writes `dist/<id>.zip` for each theme named, or for every theme.
