#!/bin/bash
# girld's third review round: work/girld_mm6/h4 (and h3's body) -> work/girld_mm6/h5. Run from the folder
# level_generation/ui/mm6_doll_heads_20261219. See README.md, girld step 8.
set -eu
W=work/girld_mm6
G=girld_mm6
T=$(mktemp -d)
mkdir -p $W/h5
cp $W/h4/*.png $W/h5/

# Body: h3's, without round 2's bust curve (it ended in a new corner). Left side: the bust rounds into the raised
# forearm (rows 160-191; rows 192-210 stay, the arms cover them in every pose), then the waist below the forearm
# (rows 212-248). Right side: the waist's V just under the top, rounded.
python $G/waist_curve.py $W/h3/grldbod.png $T/bod1.png --points \
    "160:9.3,163:9.12,166:9.45,168:10.1,170:11.35,172:13.2,174:15.1,176:17.0,178:18.75,180:20.15,182:21.0,184:21.45,186:21.65,188:21.75,191:21.8" > /dev/null
python $G/waist_curve.py $T/bod1.png $T/bod2.png --points \
    "212:24.05,214:24.85,216:25.67,218:26.48,220:27.25,222:27.92,223:28.3,224:28.62,226:29.15,228:29.55,230:29.85,232:30.1,234:30.32,236:30.5,238:30.62,240:30.6,242:30.45,244:30.2,246:29.9,248:29.6" > /dev/null
python $G/waist_curve.py $T/bod2.png $W/h5/grldbod.png --side right --near 90 --points \
    "190:70.0,192:71.2,194:72.5,196:74.1,198:75.9,200:77.4,202:78.6,204:79.3,206:79.5,208:79.2,210:78.3,212:76.9,214:75.1,216:73.1,218:71.0,220:68.8,222:66.6,224:64.3,226:62.0,228:60.0,230:57.9" > /dev/null

# Cuffs: lhu's cuff straightened (its four rim lines) and set square to each arm's axis; lhd takes lhu's arm rows.
LINES="5:44.5,9:43,11:41.3,26:41;5:49,9:47.5,11:45.5,13:45,17:44,26:44;8:64,11:62.5,13:62,18:61.5,26:61.5;8:66,11:65.5,13:65,26:64.8"
python $G/band_wrap.py $W/h4/grldlhu.png $W/h4/grldlhu.png $W/h5/grldlhu.png --lines "$LINES" \
    --levels 0,0.167,0.875,1 --span 0.03,0.92 --axis 25,80 --at 41,65 --base 38,69
python $G/band_wrap.py $W/h4/grldlho.png $W/h4/grldlhu.png $W/h5/grldlho.png --lines "$LINES" \
    --levels 0,0.167,0.875,1 --span 0.03,0.92 --axis 25,80 --at 47,73.5 --base 41,77
python - "$W" <<'EOF'
import sys
import numpy as np
from PIL import Image
w = sys.argv[1]
lhu = np.asarray(Image.open(f'{w}/h5/grldlhu.png').convert('RGBA'))
lhd = np.asarray(Image.open(f'{w}/h4/grldlhd.png').convert('RGBA')).copy()
lhd[:85] = lhu[:85]
Image.fromarray(lhd, 'RGBA').save(f'{w}/h5/grldlhd.png')
# The raised forearm's top met the body in a 1 px step: the installed doll's soft ramp there.
rhu = np.asarray(Image.open(f'{w}/h5/grldrhu.png').convert('RGBA')).copy()
installed = np.asarray(Image.open(f'{w}/installed/grldrhu.png').convert('RGBA'))
rhu[2:4, 44:58, 3] = installed[2:4, 44:58, 3]
Image.fromarray(rhu, 'RGBA').save(f'{w}/h5/grldrhu.png')
EOF

python underlap.py 45 $W/h5 $W/h5/grldbod.png
rm -rf "$T"
python check_doll.py 45 $W/h5
