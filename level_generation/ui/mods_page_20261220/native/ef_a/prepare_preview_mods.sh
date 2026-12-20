#!/bin/bash
# Prepares the mods folder of the EF-A tour (mods_preview_tour.yml): an offline registry cache
# (prepare_preview_cache.py: the signed live index with Bloodmoon Isle 1.0.1 and 1.0.0), and fc_trader from the
# content_two_mods scenario fixture, changed to need Bloodmoon Isle from 1.0.0 and below 1.0.1, so that Browse's
# preview of Bloodmoon Isle 1.0.1 says fc_trader would stay off. fc_trader is left as an update interrupted between
# its two renames (its folder in .previous, a journal in .staging), which the game puts back at its start and the Mods
# page tells once.
# Usage: prepare_preview_mods.sh <new mods folder>
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here="$repo/level_generation/ui/mods_page_20261220/native"
mods=${1:?give a new mods folder}
if [ -e "$mods" ]; then
    echo "$mods exists: give a new folder" >&2
    exit 1
fi
mkdir -p "$mods/.previous" "$mods/.staging"
printf 'format: 1\nenabled: []\n' > "$mods/enabled.yml"
python3 -I "$repo/level_generation/ui/mods_page_20261220/native/ef_a/prepare_preview_cache.py" "$mods"
cp -r "$repo/tests/scenarios/mods/fixtures/content_two_mods/fc_trader" "$mods/.previous/fc_trader"
sed -i 's/  - {mod: bloodmoon_isle, version: "1.0.1"}/  - {mod: bloodmoon_isle, version: "1.0.0", below: "1.0.1"}/' \
    "$mods/.previous/fc_trader/mod.yml"
grep -q 'below: "1.0.1"' "$mods/.previous/fc_trader/mod.yml"
printf '%s\n' 'format: 1' 'operation: install' 'id: fc_trader' 'moved: "fc_trader-1"' 'discard: ""' 'replaced: true' \
    > "$mods/.staging/fc_trader.publish"
echo "$mods"
