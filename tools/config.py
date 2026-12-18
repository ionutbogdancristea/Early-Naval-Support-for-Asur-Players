"""Settings shared by build.py and extract.py."""

PACK_NAME = 'unlock_dragonships'

# Fixed pack timestamp, so unchanged sources always give a byte-identical pack.
PACK_TIMESTAMP = 1772657791

# Where the campaign script goes inside the pack. It MUST be under script\campaign\mod\,
# otherwise the game never runs it (that is what broke the mod in Dec 2026).
SCRIPT_PACK_PATH = 'script\\campaign\\mod\\unlock_dragonships.lua'

# Every DB table file in the pack is named after the mod, never data__ (that would
# replace the vanilla table).
DB_FILE_NAME = PACK_NAME
