#!/bin/bash
# the pictures Review 1 asked for at STOP A2 -> review/stopA2/ (after stopa.sh)
P=$(cd "$(dirname "$0")/.." && pwd); cd "$P"; O=review/stopA2; T_=work/tmp; export T=2
./py headlook.py $T_/b_m.png mesh=head views=master res=700 > /dev/null & ./py headlook.py $T_/b_d.png mesh=garments,head,headgear views=front,tq,left res=700 tint=1 > /dev/null & ./py headlook.py $T_/b_g.png mesh=low views=front,tq,left res=700 tint=1 > /dev/null &
./py headlook.py $T_/b_h1.png mesh=garments,head,headgear views=180:5,140:5,90:0,-90:0 crop=40,240,1240,1440 res=640 tint=1 > /dev/null & ./py headlook.py $T_/b_h2.png mesh=low views=180:5,140:5,90:0,-90:0 crop=40,240,1240,1440 res=640 tint=1 > /dev/null & bash scripts/gripsheet.sh > /dev/null & ./py outline.py $O/7_outline_200px.png standtest > work/logs/outline.log &
./py strip.py clips $T_/b_w1.png Attack n=1 frames=15-15 size=.5 res=700 views=0:0,60:0,-60:0,90:-40 follow=B_L_Hand cull=1 across=1 wh=1 > /dev/null & ./py strip.py clips $T_/b_w2.png Attack n=1 frames=15-15 size=1.3 res=700 views=20:5,75:5,-60:5,150:10 follow=B_Spine1 cull=1 across=1 wh=1 > /dev/null & wait
python3 - "$P" <<'Q'
import sys
from PIL import Image, ImageDraw
P = sys.argv[1] + '/'; T = P + 'work/tmp/'; O = P + 'review/stopA2/'
def lab(i, t): ImageDraw.Draw(i).text((8, 6), t, fill=(255, 235, 140)); return i
rows = []
m = [Image.open(P + f'references_head/{n}.png').convert('RGBA') for n in ('front', 'three_quarter', 'left')]; box = [(290, 140, 990, 840), (270, 140, 970, 840), (180, 140, 880, 840)]; r = Image.new('RGB', (2100, 2100), (110, 110, 110))
for k, (i, b) in enumerate(zip(m, box)): c = i.crop(b); r.paste(c, (700 * k, 0), c)
for k, (n, t) in enumerate((('b_d', 'detailed mesh'), ('b_g', 'game mesh LOD0, no normal map'))): r.paste(lab(Image.open(T + n + '.png').convert('RGB').resize((2100, 700)), t), (0, 700 * (k + 1)))
lab(r, 'master').save(O + '2_head.png'); a, b = (Image.open(T + f'b_w{k}.png').convert('RGB') for k in (1, 2)); r = Image.new('RGB', (max(a.width, b.width), a.height + b.height)); r.paste(a, (0, 0)); r.paste(b, (0, a.height)); lab(r, 'left wrist at the shot, frame 15').save(O + '5_left_wrist_shot.png')
r = Image.new('RGB', (2560, 1280)); [r.paste(lab(Image.open(T + n + '.png').convert('RGB'), t), (0, y)) for n, t, y in (('b_h1', 'detailed mesh', 0), ('b_h2', 'game mesh LOD0, no normal map', 640))]; r.save(O + '3_hair.png'); Image.open(P + 'review/inputs/g2.png').save(O + '4_right_hand.png')
Q
