#!/usr/bin/env bash
# nine.sh: all nine looks outside the game -> review/looks_body.png, looks_heads.png (3 x 3: rows A B C, columns A B C)
P=$(realpath "$(dirname "$0")/.."); T=$P/work/tmp; j=(); for t in aa ab ac ba bb bc ca cb cc; do j+=("view.py $T/nine_$t.png Standing:0 $t 0 -25/4/.86/1.85;-25/3/B_Head/.3 560"); done
export CAP=4 TAIL=1; for k in 0 3 6; do $P/scripts/b.sh "${j[@]:$k:3}"; done
python3 -B - "$P" <<'X'
import sys; from PIL import Image; P=sys.argv[1]; a=Image.new('RGB',(1680,1680)); b=a.copy()
for i,t in enumerate('aa ab ac ba bb bc ca cb cc'.split()):
    q=Image.open(f'{P}/work/tmp/nine_{t}.png').convert('RGB'); o=(i%3*560,i//3*560); a.paste(q.crop((0,0,560,560)),o); b.paste(q.crop((560,0,1120,560)),o)
a.save(P+'/review/looks_body.png'); b.save(P+'/review/looks_heads.png')
X
