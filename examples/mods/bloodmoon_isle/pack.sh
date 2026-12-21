#!/usr/bin/env bash
# Stages the mod's own records into the build mount, builds the example's two Map Studio projects and packs what the game reads into the content mod
# (mods/bloodmoon_isle/) with `oymap mod pack --format 2`: the maps and their companions (maps/), their map_stats and
# bolster_maps records (tables/maps.yml, tables/bolster_maps.yml), the isle's sky theme (rendering/sky.yml) and its
# terrain material file with its images (assets/terrain_materials/). The pack writes only those files: mod.yml and
# the tables written by hand are kept, and nothing is written into studio/: every build goes under
# output/bloodmoon_isle/.
#
#   bash examples/mods/bloodmoon_isle/pack.sh
#
# Needs Map Studio (openyamm-studio/build.sh), openyamm_model_texture_cook and python3 with PyYAML, NumPy,
# SciPy and Pillow. Environment:
#   HEAVY=<cap GB>  run each oymap build, install and pack through tools/heavy.sh <cap> (our machine's memory guard,
#                   Linux with systemd only; 8 is our cap for a map build). Unset (the default): run them directly.
#   PACK_OUT=<dir>  the output folder instead of output/bloodmoon_isle.
#
# The lighting bakes need Blender, so this script never makes them: bake.sh does, into studio/<project>/bake/ (the
# isle's bloodmoonisle.lighting, .bake.json and .lamps; the dungeon's bloodmoon.lighting and .bake.json). Step 4
# checks each bake against the maps just packed (tools/lighting/mod_bakes.py): a fresh bake goes into maps/, a stale
# or missing one comes out of maps/ (its map plays unbaked) and the script prints its bake command and exits with
# status 1, as tools/lighting/stale_bakes.py does for the game's own maps. Bake, then run pack.sh again.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
example="$root/examples/mods/bloodmoon_isle"
isle="$example/studio/isle"
house="$example/studio/house"
mod="$example/mods/bloodmoon_isle"
out="${PACK_OUT:-$root/output/bloodmoon_isle}"
oy="$root/openyamm-studio/build/oymap"
assets="$root/assets_dev"

if [[ ! -x "$oy" ]]; then
    echo "pack.sh: $oy is missing: build Map Studio first (openyamm-studio/build.sh)" >&2
    exit 1
fi

heavy=()
if [[ -n "${HEAVY:-}" ]]; then
    heavy=("$root/tools/heavy.sh" "$HEAVY")
fi

# Cook any changed art before the projects resolve the mod's private textures.
${heavy[@]+"${heavy[@]}"} python3 "$root/tools/cook_mod.py" "$mod"

# Each project's build goes to $out/builds/<project id>/, where mod pack --builds reads it.
builds="$out/builds"
mkdir -p "$builds"

# 0. The mod's own records composed into the mount's tables (oymap mod stage), where the builds look names up: the
# dungeon places the mod's Blood Moon Ghouls and names its Revenant from tables/placed_monster_names.yml.
"$oy" mod stage "$mod" --assets "$assets" --mount "$out/mount" > /dev/null

# 1. The isle first: the house names the isle's entrance:house_door, which it reads from the mount. Both read the
# mod's sounds from the mount too (the isle's surf, the ossuary's hum: tables/sounds.yml).
"$oy" validate "$isle" --assets "$assets" --mount "$out/mount"
${heavy[@]+"${heavy[@]}"} "$oy" build "$isle" --assets "$assets" --mount "$out/mount" --out "$builds/bloodmoonisle"
${heavy[@]+"${heavy[@]}"} "$oy" install "$isle" --build "$builds/bloodmoonisle" --mount "$out/mount" --assets "$assets"
"$oy" validate "$house" --assets "$assets" --mount "$out/mount"
${heavy[@]+"${heavy[@]}"} "$oy" build "$house" --assets "$assets" --mount "$out/mount" --out "$builds/bloodmoon"
${heavy[@]+"${heavy[@]}"} "$oy" install "$house" --build "$builds/bloodmoon" --mount "$out/mount" --assets "$assets"

# 2. The isle's terrain material file and its weight and shore images, from its build, into the mount, where mod pack
# takes them from.
python3 "$root/openyamm-studio/calibration/outdoor_materials.py" "$isle" --mount "$out/mount" \
    --build "$builds/bloodmoonisle" --preview "$out/materials_preview.png"

# 3. The pack.
${heavy[@]+"${heavy[@]}"} "$oy" mod pack "$isle" "$house" --format 2 --id bloodmoon_isle --assets "$assets" \
    --builds "$builds" --mount "$out/mount" --out "$example/mods"

# 4. The bakes: each one checked against the hashes of the files it was baked from (the packed map and scene, its
# recipe, the game's textures, sprites and decoration models), then copied into maps/ or taken out of it.
stale=()
for project in isle house; do
    stem=bloodmoonisle
    if [[ $project == house ]]; then
        stem=bloodmoon
    fi
    if ! python3 "$root/tools/lighting/mod_bakes.py" --mod "$mod" --assets "$assets" \
            "$example/studio/$project/bake/$stem.lighting"; then
        stale+=("$project")
    fi
done

echo "packed into $mod"
if [[ ${#stale[@]} -gt 0 ]]; then
    echo "pack.sh: a lighting bake is stale or missing; its map plays unbaked until it is baked again. Bake it" \
        "(Blender with Cycles and the game built: docs/modding/MAPS.md \"Lighting\"), then run pack.sh again:" >&2
    for project in "${stale[@]}"; do
        echo "  bash examples/mods/bloodmoon_isle/bake.sh $project" >&2
    done
    exit 1
fi
