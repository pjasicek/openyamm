#!/usr/bin/env bash
# install_leadg.sh <model> <world>: installs one accepted character of lead G (28 Dec 2026, the user allowed it): old clip names into ready/, backup into work/before_install/,
# held things, body, then its rows of actors.yml (its own patch on a copy, new file and rename). Stops at the first error.
# Way back: tools/install_model.py work/before_install/source_<model>.glb --world <world> --name <model>.glb, then patch -R with ready/actors_rows.patch.
set -euo pipefail
M=$1; W=$2; R=/home/pjasicek/github/OpenYAMM; H=$R/level_generation/creatures; X=$H/${M}_opus; A=$R/assets_dev/worlds/$W/models; S=$R/assets_source/worlds/$W/models; B=$X/work/before_install
case $M in
  mm7_m398) AL="Running:Jog Fidget:FidgetLong"; HELD="mm7_m398_sword_opus mm7_m398_arrows_opus mm7_m398_arrows_flank_opus";;
  mm6_ske)  AL="Walking:Walk2 Running:Jog"; HELD="mm6_ske_sword_opus";;
  mm8_m628) AL="Walk:Walk2 Walk:Walking Run:WalkFast"; HELD="";;
  mm7_m270) AL="Walking:Walk2 Jog:Running"; HELD="mm7_m270_staff_opus";;
  mm8_m468) AL=""; HELD="";;
  *) echo "unknown $M"; exit 2;;
esac
mkdir -p "$X/work/tmp" "$B"
exec 9>"$R/level_generation/projects/mm9r_common/locks/cmake_build.lock"; flock -w 1500 9
for i in $(seq 120); do { pgrep -x cmake || pgrep -f '^[^ ]*python[0-9.]* [^ ]*cook_models.py'; } >/dev/null || break; [[ $i == 1 ]] && echo "waiting for a running build or cook"; sleep 5; done
( cd "$X/ready" && sha256sum -c --quiet sha256.txt )
if [[ ! -e $B/actors.yml ]]; then
  cp -p "$S/$M.glb" "$B/source_$M.glb"; cp -p "$A/$M.glb" "$B/runtime_$M.glb"; cp -p "$A/actors.yml" "$B/actors.yml"; cp -p "$X/ready/$M.glb" "$B/ready_without_old_names.glb"
fi
cp "$B/ready_without_old_names.glb" "$X/work/tmp/a.glb"
for p in $AL; do python3 -B "$H/claude_shared/add_clip_alias.py" "$X/work/tmp/a.glb" "$X/work/tmp/b.glb" "${p%%:*}" "${p##*:}"; mv "$X/work/tmp/b.glb" "$X/work/tmp/a.glb"; done
mv "$X/work/tmp/a.glb" "$X/ready/$M.glb"
( cd "$X/ready" && F=$(awk '{print $2}' sha256.txt | tr -d '*') && sha256sum $F > sha256.new && mv sha256.new sha256.txt )
patch --dry-run -s -p1 -d "$R" < "$X/ready/actors_rows.patch"
for h in $HELD $M; do "$R/tools/heavy.sh" 8 python3 "$R/tools/install_model.py" "$X/ready/$h.glb" --world "$W" | tail -2; done
bash "$H/opus_wave/shared.sh" bash -c 'set -e; cp "$2/actors.yml" "$1/work/tmp/actors_new.yml"; patch -s "$1/work/tmp/actors_new.yml" < "$1/ready/actors_rows.patch"; diff -u "$2/actors.yml" "$1/work/tmp/actors_new.yml" > "$1/work/tmp/installed.diff" || true; install -m 0644 "$1/work/tmp/actors_new.yml" "$2/actors.yml.new"; mv "$2/actors.yml.new" "$2/actors.yml"' _ "$X" "$A"
for h in $HELD $M; do cmp "$X/ready/$h.glb" "$S/$h.glb"; done
echo "INSTALLED $M, $(grep -c '^[+-] ' "$X/work/tmp/installed.diff") row lines changed"
