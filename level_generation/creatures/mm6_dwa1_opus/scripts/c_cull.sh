source $(dirname $0)/env.sh; export CULL=1; V=$P/work/low.blend      # c_cull.sh: only front faces, magenta-free check for holes: head, whisker, yoke, belt, hem from many sides
S $V $P/review/z_cull_head.png views=front,45/10,90/0,135/10,180/15,20/-25,60/-25,0/50 at=0,-.04,1.14 size=.46 res=700
S $V $P/review/z_cull_body.png views=front,60/15,120/15,180/-25,180/15,240/15,60/-25,0/-60 at=0,0,.72 size=.75 res=700; exit 0
