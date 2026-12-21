#!/usr/bin/env bash
# Bakes the lighting of one of the example's maps with Blender and keeps it as that map's source of truth in
# studio/<project>/bake/, where pack.sh takes it from (and checks it against the fresh build):
#
#   bash examples/mods/bloodmoon_isle/bake.sh isle     # bloodmoonisle.odm: .lighting, .bake.json, .lamps
#   bash examples/mods/bloodmoon_isle/bake.sh house    # bloodmoon.blv: .lighting, .bake.json
#
# Arguments after the project go to the baker (`--samples 16` for a draft). Run pack.sh first: the bake is made of the
# build it leaves in output/bloodmoon_isle/builds/<map>/, installed into a private asset root (a hard-link copy of
# assets_dev named `assets`, with assets_source linked beside it for the original textures). Then run pack.sh again:
# it copies the bake into the mod's maps/.
#
# Needs Blender with Cycles (`blender` on PATH, or BLENDER=<path>), the game built (build/game/openyamm: the baker asks
# it for the decoration placements and lights) and Map Studio built. Environment as pack.sh: HEAVY=<cap GB> runs
# Blender through tools/heavy.sh (16 is our cap for a bake), PACK_OUT=<dir> the output folder. Each run leaves its
# stage in <output>/bake-<project>.XXXXXX/ (the bake's reports and passes are in its bake/ folder); delete it when done.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
example="$root/examples/mods/bloodmoon_isle"
out="${PACK_OUT:-$root/output/bloodmoon_isle}"
oy="$root/openyamm-studio/build/oymap"
blender="${BLENDER:-blender}"

project="${1:-}"
case "$project" in
    isle) stem=bloodmoonisle; ext=odm; baker=bake_outdoor.py ;;
    house) stem=bloodmoon; ext=blv; baker=bake_indoor.py ;;
    *) echo "usage: bake.sh isle|house [baker arguments]" >&2; exit 2 ;;
esac
shift
studio="$example/studio/$project"
build="$out/builds/$stem"

if [[ ! -f "$build/$stem.$ext" ]]; then
    echo "bake.sh: $build/$stem.$ext is missing: run pack.sh first" >&2
    exit 1
fi
if [[ ! -x "$root/build/game/openyamm" ]]; then
    echo "bake.sh: build/game/openyamm is missing: build the game first" >&2
    exit 1
fi

heavy=()
if [[ -n "${HEAVY:-}" ]]; then
    heavy=("$root/tools/heavy.sh" "$HEAVY")
fi

# The private asset root. `cp -al` shares every file with assets_dev by hard link: the install below writes new files
# and replaces table files by rename, never in place.
mkdir -p "$out"
stage="$(mktemp -d "$out/bake-$project.XXXXXX")"
ln -s "$root/assets_source" "$stage/assets_source"
cp -al "$root/assets_dev" "$stage/assets"
# The game reads the desktop cook for scene export. Blender reads the x4 PNG for lighting.
faces="$example/mods/bloodmoon_isle/assets/textures_x4"
if [[ -d "$faces" ]]; then
    cp -al "$faces" "$stage/assets/engine/"
fi
"$oy" install "$studio" --build "$build" --root "$stage/assets"

${heavy[@]+"${heavy[@]}"} "$blender" --background --factory-startup --python-exit-code 1 \
    --python "$root/tools/lighting/$baker" -- --assets "$stage/assets" --profile "$studio/lighting.json" \
    --output "$stage/bake" "$@"

files=("$stem.lighting" "$stem.bake.json")
if [[ $project == isle ]]; then
    # The torches' light summed into pages over the bake (bake_lamps.py), read from the bake as installed.
    cp "$stage/bake/$stem.lighting" "$stage/bake/$stem.bake.json" "$stage/assets/worlds/mm7/maps/"
    python3 "$root/tools/lighting/bake_lamps.py" --installed "$stage/assets/worlds/mm7/maps/$stem.lighting" \
        --assets "$stage/assets" --output "$stage/bake"
    if [[ -f "$stage/bake/$stem.lamps" ]]; then
        files+=("$stem.lamps")
    fi
    if [[ -f "$stage/bake/$stem.landshade" ]]; then
        files+=("$stem.landshade")
    fi
fi

# Keep the bake: each file as a new file, then a rename; a companion the new bake did not make goes.
mkdir -p "$studio/bake"
for file in "${files[@]}"; do
    cp "$stage/bake/$file" "$studio/bake/.$file.new"
    mv "$studio/bake/.$file.new" "$studio/bake/$file"
done
for companion in lamps landshade; do
    if [[ -f "$studio/bake/$stem.$companion" && ! -f "$stage/bake/$stem.$companion" ]]; then
        rm "$studio/bake/$stem.$companion"
    fi
done

echo "baked: ${files[*]} in $studio/bake/"
echo "stage (reports in its bake/ folder; delete it when done): $stage"
echo "now run pack.sh: it copies the bake into the mod's maps/"
