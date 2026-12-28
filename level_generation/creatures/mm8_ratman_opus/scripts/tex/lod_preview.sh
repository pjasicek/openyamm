#!/usr/bin/env bash
# lod_preview.sh: quick preview only (plain decimation of LOD0, no LODs are built): full mesh, about 5500, 2500 and 1000 triangles -> review/stopB/7_lod_preview.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_ratman_opus; T=$P/work/tmp; i=0
for r in "" .47 .21 .085; do DECI=$r bash $P/scripts/tex/tv.sh 640 $P/export/mm8_ratman_opus.glb $T/lod_$i.png a Standing:0:-35:5:0,-.12,.80:1.85 Attack:22:-25:5:0,-.25,.85:2.0; i=$((i+1)); done
python3 - $P <<'E2'
import sys
from PIL import Image, ImageDraw
P = sys.argv[1]; o = Image.new('RGB', (4 * 640, 640 + 640 + 260), (149, 155, 166)); d = ImageDraw.Draw(o)
for i, (n, far) in enumerate((('LOD0, 11,730', 0), ('5,500, at 360 px', 360), ('2,500, at 170 px', 170), ('1,000, at 80 px', 80))):
    a = Image.open(f'{P}/work/tmp/lod_{i}.png').convert('RGB'); o.paste(a.crop((0, 0, 640, 640)), (i * 640, 0)); o.paste(a.crop((640, 0, 1280, 640)), (i * 640, 640)); d.text((i * 640 + 10, 8), n, fill=(20, 20, 20), font_size=24)
    if far: s = min(far, 250); o.paste(a.crop((0, 0, 640, 640)).resize((s, s), Image.LANCZOS), (i * 640 + 60, 1282))
o.save(f'{P}/review/stopB/7_lod_preview.png')
E2
