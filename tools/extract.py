"""Unpacks a pack into the repo's source layout, overwriting the source files.

Use it when you changed the pack in RPFM and want the repo to match:

    python tools/extract.py path/to/unlock_dragonships.pack

Save the pack uncompressed in RPFM first. Check the result with git diff.
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config
import packfile
import tsv
from schema import TABLES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    pack = packfile.read_pack(sys.argv[1])

    db_dir = os.path.join(ROOT, 'data', 'db')
    text_dir = os.path.join(ROOT, 'data', 'text')
    raw_dir = os.path.join(ROOT, 'data', 'raw')
    for d in (db_dir, text_dir, raw_dir):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)

    for path, data in pack['files']:
        parts = path.split('\\')
        if path == config.SCRIPT_PACK_PATH:
            with open(os.path.join(ROOT, 'src', 'unlock_dragonships.lua'), 'wb') as f:
                f.write(data)
        elif path.lower().endswith('.lua'):
            sys.exit(f'script at {path}; it must be at {config.SCRIPT_PACK_PATH}')
        elif parts[0] == 'db' and len(parts) == 3:
            table = parts[1]
            t = packfile.read_table(table, data)
            if (table, t['version']) not in TABLES:
                sys.exit(f'{table} version {t["version"]} is not in tools/schema.py')
            tsv.write_table_tsv(os.path.join(db_dir, table + '.tsv'), table, t['version'],
                                t['guid'], TABLES[(table, t['version'])], t['rows'])
        elif parts[0] == 'text' and len(parts) == 2 and path.endswith('.loc'):
            loc = packfile.read_loc(data)
            tsv.write_loc_tsv(os.path.join(text_dir, parts[1] + '.tsv'), loc['version'], loc['rows'])
        else:
            full = os.path.join(raw_dir, *parts)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, 'wb') as f:
                f.write(data)
        print('extracted', path)


if __name__ == '__main__':
    main()
