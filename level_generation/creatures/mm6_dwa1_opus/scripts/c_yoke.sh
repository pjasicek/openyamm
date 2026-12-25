source $(dirname $0)/env.sh      # c_yoke.sh: yoke, sleeve hems and boot cuffs with back faces hidden; detailed above, game mesh below
export CULL=1; for m in high low; do S $P/work/$m.blend $P/work/tmp/yk_$m.png views=front,35/15,90/10,back,0/70 at=0,0,.98 size=.62 res=640; S $P/work/$m.blend $P/work/tmp/bc_$m.png views=front,35/5,left,back at=0,0,.27 size=.56 res=560; done; exit 0
