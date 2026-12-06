#!/usr/bin/env python3
"""Pack themes/<id>/ as dist/<id>.zip, its files under Q2Pod/themes/<id>/, the folder the App Store's unpacker takes.

python3 tools/pack.py [ID ...]    (no ID: every theme)

Every file of the folder but screenshot.png, in name order, with a fixed date and mode, deflated at level 9: the same
files give the same zip with the same zlib."""
import pathlib
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]


def pack(tid):
    folder = ROOT/'themes'/tid
    if not (folder/'theme.txt').is_file():
        sys.exit(f'No theme {tid!r}: no themes/{tid}/theme.txt')
    out = ROOT/'dist'/f'{tid}.zip'
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, 'w') as z:
        for f in sorted(folder.iterdir()):
            if not f.is_file() or f.name == 'screenshot.png':  # the screenshot is the repo's and the gallery's
                continue
            info = zipfile.ZipInfo(f'Q2Pod/themes/{tid}/{f.name}', (1980, 1, 1, 0, 0, 0))
            info.create_system, info.external_attr, info.compress_type = 3, 0o644 << 16, zipfile.ZIP_DEFLATED
            z.writestr(info, f.read_bytes(), compresslevel=9)
    print(out.relative_to(ROOT))


if __name__ == '__main__':
    for tid in sys.argv[1:] or sorted(p.name for p in (ROOT/'themes').iterdir() if p.is_dir()):
        pack(tid)
