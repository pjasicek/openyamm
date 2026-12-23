#!/usr/bin/env bash
# install_reduced.sh <char> <world> <glb name...>: backup of source, cooked file with its textures and project export -> work/reduce/before_install/, then tools/install_model.py for cand/final/<name>.glb and the export set to the same file.
# A second install: FROM=<the file that is live now> BK=<another backup folder name>. No actors.yml. Refuses when the live source is not the file the candidate was made from, or when a backup exists.
set -euo pipefail
S=$(builtin cd "$(dirname "$0")" && pwd); W=$(builtin cd "$S/../../work/reduce" && pwd); R=/home/pjasicek/github/OpenYAMM; O=$R/level_generation/creatures/opus_wave; P=$(builtin cd "$W/../.." && pwd); c=$1; w=$2; shift 2; M=worlds/$w/models; BK=${BK:-before_install}; mkdir -p "$W/$BK" "$W/tmp"; export TMPDIR=$W/tmp
for n in "$@"; do cmp "$R/assets_source/$M/$n.glb" "${FROM:-$W/before/source_$n.glb}"; [[ ! -e $W/$BK/source_$n.glb ]] || { echo "backup of $n exists"; exit 1; }; done
A=$(sha256sum "$R/assets_dev/$M/actors.yml")
for n in "$@"; do python3 -B "$S/backup_model.py" "$w" "$n" "$W/$BK" "$P/export/$n.glb"; done
for n in "$@"; do "$O/heavy3.sh" 8 python3 "$R/tools/install_model.py" "$W/cand/final/$n.glb" --world "$w" 2>&1 | tail -n 3; cmp "$W/cand/final/$n.glb" "$R/assets_source/$M/$n.glb" && echo "source = candidate $n"; if [[ -e $P/export/$n.glb ]]; then cp "$W/cand/final/$n.glb" "$W/tmp/$n.new.glb"; mv "$W/tmp/$n.new.glb" "$P/export/$n.glb"; fi; done
echo "actors.yml before $A"; echo "actors.yml after  $(sha256sum "$R/assets_dev/$M/actors.yml")"
python3 -B "$O/cooked_check.py" | grep "$c\|^ok" || true
