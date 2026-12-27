source $(dirname $0)/env.sh      # c_slv.sh: both sleeve hems from below and behind, back faces hidden
export CULL=1; S $P/work/low.blend $P/work/tmp/sl_l.png views=30/-30,60/-20,60/-45,120/-30,180/-30 at=.29,0,.88 size=.24 res=560; S $P/work/low.blend $P/work/tmp/sl_r.png views=-30/-30,-60/-20,-60/-45,-120/-30,180/-30 at=-.29,0,.88 size=.24 res=560; exit 0
