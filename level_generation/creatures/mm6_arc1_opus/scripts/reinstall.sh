#!/usr/bin/env bash
# reinstall.sh: only the body model again (no actors.yml). BACKUP=before_install_2 must hold the live state. Install, cooked_check, films, validation of all worlds, cooked_check.
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm6_arc1_opus; O=$P/../opus_wave; export TMPDIR=$P/work/tmp BACKUP=${BACKUP:-before_install_2}; cd $R
python3 -B $P/scripts/backup.py verify || exit 1
$O/heavy3.sh 8 python3 $R/tools/install_model.py $P/export/mm6_arc1.glb --world mm6 2>&1 | tail -5
echo "== cooked_check after the install"; python3 -B $O/cooked_check.py | tail -2
cmp $P/export/mm6_arc1.glb $R/assets_source/worlds/mm6/models/mm6_arc1.glb && echo "source is the export"
python3 -B $P/scripts/backup.py verify
bash $P/scripts/arm_films.sh rd; echo "== cooked_check after the films"; python3 -B $O/cooked_check.py | tail -2
tools/heavy.sh 6 timeout 500 build/game/openyamm --headless-validate-actor-models --all-worlds > $P/work/logs/validate.txt 2>&1; echo "validation exit $?"; tail -3 $P/work/logs/validate.txt | cut -c1-300; grep -i "refused\|mm6_arc1" $P/work/logs/validate.txt | tail -5 | cut -c1-300
echo "== cooked_check at the end"; python3 -B $O/cooked_check.py | tail -2
