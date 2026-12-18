PYTHON ?= python
DATA_DIR ?= C:/Program Files (x86)/Steam/steamapps/common/Total War WARHAMMER III/data
PACK = build/unlock_dragonships.pack
THUMB = workshop/unlock_dragonships.png

.PHONY: pack install check clean

pack:
	$(PYTHON) tools/build.py

# build, then copy the pack (and the thumbnail, needed for Workshop upload) into the game
install: pack
	cp "$(PACK)" "$(DATA_DIR)/"
	@if [ -f "$(THUMB)" ]; then cp "$(THUMB)" "$(DATA_DIR)/"; else echo "warning: $(THUMB) missing, the launcher upload will fail"; fi

# compare the build with another pack: make check PACK_TO_CHECK=path/to/unlock_dragonships.pack
check:
	$(PYTHON) tools/build.py --check "$(PACK_TO_CHECK)"

clean:
	rm -rf build
