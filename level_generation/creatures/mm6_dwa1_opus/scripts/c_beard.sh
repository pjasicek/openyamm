source $(dirname $0)/env.sh      # c_beard.sh: the back edge of the beard, detailed above, game mesh below, back faces hidden
export CULL=1; for m in high low; do S $P/work/$m.blend $P/work/tmp/bd_$m.png views=left,120/0,60/-20,right at=0,-.05,1.10 size=.36 res=700; done; exit 0
