# Licences

A theme's folder carries the licences of what it copies, as one `LICENSE.txt` ([FORMAT.md](../FORMAT.md#the-folder)). It is made from the files here, each unchanged:

| File | Covers | Source |
|---|---|---|
| `Y2Reborn-MIT.txt` | The themes rebuilt from the skins of [Y2 Reborn](https://github.com/SchulzCode/Y2Reborn), and the pictures copied from them | Y2 Reborn's MIT notice, copied unchanged |
| `Noto-OFL-1.1.txt` | Noto Serif, Noto Sans (Light, Regular, Bold), Noto Sans Mono (Regular, Bold) | SIL Open Font License 1.1, under the copyright line of these fonts' name tables: "Copyright 2022 The Noto Project Authors (https://github.com/notofonts/latin-greek-cyrillic)" |
| `PixelifySans-OFL-1.1.txt` | Pixelify Sans (Regular, Medium) | SIL Open Font License 1.1, under "Copyright 2021 The Pixelify Sans Project Authors (https://github.com/eifetx/Pixelify-Sans)" |
| `Inter-OFL-1.1.txt` | Inter SemiBold, cut to Latin with its tabular digits and a taller line (Dial). OLED uses subsets of [Inter Regular and Medium from q2-coda](https://github.com/312-dev/q2-coda/tree/5a58f5b467ff2d687dbedccc09a0a40af443c768/assets/fonts) with tabular digits and adjusted line metrics. | SIL Open Font License 1.1, as the [Inter 4.1 release](https://github.com/rsms/inter/releases/tag/v4.1) ships it: "Copyright (c) 2016 The Inter Project Authors (https://github.com/rsms/inter)"; no Reserved Font Name |
| `SpaceGrotesk-OFL-1.1.txt` | Space Grotesk. Weights 520 and 700, subset for Atelier. | [Google Fonts](https://github.com/google/fonts/tree/main/ofl/spacegrotesk), SIL Open Font License 1.1 |
| `Nunito-OFL-1.1.txt` | Nunito. Weights 745 and 930, subset with adjusted line metrics for Sorbet. | [Google Fonts](https://github.com/google/fonts/tree/main/ofl/nunito), SIL Open Font License 1.1 |
| `AtkinsonHyperlegible-OFL-1.1.txt` | Atkinson Hyperlegible. Regular and Bold for Marquee. | [Google Fonts](https://github.com/google/fonts/tree/main/ofl/atkinsonhyperlegible), SIL Open Font License 1.1 |
| `Doto-OFL-1.1.txt` | Doto. Weight 900 with round dots, subset with adjusted line metrics for Carbon. | [Google Fonts](https://github.com/google/fonts/tree/main/ofl/doto), SIL Open Font License 1.1 |
| `Terminus-OFL-1.1.txt` | Q2 Grid Regular and Bold in Terminus. Summer, Cumulus and Ivy use Regular. The TrueType outlines follow the 18 px regular and 20 px bold bitmaps of Terminus Font. | SIL Open Font License 1.1 from the `terminus-font` package, copyright 2020 Dimitar Toshkov Zhekov, with the reserved name “Terminus Font”. |
| `Hack-LICENSE.txt` | Q2 Fixed in Shore, Cirrus, Ice, Terrace and Garden. A subset of Hack Regular with layout tables and hinting removed. | The licence bundled with `ttf-hack`, covering Hack and Bitstream Vera, with a note on the renamed subset. |
| `SourceCodePro-OFL-1.1.txt` | Q2 Mono in Foam, Rose and Pond. A subset of Source Code Pro Medium converted to TrueType outlines. | SIL Open Font License 1.1 from `adobe-source-code-pro-fonts`, with a note on the renamed subset. |
| `GUST-FONT-LICENSE.txt` | Q2 Pod Neo in Neo: TeX Gyre Heros Bold 2.004, cut to part of its Latin, Greek and punctuation, its outlines converted to TrueType, and renamed. Its `LICENSE.txt` says what was changed, above this text. | The GUST Font License as [GUST publishes it](https://www.gust.org.pl/projects/e-foundry/licenses/GUST-FONT-LICENSE.txt): the LaTeX Project Public License 1.3c or later, with GUST's request that derived fonts be renamed. Copyright 2006, 2009 B. Jackowski and J. M. Nowacki (on behalf of TeX Users Groups) |
| `DepartureMono-OFL-1.1.txt` | Departure Mono 1.500 in Monodeck, converted to TrueType outlines and subset. | SIL Open Font License 1.1 from the [Departure Mono release](https://github.com/rektdeckard/departure-mono/releases/tag/v1.500), with a note on the changes: "Copyright 2022–2024 Helena Zhang (helenazhang.com)" |
| `DejaVu-LICENSE.txt` | DejaVu Sans Condensed | The DejaVu project's own licence: the Bitstream Vera and Arev terms, with DejaVu's changes in the public domain |

The licence of each font is the one its own name table states. The Noto and Pixelify Sans tables hold the copyright line (name ID 0), "licensed under the SIL Open Font License, Version 1.1" (ID 13) and its address (ID 14). The DejaVu table holds the Bitstream and Tavmjong Bah copyright lines and "DejaVu changes are in public domain" (ID 0), and the full font's ID 13 is the DejaVu licence.

The OFL text is the official one from [openfontlicense.org](https://openfontlicense.org), with the font's copyright line in place of the template's. The DejaVu text is the `LICENSE` file of the DejaVu project's repository.

Y2 Reborn ships a file `Noto-OFL.txt` with its Noto fonts. That file is the Apache 2.0 text, not the OFL, so it is not these fonts' licence and is not copied here.

A font file is not kept here: a theme brings its own copy, with its `LICENSE.txt`.
