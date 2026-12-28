#!/usr/bin/env bash
# compare_viewer.sh <model>: the candidate in <model>_astra/ready/ beside accepted Claude models, same viewer, camera and light (about 30 s, headless Chrome).
# The viewer set follows the model (lead E: leade, lead F: leadf); its data file must know the model: run viewer/build_<set>.py after the first ready/.
# Writes <P>/review/claude/compare_{body,back,head,hand}.png. The references are stored pictures in compare_refs/ (models of 25 December 2026).
set -eu
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave; M=$1; case $M in mm6_natf|mm8_m632|mm7_m214|mm7_7m452|mm7_m302) export SET=${SET:-leade} ;; *) export SET=${SET:-leadf} ;; esac
P="$W/../${M}_astra"; [ -d "$P" ] || P="$W/../${M}_opus"; T="$P/work/tmp_compare"; mkdir -p "$T" "$P/review/claude"
python3 - "$M" "$T/shots.json" <<'PY'
import json,sys
s=[['body',"viewer.click('modes','new'); viewer.setTime(0.3)"],['back',"viewer.click('views','back')"],['head',"viewer.click('views','quarter'); viewer.click('focus','head')"],['hand',"viewer.click('focus','right')"],['side',"viewer.click('focus','body'); viewer.click('views','side')"]]
json.dump({sys.argv[1]:s},open(sys.argv[2],'w'))
PY
timeout 90 node "$W/../mm8_m604_opus/viewer/shots.mjs" "$T" "$M" 1600x950 "$T/shots.json"
python3 - "$M" "$T" "$W/compare_refs" "$P/review/claude" <<'PY'
import sys
from PIL import Image,ImageDraw
m,t,r,o=sys.argv[1:]; refs={'body':['mm6_dwa1','mm8_m456','mm6_natm'],'back':['mm6_dwa1','mm8_m456','mm6_natm'],'head':['mm6_dwa1','mm8_m456','mm6_natm'],'hand':['mm6_dwa1','mm7_m222','mm7_m174']}
for v,l in refs.items():
    im=Image.new('RGB',(4*640,706),(20,20,20)); d=ImageDraw.Draw(im)
    for k,(n,p) in enumerate([(m,f'{t}/{m}_{v}.png')]+[(i,f'{r}/{i}_{v}.png') for i in l]):
        im.paste(Image.open(p).convert('RGB').crop((600,96,1230,782)),(k*640,20)); d.text((k*640+6,4),('CANDIDATE ' if k==0 else 'accepted ')+n,fill=(255,220,120))
    im.save(f'{o}/compare_{v}.png')
Image.open(f'{t}/{m}_side.png').convert('RGB').crop((600,96,1230,782)).save(f'{o}/compare_side.png')
PY
echo "written: $P/review/claude/compare_*.png"
