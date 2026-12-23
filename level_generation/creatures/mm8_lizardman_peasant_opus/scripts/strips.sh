export TMPDIR=$(dirname "$(dirname "$(readlink -f "$0")")")/work/tmp; P=$(dirname $(dirname $(readlink -f $0))); B=$P/scripts/bl.sh; M=$P/work/mesh_clips.npz; R=$P/review
$B 6 strips_np.py $M $R/s3_attack.png az=0,90 n=11 w=1.35 Attack & $B 6 strips_np.py $M $R/s3_attack_blow.png az=35,-60 n=8 w=1.35 Attack:8-15 &
$B 6 strips_np.py $M $R/s3_hit_fidget.png az=35,90 n=10 w=1.35 Hit Fidget & $B 6 strips_np.py $M $R/s3_death.png az=35,90 n=10 w=1.9 Death & $B 6 strips_np.py $M $R/s3_gait.png az=35,90 n=10 w=1.35 Walk Run Sprint & wait
for h in L R; do $B 6 strips_np.py $M $R/s3_hand_$h.png az=0,90 n=9 w=.62 h=.62 cz=0 follow=B_${h}_Hand Attack:3-19 Hit & done; wait
(LIMIT=900 TAIL=70 $B 6 gate.py "${@:-}") & (LIMIT=900 TAIL=30 $B 6 holes.py) & wait
