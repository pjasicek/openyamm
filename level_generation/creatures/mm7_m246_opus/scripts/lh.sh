D=$(dirname "$(realpath "$0")"); "$D/chain.sh" 8 skin.py high.py low.py rig_mesh.py || exit 1
"$D/srv.sh" low "lh at=-.665,-.07,.90 size=.24 res=800 views=-90/0,-60/20,180/0,-120/30" "low_arm at=-.42,0,1.22 size=.70 res=800 views=front,-60/0,back,-35/5"; "$D/srv.sh" high "hh at=-.665,-.07,.90 size=.24 res=800 views=-90/0,-60/20,180/0,-120/30 objs=Skin"; echo QDONE
