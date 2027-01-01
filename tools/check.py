#!/usr/bin/env python3
"""Check every theme in themes/ and themes.list as FORMAT.md says: the lines of each theme.txt and of themes.list, run
through the firmware's own readers; the files of each folder; and, with the libraries the Q2 draws with, every glyph of
each font and every pixel of each picture.

python3 tools/check.py [--firmware PATH] [--selftest]

PATH is a Q2 Pod checkout, by default ../q2-pod beside this repo. Its C is built for this machine into build/fw
the way its host tests build it (test/fw/host.py), so this needs what they need: cc, nm, objcopy, readelf and fontTools.
Fonts and pictures go through tools/stbcheck.c, built into build/stbcheck from the stb_truetype.h and stb_image.h in
tools/stb, with the address sanitizer where cc has it. One line a theme and one for the list; the exit status is 0 only
when all of them pass. A WARNING line after a theme's names what the Q2 takes but draws badly: it leaves the status as
it is."""
import argparse
import ctypes
import io
import logging
import os
import pathlib
import re
import struct
import subprocess
import sys
import zlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
NUMBER = r'(?:0|[1-9][0-9]*)'
WORDS = r'\S+(?: \S+)*'
HEX = r'#[0-9A-Fa-f]{6}'
STYLES = ('icon', 'percent', 'both', 'inside')
# The lines FORMAT.md knows, each with its level. A rule's widget and numbers are left to the firmware's reader
# (Reader.rules).
LINES = [
    (1, rf'name {WORDS}'),
    (1, rf'version {NUMBER}'),
    (1, rf'author {WORDS}'),
    (1, rf'pair {ID.pattern}'),
    (6, rf'bundle {ID.pattern}'),
    (5, rf'variant {ID.pattern} {WORDS}'),
    (1, r'(?i:base (?:minimal|modern|compact))'),
    (1, r'caps (?:bar|home)'),
    (1, rf'accent {HEX}'),
    (1, rf'(?P<tone>accent {HEX} {WORDS})'),
    (1, rf'corners {NUMBER} {NUMBER} {NUMBER}'),
    (1, rf'color bg {HEX}'),
    (1, rf'battery (?:{"|".join(STYLES)})'),
    (1, r'home (?:split|full)'),
    (1, rf'home mark (?:none|prompt|(?:dot|chevron)(?: {HEX})?)'),
    (1, r'list mark none'),
    (1, r'album art inset'),
    (1, r'album header'),
    (1, r'playing (?:left|centred(?: 1\.x)?)'),
    (1, r'playing lock (?:left|centred)'),
    (1, r'playing bar (?:on|off)'),
    (1, r'playing icons (?:keep|slide)'),
    (1, r'playing state (?:on|off)'),
    (1, rf'icon (?:color|mono|{HEX})'),
    (1, r'clock (?:off|on)'),
    (1, r'blur on'),
    (1, r'blur dim [0-9]{1,3}'),
    (1, r'full cover (?:off|on)'),
    (1, r'popup blur on'),
    (1, r'coverflow blur on'),
    (2, r'controls raised'),
    (2, r'material glass'),
    (2, r'transitions classic'),
    (2, r'coverflow popup'),
    (1, r'boot dark'),
    (2, rf'color (?:text|muted|select|select-text|bar|bar-text|line) {HEX}'),
    (2, r'switch stock'),
    (2, r'color raw'),
    (2, r'panel (?:modern|minimal)'),
    (2, rf'panel (?:bg|tile|tile-on|text|accent) {HEX}'),
    (4, r'backdrop menus'),
    (4, rf'cover spin(?: {NUMBER})?'),
    (4, rf'playing slide {NUMBER} {NUMBER} {NUMBER} {NUMBER}'),
    (4, rf'motion cell {NUMBER}'),
    (4, rf'motion [0-3] (?:loop|once|state) {NUMBER}(?: {NUMBER} {NUMBER}){{1,2}}'),
    (4, rf'blink {NUMBER}'),
    (2, rf'fade {NUMBER}'),
    (2, rf'grow {NUMBER}'),
    (1, r'page (?:playing_page|saverscreen_page|home_page)'),
    (1, rf'(?P<rule>(?:hide|move|size|font|text|align|volume) {WORDS})'),
    (2, rf'(?P<rule>color \S+ {HEX})'),  # after the palette lines, let the reader check the widget
]
# Lines a store theme doesn't have, each with the reason. They are taken before LINES: `font regular FILE` would
# otherwise read as a rule on a widget.
GONE = [
    (r'homeart(?: |$)', "homeart shows the Studio's pictures, /Q2Pod/images/artNN.jpg on the card, which a store theme "
                        "can't bring (FORMAT.md, Level 1)"),
    (r'font (?:regular|bold)(?: |$)', 'a font is regular.ttf or bold.ttf in the folder, not a line '
                                      '(FORMAT.md, Level 3)'),
    (r'image(?: |$)', 'a picture is bar.png, select.png, playing.png or backdrop.png in the folder, not a line '
                      '(FORMAT.md, Level 4)'),
    (r'caps(?: |$)(?!(?:bar|home)$)', 'caps is `caps bar` or `caps home`, a line each (FORMAT.md, Level 1)'),
]
PICTURES = ('bar.png', 'select.png', 'select2.png', 'playing.png', 'motion.png', 'backdrop.png',
            'mask.png', 'overlay.png', 'marks.png')
FILES = ('theme.txt', 'regular.ttf', 'bold.ttf', 'LICENSE.txt', *PICTURES)
BAR = {'minimal': 30, 'modern': 30, 'compact': 26}  # the status bar's height (assets/themes/*/theme.xml, tools/ipod.py)
FILE_MAX = 131072  # a font, a picture
SMALL_MAX = 65536  # motion.png, select2.png, marks.png: CT_SMALL_MAX, patch/navigation.h
FOLDER_MAX = 8  # TH_FILES, patch/netupdate.c
LICENSE_MAX = 32768
TEXT_MAX = 16384  # CT_MAX, patch/navigation.h
UNPACK_MAX = 1 << 20  # per folder: TH_UNPACK_MAX, patch/netupdate.c
VERSION_WINDOW = 510  # what the store reads of an installed theme.txt, to tell INSTALLED from UPDATE
PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'


class Reader:
    """The firmware's reader, card_theme_parse (patch/card_theme.c, card_rules.c), built as its host tests build it:
    the whole library, since the reader calls hex, mix and utf8_text and writes st, which other files define."""

    own = None  # where the reader keeps a theme's own accents and its corners, when the firmware has them

    def __init__(self, firmware):
        if not (firmware/'test/fw/host.py').is_file():
            sys.exit(f'No Q2 Pod checkout at {firmware}: give one with --firmware PATH, to run its theme reader')
        # the checkout stays as it is: the Python of its host tests, and what they run, is compiled into build/pyc
        sys.pycache_prefix = os.environ['PYTHONPYCACHEPREFIX'] = str(ROOT/'build/pyc')
        sys.path.insert(0, str(firmware/'test/fw'))
        logging.getLogger('fontTools').setLevel(logging.ERROR)  # its subsetter's notes on the built-in faces
        try:
            import host
            out = ROOT/'build/fw'
            lib = ctypes.CDLL(str(host.build(out)))
            ct = host.offsets(out/'card_theme.o', 'ct')
            self.parse = lib.card_theme__card_theme_parse
            self.used = lib.card_rules_used
            self._valid, self._listed, self._head = lib.valid_id, lib.shelf_themes_read, lib.card_theme_head
            self._sfnt = lib.sfnt_whole
            if not hasattr(lib, 'card_theme_palette') or not hasattr(lib, 'card_theme_modes'):
                sys.exit('Use --firmware with a Q2 Pod checkout that supports level 6 theme bundles')
            self.palette, self.modes = lib.card_theme_palette, lib.card_theme_modes
            self.palette.argtypes = [ctypes.c_char_p, ctypes.c_int]
            self.modes.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
            self._pair = lib.card_theme_pair
            self._pair.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
            base = ctypes.addressof(ctypes.c_char.in_dll(lib, 'card_theme__ct'))
            self.ct = [kind.from_address(base + ct[name])
                       for name, kind in (('accent', ctypes.c_uint), ('bg', ctypes.c_uint), ('battery', ctypes.c_int))]
            sources = ''.join(f.read_text() for f in (firmware/'patch').glob('*.[ch]'))  # CT_MAX is in a header
            self.max = int(re.search(r'#define CT_MAX (\d+)', sources)[1])
            # A theme's own accents and its corners line: firmware that reads neither has none of these
            sizes = [re.search(rf'#define {name} (\d+)', sources) for name in ('CT_ACCENTS', 'CT_ACCENT_NAME')]
            if all(sizes) and all(name in ct for name in ('listed', 'list', 'names', 'round')):
                n, room = (int(m[1]) for m in sizes)
                self.own = (ctypes.c_int.from_address(base + ct['listed']), (ctypes.c_uint * n).from_address(base + ct['list']),
                            (ctypes.c_char * room * n).from_address(base + ct['names']),
                            (ctypes.c_ubyte * 3).from_address(base + ct['round']))
        except (ImportError, OSError, ValueError, AttributeError, KeyError, TypeError, subprocess.CalledProcessError) as e:
            sys.exit(f"Can't build the theme reader of {firmware} as its host tests do (cc, binutils, fontTools): {e!r}")
        self.parse.restype, self.parse.argtypes = ctypes.c_int, [ctypes.c_char_p, ctypes.c_uint]
        self.used.restype = ctypes.c_int
        self._valid.restype, self._valid.argtypes = ctypes.c_int, [ctypes.c_char_p]
        self._head.restype, self._head.argtypes = ctypes.c_int, [ctypes.c_char_p, ctypes.c_uint, ctypes.c_char_p]
        self._listed.restype, self._listed.argtypes = ctypes.c_int, [ctypes.c_char_p, ctypes.c_void_p, ctypes.c_int]
        self._sfnt.restype, self._sfnt.argtypes = ctypes.c_int, [ctypes.c_char_p, ctypes.c_uint]

    def read(self, data):
        """The accent, page colour and battery the reader takes from data (1 << 24 | 0xRRGGBB, 1 + a style; 0 for
        none), or None when it refuses the file whole."""
        if not self.parse(ctypes.create_string_buffer(data), len(data)):
            return None
        return tuple(v.value for v in self.ct)

    def accents(self, data):
        """The theme's own accents the reader lists from data, (name, 1 << 24 | 0xRRGGBB) each, and its corners
        line's (R, X, Y), (0, 0, 0) none; None when the firmware reads neither."""
        if not self.own:
            return None
        self.parse(ctypes.create_string_buffer(data), len(data))
        listed, colours, names, corners = self.own
        return [(names[i].value.decode(), colours[i]) for i in range(listed.value)], tuple(corners)

    def rules(self, data):
        """The pages and pictures data's rules reach, as the firmware's card_rules_used answers after the reader: 0 for
        none."""
        self.parse(ctypes.create_string_buffer(data), len(data))
        return self.used()

    def valid(self, tid):
        """Whether the firmware's valid_id (patch/addon.c) takes tid as a folder's name: lower-case letters, digits and
        hyphens, 15 bytes at most, excluding reserved names (CARD_RESERVED, patch/peq.h)."""
        return bool(self._valid(tid.encode()))

    def pair(self, data):
        """The firmware's partner id and the page's half (1 dark, 2 light), or None."""
        other = ctypes.create_string_buffer(16)
        half = self._pair(data, other)
        return (other.value.decode('ascii'), half) if half else None

    def picks(self, data):
        """Whether the firmware's card_theme_head (patch/card_theme.c) takes data as an installed theme: a whole file
        with a name line card_words accepts and a base that names a built-in theme taking a card theme's colours."""
        return self._head(ctypes.create_string_buffer(data), len(data), ctypes.create_string_buffer(64)) >= 0

    def lists(self, line):
        """Whether the firmware's shelf_themes_read (patch/netupdate.c) takes this themes.list line as a theme."""
        return self._listed(line.encode(), ctypes.create_string_buffer(256), 1) == 1

    def font(self, data):
        """Whether the firmware's sfnt_whole (patch/script.c), its check before it opens a font, takes data."""
        return bool(self._sfnt(ctypes.create_string_buffer(data), len(data)))


_HELPER = ROOT/'build/stbcheck'


def helper():
    """build/stbcheck, built from tools/stbcheck.c when it is missing or older than its source or the stb headers."""
    sources = [ROOT/'tools/stbcheck.c', *(ROOT/'tools/stb').glob('*.h')]
    if not _HELPER.exists() or _HELPER.stat().st_mtime < max(p.stat().st_mtime for p in sources):
        _HELPER.parent.mkdir(exist_ok=True)
        tmp = _HELPER.with_name('stbcheck.new')
        for sanitizer in (['-fsanitize=address'], []):  # the sanitizer reads past a file's end as a fault; plain cc too
            built = subprocess.run(['cc', '-O1', '-g', *sanitizer, '-o', str(tmp), str(sources[0]), '-lm'],
                                   capture_output=True, text=True)
            if built.returncode == 0:
                break
        else:
            sys.exit(f"Can't build tools/stbcheck.c with cc: {built.stderr.strip()[-400:]}")
        os.replace(tmp, _HELPER)
    return _HELPER


def sanitized():
    return b'__asan_init' in helper().read_bytes()


def stb(mode, data):
    """Run stbcheck font or png on data: (the words of its answer, None), or (None, why the library refused it, or
    faulted on it)."""
    try:
        run = subprocess.run([str(helper()), mode], input=data, capture_output=True, timeout=60,
                             env={**os.environ, 'ASAN_OPTIONS': 'detect_leaks=0'})
    except subprocess.TimeoutExpired:
        return None, 'does not finish in 60 s'
    out = run.stdout.decode(errors='replace').strip()
    if run.returncode == 0:
        return out.split(), None
    if run.returncode == 3:
        return None, 'refuses it: ' + out.removeprefix('refused ')
    fault = [line.strip() for line in run.stderr.decode(errors='replace').splitlines() if 'ERROR' in line]
    return None, f'faults on it ({fault[0] if fault else f"exit status {run.returncode}"})'


def sfnt(data):
    """A TrueType file's tables {tag: (offset, length)}, and what is wrong with its directory, or None."""
    n = struct.unpack('>H', data[4:6])[0] if len(data) >= 12 else 0
    if len(data) < 12 + 16*n:
        return {}, 'its table directory runs past the end of the file'
    tables = {}
    for i in range(n):
        tag, _, offset, length = struct.unpack('>4sIII', data[12 + 16*i:28 + 16*i])
        tables[tag.decode('latin-1')] = offset, length
        if offset + length > len(data):
            return tables, f'its {tag.decode("latin-1")!r} table runs past the end of the file'
    return tables, None


def outside_glyf(data, tables):
    """The first glyph whose outline loca puts outside glyf, which stb_truetype reads without a check, or None."""
    (head, _), (maxp, _), (loca, loca_len), (_, glyf_len) = (tables[t] for t in ('head', 'maxp', 'loca', 'glyf'))
    wide = struct.unpack('>h', data[head + 50:head + 52])[0]  # indexToLocFormat
    count = struct.unpack('>H', data[maxp + 4:maxp + 6])[0] + 1
    size = 4 if wide else 2
    if wide not in (0, 1) or loca_len < count*size:
        return f'its loca table does not hold an offset for each of its {count - 1} glyphs'
    offsets = struct.unpack(f'>{count}{"I" if wide else "H"}', data[loca:loca + count*size])
    offsets = [o * (1 if wide else 2) for o in offsets]
    return next((f'glyph {g} lies outside the glyf table' for g in range(count - 1)
                 if offsets[g] > offsets[g + 1] or offsets[g + 1] > glyf_len), None)


def check_font(name, data, reader):
    if data[:4] == b'OTTO':
        return [f'{name} has CFF outlines (OpenType "OTTO"): FORMAT.md takes TrueType outlines only']
    if data[:4] not in (b'\0\1\0\0', b'true'):
        return [f'{name} is not a TrueType font']
    tables, why = sfnt(data)
    if why:
        return [f'{name}: {why}']
    missing = [tag for tag in ('cmap', 'glyf', 'head', 'hhea', 'hmtx', 'loca', 'maxp') if tag not in tables]
    if missing:
        return [f'{name} has no {", ".join(missing)} table' + (' (CFF outlines are refused)'
                                                               if 'glyf' in missing else '')]
    why = outside_glyf(data, tables)
    if why:
        return [f'{name}: {why}']
    got, why = stb('font', data)
    if why:
        return [f'{name}: stb_truetype {why}']
    ascent, descent = int(got[1]), int(got[2])
    ratio = ascent / (ascent - descent)
    if not 0.74 <= ratio <= 0.80:
        return [f'{name}: hhea ascent {ascent} over ascent - descent {ascent - descent} is {ratio:.3f}, '
                'FORMAT.md wants 0.74 to 0.80 (stock is 0.769)']
    if not reader.font(data):
        short = ascent - descent < 256
        return [f"{name}: the firmware's sfnt_whole refuses it: the Q2 draws in its own face instead"
                + (f' (hhea ascent - descent is {ascent - descent} units, under 256)' if short else '')]
    return []


def check_picture(name, data, base):
    if data[:8] != PNG_SIGNATURE or data[12:16] != b'IHDR' or len(data) < 33:
        return [f'{name} is not a PNG']
    w, h, depth, colour, _, _, interlace = struct.unpack('>IIBBBBB', data[16:29])
    bad = []
    if colour == 3:
        bad.append('is a palette PNG: FORMAT.md takes RGB or RGBA')
    elif colour not in (2, 6):
        bad.append(f'has colour type {colour}: FORMAT.md takes RGB or RGBA')
    if depth != 8:
        bad.append(f'has {depth} bits a channel, not 8')
    if interlace:
        bad.append('is interlaced')
    if name == 'bar.png':
        want = f'375 x {BAR.get(base, "the bar height")} on {base or "its base"}'
        ok = w == 375 and h == BAR.get(base, h)
    elif name in ('select.png', 'select2.png'):
        high = 32 if base == 'compact' else 64  # a compact row is 32 px: a taller tile's corners shrink to a third of it
        want, ok = f'3 to 128 wide and 3 to {high} high on {base or "its base"}', 3 <= w <= 128 and 3 <= h <= high
    elif name == 'playing.png':
        want, ok = 'at most 375 x 320', 0 < w <= 375 and 0 < h <= 320
    elif name in ('mask.png', 'overlay.png'):
        want, ok = 'at most 256 x 256', 0 < w <= 256 and 0 < h <= 256
        if name == 'mask.png' and colour != 6:
            bad.append('needs an RGBA alpha mask')
    elif name == 'marks.png':
        want, ok = 'eight square cells up to 48 px each', w == 8*h and 0 < h <= 48
    elif name == 'motion.png':
        want, ok = 'RGBA, at most 256 x 128', colour == 6 and 0 < w <= 256 and 0 < h <= 128
    else:
        want, ok = '375 x 320', (w, h) == (375, 320)
    if not ok:
        bad.append(f'is {w} x {h}, not {want}')
    if bad:  # a picture the header refuses is not decoded: its size could be anything
        return [f'{name} {b}' for b in bad]
    got, why = stb('png', data)
    if why:
        return [f'{name}: stb_image {why}']
    if (int(got[1]), int(got[2])) != (w, h):
        return [f'{name}: stb_image reads {got[1]} x {got[2]}, its header says {w} x {h}']
    if name == 'backdrop.png' and got[3] != '1':
        return [f'{name} has an alpha below 255: a backdrop is opaque']
    return []


def png_size(data):
    """A PNG's width and height from its IHDR, or None for a file that is no PNG."""
    return struct.unpack('>II', data[16:24]) if data[:8] == PNG_SIGNATURE and len(data) >= 24 else None


def check_motion(values, files):
    """The motion lines (FORMAT.md, Motion): each within the bounds the firmware takes, and with its partners: the
    cell and the rows with motion.png over playing.png, each row inside motion.png and each place inside playing.png;
    blink with select2.png, select.png's twin; fade with the two colours it mixes; grow 1 to 16 px."""
    bad = []
    cell = int(values['motion cell']) if 'motion cell' in values else None
    rows = {key: values[key].split(' ') for key in sorted(values) if re.fullmatch(r'motion [0-3]', key)}
    motion, playing = files.get('motion.png'), files.get('playing.png')
    select, select2 = files.get('select.png'), files.get('select2.png')
    if cell is not None and not 8 <= cell <= 48:
        bad.append(f'motion cell {cell} is not 8 to 48')
    for key, (mode, n, *_) in rows.items():
        most = {'once': 9, 'loop': 16, 'state': 2}[mode]
        if not 2 <= int(n) <= most:
            bad.append(f'{key} {mode} has {n} frames, not 2 to {most}')
    if (motion is not None or cell is not None or rows) and (motion is None or cell is None or not rows):
        bad.append('motion.png, a motion cell line and a motion row go together: each is nothing without the others')
    if motion is not None and playing is None:
        bad.append('motion.png without playing.png: its frames are drawn over it')
    size, under = png_size(motion or b''), png_size(playing or b'')
    if 'cover spin' in values and not 25 <= int(values['cover spin']) <= 400:
        bad.append('cover spin needs 25 to 400 ms')
    if 'playing slide' in values:
        x, y, w, h = map(int, values['playing slide'].split())
        if playing is None:
            bad.append('playing slide without playing.png')
        elif under and (not w or not h or x + w > under[0] or y + h > under[1]):
            bad.append(f'playing slide needs a nonempty rectangle inside playing.png ({under[0]} x {under[1]})')
    for key, (mode, n, *xy) in rows.items() if cell else ():
        if size and ((int(key[-1]) + 1)*cell > size[1] or int(n)*cell > size[0]):
            bad.append(f'{key} runs past motion.png ({size[0]} x {size[1]}): {n} frames of {cell} px in row {key[-1]}')
        for x, y in zip(xy[::2], xy[1::2]):
            if under and (int(x) + cell > under[0] or int(y) + cell > under[1]):
                bad.append(f'{key} places a frame at {x} {y}, past playing.png ({under[0]} x {under[1]})')
    if 'fade' in values:
        if not 40 <= int(values['fade']) <= 200:
            bad.append(f"fade {values['fade']} is not 40 to 200")
        if 'color text' not in values or 'color select-text' not in values:
            bad.append('fade without color text and color select-text: it mixes the one into the other')
    if 'grow' in values and not 1 <= int(values['grow']) <= 16:
        bad.append(f"grow {values['grow']} is not 1 to 16")
    if 'blink' in values and not 200 <= int(values['blink']) <= 2000:
        bad.append(f"blink {values['blink']} is not 200 to 2000")
    if ('blink' in values) != (select2 is not None):
        bad.append('blink and select2.png go together: ' + ('no select2.png' if select2 is None else 'no blink line'))
    if select2 is not None and (select is None or png_size(select2) != png_size(select)):
        bad.append('select2.png is drawn in select.png\'s place: ' + ('no select.png' if select is None else
                                                                       'it is not select.png\'s size'))
    return bad


def contrast(a, b):
    """WCAG's contrast of two #rrggbb colours (FORMAT.md, Level 1): each one's relative luminance plus 0.05, the lighter
    over the darker."""
    def luminance(colour):
        def linear(at):
            v = int(colour[at:at + 2], 16)/255
            return v/12.92 if v <= 0.04045 else ((v + 0.055)/1.055)**2.4
        return 0.2126*linear(1) + 0.7152*linear(3) + 0.0722*linear(5)
    light, dark = sorted((luminance(a), luminance(b)), reverse=True)
    return (light + 0.05)/(dark + 0.05)


def setting(data, key):
    """The words of the last `key WORDS` line of a theme.txt's bytes, or None."""
    found = re.findall(rf'^{key} (.*?)\r?$', data.decode('utf-8', 'replace'), re.M)
    return found[-1] if found else None


def own_accents(data):
    """The names of a theme.txt's own accents, its `accent #rrggbb NAME` lines, in order."""
    return re.findall(rf'^accent {HEX} (.*?)\r?$', data.decode('utf-8', 'replace'), re.M)


def committed(tid):
    """themes/<tid>/theme.txt as the last commit has it, or None: a new theme, or no git."""
    try:
        run = subprocess.run(['git', '-C', str(ROOT), 'show', f'HEAD:themes/{tid}/theme.txt'], capture_output=True)
    except OSError:
        return None
    return run.stdout if run.returncode == 0 else None


def check_theme(tid, files, reader, before=None, overlay=0):
    """files: the folder's names, each its bytes (None for a folder); before: its theme.txt in the last commit, if any.
    Its problems, and its name, version and level."""
    bad = [] if ID.fullmatch(tid) else [f'{tid!r} is no id: lower-case letters and digits, words joined by hyphens']
    if len(tid.encode()) > 15:
        bad.append(f'{tid!r} is {len(tid.encode())} bytes, over 15')
    if not bad and not reader.valid(tid):
        bad.append(f"the firmware's valid_id refuses {tid!r}, a reserved name (CARD_RESERVED, patch/peq.h)")
    data = files.get('theme.txt')
    if data is None:
        return bad + ['no theme.txt'], {}
    if len(data) > reader.max:
        bad.append(f"theme.txt is {len(data)} bytes, over the firmware's {reader.max}")
    try:
        text = data.decode('utf-8').removeprefix('﻿')
    except UnicodeDecodeError:
        return bad + ['theme.txt is not UTF-8'], {}
    lines = [line.removesuffix('\r') for line in text.split('\n')]
    while lines and not lines[-1]:  # empty lines after end
        lines.pop()
    if lines[:1] != ['q2theme 1'] or lines[-1:] != ['end']:
        bad.append('theme.txt does not start with "q2theme 1" and end with "end"')
    level, page, values, seen, tones, variants = 1, '', {}, {}, {}, {}
    for n, line in enumerate(lines[1:-1], 2):
        if not line:
            continue
        gone = next((why for pattern, why in GONE if re.match(pattern, line)), None)
        lv, m = next(((lv, m) for lv, p in LINES if (m := re.fullmatch(p, line))), (0, None))
        if gone or not m:
            bad.append(f'line {n}: {line!r} is refused: {gone}' if gone else
                       f'line {n}: {line!r} is no line FORMAT.md knows')
            continue
        level, words = max(level, lv), line.split(' ')
        if overlay and n >= overlay and words[0] in ('name', 'version', 'author', 'base', 'pair', 'bundle', 'variant'):
            bad.append(f'line {n}: only the root can set {words[0]}')
        elif words[0] == 'variant':
            vid, label = line.split(' ', 2)[1:]
            if not reader.valid(vid) or len(vid) > 15:
                bad.append(f'line {n}: invalid variant id {vid!r}')
            if vid in variants or label in variants.values():
                bad.append(f'line {n}: repeated variant id or name')
            if len(label.encode()) > 27 or not reader.picks(f'q2theme 1\nname {label}\nbase compact\nend\n'.encode()):
                bad.append(f'line {n}: invalid variant name {label!r}')
            variants[vid] = label
        elif words[0] == 'page':
            page = line + '\n'
        elif 'rule' in m.re.groupindex:
            if not reader.rules(f'q2theme 1\n{page}{line}\nend\n'.encode()):
                bad.append(f"line {n}: the firmware's reader takes no rule from {line!r}")
        elif 'tone' in m.re.groupindex:  # one of the theme's own accents: a line each, told apart by name
            colour, name = line.split(' ', 2)[1:]
            if name in tones:
                bad.append(f'line {n}: accent {name} again')
            tones[name] = 1 << 24 | int(colour[1:], 16)
        else:
            key = (' '.join(words[:2]) if words[0] in ('color', 'caps', 'motion', 'cover', 'album', 'coverflow')
                   or line.startswith(('home mark ', 'playing lock ', 'playing bar ', 'playing state ', 'playing slide '))
                   or words[0] in ('blur', 'panel') and len(words) == 3 else words[0])
            if line.startswith('playing icons '):
                key = line  # keep and slide are independent flags
            if line == 'cover spin':
                line += ' 33'  # firmware default
            if key in seen and not (seen[key] < overlay <= n):
                bad.append(f'line {n}: {key} again (line {seen[key]})')
            seen[key], values[key] = n, line.split(' ', len(key.split(' ')))[-1]
    for key in ('name', 'version', 'base'):
        if key not in values:
            bad.append(f'no {key} line')
    name = values.get('name', '')
    if len(name) > 24 or len(name.encode()) > 27:
        bad.append(f'name {name!r} is {len(name)} characters and {len(name.encode())} bytes: at most 24 and 27')
    if 'name' in values and 'base' in values and not reader.picks(data):
        bad.append(f"the firmware's card_theme_head takes no theme from theme.txt (name {name!r}, base "
                   f"{values['base']!r}): the Q2 picks no theme without a name line it accepts and a built-in base")
    if len(values.get('version', '').encode()) > 7:
        bad.append(f'version {values["version"]!r} is over 7 bytes')
    start = 0
    for raw in data.split(b'\n'):  # the version line, with its line end, is inside what the store reads
        start += len(raw) + 1
        if raw.removeprefix(b'\xef\xbb\xbf').startswith(b'version '):
            if start > VERSION_WINDOW:
                bad.append(f'the version line ends at byte {start}, past the first {VERSION_WINDOW} the store reads')
            break
    base = values.get('base', '').lower()
    was = before and (setting(before, 'version'), (setting(before, 'base') or '').lower())
    if was and was[0] != values.get('version') and was[1] and base and was[1] != base:
        bad.append(f"version {was[0]} to {values.get('version')} changes base {was[1]} to {base}: a theme keeps its "
                   'base for life, as the Q2 loses a picked theme whose update changes it')
    for fn, body in sorted(files.items()):
        if body is None:
            bad.append(f'{fn}/: a theme holds no folders')
        elif fn not in FILES:
            bad.append(f'{fn} is no file FORMAT.md names' + (' (a screenshot goes in screenshots/<id>.png)'
                                                            if fn.endswith('.png') else ''))
    if len(files) > FOLDER_MAX:
        bad.append(f'the folder holds {len(files)} files, over the {FOLDER_MAX} the Q2 unpacks (TH_FILES)')
    total = sum(len(body) for body in files.values() if body)
    if total > UNPACK_MAX:
        bad.append(f'the folder is {total:,} bytes, over the {UNPACK_MAX:,} the Q2 unpacks (TH_UNPACK_MAX)')
    fonts = [fn for fn in ('regular.ttf', 'bold.ttf') if files.get(fn) is not None]
    pictures = [fn for fn in PICTURES if files.get(fn) is not None]
    level = max(level, 3 if fonts else 0, 4 if pictures else 0)
    for fn in fonts:
        bad += check_font(fn, files[fn], reader)
    for fn in pictures:
        bad += check_picture(fn, files[fn], base)
    if 'backdrop' in values and 'backdrop.png' not in pictures:
        bad.append('backdrop menus without backdrop.png')
    bad += check_motion(values, files)
    licence = files.get('LICENSE.txt')
    if fonts and licence is None:
        bad.append('a theme with a font carries its licence: no LICENSE.txt')
    if licence is not None and b'\0' in licence:
        bad.append('LICENSE.txt holds a NUL')
    if licence is not None:
        try:
            licence.decode('utf-8')
        except UnicodeDecodeError:
            bad.append('LICENSE.txt is not UTF-8')
    got = reader.read(data)
    colour = lambda key: 1 << 24 | int(values[key][1:], 16) if key in values else 0  # noqa: E731
    want = (colour('accent'), colour('color bg'), STYLES.index(values['battery']) + 1 if 'battery' in values else 0)
    if got is None:
        bad.append("the firmware's reader refuses theme.txt")
    elif got != want:
        bad.append(f"the firmware's reader takes accent, page and battery as {got}, not {want}")
    if tones or 'corners' in values:
        own = reader.accents(data)
        corners = tuple(map(int, values['corners'].split())) if 'corners' in values else (0, 0, 0)
        if own is None:
            bad.append("the firmware checked against reads no `accent #rrggbb NAME` or `corners` line: these need a "
                       "q2-pod that has a theme's own accents (--firmware PATH)")
        elif own[0] != list(tones.items()):
            bad.append(f"the firmware's reader lists the theme's own accents as {[name for name, _ in own[0]]}, not "
                       f'{list(tones)}: 16 at most, each name 15 bytes at most')
        elif own[1] != corners:
            bad.append(f"the firmware's reader takes no corners from 'corners {values['corners']}': R is 2 to 32, "
                       'X 0 to 32 and Y 0 to 8')
    warn = []  # what the Q2 draws badly but takes: it does not change the exit status
    if 'blur dim' in values:
        if int(values['blur dim']) > 90:
            bad.append('blur dim needs a percentage from 0 to 90')
        if 'blur' in seen and seen['blur'] < seen['blur dim']:
            warn.append('put blur dim before blur on so older firmware keeps the blur default')
    if 'color select-text' in values and 'color select' in values:
        ink, row = values['color select-text'], values['color select']
        if (ratio := contrast(ink, row)) < 3:
            warn.append(f'color select-text {ink} on color select {row} reads {ratio:.2f}:1, under 3:1: the selected '
                        "row's text and marks are hard to read")
    return bad, {'name': values.get('name'), 'version': values.get('version'), 'level': level, 'warn': warn,
                 'variants': variants}


MODES = ('dark', 'light')


def package_errors(tid, files):
    """The folder rules shared by the checker and the standalone packer."""
    root = files.get('theme.txt') or b''
    bundle = setting(root, 'bundle')
    bad = [] if root else ['missing or empty theme.txt']
    if bundle is not None:
        if bundle != tid or setting(root, 'pair') is not None or setting(root, 'boot') is not None:
            bad.append('bundle must name its own folder and cannot set pair or boot')
        for mode in MODES:
            if not files.get(f'{mode}/theme.txt'):
                bad.append(f'{mode}/theme.txt: missing or empty palette')
    variants = set(re.findall(r'^variant (\S+) ', root.decode('utf-8', 'replace'), re.M))
    groups = {}
    for path, body in files.items():
        parts = path.split('/')
        if len(parts) == 2 and bundle and parts[0] in MODES:
            if parts[1] not in ('theme.txt', *PICTURES):
                bad.append(f'{path}: a mode holds only a palette and pictures')
            elif parts[1] == 'theme.txt' and body and b'end' in body.splitlines():
                bad.append(f'{path}: expected a palette fragment without end')
        elif len(parts) > 1 and (len(parts) != 3 or parts[0] != 'variants' or parts[1] not in variants):
            bad.append(f'{path}: expected variants/<declared id>/<file> or a bundle mode')
        if not body or parts[-1] not in FILES:
            bad.append(f'{path}: expected a theme file')
        elif bundle and path.startswith('variants/') and parts[-1] == 'theme.txt' and setting(body, 'boot') is not None:
            bad.append(f'{path}: a bundle cannot set boot')
        cap = {'theme.txt': TEXT_MAX, 'LICENSE.txt': LICENSE_MAX, 'motion.png': SMALL_MAX, 'select2.png': SMALL_MAX,
               'marks.png': SMALL_MAX}.get(parts[-1], FILE_MAX)
        if len(body or b'') > cap:
            bad.append(f'{path} is {len(body)} bytes, over {cap:,}')
        groups.setdefault('/'.join(parts[:-1]), {})[parts[-1]] = body or b''
    for group, data in groups.items():
        if len(data) > FOLDER_MAX or sum(map(len, data.values())) > UNPACK_MAX:
            bad.append(f'{group or tid}: over {FOLDER_MAX} files or {UNPACK_MAX:,} bytes')
    if bundle:
        for mode in MODES:
            shared = groups.get('', {}).keys() | groups.get(mode, {}).keys()
            for vid in ['', *sorted(variants)]:
                names = shared | groups.get(f'variants/{vid}', {}).keys()
                if len(names) > FOLDER_MAX:
                    bad.append(f'{mode} {vid or tid}: over {FOLDER_MAX} files after merging')
    return bad


def check_collection(tid, files, reader, before):
    """For a bundle, apply each mode before checking the variants over it."""
    bad = package_errors(tid, files)
    root = files.get('theme.txt') or b''
    if setting(root, 'bundle') is None:
        errors, info = check_variants(tid, files, reader, before)
        return bad + errors, info
    if bad:
        return bad, {}
    if not root.rstrip(b'\r\n').endswith(b'\nend'):
        return bad + ['bundle needs a complete root theme.txt'], {}
    common = {key: data for key, data in files.items() if '/' not in key or key.startswith('variants/')}
    texts, info = [], {}
    for half, mode in enumerate(MODES, 1):
        extra = {key.split('/')[1]: data for key, data in files.items() if key.startswith(mode + '/')}
        palette = extra['theme.txt'].removeprefix(b'\xef\xbb\xbf').rstrip(b'\r\n') + b'\n'
        if not reader.palette(palette, half):
            bad.append(f'{mode}/theme.txt: expected only palette colours and one {mode} color bg')
        text = root.rstrip(b'\r\n')[:-3] + palette + b'end\n'
        texts.append(text)
        errors, result = check_variants(tid, {**common, **extra, 'theme.txt': text}, reader, before)
        bad.extend(f'{mode}: {error}' for error in errors)
        if result:
            info = {**result, 'warn': info.get('warn', []) + [f'{mode}: {msg}' for msg in result['warn']]}
    for vid in [None, *info.get('variants', {})]:
        body = files.get(f'variants/{vid}/theme.txt') if vid else None
        views = [text[:-4] + (body or b'').removeprefix(b'\xef\xbb\xbf') + b'\nend\n' for text in texts]
        if not reader.modes(*views):
            bad.append(f'{vid or tid}: modes need opposite pages and the same accent names in order')
    return bad, info


def check_variants(tid, files, reader, before):
    """Check the root and each look as the picker reads it, with missing files inherited individually."""
    root = {key: data for key, data in files.items() if '/' not in key}
    bad, info = check_theme(tid, root, reader, before)
    variants = info.get('variants', {})
    folders = {}
    for path, data in files.items():
        if '/' not in path:
            continue
        parts = path.split('/')
        if len(parts) != 3 or parts[0] != 'variants' or parts[1] not in variants:
            bad.append(f'{path}: expected variants/<declared id>/<file>')
        else:
            folders.setdefault(parts[1], {})[parts[2]] = data
    if not variants:
        return bad, info
    if not 2 <= len(variants) <= 16:
        bad.append('a collection needs 2 to 16 variants')
    if bad:
        return bad, info
    head = root['theme.txt'].rstrip(b'\r\n')[:-3]  # before the final end
    for i, vid in enumerate(variants):
        extra = folders.get(vid, {})
        if i and not (extra.keys() - {'LICENSE.txt'}):
            bad.append(f'variants/{vid}: missing variant files')
            continue
        body = extra.get('theme.txt', b'')
        if 'theme.txt' in extra and not body:
            bad.append(f'variants/{vid}: empty theme.txt')
            continue
        body = body.removeprefix(b'\xef\xbb\xbf').rstrip(b'\r\n')
        if body:
            body += b'\n'
        text = head + body + b'end\n'
        if len(text) + len(f'variant-id {vid}\n') > reader.max:
            bad.append(f'variants/{vid}: combined theme.txt with variant-id exceeds {reader.max} bytes')
        view = {**root, **extra, 'theme.txt': text}
        errors, result = check_theme(tid, view, reader, overlay=head.count(b'\n') + 1)
        bad.extend(f'variants/{vid}: {error}' for error in errors)
        info['warn'].extend(f'variants/{vid}: {msg}' for msg in result.get('warn', []))
    return bad, info


def check_all(themes, listing, reader, before=None):
    """themes: each folder's id and files (check_theme's); listing: themes.list's text; before: each id's theme.txt
    in the last commit. [(what, problems, info)]: each theme's, then the list's."""
    rows, out, list_bad = {}, [], []
    for n, line in enumerate(listing.split('\n'), 1):
        if not line or line.startswith('#'):
            continue
        fields = re.split(' {2,}', line)
        if '\t' in line or len(fields) != 4 or not ID.fullmatch(fields[0]):
            list_bad.append(f'line {n}: {line!r} is not "id  version  level  Name", two or more spaces apart')
        elif fields[0] in rows:
            list_bad.append(f'line {n}: {fields[0]} again')
        elif (len(fields[0].encode()) > 15 or not re.fullmatch(NUMBER, fields[1]) or len(fields[1]) > 7
              or fields[2] not in ('1', '2', '3', '4', '5', '6') or len(fields[3].encode()) > 27):
            list_bad.append(f'line {n}: {line!r}: an id is at most 15 bytes, a version a number of at most 7, a level '
                            '1 to 6 and a name at most 27 bytes')
        else:
            rows[fields[0]] = fields[1:]
            if not reader.lists(line):
                list_bad.append(f'line {n}: {line!r} is a line the Q2 skips: shelf_themes_read refuses its id '
                                "(valid_id: none of the firmware's own card folders), level or name (no control byte)")
    if len(rows) > 32:
        list_bad.append(f'{len(rows)} themes: the firmware reads 32')
    for tid, files in sorted(themes.items()):
        bad, info = check_collection(tid, files, reader, (before or {}).get(tid))
        data = files.get('theme.txt')
        if data and (other := setting(data, 'pair')):
            partner = themes.get(other, {}).get('theme.txt')
            pair = reader.pair(data)
            if not pair or pair[0] != other or other == tid:
                bad.append('pair needs another valid theme id and a color bg line')
            elif not partner or reader.pair(partner) != (tid, 3 - pair[1]):
                bad.append(f'{other} needs a pair {tid} line and the opposite light or dark page colour')
            elif (setting(data, 'base') or '').lower() != (setting(partner, 'base') or '').lower():
                bad.append(f'a pair shares one base with {other}')
            elif own_accents(data) != own_accents(partner):
                bad.append(f"a pair lists the same accents as {other}, by name and in order: one pick is both halves'")
        row = rows.get(tid)
        if row is None:
            bad.append('no line in themes.list')
        elif info:
            has = (info['version'], str(info['level']), info['name'])
            for what, got, want in zip(('version', 'level', 'name'), row, has):
                if got != want:
                    bad.append(f'themes.list has {what} {got!r}, the theme {want!r}')
        out.append((tid, bad, info))
    list_bad += [f'{tid}: no folder themes/{tid}' for tid in rows if tid not in themes]
    return out + [('themes.list', list_bad, {})]


def make_font(ascent=769, descent=-231, glyphs=3):
    """A TrueType font of `glyphs` squares, for the selftest: hhea ascent and descent as given."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    order = ['.notdef', 'A', 'B', 'C'][:glyphs]
    builder = FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder(order)
    builder.setupCharacterMap({65: 'A', 66: 'B'})
    pen = TTGlyphPen(None)
    pen.moveTo((100, 0))
    pen.lineTo((100, 700))
    pen.lineTo((500, 700))
    pen.lineTo((500, 0))
    pen.closePath()
    builder.setupGlyf({name: pen.glyph() for name in order})
    builder.setupHorizontalMetrics({name: (600, 100) for name in order})
    builder.setupHorizontalHeader(ascent=ascent, descent=descent)
    builder.setupNameTable({'familyName': 'Test', 'styleName': 'Regular'})
    builder.setupOS2(sTypoAscender=ascent, sTypoDescender=descent, usWinAscent=ascent, usWinDescent=-descent)
    builder.setupPost()
    out = io.BytesIO()
    builder.save(out)
    return out.getvalue()


def make_png(w, h, colour=6, depth=8, interlace=0, alpha=255, short=0):
    """A PNG for the selftest: a flat colour with the given alpha, and short rows fewer than its header says."""
    def chunk(kind, body):
        return struct.pack('>I', len(body)) + kind + body + struct.pack('>I', zlib.crc32(kind + body))
    channels = {2: 3, 3: 1, 6: 4}.get(colour, 1)
    pixel = bytes([40, 80, 120, alpha][:channels]) if colour != 3 else b'\0'
    pixel = b''.join(bytes([b, b]) for b in pixel) if depth == 16 else pixel
    pixels = zlib.compress((b'\0' + pixel*w)*(h - short))
    palette = chunk(b'PLTE', bytes(3)) if colour == 3 else b''
    return (PNG_SIGNATURE + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, depth, colour, 0, 0, interlace)) + palette
            + chunk(b'IDAT', pixels) + chunk(b'IEND', b''))


def selftest(reader):
    """A theme of each level passes; each rule of FORMAT.md, broken, is refused for its own reason: the lines of
    theme.txt, the folder, a font, a picture, the list."""
    paper = b'q2theme 1\nname Paper\nversion 1\nauthor Y2 Reborn\nbase compact\naccent #161513\ncolor bg #f3efe6\nend\n'
    listing = '# id  version  level  Name\npaper  1  1  Paper\n'
    font, licence = make_font(), b'The SIL Open Font License, Version 1.1\n'

    def problems(files, text=listing, tid='paper', before=None):
        return [p for _, bad, _ in check_all({tid: files}, text, reader, {tid: before}) for p in bad]

    def adding(lines):
        return paper.replace(b'\nend\n', b'\n' + lines + b'\nend\n')

    day = adding(b'pair ink')
    night = paper.replace(b'Paper', b'Ink').replace(b'#f3efe6', b'#111111').replace(b'end\n', b'pair paper\nend\n')
    def pair_problems(other):
        both = {'paper': {'theme.txt': day}, 'ink': {'theme.txt': other}}
        return [p for _, bad, _ in check_all(both, listing + 'ink  1  1  Ink\n', reader) for p in bad]

    assert not pair_problems(night)
    for bad in (night.replace(b'paper', b'else'), night.replace(b'111111', b'ffffff'),
                night.replace(b'compact', b'modern'), night.replace(b'pair paper', b'pair ../paper')):
        assert pair_problems(bad)
    assert problems({'theme.txt': day}) and problems({'theme.txt': adding(b'pair paper')})
    tones = b'\naccent #336699 Blue\naccent #883344 Wine\nend\n'
    day, night = day.replace(b'\nend\n', tones), night.replace(b'\nend\n', tones.replace(b'883344', b'aa3355'))
    assert not pair_problems(night)  # a pair's halves list the same names, each with its own colours
    for bad in (night.replace(b'Wine', b'Rose'), night.replace(b'\naccent #aa3355 Wine', b''),
                night.replace(b'accent #336699 Blue\naccent #aa3355 Wine', b'accent #aa3355 Wine\naccent #336699 Blue')):
        assert any('lists the same accents' in p for p in pair_problems(bad)), pair_problems(bad)

    def level(n):
        return listing.replace('1  1', f'1  {n}')

    def patched(data, tag, at, new):  # data with `new` over the bytes at offset `at` of table `tag`
        offset = sfnt(data)[0][tag][0] + at
        return data[:offset] + new + data[offset + len(new):]

    short = struct.unpack('>h', font[sfnt(font)[0]['head'][0] + 50:][:2])[0] == 0  # loca: half offsets, 16 bits
    pictures = {'bar.png': make_png(375, 26), 'select.png': make_png(12, 32), 'playing.png': make_png(375, 294),
                'backdrop.png': make_png(375, 320, colour=2)}
    with_font = {'theme.txt': paper, 'regular.ttf': font, 'bold.ttf': make_font(ascent=780, descent=-220),
                 'LICENSE.txt': licence}
    moving = {'theme.txt': adding(b'motion cell 22\nmotion 0 loop 6 118 161 233 161'), 'motion.png': make_png(132, 22),
              'playing.png': make_png(375, 294)}
    blinking = {'theme.txt': adding(b'blink 530'), 'select.png': make_png(12, 32), 'select2.png': make_png(12, 32)}
    fading = adding(b'color text #102030\ncolor select-text #c0a080\nfade 120')

    def motion(lines, pictures=None):  # `moving` with other lines, and pictures added, changed or (None) gone
        files = {**moving, 'theme.txt': adding(lines), **(pictures or {})}
        return {k: v for k, v in files.items() if v is not None}
    assert reader.read(b'q2theme 1\naccent #161513\n') is None  # cut short: refused whole
    assert reader.read(paper) == (1 << 24 | 0x161513, 1 << 24 | 0xf3efe6, 0)
    choices = b'variant white White\nvariant ink India Ink'
    collection = {'theme.txt': adding(choices), 'variants/ink/theme.txt': b'color bg #101010\n'}
    shared = paper.split(b'accent #')[0] + b'bundle paper\ntransitions classic\ncoverflow popup\nend\n'
    bundle = {'theme.txt': shared, 'dark/theme.txt': b'color bg #151515\naccent #6688aa Blue\n',
              'light/theme.txt': b'color bg #fffaff\naccent #336699 Blue\n'}
    both = {**bundle, 'theme.txt': shared.replace(b'end\n', choices + b'\nend\n'),
            'variants/ink/theme.txt': b'color select #101010\ncolor select-text #f0f0f0\n'}
    passes = [({'theme.txt': paper}, listing),
              (bundle, level(6)), (both, level(6)),
              ({**bundle, 'dark/bar.png': pictures['bar.png'], 'light/select.png': pictures['select.png']}, level(6)),
              ({'theme.txt': adding(b'transitions classic\ncoverflow popup\ncoverflow blur on')}, level(2)),
              (collection, level(5)),
              ({'theme.txt': adding(choices), 'variants/ink/bar.png': pictures['bar.png']}, level(5)),
              ({**collection, 'variants/white/theme.txt': b'color raw\npanel modern\npanel bg #ffffff\npanel tile #eeeeee'},
               level(5)),
              ({**collection, 'playing.png': pictures['playing.png'],
                'variants/ink/theme.txt': b'playing slide 0 0 1 1'}, level(5)),
              ({'theme.txt': paper.replace(b'Paper', b'mark paper')}, listing.replace('Paper', 'mark paper')),
              ({'theme.txt': adding(b'caps bar\ncaps home\npage playing_page\nhide img_cover\n'
                                    b'font scrlabel_title 20')}, listing),
              ({'theme.txt': adding(b'home full\nclock on\nboot dark')}, listing),
              ({'theme.txt': adding(b'playing centred')}, listing),
              ({'theme.txt': adding(b'playing icons keep\nplaying icons slide\nplaying state off')}, listing),
              ({'theme.txt': adding(b'playing left')}, listing),
              ({'theme.txt': adding(b'playing centred 1.x')}, listing),
              ({'theme.txt': adding(b'page playing_page\nmove label_ipod_quality 194 108')}, listing),  # Q2 Pod's own row
              ({'theme.txt': adding(b'playing lock left\npage playing_page\nmove slide_indicator1 310 172')}, listing),
              ({'theme.txt': adding(b'playing left\nplaying lock centred\nplaying bar off\nplaying icons keep\nvolume beside\n'
                                    b'volume font 0\npage playing_page\nalign scrlabel_title left')}, listing),
              ({'theme.txt': adding(b'playing lock centred\npage playing_page\nsize scroll_lrc 327 160\n'
                                    b'move view_info 24 8\nsize visualizer 327 186')}, listing),
              ({'theme.txt': adding(b'page playing_page\ncolor scroll_lrc #f2f3f5\ncolor view_info #ffffff\n'
                                    b'color visualizer #123456\ncolor scrlabel_title #000000')}, level(2)),
              ({'theme.txt': adding(b'color text #000000')}, level(2)),
              ({'theme.txt': paper.replace(b'base compact', b'base Compact')}, listing),  # matched without case
              (with_font, level(3)),
              ({'theme.txt': paper, **pictures}, level(4)),
              ({'theme.txt': paper, 'backdrop.png': make_png(375, 320, alpha=255)}, level(4)),  # RGBA, every alpha 255
              ({'theme.txt': paper, 'playing.png': make_png(375, 294, alpha=100)}, level(4)),  # playing may have alpha
              ({'theme.txt': paper.replace(b'compact', b'modern'), 'bar.png': make_png(375, 30),
                'select.png': make_png(30, 64)}, level(4)),  # modern's tile may be as high as 64
              (moving, level(4)),
              (motion(b'motion cell 22\nmotion 0 state 2 0 0\ncover spin 53'), level(4)),
              ({'theme.txt': adding(b'cover spin'), 'marks.png': make_png(384, 48),
                'mask.png': make_png(256, 256), 'overlay.png': make_png(192, 180)}, level(4)),
              ({'theme.txt': adding(b'playing slide 374 293 1 1'), **pictures}, level(4)),
              (motion(b'motion cell 8\nmotion 0 once 9 0 0\nmotion 3 loop 16 367 286 0 0',
                      {'motion.png': make_png(128, 32)}),
               level(4)),  # each bound at its end: a place at playing.png's corner, row 3 at motion.png's foot
              (motion(b'motion cell 48\nmotion 0 loop 2 327 246', {'motion.png': make_png(96, 48)}), level(4)),
              ({**moving, **blinking,
                'theme.txt': adding(b'motion cell 22\nmotion 0 loop 6 118 161 233 161\nblink 2000')}, level(4)),
              (blinking, level(4)),
              ({'theme.txt': fading}, level(2)),
              ({'theme.txt': fading.replace(b'fade 120', b'fade 200')}, level(2)),
              ({'theme.txt': adding(b'grow 1')}, level(2)),
              ({'theme.txt': adding(b'switch stock')}, level(2)),
              ({'theme.txt': adding(b'home split\nhome mark dot #1E1C1A')}, listing),
              ({'theme.txt': adding(b'home mark chevron')}, listing),
              ({'theme.txt': adding(b'home mark prompt')}, listing),
              ({'theme.txt': adding(b'home mark none')}, listing),
              ({'theme.txt': adding(b'list mark none')}, listing),
              ({'theme.txt': adding(b'album art inset')}, listing),
              ({'theme.txt': adding(b'album art inset\nalbum header')}, listing),
              ({'theme.txt': adding(b'blur on\npopup blur on\ncoverflow blur on\nfull cover on')}, listing),
              ({'theme.txt': adding(b'blur dim 0')}, listing),
              ({'theme.txt': adding(b'blur dim 90\nblur on')}, listing),
              ({'theme.txt': adding(b'controls raised')}, level(2)),
              ({'theme.txt': adding(b'material glass')}, level(2)),
              ({'theme.txt': adding(b'controls raised\nmaterial glass')}, level(2)),
              ({'theme.txt': adding(b'backdrop menus'), 'backdrop.png': pictures['backdrop.png']}, level(4)),
              ({'theme.txt': adding(b'icon mono')}, listing),
              ({'theme.txt': adding(b'icon color')}, listing),
              ({'theme.txt': adding(b'icon #A0b1C2')}, listing),
              ({'theme.txt': adding(b'accent #5a96de Blue\naccent #D65152 Deep Red')}, listing),
              ({'theme.txt': adding(b'accent #5a96de ' + b'N'*15)}, listing),
              ({'theme.txt': adding(b'\n'.join(b'accent #5a96de Tone %d' % i for i in range(16)))}, listing),
              ({'theme.txt': adding(b'corners 8 8 2')}, listing),
              ({'theme.txt': adding(b'corners 32 0 8')}, listing),
              ({'theme.txt': fading.replace(b'fade 120', b'fade 120\ngrow 16')}, level(2))]
    for files, text in passes:
        assert problems(files, text) == [], problems(files, text)
    two, bumped = listing.replace('paper  1', 'paper  2'), paper.replace(b'version 1', b'version 2')
    for files, text, old in (({'theme.txt': bumped}, two, paper),  # a new version, the same base
                             ({'theme.txt': bumped.replace(b'compact', b'Compact')}, two, paper),  # without case
                             ({'theme.txt': bumped}, two, paper.replace(b'compact', b'Compact')),
                             ({'theme.txt': paper.replace(b'compact', b'modern')}, listing, paper),  # no new version
                             ({'theme.txt': bumped.replace(b'compact', b'modern')}, two, None)):  # a new theme
        assert problems(files, text, 'paper', old) == [], problems(files, text, 'paper', old)
    for lines, warns in ((b'material glass\nblur dim 040\nblur on', 0), (b'material glass\nblur on\nblur dim 40', 1),
                         (b'color select-text #161513\ncolor select #161513', 1),  # the same colour
                         (b'color select-text #ffffff\ncolor select #959595', 1),  # 2.99:1
                         (b'color select-text #ffffff\ncolor select #949494', 0),  # 3.03:1
                         (b'color select-text #161513\ncolor select #f3efe6', 0),
                         (b'color select-text #161513', 0), (b'color select #161513', 0)):  # one of the two
        files = {'theme.txt': adding(lines)}  # a warning is no failure: problems() is empty
        got = [w for _, _, info in check_all({'paper': files}, level(2), reader) for w in info.get('warn', [])]
        assert problems(files, level(2)) == [] and len(got) == warns, (lines, got)
    refused = [
        (bundle, level(5), 'paper', 'themes.list has level'),
        ({**bundle, 'theme.txt': shared.replace(b'bundle paper', b'bundle ink')}, level(6), 'paper', 'own folder'),
        ({**bundle, 'dark/bar.png': pictures['bar.png'] + b'\0' * FILE_MAX}, level(6), 'paper', 'over 131,072'),
        ({**bundle, 'theme.txt': shared.ljust(TEXT_MAX + 1, b'\n')}, level(6), 'paper', 'over 16,384'),
        ({**bundle, 'theme.txt': shared.replace(b'end\n', b'pair ink\nend\n')}, level(6), 'paper', 'cannot set pair'),
        ({**bundle, 'light/theme.txt': b''}, level(6), 'paper', 'missing or empty'),
        ({**bundle, 'light/theme.txt': bundle['dark/theme.txt']}, level(6), 'paper', 'light color bg'),
        ({**bundle, 'dark/theme.txt': bundle['dark/theme.txt'] + b'home split\n'}, level(6), 'paper', 'only palette'),
        ({**bundle, 'light/theme.txt': b'q2theme 1\ncolor bg #ffffff\nend\n'}, level(6), 'paper', 'palette fragment'),
        ({**bundle, **{f'{p}.png': b'x' for p in ('bar', 'playing', 'mask', 'marks', 'select', 'overlay', 'backdrop')},
          'light/motion.png': b'x'}, level(6), 'paper', 'files after merging'),
        ({**bundle, 'light/theme.txt': b'color bg #fffaff\naccent #445566 Sky\n'}, level(6), 'paper', 'same accent'),
        ({**bundle, 'dark/bold.ttf': font}, level(6), 'paper', 'only a palette and pictures'),
        ({**bundle, 'dark/bar.png': b'broken'}, level(6), 'paper', 'bar.png'),
        ({**bundle, 'dark/icons/bar.png': pictures['bar.png']}, level(6), 'paper', 'expected variants'),
        ({**both, 'variants/ink/theme.txt': b'color bg #111111'}, level(6), 'paper', 'opposite pages'),
        ({**both, 'variants/ink/theme.txt': b'bundle other'}, level(6), 'paper', 'only the root'),
        ({**both, 'variants/ink/theme.txt': b'boot dark'}, level(6), 'paper', 'cannot set boot'),
        (collection, level(4), 'paper', 'themes.list has level'),
        ({'theme.txt': adding(choices)}, level(5), 'paper', 'missing variant files'),
        ({'theme.txt': adding(b'variant ink Ink')}, level(5), 'paper', '2 to 16 variants'),
        ({'theme.txt': adding(b'\n'.join(b'variant v%d Name %d' % (i, i) for i in range(17)))}, level(5), 'paper',
         '2 to 16 variants'),
        ({**collection, 'theme.txt': adding(choices + b'\nvariant white Other')}, level(5), 'paper', 'repeated variant'),
        ({**collection, 'theme.txt': adding(choices + b'\nvariant other White')}, level(5), 'paper', 'repeated variant'),
        ({**collection, 'theme.txt': adding(choices + b'\nvariant q2 Other')}, level(5), 'paper', 'invalid variant id'),
        ({**collection, 'theme.txt': adding(choices + b'\nvariant other ' + b'x'*25)}, level(5), 'paper', 'invalid variant name'),
        ({**collection, 'variants/ink/theme.txt': b'base modern'}, level(5), 'paper', 'only the root can set base'),
        ({**collection, 'variants/ink/theme.txt': choices}, level(5), 'paper', 'only the root can set variant'),
        ({**collection, 'variants/ink/theme.txt': b'color bg #222222\ncolor bg #333333'}, level(5), 'paper', 'color bg again'),
        ({**collection, 'variants/ink/theme.txt': b'\n' * reader.max + b'clock on'}, level(5), 'paper', 'with variant-id exceeds'),
        ({**collection, 'variants/ink/theme.txt': b''}, level(5), 'paper', 'empty theme.txt'),
        ({**collection, 'variants/ink/bar.png': make_png(375, 30)}, level(5), 'paper', 'not 375 x 26'),
        ({**collection, 'variants/ink/regular.ttf': font}, level(5), 'paper', 'no LICENSE.txt'),
        ({**collection, 'variants/other/bar.png': b'x'}, level(5), 'paper', 'expected variants/'),
        ({**collection, 'variants/ink/more/file': b'x'}, level(5), 'paper', 'expected variants/'),
        ({'theme.txt': adding(b'material glass\nmaterial glass')}, level(2), 'paper', 'material again'),
        ({'theme.txt': adding(b'material glass extra')}, level(2), 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'blur dim 91')}, listing, 'paper', 'from 0 to 90'),
        ({'theme.txt': adding(b'blur dim -1')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'blur dim 0040')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'blur dim 40 extra')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'blur dim 0\nblur dim 90')}, listing, 'paper', 'blur dim again'),
        ({'theme.txt': adding(b'panel modern\npanel minimal')}, level(2), 'paper', 'panel again'),
        ({'theme.txt': adding(b'panel tile #aaaaaa\npanel tile #ffffff')}, level(2), 'paper', 'panel tile again'),
        # theme.txt and its lines
        ({'theme.txt': paper[:-4]}, listing, 'paper', 'does not start with'),
        ({'theme.txt': paper.replace(b'name Paper', b'name Pa\0per')}, listing, 'paper', 'reader refuses'),
        ({'theme.txt': paper.replace(b'accent #', b'accent  #')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'accent #000000')}, listing, 'paper', 'accent again'),
        ({'theme.txt': adding(b'page playing_page\nhide img_nothing')}, listing, 'paper', 'takes no rule'),
        ({'theme.txt': adding(b'playing lock centre')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'playing icons slide\nplaying icons slide')}, listing, 'paper', 'playing icons slide again'),
        ({'theme.txt': adding(b'playing icons keep\nplaying icons keep')}, listing, 'paper', 'playing icons keep again'),
        ({'theme.txt': adding(b'playing icons sideways')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'playing state off\nplaying state on')}, listing, 'paper', 'playing state again'),
        ({'theme.txt': adding(b'playing bar on\nplaying bar off')}, listing, 'paper', 'playing bar again'),
        ({'theme.txt': adding(b'volume font 7')}, listing, 'paper', 'takes no rule'),
        ({'theme.txt': adding(b'page playing_page\nalign scrlabel_title middle')}, listing, 'paper', 'takes no rule'),
        ({'theme.txt': adding(b'playing centred 1xx')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'playing left\nplaying centred')}, listing, 'paper', 'playing again'),
        ({'theme.txt': adding(b'playing lock left\nplaying lock centred')}, listing, 'paper', 'playing lock again'),
        ({'theme.txt': adding(b'color scroll_lrc #abcdef')}, level(2), 'paper', 'takes no rule'),
        ({'theme.txt': adding(b'page home_page\ncolor view_info #abcdef')}, level(2), 'paper', 'takes no rule'),
        ({'theme.txt': adding(b'page playing_page\ncolor img_cover #abcdef')}, level(2), 'paper', 'takes no rule'),
        ({'theme.txt': adding(b'page playing_page\ncolor visualizer #fff')}, level(2), 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'hide img_cover')}, listing, 'paper', 'takes no rule'),  # before any page line
        ({'theme.txt': adding(b'page playing_page\nhide label_ipod_quality')}, listing, 'paper', 'takes no rule'),  # hidden already
        ({'theme.txt': paper.replace(b'name Paper', b'name ' + b'N'*25)}, listing, 'paper', 'at most 24 and 27'),
        ({'theme.txt': paper.replace(b'name Paper', b'name Pa\x7fper')}, listing, 'paper', 'takes no theme from'),
        ({'theme.txt': paper.replace(b'name Paper', b'name Pa\xef\xbb\xbfper')}, listing, 'paper',
         'takes no theme from'),  # U+FEFF
        ({'theme.txt': paper.replace(b'name Paper', b'name ' + '紙'.encode()*10)}, listing, 'paper',
         'at most 24 and 27'),
        ({'theme.txt': paper.replace(b'version 1\n', b'')}, listing, 'paper', 'no version line'),
        ({'theme.txt': paper.replace(b'version 1', b'version 12345678')}, listing, 'paper', 'over 7 bytes'),
        ({'theme.txt': paper.replace(b'version 1\n', b'').replace(b'Y2 Reborn', b'x'*500 + b'\nversion 1')},
         listing, 'paper', 'ends at byte'),
        ({'theme.txt': paper.replace(b'version 1', b'version 2')}, listing, 'paper', 'themes.list has version'),
        ({'theme.txt': paper.replace(b'version 1', b'version 01')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': paper.replace(b'base compact\n', b'')}, listing, 'paper', 'no base line'),
        ({'theme.txt': bumped.replace(b'compact', b'modern')}, two, 'paper', 'keeps its base for life', paper),
        ({'theme.txt': paper.replace(b'compact', b'classic')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'caps on')}, listing, 'paper', 'caps is `caps bar`'),
        ({'theme.txt': adding(b'caps bar\ncaps bar')}, listing, 'paper', 'caps bar again'),
        ({'theme.txt': adding(b'boot auto')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'home carousel')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'home mark star')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'home mark prompt #1E1C1A')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'list mark none extra')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'backdrop menus')}, level(4), 'paper', 'backdrop menus without backdrop.png'),
        ({'theme.txt': adding(b'home mark none #1E1C1A')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'home mark dot\nhome mark none')}, listing, 'paper', 'home mark again'),
        ({'theme.txt': adding(b'icon #fff')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'icon mono\nicon color')}, listing, 'paper', 'icon again'),
        ({'theme.txt': adding(b'accent #5a96de Blue\naccent #d65152 Blue')}, listing, 'paper', 'accent Blue again'),
        ({'theme.txt': adding(b'accent #5a96de ' + b'N'*16)}, listing, 'paper', "lists the theme's own accents"),
        ({'theme.txt': adding(b'\n'.join(b'accent #5a96de Tone %d' % i for i in range(17)))}, listing, 'paper',
         "lists the theme's own accents"),
        ({'theme.txt': adding(b'accent #5a96de  Blue')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'accent #5a96d Blue')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'corners 1 8 2')}, listing, 'paper', 'takes no corners'),
        ({'theme.txt': adding(b'corners 8 33 2')}, listing, 'paper', 'takes no corners'),
        ({'theme.txt': adding(b'corners 8 8 9')}, listing, 'paper', 'takes no corners'),
        ({'theme.txt': adding(b'corners 8 8')}, listing, 'paper', 'no line FORMAT.md knows'),
        ({'theme.txt': adding(b'corners 8 8 2\ncorners 9 9 2')}, listing, 'paper', 'corners again'),
        ({'theme.txt': adding(b'clock on\nclock off')}, listing, 'paper', 'clock again'),
        ({'theme.txt': adding(b'homeart 10 jgj')}, listing, 'paper', 'artNN.jpg'),
        ({'theme.txt': adding(b'font regular serif.ttf')}, listing, 'paper', 'regular.ttf or bold.ttf'),
        ({'theme.txt': adding(b'font bold bold.ttf')}, listing, 'paper', 'regular.ttf or bold.ttf'),
        ({'theme.txt': adding(b'image bar bar.png')}, listing, 'paper', 'a picture is bar.png'),
        ({'theme.txt': adding(b'color text #000000')}, listing, 'paper', 'themes.list has level'),
        # the id
        ({'theme.txt': paper}, listing, 'Paper', 'is no id'),
        ({'theme.txt': paper}, listing.replace('paper', 'a' * 16), 'a' * 16, 'over 15'),
        ({'theme.txt': paper}, listing.replace('paper', 'q2'), 'q2', 'valid_id refuses'),  # one of CARD_RESERVED
        # the folder
        ({'theme.txt': paper, 'notes.md': b''}, listing, 'paper', 'notes.md is no file'),
        ({'theme.txt': paper, 'screenshot.png': pictures['bar.png']}, listing, 'paper', 'screenshots/<id>.png'),
        ({'theme.txt': paper, 'art': None}, listing, 'paper', 'holds no folders'),
        ({'theme.txt': paper, 'notes.md': b'x' * UNPACK_MAX}, listing, 'paper', 'the Q2 unpacks'),
        ({'theme.txt': paper, 'select.png': pictures['select.png']}, listing, 'paper', 'themes.list has level'),
        ({'theme.txt': paper, 'regular.ttf': font, 'LICENSE.txt': licence}, listing, 'paper', 'themes.list has level'),
        ({k: v for k, v in with_font.items() if k != 'LICENSE.txt'}, level(3), 'paper', 'no LICENSE.txt'),
        ({**with_font, 'LICENSE.txt': b'x' * 32769}, level(3), 'paper', 'over 32,768'),
        ({**with_font, 'LICENSE.txt': b'\xff\xfe'}, level(3), 'paper', 'LICENSE.txt is not UTF-8'),
        # a font
        ({**with_font, 'regular.ttf': b'<html>'}, level(3), 'paper', 'is not a TrueType font'),
        ({**with_font, 'regular.ttf': b'OTTO' + font[4:]}, level(3), 'paper', 'CFF outlines'),
        ({**with_font, 'regular.ttf': font.replace(b'glyf', b'gly2', 1)}, level(3), 'paper', 'no glyf table'),
        ({**with_font, 'regular.ttf': font + b'\0' * FILE_MAX}, level(3), 'paper', 'over 131,072'),
        ({**with_font, 'regular.ttf': font[:200]}, level(3), 'paper', 'runs past the end'),
        ({**with_font, 'regular.ttf': make_font(ascent=900, descent=-100)}, level(3), 'paper', 'is 0.900'),
        ({**with_font, 'regular.ttf': make_font(ascent=600, descent=-400)}, level(3), 'paper', 'is 0.600'),
        ({**with_font, 'regular.ttf': make_font(ascent=77, descent=-23)}, level(3), 'paper', 'sfnt_whole refuses'),
        ({**with_font, 'regular.ttf': patched(font, 'maxp', 4, b'\x00\x01')}, level(3), 'paper', 'past its 1 glyphs'),
        ({**with_font, 'bold.ttf': patched(font, 'loca', 2 if short else 4, b'\x7f\xff')}, level(3), 'paper',
         'lies outside the glyf'),
        # a picture
        ({'theme.txt': paper, 'bar.png': b'GIF89a'}, level(4), 'paper', 'is not a PNG'),
        ({'theme.txt': paper, 'bar.png': make_png(375, 26, colour=3)}, level(4), 'paper', 'palette PNG'),
        ({'theme.txt': paper, 'bar.png': make_png(375, 26, colour=0)}, level(4), 'paper', 'colour type 0'),
        ({'theme.txt': paper, 'bar.png': make_png(375, 26, depth=16)}, level(4), 'paper', '16 bits a channel'),
        ({'theme.txt': paper, 'bar.png': make_png(375, 26, interlace=1)}, level(4), 'paper', 'is interlaced'),
        ({'theme.txt': paper, 'bar.png': make_png(375, 26) + b'\0' * FILE_MAX}, level(4), 'paper', 'over 131,072'),
        ({'theme.txt': paper, 'bar.png': make_png(375, 30)}, level(4), 'paper', 'not 375 x 26 on compact'),
        ({'theme.txt': paper, 'bar.png': make_png(374, 26)}, level(4), 'paper', 'not 375 x 26 on compact'),
        ({'theme.txt': paper, 'select.png': make_png(129, 32)}, level(4), 'paper', 'not 3 to 128 wide'),
        ({'theme.txt': paper, 'select.png': make_png(2, 32)}, level(4), 'paper', 'not 3 to 128 wide'),
        ({'theme.txt': paper, 'select.png': make_png(12, 65)}, level(4), 'paper', 'not 3 to 128 wide'),
        ({'theme.txt': paper, 'select.png': make_png(12, 33)}, level(4), 'paper', 'to 32 high on compact'),
        ({'theme.txt': paper, 'playing.png': make_png(376, 320)}, level(4), 'paper', 'not at most 375 x 320'),
        ({'theme.txt': paper, 'playing.png': make_png(375, 321)}, level(4), 'paper', 'not at most 375 x 320'),
        ({'theme.txt': paper, 'backdrop.png': make_png(375, 319)}, level(4), 'paper', 'not 375 x 320'),
        ({'theme.txt': paper, 'backdrop.png': make_png(375, 320, alpha=254)}, level(4), 'paper', 'alpha below 255'),
        ({'theme.txt': paper, 'bar.png': make_png(375, 26, short=2)}, level(4), 'paper', 'stb_image refuses'),
        # the list
        ({'theme.txt': paper}, listing + 'paper  1  1  Paper\n', 'paper', 'paper again'),
        ({'theme.txt': paper}, 'paper\t1\t1\tPaper\n', 'paper', 'two or more spaces apart'),
        ({'theme.txt': paper}, 'paper 1 1 Paper\n', 'paper', 'two or more spaces apart'),
        ({'theme.txt': paper}, listing + 'ghost  1  1  Ghost\n', 'paper', 'no folder themes/ghost'),
        ({'theme.txt': paper}, '', 'paper', 'no line in themes.list'),
        ({'theme.txt': paper}, listing.replace('Paper', 'N' * 28), 'paper', 'a name at most 27 bytes'),
        ({'theme.txt': paper}, listing.replace('1  1', '1  7'), 'paper', 'a level 1 to 6'),
        ({'theme.txt': paper}, listing.replace('1  1', '12345678  1'), 'paper', 'a version a number of at most 7'),
        ({'theme.txt': paper}, listing + 'coverflow  1  1  Cover Flow\n', 'paper', 'a line the Q2 skips'),
        ({'theme.txt': paper}, listing.replace('Paper', 'Pa\x01per'), 'paper', 'a line the Q2 skips'),
        ({'theme.txt': adding(b'cover spin 24')}, level(4), 'paper', '25 to 400'),
        ({'theme.txt': adding(b'cover spin 401')}, level(4), 'paper', '25 to 400'),
        (motion(b'motion cell 22\nmotion 0 state 3 0 0'), level(4), 'paper', 'state has 3 frames'),
        ({'theme.txt': paper, 'mask.png': make_png(42, 42, colour=2)}, level(4), 'paper', 'RGBA alpha mask'),
        ({'theme.txt': paper, 'overlay.png': make_png(257, 42)}, level(4), 'paper', 'at most 256'),
        ({'theme.txt': paper, 'marks.png': make_png(35, 35)}, level(4), 'paper', 'eight square'),
        # motion: each line's bounds, its partners and the two smaller pictures
        ({'theme.txt': adding(b'playing slide 0 0 375 1')}, level(4), 'paper', 'without playing.png'),
        ({'theme.txt': adding(b'playing slide 0 0 0 1'), **pictures}, level(4), 'paper', 'nonempty rectangle'),
        ({'theme.txt': adding(b'playing slide 1 0 375 1'), **pictures}, level(4), 'paper', 'inside playing.png'),
        (motion(b'motion cell 7\nmotion 0 loop 6 118 161'), level(4), 'paper', 'motion cell 7 is not 8 to 48'),
        (motion(b'motion cell 49\nmotion 0 loop 2 0 0', {'motion.png': make_png(98, 49)}), level(4), 'paper',
         'motion cell 49 is not 8 to 48'),
        (motion(b'motion cell 22\nmotion 0 loop 1 0 0'), level(4), 'paper', 'not 2 to 16'),
        (motion(b'motion cell 8\nmotion 0 loop 17 0 0', {'motion.png': make_png(136, 8)}), level(4), 'paper',
         'not 2 to 16'),
        (motion(b'motion cell 22\nmotion 0 once 10 0 0', {'motion.png': make_png(220, 22)}), level(4), 'paper',
         'not 2 to 9'),
        (motion(b'motion cell 22\nmotion 4 loop 2 0 0'), level(4), 'paper', 'no line FORMAT.md knows'),
        (motion(b'motion cell 22\nmotion 0 loop 2 0 0 22 0 44 0'), level(4), 'paper', 'no line FORMAT.md knows'),
        (motion(b'motion cell 22\nmotion 0 loop 2 -1 0'), level(4), 'paper', 'no line FORMAT.md knows'),
        (motion(b'motion cell 22\nmotion 0 loop 2 0 0\nmotion 0 loop 3 0 0'), level(4), 'paper', 'motion 0 again'),
        (motion(b'motion cell 22\nmotion cell 22\nmotion 0 loop 2 0 0'), level(4), 'paper', 'motion cell again'),
        (motion(b'motion cell 22\nmotion 1 loop 2 0 0'), level(4), 'paper', 'runs past motion.png'),
        (motion(b'motion cell 22\nmotion 0 loop 7 0 0'), level(4), 'paper', 'runs past motion.png'),
        (motion(b'motion cell 22\nmotion 0 loop 6 354 0'), level(4), 'paper', 'past playing.png'),
        (motion(b'motion cell 22\nmotion 0 loop 6 0 0 0 273'), level(4), 'paper', 'past playing.png'),
        (motion(b'motion cell 22\nmotion 0 loop 6 118 161', {'playing.png': make_png(139, 183)}), level(4), 'paper',
         'past playing.png'),  # X, Y count in playing.png's own pixels
        (motion(b'motion 0 loop 6 118 161'), level(4), 'paper', 'go together'),  # no cell line
        (motion(b'motion cell 22'), level(4), 'paper', 'go together'),  # no row
        (motion(b''), level(4), 'paper', 'go together'),  # motion.png alone
        (motion(b'motion cell 22\nmotion 0 loop 6 118 161', {'motion.png': None}), level(4), 'paper', 'go together'),
        (motion(b'motion cell 22\nmotion 0 loop 6 118 161', {'playing.png': None}), level(4), 'paper',
         'without playing.png'),
        (motion(b'motion cell 22\nmotion 0 loop 6 118 161', {'motion.png': make_png(132, 22, colour=2)}), level(4),
         'paper', 'not RGBA, at most 256 x 128'),
        (motion(b'motion cell 22\nmotion 0 loop 6 118 161', {'motion.png': make_png(257, 22)}), level(4), 'paper',
         'not RGBA, at most 256 x 128'),
        (motion(b'motion cell 22\nmotion 0 loop 6 118 161', {'motion.png': make_png(132, 22) + b'\0' * SMALL_MAX}),
         level(4), 'paper', 'over 65,536'),
        (motion(b'motion cell 22\nmotion 0 loop 6 118 161\nmotion 1 loop 2 0 0'), listing, 'paper',
         'themes.list has level'),
        ({'theme.txt': fading.replace(b'fade 120', b'fade 39')}, level(2), 'paper', 'fade 39 is not 40 to 200'),
        ({'theme.txt': fading.replace(b'fade 120', b'fade 201')}, level(2), 'paper', 'fade 201 is not 40 to 200'),
        ({'theme.txt': adding(b'color text #102030\nfade 120')}, level(2), 'paper', 'without color text and'),
        ({'theme.txt': adding(b'grow 0')}, level(2), 'paper', 'grow 0 is not 1 to 16'),
        ({'theme.txt': adding(b'grow 17')}, level(2), 'paper', 'grow 17 is not 1 to 16'),
        ({'theme.txt': adding(b'color select-text #c0a080\nfade 120')}, level(2), 'paper', 'without color text and'),
        ({'theme.txt': fading}, listing, 'paper', 'themes.list has level'),
        ({**blinking, 'theme.txt': adding(b'blink 199')}, level(4), 'paper', 'blink 199 is not 200 to 2000'),
        ({**blinking, 'theme.txt': adding(b'blink 2001')}, level(4), 'paper', 'blink 2001 is not 200 to 2000'),
        ({**blinking, 'theme.txt': paper}, level(4), 'paper', 'no blink line'),
        ({k: v for k, v in blinking.items() if k != 'select2.png'}, level(4), 'paper', 'no select2.png'),
        ({k: v for k, v in blinking.items() if k != 'select.png'}, level(4), 'paper', 'no select.png'),
        ({**blinking, 'select2.png': make_png(13, 32)}, level(4), 'paper', "not select.png's size"),
        ({**blinking, 'select2.png': make_png(12, 32) + b'\0' * SMALL_MAX}, level(4), 'paper', 'over 65,536'),
        ({**blinking, 'select2.png': make_png(2, 32)}, level(4), 'paper', 'not 3 to 128 wide'),
        ({**with_font, **pictures, **blinking, 'theme.txt': adding(b'blink 530'), 'motion.png': make_png(22, 22)},
         level(4), 'paper', 'over the 8 the Q2 unpacks'),  # 10 files
        ({**with_font, **blinking, 'theme.txt': adding(b'blink 530'), 'bar.png': pictures['bar.png'],
          'playing.png': pictures['playing.png'], 'backdrop.png': pictures['backdrop.png']},
         level(4), 'paper', 'holds 9 files, over the 8'),
    ]
    faulty = {**with_font, 'regular.ttf': patched(font, 'glyf', 0, b'\x70\x00')}  # 28672 contours in the first glyph
    if sanitized():  # the fault is a read past the font's end: the sanitizer finds it
        refused.append((faulty, level(3), 'paper', 'faults on it'))
    for files, text, tid, reason, *old in refused:
        found = problems(files, text, tid, *old)
        assert any(reason in p for p in found), (reason, found)
    print(f'selftest: ok, {len(passes)} passed and {len(refused)} refused as they should be'
          + ('' if sanitized() else '; the glyph fault case needs cc with -fsanitize=address, not run'))
    return 0


def theme_files(folder):
    """Preserve unexpected folders and symlinks as invalid entries for check_theme."""
    files = {}
    if folder.is_dir() and not folder.is_symlink():
        for f in folder.rglob('*'):
            known = f.parent == folder and f.name in ('variants', *MODES) or f.parent == folder/'variants'
            if known and not f.is_symlink() and f.is_dir() and any(f.iterdir()):
                continue
            files[f.relative_to(folder).as_posix()] = f.read_bytes() if not f.is_symlink() and f.is_file() else None
    return files


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--firmware', type=pathlib.Path, default=ROOT.parent/'q2-pod', help='a Q2 Pod checkout')
    ap.add_argument('--selftest', action='store_true', help='check the checker')
    args = ap.parse_args()
    os.environ['TMPDIR'] = str(ROOT/'build/tmp')  # cc's files and every other scratch file stay under build/
    (ROOT/'build/tmp').mkdir(parents=True, exist_ok=True)
    reader = Reader(args.firmware)
    if args.selftest:
        return selftest(reader)
    themes = {p.name: theme_files(p) for p in (ROOT/'themes').iterdir()}
    results = check_all(themes, (ROOT/'themes.list').read_text(encoding='utf-8'), reader,
                        {tid: committed(tid) for tid in themes})
    for what, bad, info in results:
        print(f'{what}: ' + (f'FAIL: {"; ".join(bad)}' if bad else f'ok, level {info["level"]}' if info else 'ok'))
        for line in info.get('warn', []):
            print(f'{what}: WARNING: {line}')
    return 1 if any(bad for _, bad, _ in results) else 0


if __name__ == '__main__':
    sys.exit(main())
