#!/bin/bash
D=$(cd "$(dirname "$0")/.." && pwd)
"$D/py" shot.py low review/l0.png front,tql,left,back,btq cull=1 & "$D/py" shot.py low review/l1.png front,tql,left,back,up size=.72 at=0,0,1.3 res=900 cull=1 wh=.8 & "$D/py" shot.py low review/l2.png front,tql,left,back,35:-40 size=.32 at=0,-.02,1.56 res=900 cull=1 wh=.9 & wait
