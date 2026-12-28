#!/usr/bin/env bash
# look.sh <glb> <prefix> <clay|flat|''> <shot>...: pictures into work/tmp/<prefix><name>.png and one sheet work/tmp/<prefix>.jpg (H=height, N=columns)
set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra; G=$1; X=$2; C=$3; shift 3
python3 $P/claude/list.py "$G" $P/work/before_claude/mm7_m430_dagger_astra.glb $P/work/tmp/$X $P/work/tmp/$X.json "$C" "$@"
bash $P/../opus_wave/leadf_heavy.sh mm7_m430 6 /snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P $P/claude/shots_high.py -- $P/work/tmp/$X.json > $P/work/tmp/$X.log 2>&1 || { tail -20 $P/work/tmp/$X.log; exit 1; }
F=(); for a in "$@"; do F+=("$P/work/tmp/$X${a%%:*}.png"); done
python3 $P/claude/sheet.py $P/work/tmp/$X.jpg "${H:-700}" "${N:-4}" "${F[@]}"
