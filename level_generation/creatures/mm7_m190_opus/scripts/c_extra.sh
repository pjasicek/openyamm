# what c_all.sh leaves out of STOP A: head turn limits, silhouette strip, close views of the detailed head
source $(dirname $0)/env.sh
{ B lookgate.py > $P/work/logs/look.log 2>&1; } & bash $P/scripts/c_view.sh silhouette zoom=1.75,1.5,.85 Standing:front:0,0,0 Attack:front:0.4,.5,.64 & S $P/work/head.blend $P/review/head_high.png views=front,left,back zoom=head res=900 & wait
