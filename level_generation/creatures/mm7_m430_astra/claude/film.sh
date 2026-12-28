#!/usr/bin/env bash
# film.sh <glb> <prefix in work/tmp> <views> <clip[:a-b[:step]]>...  (env H, COLS, HIT, TEX): labelled sheets work/tmp/<prefix><clip>_<view>.jpg
set -e; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra; G=$1; X=$2; V=$3; shift 3; mkdir -p "$P/work/tmp/cells_$X"
timeout 1500 /snap/bin/blender -b --factory-startup -t 4 --python-exit-code 1 -P "$P/claude/film.py" -- "$G" "$P/work/tmp/cells_$X/" "$V" "$@" > "$P/work/tmp/$X.film.log" 2>&1 || { tail -5 "$P/work/tmp/$X.film.log"; exit 1; }
python3 -B - "$P" "$X" "${COLS:-8}" "${HIT:--1}" <<'Q'
import sys,re,collections
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P,X,C,hit=Path(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);D=P/f'work/tmp/cells_{X}';g=collections.defaultdict(list)
for f in sorted(D.glob('cell_*.png')):m=re.match(r'cell_([A-Za-z]+)_(.+)_(\d+)',f.stem);g[m[1],m[2]].append((int(m[3]),f))
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
for (c,v),L in g.items():
    I=[(n,Image.open(f).convert('RGB')) for n,f in L];w,h=I[0][1].size;S=Image.new('RGB',(C*w,-(-len(I)//C)*h),(20,20,20));d=ImageDraw.Draw(S)
    for i,(n,q) in enumerate(I):x,y=i%C*w,i//C*h;S.paste(q,(x,y));d.text((x+6,y+4),f'{c} {n}'+(' HIT' if n==hit and c=='Attack' else ''),(255,60,40) if n==hit and c=='Attack' else (255,240,150),font=F)
    S.save(P/f'work/tmp/{X}{c}_{v}.jpg',quality=88);print(P/f'work/tmp/{X}{c}_{v}.jpg',S.size)
for L in g.values():
    for _,f in L:f.unlink()
D.rmdir()
Q
