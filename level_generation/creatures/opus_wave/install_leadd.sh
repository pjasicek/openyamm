#!/usr/bin/env bash
# install_leadd.sh <model> <world>: installs one approved character of lead D (25 Dec 2026, the user allowed it). Steps: candidate of work/reduce with the old clip names into ready/,
# backup into work/before_install/, held things, body, then its rows of actors.yml (new file and rename, own rows only). Stops at the first error. Way back: tools/install_model.py work/before_install/source_<model>.glb --world <world> --name <model>.glb (the old cooked textures may be pruned, so never copy the runtime file), then its old rows of actors.yml.
set -euo pipefail
M=$1; W=$2; R=/home/pjasicek/github/OpenYAMM; H=$R/level_generation/creatures; X=$H/${M}_opus; A=$R/assets_dev/worlds/$W/models; S=$R/assets_source/worlds/$W/models; B=$X/work/before_install
case $M in
  mm7_m174) AL="Walking:Walk2 Running:Jog"; HELD="";;
  mm6_mfp)  AL="Walk2:Walking Jog:Running"; HELD="mm6_mfp_knife_opus";;
  mm6_dwa1) AL="Walk2:Walking Run2:Running"; HELD="mm6_dwa1_axe_opus";;
  mm6_bar1) AL="Jog:Running"; HELD="mm6_bar1_sword_opus";;
  mm6_natm) AL="Walk2:Walking Jog:Running"; HELD="mm6_natm_spear_opus mm6_natm_buckler_opus";;
  *) echo "unknown $M"; exit 2;;
esac
mkdir -p "$X/work/tmp" "$B"
# A normal game build also cooks all models and deletes every texture no source GLB names at its start: hold the build lock, and wait for a cook or build that does not take it.
exec 9>"$R/level_generation/projects/mm9r_common/locks/cmake_build.lock"; flock -w 1500 9
for i in $(seq 120); do { pgrep -x cmake || pgrep -f '^[^ ]*python[0-9.]* [^ ]*cook_models.py'; } >/dev/null || break; [[ $i == 1 ]] && echo "waiting for a running build or cook"; sleep 10; done
echo "== 1 ready/ with the old clip names"
cp "$X/work/reduce/$M.glb" "$X/work/tmp/a.glb"
for p in $AL; do python3 -B "$H/claude_shared/add_clip_alias.py" "$X/work/tmp/a.glb" "$X/work/tmp/b.glb" "${p%%:*}" "${p##*:}"; mv "$X/work/tmp/b.glb" "$X/work/tmp/a.glb"; done
mv "$X/work/tmp/a.glb" "$X/ready/$M.glb"
for h in $HELD; do if [[ -e $X/work/reduce/$h.glb ]]; then cp "$X/work/reduce/$h.glb" "$X/work/tmp/h.glb"; mv "$X/work/tmp/h.glb" "$X/ready/$h.glb"; fi; done
echo "== 2 backup"
[[ -e $B/actors.yml ]] || { cp -p "$S/$M.glb" "$B/source_$M.glb"; cp -p "$A/$M.glb" "$B/runtime_$M.glb"; cp -p "$A/actors.yml" "$B/actors.yml"; }
( cd "$B" && sha256sum source_$M.glb runtime_$M.glb actors.yml | tee sha256.txt )
echo "== 3 rows, tried first"
python3 -B "$X/scripts/bind.py" "$A/actors.yml" "$X/work/tmp/actors_try.yml"
if [[ $M == mm7_m174 ]]; then
  echo "== 3b effect of the sun crown, before the rows name it"
  L=$R/assets_dev/engine/effects/authored/library.yml; [[ -e $B/library.yml ]] || cp -p "$L" "$B/library.yml"
  grep -q 'fx/sun_crown' "$L" || bash "$H/opus_wave/shared.sh" bash -c 'set -e; python3 -B "$1/scripts/add_effect.py" "$2" "$1/work/tmp/library_new.yml"; diff "$2" "$1/work/tmp/library_new.yml" || true; install -m 0644 "$1/work/tmp/library_new.yml" "$2.new"; mv "$2.new" "$2"' _ "$X" "$L"
fi
echo "== 4 models"
for h in $HELD $M; do "$R/tools/heavy.sh" 8 python3 "$R/tools/install_model.py" "$X/ready/$h.glb" --world "$W"; done
echo "== 5 rows"
bash "$H/opus_wave/shared.sh" bash -c 'set -e; python3 -B "$1/scripts/bind.py" "$2/actors.yml" "$1/work/tmp/actors_new.yml"; diff -u "$2/actors.yml" "$1/work/tmp/actors_new.yml" > "$1/work/tmp/installed.diff" || true; install -m 0644 "$1/work/tmp/actors_new.yml" "$2/actors.yml.new"; mv "$2/actors.yml.new" "$2/actors.yml"' _ "$X" "$A"
cat "$X/work/tmp/installed.diff"
sha256sum "$X/ready/"*.glb "$S/$M.glb"
echo "== 6 textures"; python3 "$H/opus_wave/cooked_check.py" | tail -2
echo INSTALLED "$M"
