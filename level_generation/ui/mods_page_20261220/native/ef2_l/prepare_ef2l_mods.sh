#!/bin/bash
# Prepares the EF2-L tour (the one question before every install, FINISH_PLAN.md "EF2-L done"): the example mod and
# the first-change lantern 1.2.0 on, a ZIP of the lantern 1.3.0 beside it (Update), and a ZIP of fc_beacon 1.0.0, a
# copy of the lantern under another id, which enabled.yml lists although it is not installed: its install says it is
# on from the next start.
# Usage: prepare_ef2l_mods.sh <new scratch folder>; writes <scratch>/mods.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
scratch=${1:?give a new scratch folder}
if [ -e "$scratch" ]; then
    echo "$scratch exists: give a new folder" >&2
    exit 1
fi
mods="$scratch/mods"
mkdir -p "$mods" "$scratch/lantern_1.3.0" "$scratch/beacon"
cp -r "$repo/examples/mods/bloodmoon_isle/mods/bloodmoon_isle" "$mods/bloodmoon_isle"
cp -r "$repo/tests/fixtures/content_mods/first_change/fc_lantern" "$mods/fc_lantern"
printf 'format: 1\nenabled: [bloodmoon_isle, fc_lantern, fc_beacon]\n' > "$mods/enabled.yml"
target="$scratch/lantern_1.3.0/fc_lantern"
cp -r "$repo/tests/fixtures/content_mods/first_change/fc_lantern" "$target"
sed -i 's/^version: "1.2.0"/version: "1.3.0"/' "$target/mod.yml"
grep -q '^version: "1.3.0"' "$target/mod.yml"
sed -i 's/encounter_chance: 25}/encounter_chance: 30}/' "$target/tables/town.yml"
(cd "$scratch/lantern_1.3.0" && zip -qr "$mods/fc_lantern-1.3.0.zip" fc_lantern)
beacon="$scratch/beacon/fc_beacon"
cp -r "$repo/tests/fixtures/content_mods/first_change/fc_lantern" "$beacon"
sed -i -e 's/^id: fc_lantern$/id: fc_beacon/' -e 's/^version: "1.2.0"/version: "1.0.0"/' \
    -e 's/^name: .*/name: "The beacon"/' "$beacon/mod.yml"
grep -q '^id: fc_beacon$' "$beacon/mod.yml"
(cd "$scratch/beacon" && zip -qr "$mods/fc_beacon-1.0.0.zip" fc_beacon)
echo "$scratch"
