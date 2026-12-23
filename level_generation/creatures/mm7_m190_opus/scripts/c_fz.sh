# freeze round, shape only: c_fz.sh [head|low]  parts, mail, head, high, low and close pictures of the game mesh and the detailed one in work/tmp/z_*.png
D=$(dirname $0); source $D/env.sh; L=$P/work/low.blend; H=$P/work/high.blend; Z=$P/work/tmp
{ [ "$1" ] || { B parts.py | grep "PARTS\|rror\|line"; B mail.py | grep "MAIL\|rror\|line"; }; [ "$1" = low ] || { TAIL=60 B head.py | grep "lids\|HEAD\|rror\|line"; B high.py; }; TAIL=60 B low.py | grep "LOW\|lids\|hem\|unfold\|rror\|line\|GRIP low round 5"; } > $P/work/logs/fz.log 2>&1
rm -f $Z/z_hh.png; bash $D/c_fzpic.sh; [ -f $Z/z_hh.png ] || bash $D/c_fzpic.sh cpu
