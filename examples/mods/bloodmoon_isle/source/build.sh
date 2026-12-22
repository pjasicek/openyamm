#!/usr/bin/env bash
# Rebuilds the example's own art from the game's shipped art and cooks it into the mod (README.md beside this file):
#   1. make_ghoul.py   the Blood Moon Ghoul model (the MM7 Ghoul with three crimson tiers)
#   2. make_blade.py   the Moonsilver Blade's icon (written straight into the mod) and ground model
#   3. make_altar.py   the Blood Moon altar decoration model
#   4. make_sound.sh   the Ghoul's howl (written straight into the mod)
#   5. make_audio.py   the isle's track, the shore waves and the moon hum, synthesised (written straight into the mod)
#   6. make_loading.py the loading picture, framed from loading/isle_capture.jpg (written straight into the mod)
#   7. make_arch.py    the ruined arch, a walkable decoration with its own collision mesh (Blender, headless)
#   8. make_hut_picture.py  Vela's Hut's still picture, from the listing's capture of the hut (written into the mod)
#   9. make_ending.py   the ending's certificate and its six-second film (written straight into the mod)
#  10. make_surfaces.py  the inn roof and the dungeon seals, as x4 PNG masters
# then tools/install_model.py --mod cooks the four models into mods/bloodmoon_isle/assets/models/ (desktop) and
# cooked/android/assets/models/ (Android; the arch's collision_* objects become its collision mesh),
# tools/item_model_shapes.py --mod writes the blade's ground bounds into world_items/items.yml and tools/cook_mod.py
# cooks Ysolde's portrait frames into face atlases and the loading picture.
#
#   bash examples/mods/bloodmoon_isle/source/build.sh
#
# Needs the game's model texture cooker built (build/game/openyamm_model_texture_cook in the core), python3 with
# NumPy, SciPy and Pillow, ffmpeg (with libtheora and libvorbis) and Blender 5.x (`blender` on PATH, or BLENDER=<path>). Environment: OPENYAMM=<core>
# (found by itself inside the core or beside a mod repository), ART_OUT=<dir> for the uncooked models (default
# <core>/output/bloodmoon_isle/art).
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1

source_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mod="$(cd "$source_dir/../mods/bloodmoon_isle" && pwd)"
core="$(python3 -c "import sys; sys.path.insert(0, '$source_dir'); import glb; print(glb.core_root())")"
out="${ART_OUT:-$core/output/bloodmoon_isle/art}"
mkdir -p "$out"

python3 "$source_dir/make_ghoul.py" "$out/bloodmoon_ghoul.glb" --preview "$out/preview"
python3 "$source_dir/make_blade.py" "$out/bloodmoon_isle_moonsilver.glb" --preview "$out/preview/blade_icon.png"
python3 "$source_dir/make_altar.py" "$out/bloodmoon_isle_moon_altar.glb" --preview "$out/preview/altar_column.png"
OPENYAMM="$core" bash "$source_dir/make_sound.sh"
python3 "$source_dir/make_audio.py" --mod "$mod"
python3 "$source_dir/make_loading.py"
python3 "$source_dir/make_hut_picture.py"
python3 "$source_dir/make_ending.py"
python3 "$source_dir/make_surfaces.py"
OPENYAMM="$core" "${BLENDER:-blender}" --background --factory-startup --python-exit-code 1 \
    --python "$source_dir/make_arch.py" -- "$out/bloodmoon_isle_ruined_arch.glb"

python3 "$core/tools/install_model.py" --mod "$mod" "$out/bloodmoon_ghoul.glb" --world mm7
python3 "$core/tools/install_model.py" --mod "$mod" "$out/bloodmoon_isle_moonsilver.glb" --world-items
python3 "$core/tools/install_model.py" --mod "$mod" "$out/bloodmoon_isle_moon_altar.glb" --decoration
python3 "$core/tools/install_model.py" --mod "$mod" "$out/bloodmoon_isle_ruined_arch.glb" --decoration
python3 "$core/tools/item_model_shapes.py" --mod "$mod" --assets "$core/assets_dev"
# Ysolde's portrait frames into one face atlas per profile, then the whole cook verified (no half cook, nothing stale).
python3 "$core/tools/cook_mod.py" "$mod"
echo "art cooked into $mod/assets (desktop) and $mod/cooked/android/assets (Android)"
