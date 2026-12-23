# the runs alone: solve, gate, belt, stretch, look gate and pictures (work/tmp/r_run.png)
D=$(dirname $0); source $D/env.sh; bash $D/c_only.sh Running,Sprint,Attack; python3 $D/stretch.py Running Sprint Attack > $P/work/logs/str.log 2>&1; bash $D/c_view.sh ../work/tmp/r_run zoom=1.5,1.1,.75 Running:front:0,.07,.13,.2,.27,.33,.4,.47 Running:left:0,.07,.13,.2,.27,.33,.4,.47 Sprint:front:0,.07,.13,.17,.23,.27,.33,.37 Sprint:left:0,.07,.13,.17,.23,.27,.33,.37
[ "$1" ] && B lookgate.py > $P/work/logs/look.log
