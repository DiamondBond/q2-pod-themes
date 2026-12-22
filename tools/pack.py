#!/usr/bin/env python3
"""Pack themes/<id>/ as dist/<id>.zip, its files under Q2Pod/themes/<id>/, the folder the App Store's unpacker takes.

python3 tools/pack.py [ID ...]    (no ID: every theme)

Every file of the folder and its variants (including fonts, pictures and licences), in name order,
with a fixed date and mode, deflated at level 9: the same files give the same zip with the same zlib."""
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
        for f in sorted(folder.rglob('*')):
            if f.is_symlink():
                sys.exit(f'{f}: a theme cannot contain a symlink')
            if not f.is_file():
                continue
            path = f.relative_to(folder)
            if len(path.parts) != 1 and (len(path.parts) != 3 or path.parts[0] != 'variants'):
                sys.exit(f'{f}: expected variants/<id>/<file>')
            info = zipfile.ZipInfo(f'Q2Pod/themes/{tid}/{path.as_posix()}', (1980, 1, 1, 0, 0, 0))
            info.create_system, info.external_attr, info.compress_type = 3, 0o644 << 16, zipfile.ZIP_DEFLATED
            z.writestr(info, f.read_bytes(), compresslevel=9)
    print(out.relative_to(ROOT))


if __name__ == '__main__':
    for tid in sys.argv[1:] or sorted(p.name for p in (ROOT/'themes').iterdir() if p.is_dir()):
        pack(tid)
