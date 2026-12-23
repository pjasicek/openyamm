export TMPDIR=$(dirname "$(dirname "$(readlink -f "$0")")")/work/tmp; P=$(dirname $(dirname $(readlink -f $0))); B=$P/scripts/bl.sh; R=$P/review
$B 6 garments.py && $B 6 low.py && { $B 6 rig.py & $B 6 shot.py $P/work/high.blend $R/s2_high.png views=front,left,back,tq res=900 hide=SkinPlain,HeadPlain & $B 6 shot.py $P/work/low.blend $R/s2_low.png views=front,left,back,tq res=900 & wait; }
