#!/bin/bash
# girld's fourth review round: work/girld_mm6/h5 (and h3's body) -> work/girld_mm6/h6. Run from the folder
# level_generation/ui/mm6_doll_heads_20261219. See README.md, girld step 9.
set -eu
W=work/girld_mm6
G=girld_mm6
T=$(mktemp -d)
mkdir -p $W/h6
cp $W/h5/*.png $W/h6/

# Body: round 3's chain from h3's body, but the left bust grows outward. The original outline cut its lower half off
# along a diagonal (rows 170-192, poses B and C; "da fehlt richtig viel"); Qwen's B/C painting had it round down to the
# forearm. The bust now stays near its widest column and rounds into the raised forearm (rows 167-193); in pose A the
# sleeve's top goes behind it (below). Waist (rows 212-248) and the right side as in round 3.
python $G/waist_curve.py $W/h3/grldbod.png $T/bod1.png --outward --width 24 --points \
    "160:9.26,163:9.12,166:9.15,168:9.3,170:9.5,172:9.75,174:10.0,176:10.3,178:10.65,180:11.05,182:11.55,184:12.15,186:12.85,188:13.6,190:14.5,192:15.5,193:16.0" > /dev/null
python $G/waist_curve.py $T/bod1.png $T/bod2.png --points \
    "212:24.05,214:24.85,216:25.67,218:26.48,220:27.25,222:27.92,223:28.3,224:28.62,226:29.15,228:29.55,230:29.85,232:30.1,234:30.32,236:30.5,238:30.62,240:30.6,242:30.45,244:30.2,246:29.9,248:29.6" > /dev/null
python $G/waist_curve.py $T/bod2.png $T/bod3.png --side right --near 90 --points \
    "190:70.0,192:71.2,194:72.5,196:74.1,198:75.9,200:77.4,202:78.6,204:79.3,206:79.5,208:79.2,210:78.3,212:76.9,214:75.1,216:73.1,218:71.0,220:68.8,222:66.6,224:64.3,226:62.0,228:60.0,230:57.9" > /dev/null

# Pose A's black outline under the arm ends (left of the hem and down the waist): the game's scaling let it through
# the arms' last soft column as a dark vertical line. Hem and skin beside it take its place.
cp $T/bod3.png $W/h6/grldbod.png
python underlap.py 45 $W/h6 $W/h6/grldbod.png
python $G/under_fill.py $W/h6/grldbod.png $W/h6/grldbod.png --rows 194,211 --cols 10,26 > /dev/null
cp $W/h6/grldbod.png $T/bod4.png

# Stretching the bust outward bent its pleats sideways. Qwen repainted the top on pose B (r4/in_bustB.png from the
# stretched body, prompts/bust_girld_mm6.txt, 0.7 seed 1, the user's pick): both breasts, up to the sleeve, so they
# match; the braid's tip keeps its own pixels.
python pose_repaint.py 45 $W/h6 B $W/r4/bust_d0.7_s1.png --box 96,190,236,330 --write 114,232,206,288 --feather 6 \
    --only bod
python - "$T/bod4.png" "$W/h6/grldbod.png" <<'EOF'
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
before = np.asarray(Image.open(sys.argv[1]).convert('RGBA'))
after = np.asarray(Image.open(sys.argv[2]).convert('RGBA')).copy()
y0, y1, x0, x1 = 132, 172, 48, 76  # the braid's tip (canvas 168-196 x 226-266)
region = before[y0:y1, x0:x1].astype(int)
hair = np.zeros(before.shape[:2], bool)
hair[y0:y1, x0:x1] = (region[..., 0] >= region[..., 1]) & (region[..., 3] > 0)
hair = ndimage.binary_dilation(hair, iterations=1)
hair[:y0] = hair[y1:] = False
after[hair, :3] = before[hair, :3]
Image.fromarray(after, 'RGBA').save(sys.argv[2])
EOF

# The arm ends met the body in straight vertical cuts (the arm layers' last column; the user's red lines). B and C:
# the raised forearm goes behind the body, whose outline runs from the bust over the hem's end down to the waist, with
# the waist's own rim. A: the hanging arm's inner side rounds from the sleeve into its diagonal (an armpit; the waist
# shows beside it).
cp $W/h6/grldbod.png $T/bod5.png
python $G/edge_over.py $T/bod5.png $W/h6/grldrhu.png $W/h6/grldbod.png $W/h6/grldrhu.png --body-rows 194,211 \
    --points "192:15.5,193:16.0,194:16.4,196:16.9,198:17.4,199:17.7,200:19.3,202:20.1,204:20.9,206:21.7,208:22.5,210:23.3,212:24.05" \
    > /dev/null
# A: pose A's arm layer carried the painting of the body beside the sleeve (the old bust with a light spot over the
# sleeve's top, a darker hem and belly beside its band: a colour edge to the body layer's). It is cut along the
# sleeve's own right side down to the band's end; below, the arm's inner side rounds into its diagonal.
python $G/layer_cut.py $W/h6/grldrhd.png $T/rhd1.png --offset 70,-170 \
    --points "171:14.0,175:15.0,180:15.6,185:16.6,190:18.0,194:19.0,198:19.6,201:20.2,204:20.8,206:21.4,207:21.8"
python $G/waist_curve.py $T/rhd1.png $W/h6/grldrhd.png --side right --width 8 \
    --points "37:2.2,39:2.4,42:3.0,46:4.2,50:6.2,54:9.2,57:12.4,60:17.35,62:20.22" > /dev/null
# The sleeve's top still lay over the bust: its old painting, big sequins and a light strip of the bust's rim beside it
# (the user's next mark). It goes behind the bust, so the sleeve comes out from under the bust's curve.
python $G/arm_behind.py $W/h6/grldbod.png $W/h6/grldrhd.png $W/h6/grldrhd.png --offset 70,-170 --rows 170,192
python underlap.py 45 $W/h6 $W/h6/grldbod.png

rm -rf "$T"
python check_doll.py 45 $W/h6 --grow 124,258,146,292
