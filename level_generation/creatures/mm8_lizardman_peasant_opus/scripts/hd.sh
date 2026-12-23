#!/usr/bin/env bash
# hd.sh: head.py and its close pictures
export TMPDIR=$(dirname "$(dirname "$(readlink -f "$0")")")/work/tmp; P=$(dirname "$(dirname "$(readlink -f "$0")")"); B=$P/scripts/bl.sh
$B 6 head.py && { $B 6 shot.py $P/work/head.blend $P/review/f1_headg.png at=0,-.09,1.53 views=front,tq,left,top res=900 size=.30 objs=HeadGame,Eye,Fang & $B 6 shot.py $P/work/head.blend $P/review/f1_headw.png at=0,-.09,1.53 views=tq,left res=1200 size=.26 objs=HeadGame wire=1 & $B 6 shot.py $P/work/head.blend $P/review/f1_head.png at=0,-.09,1.53 views=front,tq,left res=1000 size=.30 hide=HeadPlain,HeadGame & wait; } | grep -vE "server_bl|^== shot"
