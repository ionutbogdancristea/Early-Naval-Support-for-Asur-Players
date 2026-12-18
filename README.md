# Teclis & Aislinn: The Dragonship Expedition Fleet

Total War: Warhammer III mod (`unlock_dragonships.pack`). Playing as Teclis (Order of Loremasters):
Aislinn is confederated on turn 1, five named dragonship captains join the lord pool, dragonship
supplies come in every turn, and dragonship lords get sea-attrition immunity and horde growth.

## Layout

| Path | What it is |
|---|---|
| `src/unlock_dragonships.lua` | The campaign script. Goes into the pack at `script\campaign\mod\` (it only runs from there). |
| `data/db/*.tsv` | The mod's DB tables, one file per table. |
| `data/text/dragonships_names.loc.tsv` | The captains' names. |
| `data/raw/` | Files copied into the pack as they are (RPFM settings, and some game text files, see Notes). |
| `tools/` | Build script, extractor and pack reader/writer. |
| `workshop/` | Steam Workshop thumbnail (`unlock_dragonships.png`). |
| `build/` | Generated pack (not committed). |

## Building

Needs Python 3, plus `make` if you want the shortcuts (on Windows: Git Bash with make).

```
make                 # build/unlock_dragonships.pack
make install         # build and copy pack + thumbnail into the game's data folder
make check PACK_TO_CHECK=some.pack   # compare the build with another pack, file by file
```

Without make: `python tools/build.py`, or `python tools/build.py --check some.pack`.
If your Python command is `python3`, use `make PYTHON=python3`. If your game is not in the default
Steam folder, use `make install DATA_DIR="D:/.../data"`.

Builds are deterministic: unchanged sources give a byte-identical pack.

## Editing

- **Names:** the captains' full names are in the first-name entries of `dragonships_names.loc.tsv`;
  the surname entries are blank on purpose, so random High Elf lords don't all share five surnames.
  In `names_tables.tsv`, frequency `1` lets random lords also roll these names; `0` should stop that.
- **Supplies per turn, factions, bundles:** top of `src/unlock_dragonships.lua`.
- **Edited the pack in RPFM instead?** Save it uncompressed, then `python tools/extract.py that.pack`
  rewrites the source files from it. Check the result with `git diff`.

## Deploying

1. `make install` (or copy `build/unlock_dragonships.pack` and the thumbnail into the data folder).
2. Upload from the CA launcher. The thumbnail must be a real PNG named `unlock_dragonships.png`.
3. Delete both files from the data folder and play from the Workshop copy. With a same-named copy in
   both places, the launcher shows one entry and you can't tell which one loads.

## Notes

- `src/unlock_dragonships.lua` contains the whole script twice (pasted twice at some point). Both
  copies run, so supplies arrive twice per turn and the listeners fire twice. It works, but if you
  clean it up, remember the per-turn supplies will halve.
- `data/raw/text/` holds `credits.xml`, `credits_dlc.xml`, `default_keys.xml` and `build_info`: copies
  of the game's own files from Patch 7.0 that ended up in the pack. They replace the game's versions
  (key bindings included). Deleting that folder removes them from the pack.
- After a game patch, open the built pack in RPFM and run Diagnostics. If a table is outdated,
  update it there, run `tools/extract.py`, and add the new table version to `tools/schema.py`.
