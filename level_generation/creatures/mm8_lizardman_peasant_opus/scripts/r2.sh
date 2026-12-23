P=$(dirname $(dirname $(readlink -f $0))); B=$P/scripts/bl.sh
( $B 6 head.py && $B 6 shot.py $P/work/head.blend $P/review/s1_head.png zoom=head views=front,tq,left,back hide=HeadPlain ) &
( $B 6 skin.py && { $B 6 shot.py $P/work/skin.blend $P/review/s1_hand.png zoom=hand views=front,left,right,tq hide=SkinPlain & $B 6 shot.py $P/work/skin.blend $P/review/s1_foot.png zoom=foot views=front,left,tq,top hide=SkinPlain & wait; } ) & wait
