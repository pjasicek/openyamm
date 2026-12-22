#!/usr/bin/env bash
# Refreshes the example's own repository (github.com/pjasicek/openyamm-mod-bloodmoon-isle, a GitHub template) from
# this folder, the example's source of truth, so that it shows exactly the layout of a modder's mod repository
# (docs/modding/README.md, "The two repositories"):
#   - AGENTS.md, CLAUDE.md, .gitignore, .gitattributes, pack.sh and bake.sh as `oymap mod new` writes them, pack.sh
#     listing studio/isle and studio/house in build order (it cooks the mod's art and stages the mod first), bake.sh
#     baking either (`bash bake.sh isle|house`; this folder's own bake.sh works only inside the core and is not
#     copied), and the OpenYAMM checkout named as ../openyamm;
#   - README.md from demo_repo/README.md;
#   - studio/ (the Map Studio projects) and mods/ (enabled.yml and the mod), copied whole;
#   - source/ (the art's makers), without source/portraits/ (the portrait route runs inside the core);
#   - tests/bloodmoon_isle.yml and bloodmoon_isle_hunters.yml, the example's scenarios with their fixture pointed at
#     ../mods;
#   - dist/bloodmoon_isle-<version>.zip, the release ZIP, made by `oymap mod zip` as a modder makes it.
# It commits nothing: review `git -C <repo> status` and commit there.
#
#   bash examples/mods/bloodmoon_isle/sync_demo_repo.sh [<demo repository folder>]
#
# Default folder: openyamm-mod-bloodmoon-isle beside this checkout. Needs Map Studio built (openyamm-studio/build.sh)
# and rsync.
set -euo pipefail

example="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd "$example/../../.." && pwd)"
demo="$(cd "${1:-$root/../openyamm-mod-bloodmoon-isle}" && pwd)"
oy="$root/openyamm-studio/build/oymap"

if [[ ! -x "$oy" ]]; then
    echo "sync_demo_repo.sh: $oy is missing: build Map Studio first (openyamm-studio/build.sh)" >&2
    exit 1
fi

if [[ ! -d "$demo/.git" ]]; then
    echo "sync_demo_repo.sh: $demo is not a git checkout of the demo repository" >&2
    exit 1
fi

scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT

# The files every modder's repository starts with.
"$oy" mod new bloodmoon_isle --world mm7 --dir "$scratch/scaffold" --name "Bloodmoon Isle" --author OpenYAMM \
    --core ../openyamm > /dev/null
for file in AGENTS.md CLAUDE.md .gitignore .gitattributes; do
    cp "$scratch/scaffold/$file" "$demo/$file"
done
# The scaffold's pack.sh with the two projects listed; it cooks the mod's art and stages the mod's own records into the
# mount before the builds (the dungeon places the mod's Blood Moon Ghouls).
sed -e 's/^projects=()$/projects=(isle house)/' "$scratch/scaffold/pack.sh" > "$demo/pack.sh"
grep -q '^projects=(isle house)$' "$demo/pack.sh" && grep -q 'mod stage' "$demo/pack.sh" \
    || { echo "sync_demo_repo.sh: the scaffold's pack.sh changed" >&2; exit 1; }
chmod 755 "$demo/pack.sh"
# The scaffold's bake.sh: it reads each project's map, world and kind from its project.yml and finds the core as pack.sh
# does, so it bakes studio/isle and studio/house as it is.
cp "$scratch/scaffold/bake.sh" "$demo/bake.sh"
chmod 755 "$demo/bake.sh"
cp "$example/demo_repo/README.md" "$demo/README.md"

# The sources and the built mod.
mkdir -p "$demo/studio" "$demo/mods" "$demo/tests"
rsync -a --delete --exclude 'build/' --exclude '.oymap/' "$example/studio/" "$demo/studio/"
rsync -a --delete "$example/mods/" "$demo/mods/"
# The art's makers (source/README.md; they find the core beside a mod repository). The portrait route
# (source/portraits/: Codex briefs and runs, scripts that run inside the core) stays in the OpenYAMM repository; the
# demo carries its result, the frames in the mod's assets/icons_x2/.
rsync -a --delete --exclude 'portraits/' "$example/source/" "$demo/source/"
for scenario in bloodmoon_isle bloodmoon_isle_hunters; do
    sed 's|^  fixture: .*examples/mods/bloodmoon_isle/mods$|  fixture: ../mods|' \
        "$root/tests/scenarios/mods/$scenario.yml" > "$demo/tests/$scenario.yml"
done

# The release ZIP, as a modder makes it.
"$oy" mod zip "$demo/mods/bloodmoon_isle" --out "$demo/dist"

git -C "$demo" status --short
