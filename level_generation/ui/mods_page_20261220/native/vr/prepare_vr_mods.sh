#!/bin/bash
# Prepares the VR tours ("versions a save needs", FINISH_PLAN.md): a mods folder with the example mod and the
# first-change lantern 1.2.0 on, a dropped ZIP of the lantern 1.3.0 beside it (the Mods page offers Update), and the
# lantern 1.4.0 as a folder the first tour installs from the console, so that 1.2.0, which the tour's save names, is
# pushed out of .previous into .archive.
# Usage: prepare_vr_mods.sh <new scratch folder>; writes <scratch>/mods, <scratch>/lantern_1.4.0/fc_lantern.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
scratch=${1:?give a new scratch folder}
if [ -e "$scratch" ]; then
    echo "$scratch exists: give a new folder" >&2
    exit 1
fi
mods="$scratch/mods"
mkdir -p "$mods" "$scratch/lantern_1.3.0" "$scratch/lantern_1.4.0"
cp -r "$repo/examples/mods/bloodmoon_isle/mods/bloodmoon_isle" "$mods/bloodmoon_isle"
cp -r "$repo/tests/fixtures/content_mods/first_change/fc_lantern" "$mods/fc_lantern"
printf 'format: 1\nenabled: [bloodmoon_isle, fc_lantern]\n' > "$mods/enabled.yml"
# Later releases: another version and another encounter chance, so their files differ from 1.2.0's.
for version in 1.3.0 1.4.0; do
    target="$scratch/lantern_$version/fc_lantern"
    chance=$((10 * ${version:2:1}))
    cp -r "$repo/tests/fixtures/content_mods/first_change/fc_lantern" "$target"
    sed -i "s/^version: \"1.2.0\"/version: \"$version\"/" "$target/mod.yml"
    grep -q "^version: \"$version\"" "$target/mod.yml"
    sed -i "s/encounter_chance: 25}/encounter_chance: $chance}/" "$target/tables/town.yml"
    grep -q "encounter_chance: $chance}" "$target/tables/town.yml"
done
(cd "$scratch/lantern_1.3.0" && zip -qr "$mods/fc_lantern-1.3.0.zip" fc_lantern)
echo "$scratch"
