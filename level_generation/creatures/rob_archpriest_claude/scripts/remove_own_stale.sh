#!/usr/bin/env bash
# Remove the replaced v12's own stale cooked textures listed by install_v16.sh (work/install_v16/stale_own.txt: OWN
# <absolute path> <old image>), each by its absolute path, then cook_models.py --verify again.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
o=$repo/level_generation/creatures/rob_archpriest_claude/work/install_v16
while read -r tag path img; do
  [[ "$tag" == OWN && "$path" == /home/pjasicek/github/OpenYAMM/assets_*/*.oytex && -f "$path" ]] || continue
  rm -f -- "$path" && echo "removed $path ($img)"
done < "$o/stale_own.txt"
python3 "$repo/tools/cook_models.py" --verify > "$o/cook_verify_after.log" 2>&1 && w=0 || w=$?
echo "verify after exit $w, unreferenced $(grep -c '^unreferenced' "$o/cook_verify_after.log")"
python3 "$repo/level_generation/creatures/rob_fallen_angel_claude/scripts/stale_textures_of.py" \
    "$o/cook_verify_after.log" "$o/old_png" | cut -c1-12 | sort | uniq -c
