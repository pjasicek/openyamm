N=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; export T=1
one() { c=$1; v=$2; fr=$3; n=$4; rs=$5; sz=$6; fo=$7
  $N/py strip.py frozen/clips work/tmp/fa_${c}_${v}_0.png $c n=$n views=$v frames=$fr res=$rs size=$sz cull=1 $fo > /dev/null 2>$N/work/logs/film.err &
  $N/py strip.py calm/clips work/tmp/fa_${c}_${v}_1.png $c n=$n views=$v frames=$fr res=$rs size=$sz cull=1 $fo > /dev/null 2>$N/work/logs/film.err & }
one Walk2 back 0-24 13 260 1.9; one Walk2 left 0-24 13 260 1.9; one Walk2 front 0-24 13 260 1.9; wait
one Jog back 0-20 11 300 2.0; one Jog left 0-20 11 300 2.0; one Jog front 0-20 11 300 2.0; wait
one Sprint back 0-16 9 340 2.0; one Sprint left 0-16 9 340 2.0; one Sprint front 0-16 9 340 2.0; wait
one Attack back 9-23 15 240 2.0; one Attack left 9-23 15 240 2.2; one Cast back 6-24 15 240 2.0; one Cast left 6-24 15 240 2.0; wait
one Hit back 0-15 16 230 1.9; one Hit left 0-15 16 230 1.9; one Death front 2-36 18 240 1.9; one Death left 2-36 18 240 2.2; wait
one Fidget back 0-80 14 240 1.9; one Fidget left 0-80 14 240 1.9; one Death right 0-14 15 240 2.0; wait
python3 $N/scripts/films.py Walk2=back,left,front Jog=back,left,front Sprint=back,left,front Attack=back,left Cast=back,left Hit=back,left Death=front,left,right Fidget=back,left
