"""Builds build/unlock_dragonships.pack from the repo's source files.

    python tools/build.py              # build
    python tools/build.py --check X    # build, then compare with pack X file by file
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
import packfile
import tsv
from schema import TABLES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def collect_files():
    files = []

    # campaign script
    with open(os.path.join(ROOT, 'src', 'unlock_dragonships.lua'), 'rb') as f:
        files.append((config.SCRIPT_PACK_PATH, f.read()))

    # DB tables: data/db/<table>.tsv -> db\<table>\unlock_dragonships
    db_dir = os.path.join(ROOT, 'data', 'db')
    for name in sorted(os.listdir(db_dir)):
        if not name.endswith('.tsv'):
            continue
        table, version, guid, rows = tsv.read_table_tsv(os.path.join(db_dir, name), TABLES)
        if name != table + '.tsv':
            raise ValueError(f'data/db/{name} holds {table}; name the file {table}.tsv')
        data = packfile.write_table(table, version, guid, rows)
        files.append((f'db\\{table}\\{config.DB_FILE_NAME}', data))

    # text: data/text/<name>.loc.tsv -> text\<name>.loc
    text_dir = os.path.join(ROOT, 'data', 'text')
    for name in sorted(os.listdir(text_dir)):
        if name.endswith('.loc.tsv'):
            version, rows = tsv.read_loc_tsv(os.path.join(text_dir, name))
            files.append(('text\\' + name[:-4], packfile.write_loc(rows, version)))

    # raw files, copied as they are: data/raw/a/b.xml -> a\b.xml
    raw_dir = os.path.join(ROOT, 'data', 'raw')
    for dirpath, _, names in os.walk(raw_dir):
        for name in names:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, raw_dir).replace(os.sep, '\\')
            with open(full, 'rb') as f:
                files.append((rel, f.read()))

    paths = [p for p, _ in files]
    dupes = {p for p in paths if paths.count(p) > 1}
    if dupes:
        raise ValueError(f'same pack path from two sources: {sorted(dupes)}')
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', metavar='PACK', help='compare the build with this pack')
    args = ap.parse_args()

    files = collect_files()
    out_dir = os.path.join(ROOT, 'build')
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, config.PACK_NAME + '.pack')
    packfile.write_pack(out, files, config.PACK_TIMESTAMP)
    print(f'built {out} ({os.path.getsize(out):,} bytes, {len(files)} files)')

    if args.check:
        other = packfile.read_pack(args.check)
        mine = dict(packfile.read_pack(out)['files'])
        theirs = dict(other['files'])
        same = True
        for p in sorted(set(mine) | set(theirs), key=str.lower):
            if p not in theirs:
                print(f'  only in build: {p}'); same = False
            elif p not in mine:
                print(f'  only in {args.check}: {p}'); same = False
            elif mine[p] != theirs[p]:
                print(f'  differs: {p}'); same = False
        if other['type'] != packfile.PACK_TYPE_MOD:
            print(f'  {args.check} has pack type {other["type"]}, the build is Mod (3)')
        print('contents identical' if same else 'contents differ')
        sys.exit(0 if same else 1)


if __name__ == '__main__':
    main()
