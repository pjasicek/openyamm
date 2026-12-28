#!/usr/bin/env bash
# cand.sh: the textured candidate into ready/ (nothing is installed), checked rows and patch beside it, cooked into work/cand for the private game
set -euo pipefail
S=$(dirname "$(realpath "$0")"); P=$(realpath $S/../../..); R=$(realpath $P/../../..); A=worlds/mm7/models; C=$P/work/cand
cp $P/export/mm7_m302_p.glb $P/ready/mm7_m302.glb; cp $P/export/mm7_m302_club_p.glb $P/ready/mm7_m302_club.glb
mkdir -p $C/source/$A; cp $P/ready/mm7_m302.glb $P/ready/mm7_m302_club.glb $C/source/$A/
python3 -B $R/tools/cook_models.py --profile desktop --source $C/source --output $C/cooked | tail -3
python3 -B $S/rows_claude.py | tail -8
(cd $P/ready; sha256sum mm7_m302.glb mm7_m302_club.glb mm7.rows.yml rise_of_baa.rows.yml actors_rows.patch > sha256.txt)
ls -la $C/cooked/$A | head; ls -la $P/ready
