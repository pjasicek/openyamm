#!/bin/bash
# girlb, mask-fitted, from the free version: build_girlb_fit.sh <torso seed> <out dir>
# free5 (commit 742dafe70c) -> head 94 % (chin below the earrings), sides moved inward, neck 4 rows shorter ->
# neck, shoulders and top repainted in one pass (torso/q_s<seed>.png), left earring (earring/q_s4.png) ->
# fit_free.sh -> elbow and waist rounded -> sword fingers and hanging forearm get their full outline back ->
# remnant of the top at the right arm's inner edge cut -> sword fist repaint (fist3/h_s1.png).
set -e
PY=${PY:-python}; export PY
SEED=$1; OUT=$2
G=work/girlb; F=$OUT/free; W=$OUT/build
rm -rf "$OUT" && mkdir -p "$F" && cp $G/free5/*.png "$F"/
B=$F/grlbbod.png
"$PY" shrink_head.py $G/free5/grlbbod.png $B --scale 0.94 --center-x 61 --chin 118 --base 140 > /dev/null
"$PY" warp_fit.py 41 $B $B --rows 96,204 --center 66 --fade 10 > /dev/null
"$PY" neck_shorten.py $B $B --chin 119 --base 136 --drop 4 --band 32,104 --fade 8
"$PY" region_repaint.py $B $G/torso/q_s$SEED.png $B --box 0,122,166,232 --feather 8
"$PY" region_repaint.py $B $G/earring/q_s4.png $B --box 30,90,70,130 --feather 4
bash fit_free.sh 41 "$F" "$W"
"$PY" round_region.py 41 $W/3_min $W/4 --region 240,280,300,322 --sigma 4 --level 150 > /dev/null
"$PY" round_region.py 41 $W/4 $W/5 --region 112,236,156,320 --sigma 3 --level 150 > /dev/null
"$PY" restore_outline.py $W/1_fit/grlbrhb.png $W/5/grlbrhb.png $W/5/grlbrhb.png --sigma 1.2 --level 128
"$PY" restore_outline.py $W/1_fit/grlblho.png $W/5/grlblho.png $W/5/grlblho.png --rows 0,80 --cols 0,24 --sigma 2 \
    --level 150
"$PY" - $W/5 <<'PYEOF'
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
import conform, poses
d = sys.argv[1]
names = poses.assets(41); poses.BODY_POINT = (60, 47); pts = poses.geometry(41)
p = f'{d}/{names["rhd"]}.png'
a = np.asarray(Image.open(p).convert('RGBA')).copy()
ox, oy = pts['rhd'][0] * 2, pts['rhd'][1] * 2
rgb = a[..., :3].astype(int)
skin = ((rgb[..., 0] > 110) & (rgb[..., 0] - rgb[..., 2] > 40) & (rgb[..., 0] - rgb[..., 1] < 75)
        & (rgb[..., 1] > 60) & (rgb[..., 0] - rgb[..., 1] > 25))
bad = (a[..., 3] > 0) & ~skin
reg = np.zeros(bad.shape, bool); reg[276 - oy:301 - oy, 136 - ox:147 - ox] = True
bad &= reg
lab, n = ndimage.label(bad)
cut = np.zeros_like(bad)
for i in range(1, n + 1):
    c = lab == i
    if (ndimage.binary_dilation(c) & (a[..., 3] == 0)).any():
        cut |= c
a[cut] = 0
al = a[..., 3].copy()
sm = conform.smooth_alpha(al.copy(), sigma=2.0, level=150)
reg = np.zeros(al.shape, bool); reg[270 - oy:310 - oy, 128 - ox:150 - ox] = True
new = np.where(reg, np.minimum(al, sm), al)
a[..., 3] = new; a[new == 0] = 0
conform.soften_rim(a, width=2, sigma=0.8); a[new == 0] = 0
Image.fromarray(a, 'RGBA').save(p)
PYEOF
"$PY" -c "from PIL import Image; im=Image.open('$G/fist3/h_s1.png'); im.crop((0,0,34*12,im.height)).save('$OUT/fingers.png')"
"$PY" hand_merge.py $W/5/grlbrhu.png $G/fist3/h_s1.png $W/5/grlbrhu.png --box 0,0,58,28 > /dev/null
"$PY" hand_merge.py $W/5/grlbrhb.png $OUT/fingers.png $W/5/grlbrhb.png --box 0,0,34,28 > /dev/null
# The elbow, waist and spike steps left the hanging arm (rhd), the raised forearm (rhu) and the waist beside them
# narrower than the bench mask: background showed between arm and body. Give them back their outline.
cp $W/5/grlbrhd.png $W/rhd_before_restore.png
"$PY" restore_outline.py $W/1_fit/grlbrhd.png $W/5/grlbrhd.png $W/5/grlbrhd.png --sigma 2 --level 150 --nearest \
    --rows 0,60
# The strip the arm gained lies against the body: shade it, or it looks lit through.
"$PY" shade_fresh.py $W/rhd_before_restore.png $W/5/grlbrhd.png $W/5/grlbrhd.png --factor 0.55 --rows 0,60
"$PY" restore_outline.py $W/1_fit/grlbrhu.png $W/5/grlbrhu.png $W/5/grlbrhu.png --sigma 2 --level 150
# The bench mask has a 2 px step on the raised forearm's top at the elbow; keep the top edge straight there.
"$PY" -c "
import numpy as np; from PIL import Image
p = '$W/5/grlbrhu.png'; im = np.asarray(Image.open(p)).copy()
im[0:2, :, 3] = 0; im[2, 40:, 3] = np.minimum(im[2, 40:, 3], 64)
Image.fromarray(im, 'RGBA').save(p)"
"$PY" restore_outline.py $W/1_fit/grlbbod.png $W/5/grlbbod.png $W/5/grlbbod.png --sigma 2 --level 150 \
    --rows 160,240 --cols 0,30 --nearest
# The left cup (left on the picture) ran down to a pointed dark tip beside the arm: round the outline there and turn
# the strip below the cup into waist skin.
"$PY" round_region.py 41 $W/5 $W/5 --region 112,196,150,282 --sigma 5 --level 150 > /dev/null
"$PY" cup_tip.py $W/5/grlbbod.png $W/5/grlbbod.png --origin 120,94 --start 140,272 --slope 1.7 --cols 138,150 \
    --rows 270,295 --dark 105 --ref 298 --ref-cols 142,149
"$PY" smooth_both.py 41 $W/5/grlbbod.png $W/5/grlbbod.png --asset grlbbod --region 0,110,26,176 --sigma 5
# The cup's outer edge just above the arm still sat inside the mask (a notch); then Qwen repaints the cup's lower edge
# round with its gold trim and the waist skin below (prompts/cup_bottom_girlb.txt, seed 2, denoise 0.8).
"$PY" restore_outline.py $W/1_fit/grlbbod.png $W/5/grlbbod.png $W/5/grlbbod.png --rows 140,178 --cols 0,22 --sigma 1.5 \
    --level 128 --nearest
"$PY" region_repaint.py $W/5/grlbbod.png $G/cupb/q_s2.png $W/5/grlbbod.png --box 0,150,44,200 --feather 6
# The cup's outer side (left on the picture) as one round curve inside the mask, no corner on top.
"$PY" round_side.py $W/5/grlbbod.png $W/5/grlbbod.png --asset grlbbod --rows 108,186 --sigma 4
"$PY" carve_corner.py $W/5/grlbbod.png $W/5/grlbbod.png --start 53.5,106 --end 40,114 --power 1.5
# The hanging hand went soft in the fit: repainted on the fitted layer (prompts/hand_fix.txt, seed 2, denoise 0.75).
"$PY" hand_merge.py $W/5/grlbrhd.png $G/rhd_fit/h_s2.png $W/5/grlbrhd.png --box 0,70,56,118 > /dev/null
# Raised forearm (lho, right on the picture): blend its top into the upper arm (no light seam at the elbow), then
# even out its inner elbow edge (a notch, ragged partial pixels and pinholes).
"$PY" seam_blend.py $W/5/grlblho.png $W/5/grlbbod.png $W/5/grlblho.png --arm-at 234,296 --body-at 120,94 --rows 10
"$PY" fill_left_dent.py $W/5/grlblho.png $W/5/grlblho.png --asset grlblho --rows 0,36 --sigma 4
# The left hand (right on the picture) filled the whole mask and looked clumsy: shrink it about the wrist.
for n in grlblhd grlblhu; do
    "$PY" shrink_part.py $W/5/$n.png $W/5/$n.png --center 18,84 --toward 18,120 --scale 0.88 --ramp 6
done
# The free layers carry a few stray olive pixels (85,85,0); give them their neighbours' colour.
"$PY" -c "
import glob, numpy as np; from PIL import Image
for p in glob.glob('$W/5/*.png'):
    a = np.asarray(Image.open(p).convert('RGBA')).copy(); c = a.astype(int)
    bad = (c[..., 3] > 0) & (c[..., 2] < 8) & (abs(c[..., 0] - c[..., 1]) < 6) & (c[..., 0] > 40)
    for y, x in zip(*np.nonzero(bad)):
        n = c[max(y - 1, 0):y + 2, max(x - 1, 0):x + 2].reshape(-1, 4)
        n = n[(n[:, 3] > 0) & ~((n[:, 2] < 8) & (abs(n[:, 0] - n[:, 1]) < 6))]
        a[y, x, :3] = n[:, :3].mean(0)
    Image.fromarray(a, 'RGBA').save(p)"
cp -r $W/5 $OUT/fitted
"$PY" conform.py score 41 $OUT/fitted
