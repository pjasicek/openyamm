#!/bin/bash
# Lane L1, 2026-12-10: take the Soldier round-3 Codex edits (raw/round3/<view>) as the new conform sources: the
# outline fit first (one uniform scale + offset, only for views below IoU 0.95, in raw/round3/fit/), then the conform
# to the base (texture-copy fill). The round-2 sources stay in raw/round2/preconform_<view>.
#     l1_soldier_after_r3.sh <. | tier_b> <view> ...
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
G=$C/mm6_gua_rebuild_claude/references_hd
T=$C/rob_soldier_claude/references_hd/$1
shift
mkdir -p $T/raw/round2 $T/raw/round3/fit
for v in "$@"; do
    if [ ! -f $T/raw/round3/$v ]; then
        echo "missing $T/raw/round3/$v"
        exit 1
    fi
    if [ ! -f $T/raw/round2/preconform_$v ]; then
        cp $T/raw/preconform/$v $T/raw/round2/preconform_$v
    fi
    cp $T/raw/round3/$v $T/raw/round3/fit/$v
done
python3 $S/outline_fit.py --masters $T/raw/round3/fit --base $G --views "$@" --json $T/raw/round3/fit/outline_fit.json > $T/raw/round3/fit/measure.txt
fitviews=$(python3 -c "import json,sys; r=json.load(open(sys.argv[1])); print(' '.join(v['view'] for v in r['views'] if v['iou'] < 0.95))" $T/raw/round3/fit/outline_fit.json)
if [ -n "$fitviews" ]; then
    python3 $S/outline_fit.py --masters $T/raw/round3/fit --base $G --apply --views $fitviews --json $T/raw/round3/fit/outline_fit.json
fi
for v in "$@"; do
    cp $T/raw/round3/fit/$v $T/raw/preconform/$v
done
python3 $S/conform_to_base.py --masters $T --base $G --views "$@" \
    --note 01_front.png="round-3 edit (review round 2), fitted, conformed" \
    --note 02_back.png="round-3 edit (review round 2), fitted, conformed" \
    --note 04_right.png="round-3 edit (review round 2), conformed"
