#!/usr/bin/env python3
"""Pack themes/<id>/ as dist/<id>.zip, its files under Q2Pod/themes/<id>/, the folder the App Store's unpacker takes.

python3 tools/pack.py [ID ...]    (no ID: every theme)

Every file of the folder, modes and variants (including fonts, pictures and licences), in name order,
with a fixed date and mode, deflated at level 9: the same files give the same zip with the same zlib."""
import pathlib
import sys
import zipfile

if __package__:
    from .check import ID, package_errors, theme_files
else:
    from check import ID, package_errors, theme_files

ROOT = pathlib.Path(__file__).resolve().parents[1]


def pack(tid):
    folder = ROOT/'themes'/tid
    if not ID.fullmatch(tid) or len(tid) > 15 or not (folder/'theme.txt').is_file():
        sys.exit(f'No theme {tid!r}: no themes/{tid}/theme.txt')
    files = theme_files(folder)
    if errors := package_errors(tid, files):
        sys.exit(f'{tid}: ' + '; '.join(errors))
    out = ROOT/'dist'/f'{tid}.zip'
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, 'w') as z:
        for path, data in sorted(files.items()):
            info = zipfile.ZipInfo(f'Q2Pod/themes/{tid}/{path}', (1980, 1, 1, 0, 0, 0))
            info.create_system, info.external_attr, info.compress_type = 3, 0o644 << 16, zipfile.ZIP_DEFLATED
            z.writestr(info, data, compresslevel=9)
    print(out.relative_to(ROOT))


if __name__ == '__main__':
    for tid in sys.argv[1:] or sorted(p.name for p in (ROOT/'themes').iterdir() if p.is_dir()):
        pack(tid)
