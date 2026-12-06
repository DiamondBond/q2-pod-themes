#!/usr/bin/env python3
"""Check every theme in themes/ and themes.list as FORMAT.md says, running the firmware's own reader on each theme.txt.

python3 tools/check.py [--firmware PATH] [--selftest]

PATH is a Q2 Pod checkout, by default ../q2-pod beside this repo. Its C is built for this machine into build/fw
the way its host tests build it (test/fw/host.py), so this needs what they need: cc, nm, objcopy, readelf and fontTools.
One line a theme and one for the list; the exit status is 0 only when all of them pass."""
import argparse
import ctypes
import logging
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
NUMBER = r'(?:0|[1-9][0-9]*)'
WORDS = r'\S+(?: \S+)*'
HEX = r'#[0-9A-Fa-f]{6}'
STYLES = ('icon', 'percent', 'both', 'inside')
# The lines FORMAT.md knows, each with its level. The first match wins, so `font regular|bold FILE` is taken before the
# rules' `font W PX`. A rule's widget and numbers are left to the firmware's reader (Reader.rules).
LINES = [
    (1, rf'name {WORDS}'),
    (1, rf'version {NUMBER}'),
    (1, rf'author {WORDS}'),
    (1, r'base (?:minimal|modern|compact)'),
    (1, r'caps on'),
    (1, rf'accent {HEX}'),
    (1, rf'color bg {HEX}'),
    (1, rf'battery (?:{"|".join(STYLES)})'),
    (2, rf'color (?:text|muted|select|select-text|bar|bar-text|line) {HEX}'),
    (3, r'font (?:regular|bold) (?P<file>[^\s/]+\.ttf)'),
    (4, r'image (?:backdrop|bar|playing) (?P<file>[^\s/]+\.(?:png|jpg))'),
    (4, rf'image select (?P<file>[^\s/]+\.(?:png|jpg))(?: {NUMBER}){{4}}'),
    (1, r'page (?:playing_page|saverscreen_page|home_page)'),
    (1, rf'(?P<rule>(?:hide|move|size|font|text|homeart) {WORDS})'),
]
MAGIC = {'.ttf': (b'\0\1\0\0', b'true'), '.png': (b'\x89PNG\r\n\x1a\n',), '.jpg': (b'\xff\xd8\xff',)}


class Reader:
    """The firmware's reader, card_theme_parse (patch/card_theme.c, card_rules.c), built as its host tests build it:
    the whole library, since the reader calls hex, mix and utf8_text and writes st, which other files define."""

    def __init__(self, firmware):
        if not (firmware/'test/fw/host.py').is_file():
            sys.exit(f'No Q2 Pod checkout at {firmware}: give one with --firmware PATH, to run its theme reader')
        sys.dont_write_bytecode = True  # the checkout stays as it is
        sys.path.insert(0, str(firmware/'test/fw'))
        logging.getLogger('fontTools').setLevel(logging.ERROR)  # its subsetter's notes on the built-in faces
        try:
            import host
            out = ROOT/'build/fw'
            lib = ctypes.CDLL(str(host.build(out)))
            ct = host.offsets(out/'card_theme.o', 'ct')
            self.parse = lib.card_theme__card_theme_parse
            self.used = lib.card_rules_used
            base = ctypes.addressof(ctypes.c_char.in_dll(lib, 'card_theme__ct'))
            self.ct = [kind.from_address(base + ct[name])
                       for name, kind in (('accent', ctypes.c_uint), ('bg', ctypes.c_uint), ('battery', ctypes.c_int))]
            self.max = int(re.search(r'#define CT_MAX (\d+)', (firmware/'patch/card_theme.c').read_text())[1])
        except (ImportError, OSError, ValueError, AttributeError, KeyError, TypeError, subprocess.CalledProcessError) as e:
            sys.exit(f"Can't build the theme reader of {firmware} as its host tests do (cc, binutils, fontTools): {e!r}")
        self.parse.restype, self.parse.argtypes = ctypes.c_int, [ctypes.c_char_p, ctypes.c_uint]
        self.used.restype = ctypes.c_int

    def read(self, data):
        """The accent, page colour and battery the reader takes from data (1 << 24 | 0xRRGGBB, 1 + a style; 0 for
        none), or None when it refuses the file whole."""
        if not self.parse(ctypes.create_string_buffer(data), len(data)):
            return None
        return tuple(v.value for v in self.ct)

    def rules(self, data):
        """The pages and pictures data's rules reach, as the firmware's card_rules_used answers after the reader: 0 for
        none."""
        self.parse(ctypes.create_string_buffer(data), len(data))
        return self.used()


def check_theme(tid, files, reader):
    """files: the folder's names, each its bytes (None for a folder). Its problems, and its name, version and level."""
    bad = [] if ID.fullmatch(tid) else [f'{tid!r} is no id: lower-case letters and digits, words joined by hyphens']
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
    level, page, values, seen, named = 1, '', {}, {}, {}
    for n, line in enumerate(lines[1:-1], 2):
        if not line:
            continue
        lv, m = next(((lv, m) for lv, p in LINES if (m := re.fullmatch(p, line))), (0, None))
        if not m:
            bad.append(f'line {n}: {line!r} is no line FORMAT.md knows')
            continue
        level, words = max(level, lv), line.split(' ')
        if words[0] == 'page':
            page = line + '\n'
        elif 'rule' in m.re.groupindex:
            if not reader.rules(f'q2theme 1\n{page}{line}\nend\n'.encode()):
                bad.append(f"line {n}: the firmware's reader takes no rule from {line!r}")
        else:
            key = ' '.join(words[:2]) if words[0] in ('color', 'font', 'image') else words[0]
            if key in seen:
                bad.append(f'line {n}: {key} again (line {seen[key]})')
            seen[key], values[key] = n, line.split(' ', len(key.split(' ')))[-1]
            if 'file' in m.re.groupindex:
                named[m['file']] = n
    bad += [f'no {key} line' for key in ('name', 'version') if key not in values]
    for name, n in named.items():
        if name not in files:
            bad.append(f'line {n}: no {name} in the folder')
        elif not (files[name] or b'').startswith(MAGIC[pathlib.PurePath(name).suffix]):
            bad.append(f'{name} is not a {pathlib.PurePath(name).suffix} file')
    for name, body in sorted(files.items()):
        if body is None:
            bad.append(f'{name}/: a theme holds no folders')
        elif name not in ('theme.txt', 'screenshot.png', *named) and not name.endswith('.txt'):
            bad.append(f'{name} is no file a line names, licence (.txt) or screenshot.png')
    got = reader.read(data)
    colour = lambda key: 1 << 24 | int(values[key][1:], 16) if key in values else 0  # noqa: E731
    want = (colour('accent'), colour('color bg'), STYLES.index(values['battery']) + 1 if 'battery' in values else 0)
    if got is None:
        bad.append("the firmware's reader refuses theme.txt")
    elif got != want:
        bad.append(f"the firmware's reader takes accent, page and battery as {got}, not {want}")
    return bad, {'name': values.get('name'), 'version': values.get('version'), 'level': level}


def check_all(themes, listing, reader):
    """themes: each folder's id and files (check_theme's); listing: themes.list's text. [(what, problems, info)]: each
    theme's, then the list's."""
    rows, out, list_bad = {}, [], []
    for n, line in enumerate(listing.split('\n'), 1):
        if not line or line.startswith('#'):
            continue
        fields = re.split(' {2,}', line)
        if '\t' in line or len(fields) != 4 or not ID.fullmatch(fields[0]):
            list_bad.append(f'line {n}: {line!r} is not "id  version  level  Name", two or more spaces apart')
        elif fields[0] in rows:
            list_bad.append(f'line {n}: {fields[0]} again')
        else:
            rows[fields[0]] = fields[1:]
    if len(rows) > 32:
        list_bad.append(f'{len(rows)} themes: the firmware reads 32')
    for tid, files in sorted(themes.items()):
        bad, info = check_theme(tid, files, reader)
        row, has = rows.get(tid), info and [info['version'], str(info['level']), info['name']]
        if row is None:
            bad.append('no line in themes.list')
        elif has and row != has:
            bad.append(f'themes.list has {"  ".join(row)!r}, the theme {"  ".join(map(str, has))!r}')
        out.append((tid, bad, info))
    list_bad += [f'{tid}: no folder themes/{tid}' for tid in rows if tid not in themes]
    return out + [('themes.list', list_bad, {})]


def selftest(reader):
    """A level 1 theme passes; a broken theme, a broken list line and a theme the list misstates are each refused, for
    their own reason."""
    paper = b'q2theme 1\nname Paper\nversion 1\nauthor Y2 Reborn\nbase compact\naccent #161513\ncolor bg #f3efe6\nend\n'
    listing = '# id  version  level  Name\npaper  1  1  Paper\n'

    def problems(files, listing=listing, tid='paper'):
        return [p for _, bad, _ in check_all({tid: files}, listing, reader) for p in bad]

    def adding(lines):
        return paper.replace(b'\nend\n', b'\n' + lines + b'\nend\n')

    assert reader.read(b'q2theme 1\naccent #161513\n') is None  # cut short: refused whole
    assert reader.read(paper) == (1 << 24 | 0x161513, 1 << 24 | 0xf3efe6, 0)
    passes = [({'theme.txt': paper}, listing),
              ({'theme.txt': adding(b'page playing_page\nhide img_cover\nhomeart 10 jgj')}, listing),
              ({'theme.txt': adding(b'color text #000000')}, listing.replace('1  1', '1  2'))]
    for files, text in passes:
        assert problems(files, text) == [], problems(files, text)
    refused = [({'theme.txt': paper[:-4]}, listing, 'paper', 'does not start with'),
               ({'theme.txt': paper.replace(b'name Paper', b'name Pa\0per')}, listing, 'paper', 'reader refuses'),
               ({'theme.txt': paper.replace(b'accent #', b'accent  #')}, listing, 'paper', 'no line FORMAT.md knows'),
               ({'theme.txt': adding(b'accent #000000')}, listing, 'paper', 'accent again'),
               ({'theme.txt': adding(b'page playing_page\nhide img_nothing')}, listing, 'paper', 'takes no rule'),
               ({'theme.txt': adding(b'hide img_cover')}, listing, 'paper', 'takes no rule'),  # before any page line
               ({'theme.txt': adding(b'font regular serif.ttf')}, listing, 'paper', 'no serif.ttf in the folder'),
               ({'theme.txt': adding(b'font regular serif.ttf'), 'serif.ttf': b'<html>'}, listing, 'paper',
                'not a .ttf file'),
               ({'theme.txt': paper, 'notes.md': b''}, listing, 'paper', 'notes.md is no file'),
               ({'theme.txt': paper, 'art': None}, listing, 'paper', 'holds no folders'),
               ({'theme.txt': paper.replace(b'version 1', b'version 2')}, listing, 'paper', 'themes.list has'),
               ({'theme.txt': adding(b'color text #000000')}, listing, 'paper', 'themes.list has'),  # level 2
               ({'theme.txt': paper}, listing, 'Paper', 'is no id'),
               ({'theme.txt': paper}, listing + 'paper  1  1  Paper\n', 'paper', 'paper again'),
               ({'theme.txt': paper}, 'paper\t1\t1\tPaper\n', 'paper', 'two or more spaces apart'),
               ({'theme.txt': paper}, 'paper 1 1 Paper\n', 'paper', 'two or more spaces apart'),
               ({'theme.txt': paper}, listing + 'neon  1  1  Neon Night\n', 'paper', 'no folder themes/neon'),
               ({'theme.txt': paper}, '', 'paper', 'no line in themes.list')]
    for files, text, tid, reason in refused:
        found = problems(files, text, tid)
        assert any(reason in p for p in found), (reason, found)
    print(f'selftest: ok, {len(passes)} passed and {len(refused)} refused as they should be')
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--firmware', type=pathlib.Path, default=ROOT.parent/'q2-pod', help='a Q2 Pod checkout')
    ap.add_argument('--selftest', action='store_true', help='check the checker')
    args = ap.parse_args()
    reader = Reader(args.firmware)
    if args.selftest:
        return selftest(reader)
    themes = {p.name: {f.name: f.read_bytes() if f.is_file() else None for f in p.iterdir()} if p.is_dir() else {}
              for p in (ROOT/'themes').iterdir()}
    results = check_all(themes, (ROOT/'themes.list').read_text(encoding='utf-8'), reader)
    for what, bad, info in results:
        print(f'{what}: ' + (f'FAIL: {"; ".join(bad)}' if bad else f'ok, level {info["level"]}' if info else 'ok'))
    return 1 if any(bad for _, bad, _ in results) else 0


if __name__ == '__main__':
    sys.exit(main())
