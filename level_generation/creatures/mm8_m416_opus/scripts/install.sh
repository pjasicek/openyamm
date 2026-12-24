#!/usr/bin/env bash
# install.sh LEAD_SAID_INSTALL: backup, four models, six rows (fresh read, temp file, rename), the game's own check. Back: ../opus_wave/shared.sh python3 -B scripts/backup.py restore
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m416_opus; W=$P/../opus_wave; M=worlds/mm8/models; Y=$R/assets_dev/$M/actors.yml; export TMPDIR=$P/work/tmp
[[ ${1:-} == LEAD_SAID_INSTALL ]] || { echo "needs the lead's word"; exit 1; }
src() { [[ $1 == mm8_m416 ]] && echo $P/export/$1.glb || echo $P/work/export/$1.glb; }
F="mm8_m416 mm8_m416_crossbow mm8_m416_bolt mm8_m416_quiver"
for f in $F; do cmp $(src $f) $P/work/cand/source/$M/$f.glb; done; echo "same files as in the accepted game shots"
python3 -B $P/scripts/backup.py
for f in $F; do $W/shared.sh $W/heavy3.sh 8 python3 $R/tools/install_model.py $(src $f) --world mm8 2>&1 | tail -2 | cut -c1-250; cmp $(src $f) $R/assets_source/$M/$f.glb; done
$W/shared.sh bash -c "cp $Y $P/work/actors_just_before.yml && python3 -B $P/scripts/bind.py $Y $Y.tmp416 && chmod --reference=$Y $Y.tmp416 && mv -f $Y.tmp416 $Y"
diff $P/work/actors_just_before.yml $Y > $P/work/installed_diff.txt || true; echo "changed lines: $(grep -c '^>' $P/work/installed_diff.txt)"
builtin cd $R
$W/heavy3.sh 6 ./build/game/openyamm --headless-validate-actor-models --all-worlds > $P/work/logs/validate.txt 2>&1 && echo "validate exit 0" || echo "validate exit $?"
tail -3 $P/work/logs/validate.txt | cut -c1-300; grep -i "m416.*\(refus\|warn\|fail\)" $P/work/logs/validate.txt | head -5 | cut -c1-300 || true
for f in $F; do sha256sum assets_source/$M/$f.glb assets_dev/$M/$f.glb; done | tee $P/work/installed_sha256.txt
for m in "near" "attack"; do for t in 0; do python3 -B $P/scripts/ingame.py $P inst_$m --world mm8 --ids 13,14,15 $([[ $m == near ]] && echo --near || echo "--clip Attack") 2>&1 | tail -1 | cut -c1-200; done; done
python3 -B $P/scripts/ingame.py $P inst_dead --world mm8 --ids 13,14,15 --clip Dead 2>&1 | tail -1 | cut -c1-200
python3 -B $P/scripts/ingame.py $P inst_fight --world mm8 --ids 184,185,186 --fight 2>&1 | tail -1 | cut -c1-200
grep -l "load failed" $P/review/ingame/inst_*/game.log || echo "no load failed"
echo INSTALLDONE
