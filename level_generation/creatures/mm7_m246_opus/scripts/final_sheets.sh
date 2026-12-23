#!/usr/bin/env bash
# final_sheets.sh: STOP B pictures from the final model (work/lod0.glb = LOD0 without the lining twins, which Cycles shows as dark facets) -> review/b_*.png
D=$(dirname "$(realpath "$0")"); v() { bash "$D/v.sh" "$@"; }
v b_turn res=900 cols=4 {a,b,c}:Standing:0:{0,-45,90,180}:5:0,0,.98:2.1 &
v b_heads res=800 cols=3 {a,b,c}:Standing:0:{0,40,90}:3:0,-.1,1.60:.44 &
v b_hands res=800 cols=4 b:Standing:0:-20:10:-.42,-.25,.86:.42 b:Standing:0:70:10:-.42,-.25,.86:.42 b:Standing:0:160:20:-.42,-.25,.86:.42 b:Standing:0:0:-20:-.42,-.25,.86:.42 b:Standing:0:0:15:.18,-.3,1.02:.42 b:Standing:0:60:10:.18,-.3,1.02:.42 b:Standing:0:-60:10:.18,-.3,1.02:.42 b:Standing:0:0:55:.18,-.3,1.02:.42 &
# one picture per 0.064 s of game time up to the blow (1.28 clip seconds per game second), then the recovery
v b_attack res=560 cols=6 b:Attack:{0,.2,.33,.47,.6,.67,.73,.77,.8,.87,1.0,1.2}:{-20,-90}:5:0,-.2,1.1:2.7 &
v b_wear res=800 cols=4 b:Standing:0:60:50:.38,0,1.4:.5 b:Standing:0:180:20:0,0,1.2:1.0 b:Standing:0:-90:5:-.33,0,1.15:.8 b:Standing:0:20:10:0,0,.35:.8 & wait
