#!/bin/bash
# girlc, painted in the original frame (doll.py build 43 --original ... --variant _v4b2), then:
# head 93 % -> neck/shoulders/neckline repaint (torso/q_s1.png) -> review fixes.
set -e
PY=${PY:-python}; export PY
W=work/girlc_orig_v4b2; OUT=${1:-$W/final}
rm -rf "$OUT" && mkdir -p "$OUT" && cp $W/fitted/*.png "$OUT"/
B=$OUT/grlcbod.png
"$PY" shrink_head.py $B $B --scale 0.93 --center-x 66 --chin 92 --base 110 > /dev/null
"$PY" region_repaint.py $B $W/torso/q_s1.png $B --box 0,96,150,184 --feather 8 --backdrop 40,30,25
# ghost of pose A's hand on the hip (visible in B and C), a stray tan pixel
"$PY" heal.py $B $B --box 96,286,128,356 --grain 0.15 --feather 5
"$PY" heal.py $B $B --box 120,284,127,292 --grain 0.1
# gloves in B and C as in A
for n in rhu rhb; do "$PY" glove_match.py $OUT/grlc$n.png $OUT/grlcrhd.png $OUT/grlc$n.png > /dev/null; done
for n in lhu lhd; do "$PY" glove_match.py $OUT/grlc$n.png $OUT/grlclho.png $OUT/grlc$n.png > /dev/null; done
# grey backdrop left on the hair's outline
"$PY" peel_grey.py $B $B --rows 30,130 --spread 20 --dark 40 --rounds 8 --dull 0.45 > /dev/null
# left side of the blouse (left on the picture): one smooth curve instead of the mask's stairs
"$PY" round_side.py $B $B --asset grlcbod --rows 112,192 --sigma 4
# upper arm (right on the picture): the mask's stairs rounded inward
"$PY" round_region.py 43 $OUT $OUT.r --region 250,240,300,310 --sigma 4 --level 150 > /dev/null
rm -rf "$OUT" && mv "$OUT.r" "$OUT"
# blouse at the side of the chest (left on the picture, seen in B and C): dark smear and a skin remnant
"$PY" region_repaint.py $B $W/side/q_s2_left.png $B --box 0,108,26,212 --feather 6 --backdrop 40,30,25
# grey backdrop between the fingers and in the trousers' gap, a gold fleck on the hanging glove, the boot toe smear
"$PY" peel_grey.py $B $B --rows 130,600 --rounds 3 > /dev/null
for n in rhd lho; do "$PY" peel_grey.py $OUT/grlc$n.png $OUT/grlc$n.png --rows 0,400 --rounds 4 > /dev/null; done
"$PY" heal.py $OUT/grlcrhd.png $OUT/grlcrhd.png --box 28,68,38,78 --grain 0.2
"$PY" heal.py $OUT/grlcrhd.png $OUT/grlcrhd.png --box 0,90,40,118 --bright 22
"$PY" heal.py $B $B --box 64,580,88,594 --grain 0.3
# hand on the hip (pose A): the mask's stairs at its underside and the cuff's end rounded inward
"$PY" round_region.py 43 $OUT $OUT.r --region 228,368,264,425 --sigma 5 --level 170 > /dev/null
rm -rf "$OUT" && mv "$OUT.r" "$OUT"
# hand on the hip (pose A) repainted as one gloved hand
"$PY" hand_merge.py $OUT/grlclho.png ${HAND:-$W/hiphand2/h_s1_big.png} $OUT/grlclho.png --box 0,40,50,142 --limit $W/hiphand2/limit.png > /dev/null
# near-black grey shadow band on the outline (shoulders, hair ends), then the stairs on the upper body rounded inward
"$PY" peel_grey.py $B $B --rows 90,230 --spread 14 --dark 20 --rounds 12 > /dev/null
"$PY" round_side.py $B $B --asset grlcbod --rows 108,214 --sigma 5
"$PY" round_region.py 43 $OUT $OUT.r --region 100,180,300,330 --sigma 3 --level 150 > /dev/null
rm -rf "$OUT" && mv "$OUT.r" "$OUT"
# hanging arm (pose A): dull fill colour at the top of the upper arm, a dark brown patch at its inner side
"$PY" heal.py $OUT/grlcrhd.png $OUT/grlcrhd.png --box 74,0,94,15 --grain 0.2
"$PY" heal.py $OUT/grlcrhd.png $OUT/grlcrhd.png --box 84,22,94,40 --grain 0.3 --feather 3
# left shoulder with the hair ends, and the right upper arm: repainted on the smoothed outline (crisp edge again)
"$PY" region_repaint.py $B $W/side2/q_s2.png $B --box 0,96,60,216 --feather 6 --backdrop 40,30,25
"$PY" region_repaint.py $B $W/uarm/q_s1.png $B --box 110,130,166,216 --feather 6 --backdrop 40,30,25
# elbow: the forearm layers' top skin toned like the upper arm above it, the stepped corner rounded inward
for n in lho lhu lhd; do
  at=$([ $n = lho ] && echo 234,296 || echo 258,296)
  "$PY" skin_top.py $OUT/grlc$n.png $B $OUT/grlc$n.png --arm-at $at --body-at 120,94 --rows 14 > /dev/null
done
"$PY" round_region.py 43 $OUT $OUT.r --region 228,280,300,318 --sigma 5 --level 170 > /dev/null
rm -rf "$OUT" && mv "$OUT.r" "$OUT"
# stretched glove (pose A): stairs on the forearm's lower edge rounded inward, the fingertips only lightly (gaps kept)
"$PY" round_region.py 43 $OUT $OUT.r --region 72,300,140,362 --sigma 4 --level 150 --ease 4 > /dev/null
rm -rf "$OUT" && mv "$OUT.r" "$OUT"
"$PY" round_region.py 43 $OUT $OUT.r --region 30,340,100,400 --sigma 1.2 --level 120 --ease 3 > /dev/null
rm -rf "$OUT" && mv "$OUT.r" "$OUT"
# right fist on the picture (lhd, lhu): the old one ran into the image's right and bottom border (fingers cut off);
# the layer grows to 46x128 (lhd/lhu are not in the bench masks) and the lower fist is repainted as a whole gloved fist
# (prompts/fist_glove_girlc.txt, seed 3, the part below row 90)
F=$W/fist
for n in lhd lhu; do
  "$PY" -c "from PIL import Image; import sys; s=Image.open(sys.argv[1]).convert('RGBA'); p=Image.new('RGBA',(46,128)); p.alpha_composite(s,(0,0)); p.save(sys.argv[1])" $OUT/grlc$n.png
  "$PY" hand_merge.py $OUT/grlc$n.png $F/q_s3_low.png $OUT/grlc$n.png --box 0,90,46,128 --limit $F/opaque.png > /dev/null
done
# fuller bust as the MM6 original (the user, 2026-12-20, twice): Qwen on pose B (prompts/bust2_girlc.txt, the original
# doll as the reference, seed 1, denoise 0.72): rounder, lower breasts, the neckline's point at the line under them where
# the belly's band and seams start; into the body only
"$PY" pose_repaint.py 43 $OUT B $W/bust2/q_s1.png --box 100,180,260,340 --write 118,190,244,286 --feather 6 --only bod
# the neckline's two gold bands run on into the belly's two bands, no point, no crossing (the user, 2026-12-20; Qwen on
# pose B, prompts/vee_girlc.txt, seed 2, denoise 0.7)
"$PY" pose_repaint.py 43 $OUT B $W/vee/q_s2.png --box 120,200,240,320 --write 138,202,215,300 --feather 4 --only bod
# the belly's band sat 5 px left of the neckline's point and shifting it left steps (the user): rebuilt straight under
# the point from its clean rows 284-312, from the point down to the buckle (canvas columns 155-173 + 5)
"$PY" tile_band.py $B $B --cols 35,53 --source 190,218 --rows 180,231 --dx 5 --feather 2 --top 5 --mirror
# the neckline's left band curved outward round the breast instead of a straight slant into the point (the user's
# sketch, 2026-12-20; canvas box 140,222,170,270)
"$PY" shift_region.py $B $B --box 20,128,50,176 --dx -3 --margin 8 --bulge
# the choker had a step at the neck's middle (the head's 93 % shrink ends there; the user): its right half down 3 px,
# eased in over 8 px (canvas box 186,184,214,208)
"$PY" shift_region.py $B $B --box 66,90,94,114 --dx 3 --ramp 8 --margin 5 --vertical
# left sleeve on the picture: studded cuff band at the shoulder; the sword arm's forearm (B, C) as the long glove up to
# the body, its studded cuff at the elbow end (sleeve/rough.py; the user 2026-12-20: the glove reaches the elbow)
"$PY" $W/sleeve/rough.py $OUT
# B/C: skin coloured edge pixels the MM6 body had under the bust's lower left (pose A's arm covers them): cloth
"$PY" heal.py $B $B --box 14,172,27,182 --grain 0.1 --feather 1
# pose A: the outstretched arm comes out from behind the fuller chest without a darker patch or step (seed 1, 0.68)
"$PY" pose_repaint.py 43 $OUT A $W/sleeve/qa3_s1.png --box 80,176,176,320 --write 112,236,150,304 --feather 4 --only rhd
# pose A: the outstretched arm's dark top left corner beside a gap in the outline, rounded inward
"$PY" round_region.py 43 $OUT $OUT.r --region 124,256,140,274 --sigma 2.5 --level 160 --ease 2 > /dev/null
rm -rf "$OUT" && mv "$OUT.r" "$OUT"
# no band at the wrists (the user, 2026-12-20): the hip hand's wrist band (pose A) becomes glove before the redraws
"$PY" heal.py $OUT/grlclho.png $OUT/grlclho.png --box 0,74,40,93 --grain 0 --feather 2
# the head 5 px right, over the neck and the choker (the user, 2026-12-20: "kopf ist nach links verschoben"); the
# shrunk head has room inside the original outline; the redraws below repaint the neck from there
"$PY" -c "import conform; conform.original('grlcbod').save('$W/orig_grlcbod.png')"
"$PY" shrink_head.py $B $B --scale 1 --center-x 66 --chin 92 --base 110 --dx 5 --outline $W/orig_grlcbod.png > /dev/null
# the hip hand: the jeans showed through a slit between thumb and fingers (the user: "hand kaputt")
"$PY" close_slit.py $OUT/grlclho.png $OUT/grlclho.png --box 0,104,30,140 --most 6 > /dev/null
# pose A: the gap between the hanging arm and the breast shows the backdrop; the arm's skin runs up into it (the
# user's sketch, 2026-12-20)
"$PY" arm_gap.py 43 $OUT --arm rhd --rows 264,269 --left 131 --source 270
# the upper arm's outline (all poses): the steps before left it in stairs with a light rim, which the redraws then
# paint as lines along the arm (the user, 2026-12-20: "sieht schlimm aus"); smoothed at its width, rim from inside
"$PY" layer_outline.py 43 $OUT --key bod --box 234,250,292,296 --open bottom --current --rim 4 > /dev/null
# holes between the neck and the hair (left by the head's shrinking) show the backdrop in the redraws' input,
# which then paint it: closed first
"$PY" fill_holes.py "$OUT" --row 43 > /dev/null
[ -n "$PRE_WHOLE" ] && exit 0  # stop here to make the Qwen inputs of the redraws below
# one coherent redraw of the upper body over all the patches above (the user, 2026-12-20: shifted and patched pixels
# left steps and seams everywhere): Qwen on pose B (prompts/torso_whole_girlc.txt, input inB2, seed 1, denoise 0.62), into the
# layer on top at each pixel
"$PY" pose_repaint.py 43 $OUT B $W/whole/qB4_s1.png --box 70,170,310,410 --write 86,186,300,404 --feather 6
[ -n "$PRE_ARMS" ] && exit 0
# and of pose A's arms (prompts/arms_whole_girlc.txt, seed 1, denoise 0.62): the hanging arm and the hip hand's glove
# with separate fingers and no wrist band, the upper arm between the sleeve's cuff and the elbow (the body; below it the
# poses differ, the cuff's studs come from pose B's redraw)
for key in rhd lho; do
  "$PY" pose_repaint.py 43 $OUT A $W/whole/qA4_s3.png --box 40,226,290,476 --feather 4 --only $key
done
"$PY" pose_repaint.py 43 $OUT A $W/whole/qA4_s3.png --box 40,226,290,476 --write 236,258,300,308 --feather 4 --only bod
# the hip hand as a gloved fist, like the original's (the user, 2026-12-20, with the MM6 picture): Qwen drew it with
# fingers down the thigh, which read as broken
"$PY" pose_repaint.py 43 $OUT A $W/whole/qH_s3.png --box 200,360,296,456 --write 214,374,292,456 --feather 5 --only lho
# the user, 2026-12-20: the arm looked too thin, fingers cut off: every layer grown back out to the original outline
# where the art fell short of it
# (the head is smaller on purpose; the sword arm's end beside the chest is wider than an arm in the original)
"$PY" fill_to_mask.py 43 $OUT --exempt 140,90,256,228 132,280,150,316 --unmasked > /dev/null
# sword fist (B, C): the original runs into the layer's top row, a straight line that read as cut off (the user,
# 2026-12-20): the top corners rounded into knuckles
"$PY" round_region.py 43 $OUT $OUT.r --region 84,282,124,294 --sigma 4 --level 160 --ease 2 > /dev/null
rm -rf "$OUT" && mv "$OUT.r" "$OUT"
# the joins (elbow of the hanging arm, the outstretched arm under the chest, the body below the sword arm) keep their
# alpha in conform.py smooth: rounded here per pose over all layers, or the grown outline's stairs and the elbow notch
# stay; also the bust's outermost point (a corner)
for region in 228,276,300,318 116,248,146,292 118,236,142,280 128,298,150,326; do
  "$PY" round_region.py 43 $OUT $OUT.r --region $region --sigma 4 --level 150 --ease 3 > /dev/null
  rm -rf "$OUT" && mv "$OUT.r" "$OUT"
done
# the forearm's top is wider than the upper arm's end at the outer side (a step in the outline, the user): rounded
# with a wider blur
"$PY" round_region.py 43 $OUT $OUT.r --region 262,280,302,310 --sigma 6 --level 170 --ease 3 > /dev/null
rm -rf "$OUT" && mv "$OUT.r" "$OUT"
# soft outline everywhere, the outline's shallow waves shaved (alpha only, inward, colours untouched; joins between
# layers stay opaque)
"$PY" conform.py smooth 43 $OUT $OUT.r > /dev/null
rm -rf "$OUT" && mv "$OUT.r" "$OUT"
# elbow seam (dotted line, tone step) from the table geometry; holes the grey removal left in the hair
"$PY" elbow_seam.py 43 "$OUT"
# the upper arm once more after the outline steps (they cut it in stairs, 3 px inside the original, thinner than
# the cuff below it): the original's outline, smoothed
"$PY" layer_outline.py 43 $OUT --key bod --box 234,250,300,296 --open bottom --rim 2 > /dev/null
"$PY" fill_holes.py "$OUT" --row 43 > /dev/null
# the whole arm on the right of the picture in every pose: one outline, even skin, a drawn cuff, a smooth glove, the
# fist; the legs' outline without stairs (2026-12-21)
bash left_arm_girlc.sh "$OUT"
"$PY" fill_holes.py "$OUT" --row 43 > /dev/null
"$PY" check_doll.py 43 "$OUT"
