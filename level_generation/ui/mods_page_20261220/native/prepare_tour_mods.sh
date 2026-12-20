#!/bin/bash
# The mods folder the native Mods page tours play with (mods_page_tour.yml, mods_load_tour.yml): the example mod
# and the first-change fixture lantern on, the fixture cellar off, and Saltwatch dropped in as a ZIP to install.
# Usage: prepare_tour_mods.sh <empty or missing folder>
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
out=${1:?give the folder to fill}
if [ -e "$out" ] && [ -n "$(ls -A "$out")" ]; then
    echo "$out is not empty" >&2
    exit 1
fi
mkdir -p "$out"
cp -r "$repo/examples/mods/bloodmoon_isle/mods/bloodmoon_isle" "$out/bloodmoon_isle"
cp -r "$repo/tests/fixtures/content_mods/first_change/fc_lantern" "$out/fc_lantern"
cp -r "$repo/tests/fixtures/content_mods/first_change/fc_cellar" "$out/fc_cellar"
printf 'format: 1\nenabled: [bloodmoon_isle, fc_lantern]\n' > "$out/enabled.yml"
(cd "$repo/tests/fixtures/content_mods/design" && zip -qr "$out/saltwatch-1.0.0.zip" saltwatch)
echo "$out"
