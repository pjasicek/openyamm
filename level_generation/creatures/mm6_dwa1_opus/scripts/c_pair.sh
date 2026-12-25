source $(dirname $0)/env.sh; T=$P/work/tmp      # c_pair.sh: sprite above, model below, in the sprite's own five views (pair.py puts them together)
for v in front tqr right backr back; do B strip.py $T/p_turn_$v.png zoom=1.50,1.10,.72 Standing:$v:1 | grep -i error; done
for v in front tqr right back; do B strip.py $T/p_head_$v.png on=B_Head zoom=.56,.49,.03 Standing:$v:1 | grep -i error; done
r() { echo $2 | tr ',' ' ' > $T/p_$1.txt; B strip.py $T/p_$1.png zoom=1.9,1.65,.86 $3:front:$2 | grep -i error; }
r attack ${AT:-.13,.33,.47,.60,.633,.80} Attack; r hit .0,.13,.23,.33,.5,.7 Hit; r death .13,.33,.5,.7,.9,1.5 Death
python3 $P/scripts/pair.py; exit 0
