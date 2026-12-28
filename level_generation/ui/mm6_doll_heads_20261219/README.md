# MM6 doll heads (2026-12-19)

The twelve original MM6 player dolls (character_data rows 38-49, layer sets `mla*`..`grld*` in
`assets_dev/engine/icons_x2/`) get heads that match their portraits, as `girle` got in `mm6_heather_pc_20261217`.
Only the head, hair and neck are repainted; the outfit, arms and alpha below the cut stay the original pixels.

Model: Qwen-Image-Edit-2511 (Q4_K_M GGUF) with the Lightning 4-step LoRA in a local ComfyUI (`qwen_edit.py` talks to
it on 127.0.0.1:8188).

## Original faces (maintainer, 2026-12-22)

The portraits stay the original MM6 frames (this branch keeps them as on `main`); the dolls get those faces. Hair
and jewellery follow the real MM6 dolls (`grlabod`..`grldbod` in the GOG install's `data/icons.lod`; the layers of
`main` are MMerge's ports), inside the present outline (geometry rule below). Outfits stay; MM6's outfits only on
request. The photographic portraits and their tools are on the local branch `mm6-doll-heads-photo`.

`python head_in.py girla <out dir> --portrait <original frame 01>` puts the original face on the doll's head;
`prompts/orig_head_girla.txt` (image 2 the portrait enlarged on grey, image 3 the MM6 doll's head) at denoise 0.9 keeps
the face and paints MM6's wavy hair (0.8 changes nothing). Then `head_on.py`, `underlap.py`, `check_doll.py`.

## Geometry rule (maintainer, 2026-12-19)

The in-game pieces (body, both arms, the arm variants, the fingers) keep their original size, table offsets and
silhouette: `tools/pc_art/build.py` checks the bench's published masks against the installed layers at the table
offsets, and the equipment art is fitted to them. So the final step for every doll is
`python conform.py fit <row> <new layers> <out>`: padding dropped, each layer's alpha exactly the original's
(opaque where layers meet), bare pixels filled from the nearest painted colour; `python conform.py score <row> <dir>`
gives the bench's silhouette match (all twelve: 100.00 % for the empty-hand and the weapon mask).
`character_data.txt` stays unchanged. Hair that is fuller than the old head is cut at the old outline; hair that is
smaller leaves the old outline filled with smeared hair colour (girla's crown, girld).

girla's head after the rule (chosen variant A): the head pass was repeated from the original head instead of
the new one, `prompts/head_keep.txt` with `back_s4.png` as the face, `--denoise 0.8` (keeps the old head's size,
neck length and outline; 1.0 had painted the head about 20 % smaller and higher, a long neck), merged with
`head_fit.py 39 work/girla/conform work/girla/back_s4.png work/girla/keep08` (its Qwen file copied in first).
`scale_head.py` (head scaled about the chin) was tried and not used.

## All dolls: `doll.py`

`python doll.py build <character row>` runs the girla recipe without stops for one doll, with the layer names and
points from `character_data.txt` and `doll_types.txt` (the men's arm layers are named `male?l..`, one asset can
serve two hand keys): the body gets 24 empty rows on top first (no crown repair needed), the head comes from
portrait frame 01 with `prompts/head_generic.txt` (seed 2), the whole doll in its three poses with
`prompts/whole_generic.txt` at denoise 0.7, and `work/<portrait>/review.png` shows portrait, old doll and the new
doll in poses A, B, C. Rows per type (unpadded): women Qwen input 300, cut 160, face kept above 130; men 260, 125,
105. `python doll.py install <row>` copies `out/` into `icons_x2` and moves the body y up by 12.
Rows: 38 malea, 40 maleb, 41 girlb, 42 malec, 43 girlc, 44 maleh, 45 girld, 46 maled, 47 malee, 48 malef, 49 maleg
(39 girla was made by hand, below).

## girla, step by step

Steps per doll:

1. `python prepare_input.py grla girla01 work/girla` writes `in_doll.png` (top 300 canvas rows of the body, 4x on
   grey) and `in_face.png` (the portrait, 4x on grey).
2. `python qwen_edit.py work/girla/qwen_s2.png prompts/girla.txt work/girla/in_doll.png work/girla/in_face.png
   --seed 2`; try a few seeds and keep the one closest to the portrait.
3. `python merge_head.py grla work/girla/qwen_s2.png work/girla/out`: Qwen above row 160 (12 px feather), the
   original below it; the skin of the body and arm layers is scaled to the new neck's colour (`skin gain`).
   Install `out/grlabod.png` (and the arm layers only when the gain is not about 1).
   Optional outfit detail: the merged doll on grey at 3x (`in_full3x.png`, padded to 504x1784), `prompts/girla_outfit.txt`,
   then `python merge_outfit.py grla work/girla/out_back work/girla/outfit_s2.png work/girla/out_outfit_s2`: Qwen's
   colours below row 130 inside the doll's own alpha (the arm layers still join), gaps filled from the nearest Qwen
   pixel, the arm layers scaled to the new upper-arm skin.
   Better than the outfit-only pass (its arms and hands stayed the old flat ones): the whole doll in its three arm
   poses, `python poses.py compose 39 work/girla/out_back work/girla/poses`, Qwen on each `in_pose<P>.png` with
   `--denoise 0.7` (0.55 changes almost nothing, 1.0 moves the silhouette), then
   `python poses.py cut 39 work/girla/out_back work/girla/poses work/girla/out_whole`: every layer inside its own
   alpha (narrowed to Qwen's soft edge where Qwen drew the figure narrower, never wider), body from pose A, the arms
   from the pose they show in, the head rows from the head pass.
   If the new hair is taller than the old head, the layer's top row cuts it off: put the body's top 276 rows under
   24 grey rows (4x, `work/girla/in_crown.png`), run `prompts/girla_crown.txt` with `--denoise 0.9` (0.8 leaves the
   cut, 1.0 changes the hair colour; Qwen moves the head up 3 doll pixels), then
   `python extend_top.py out_whole2/grlabod.png crown_d0.9.png out_whole2/grlabod_crown.png --shift 3`. The layer is
   24 rows taller, so the body y in `character_data.txt` moves by 12 (girla row 39: -47 to -35).
   `cut` also: closes the thin grey lines Qwen keeps on the old layer seams (they are not background), makes the
   half-transparent last row of a layer opaque where it meets another layer (else the background shows as a line at
   the elbow), gives the outermost pixel ring the colour from one pixel in (Qwen's light rim on grey), and with
   `--taper` lets hair that ends in the head pass's straight cut run out in uneven tips. After `extend_top.py`
   changed the table, pass the old body origin with `--body-point` (else everything is cut 12 pixels off).
   Finally `python round_crown.py out_whole3/grlabod_crown.png out_whole3/grlabod_round.png` rounds the head's outline
   (convex hull, top 52 rows) where the completed crown is narrower than the hair below; that file is installed.
4. Check in game: a startup console file with `doll 1 portrait 39`, `doll 1 clear`, `doll 1 show` and an engine
   screenshot (on Windows the run must be `--visible`, a minimized window captures black).

| Doll | Seed | Cut | Skin gain | Installed |
|------|------|-----|-----------|-----------|
| girla (short hair, superseded) | 2 | 160 | 1.01 1.00 1.04 (arms unchanged) | grlabod.png |
| girla (long hair behind the shoulders, outfit detail; superseded) | head `back_s4` (identity `long_s1`), outfit `outfit_s2` | 190 / outfit 130 | arms 0.885 0.897 0.927 | - |
| girla (chosen) | head `back_s4`, whole-doll passes `poses/qwen_pose{A,B,C}` (seed 2, denoise 0.7, `prompts/girla_whole.txt`) | head 190, poses below 130 | - | `out_whole3/` (`cut 39 ... --taper 100,146,165,192,216 --body-point 60,47`): `grlabod_round.png` (618 rows, body y -35) and all six arm layers |

## girla, final pass (accepted 2026-12-19)

After `conform.py fit` (the 100 % match), in this order, each step's output the next one's input:

1. Head smaller inside its old outline: `python shrink_head.py <body> <out> --scale 0.92 --center-x 67 --chin 88
   --base 112` (scale eases back to 1 between chin and shoulders; the backdrop shows around the head).
2. `python conform.py smooth-poses <row> <layers> <out>`: the outline of each pose (body and arms together) cut to
   a smooth curve, only inward (blur sigma 2.5, threshold 170; 5.0 within 10 px of where a seam meets the
   outline, the elbow); free edges also per layer; grey in arm/hand layers recoloured to skin; near-opaque alpha
   to 255; the outer 4 px of colour softened; pinholes up to 8 px filled.
3. Open hands repainted: the hand over a flat dark backdrop (40,30,25), 10-12x, `prompts/hand_fix.txt` (or
   `hand_fix_l.txt`) at `--denoise 0.75`, three seeds, the best laid back with `python hand_merge.py <smoothed
   layer> <qwen.png> <out> --box x0,y0,x1,y1 --limit <unsmoothed layer>` (gaps open, nothing past the old outline,
   not smoothed again). `shrink_part.py` (a hand smaller about the wrist) was tried and not used.

`conform.py score 39`: 94.30 % empty hand, 94.10 % weapon, nothing outside (girle, accepted: 96 %, 39 outside).
The free version (not fitted to the masks, body y -35) is commit 3bb7c58238; the fitted, reviewed version is fee5f6da45.

Review fixes (in fee5f6da45): `review_parts.py 39 <png>` shows every piece old|new and poses A, B, C.
`fit_forearm.py 39 <layers> <out> lhd lhu --taper 14` matches the shield and grip forearms to the upper arm (tone,
seam, outline). `patch_under.py 39 <layers> work/girla/hip/r_s1.png <out> --box 190,320,290,470 --under lho`
replaces fingers painted into the hip (`prompts/hip_fix.txt`). The sword fist: repainted (`prompts/fist_fix.txt`),
then `shrink_part.py ... --scale 1.15 --limit <original>` to almost its original size. The grip fist:
`prompts/fist_front.txt` seed 4 (knuckles toward the body; the user kept it without the thumb).
In game: `doll 1 equip mainhand 2` (sword, left open hand), `... offhand 99` (shield), `mainhand 6` (two-hander,
grip fist).

## girlb, free version (commit 82b949a3dd)

From `doll.py build 41` (`work/girlb/head`, poses at body point 60,35), in this order:

1. Outfit: `prompts/girlb_whole.txt` (a doll-specific outfit description; `whole_generic.txt` left it soft), seed 2,
   denoise 0.7, `poses.py cut 41 work/girlb/head work/girlb/poses work/girlb/out2_s2 --body-point 60,35
   --head-rows 154 --suffix _g2`.
2. Outline: `python free_smooth.py 41 <layers> <out> --body-point 60,35` (conform.py smooth-poses at the free body
   point).
3. Hands: `hand_input.py` (box over a dark backdrop, 12x) and Qwen at 0.75, `hand_merge.py ... --limit <unsmoothed
   layer>`; boxes rhd 0,70,56,118 (`hand_fix.txt`, seed 2), rhu+rhb 0,0,58,28 (`fist_fix.txt`, seed 2; rhb takes the
   repaint's first 34 columns), lhd 0,70,34,132 and lhu 0,70,34,120 (`fist_front.txt`, seeds 3 and 1). Then pinholes
   closed, `fit_forearm.py 41 ... lhd lhu --taper 14 --body-point 60,35`, the sword forearm's skin matched to rhd's.
4. Hip: `patch_under.py 41 <layers> work/girlb/hip/r_s1.png <out> --box 190,320,290,470 --under lho --body-point
   60,35` (`prompts/hip_fix_girlb.txt`).
5. Hand at the hip: `prompts/hand_rest_l.txt` (fingers loosely closed; thin spread fingers looked pixelated), seed 3,
   `hand_merge.py --limit` an all-opaque image (outline from the repaint, not the old stairs), alpha smoothed
   (sigma 2, level 140, from row 60 down).
6. `all_poses.sh 41 <out.png>`: the five setups in game (it also stops the game processes run_game.py leaves open
   on Windows).

## girlb, fitted (commit fdaa7013a6)

`bash build_girlb_fit.sh 3 <out dir>` rebuilds it from `work/girlb/free5` (torso repaint seed 3); the script
comments each step. Beyond girla's recipe:

- On the free version: `shrink_head.py` 0.94, `warp_fit.py` (sides moved onto the original edges instead of cut),
  `neck_shorten.py` (chin row below the earrings), one torso repaint (`prompts/torso_girlb.txt`) and the left
  earring (`prompts/earring_girlb.txt`), both with `region_repaint.py` (colours only).
- After `fit_free.sh`: `restore_outline.py` gives rhb, lho, rhd (rows 0–60 only, or it fills the finger gaps),
  rhu and the waist their mask outline back (`--nearest`: new pixels take the neighbouring colour, blurred);
  `shade_fresh.py` shades the strip the hanging arm gained against the body (flat, it looked lit through).
- Left cup (left on the picture): `round_region.py`, `cup_tip.py`, `smooth_both.py`, `round_side.py` (one round
  outer curve inside the mask) and a Qwen repaint of its lower edge (`prompts/cup_bottom_girlb.txt`, seed 2).
- `carve_corner.py`: the strap/neck corner; `seam_blend.py` + `fill_left_dent.py`: the shield forearm's elbow;
  `hand_merge.py` with `work/girlb/rhd_fit/h_s2.png` (`prompts/hand_fix.txt` on the fitted layer): the hanging
  hand; `shrink_part.py` 0.88 on lhd/lhu (the left hand looked clumsy at full mask size); stray olive pixels.
- Check the renders without the game first (`doll.pose_picture`, `armcmp.py` draws the original outline in red),
  then `all_poses.sh 41`. Masks: empty hand 94.1 %, weapon 94.4 %, nothing outside.

girla's sword fingers (commit 678e238950): `restore_outline.py` on rhb, the fist repainted (`work/girla/fix10`).

## girlc, painted in the original frame (2026-12-21)

`bash build_girlc.sh` rebuilds `work/girlc_orig_v4b2/final`; the script comments each step. Nothing is painted free and
fitted later: `doll.py build 43 --original --variant _v4b2` stays inside the masks from the start, the body y keeps its
value. Its end, `left_arm_girlc.sh`, holds the order that worked: one outline per arm (`arm_curve.py`), Qwen for the
cloth over that smooth base with the good hand as image 2, then the small edges drawn as supersampled curves
(`touch_girlc.py`, `cuff_again.py`, `side_curve.py`, `stud.py`). Moving pixels spot by spot first cost most rounds.

## girla and girlb, second round (2026-12-21)

`bash build_girlab_r2.sh a|b` rebuilds `work/girl?_r2/final` from commit 678e238950: girlc's arm outlines (the masks are
the same), a Qwen redraw per pose over them, `finish_girlab.sh` for skin hue, stray pixels and edges, then the checks.
Curves have to start and end on the outline that is there (measure the layer), or each end is a step of 1–2 px.
`check_doll.py` still counts 6 and 3 grey pixels: the metal buckles at the boot's edge, not backdrop. girla's 6 seam
pixels were the breast's dark edge over the arm (0 since `cup_edge`). `touch_girlab.py` holds the user's last marks (belt at the hip, arm under
the breast, trims, girlb's shoulder).

The hands are painted at 14x on a flat backdrop and set in with `put_hand.py`, own outline included: moving pixels in
the old thin fingers never satisfied. Fist: girlc's `lhu`, box -14,56,50,124, `prompts/fist_skin_thumb.txt`, seed 1; then
`fist_grip.py` takes the thumb away (around a grip it lies on the far side, and Qwen would not leave it out). Hanging hand: girla's `rhd`, box -6,54,66,122,
`prompts/hand_side_skin.txt`, seed 1 (`h1.png`). The game draws `lhu` for the two-hander and for a second weapon alike;
`lhd` belongs to the shield.

## girld, dirndl and green trousers (2026-12-21)

`bash build_girld.sh` rebuilds `work/girld_orig/final` from the kept Qwen paintings in 45 seconds. The order:

1. Input: `girld/blonde.py` and `girld/merge.py` give the original figure the new blonde head, `girld/base_white.py`
   smooths the outline and whitens the blouse (on the stair-stepped original Qwen kept the green blouse).
2. Outfit painted free at denoise 0.9 (0.8 keeps the old clothes). The user chose two paintings: the head with both
   plaits and the gaze at the viewer from L_1 (seed 1), the clothes from tA (`prompts/girld_whole_tA.txt`, seed 1):
   white blouse with a straight neckline, brown leather bodice, dark green trousers, brown boots, no skirt.
3. Both stand on flat magenta (`prompts/backdrop_magenta.txt`), so they can be cut out, and `fit_warp.py` bends them onto
   the original silhouette (overlap 0.78 -> 0.99): nothing is cut off, no detail is painted twice. `--rigid` keeps the
   face unbent. `girld/join.py` puts L_1 above the bust on tA; `prompts/bust_girld.txt` (denoise 0.55) sharpens it.
4. girla's, girlb's and girld's original arm layers have the same alpha to the pixel, and the bodies are the same from
   the shoulders down. `girld/target.py` therefore takes girlb's approved arms, hands and body outline.
5. `prompts/hip_girld.txt` (seed 1) paints the hip without the hand. `prompts/arm_girld.txt` (denoise 0.6) paints the open
   arm in one piece from the sleeve to the hand, so no elbow shows; `girld/finish.py` gives the hanging forearms the
   same shading row by row and cleans the rims.
6. `soft_edge.py <row> <dir>` takes the pixel stairs off the outline (it fades over two pixels, inside the original
   outline, joints stay opaque). It works for every doll.

7. Head: the painted one was rejected (drawn look, not the portrait's woman, wrong hairline, pale hair).
   `girld/portrait_in.py 0.08` sets the face, hairline and bead band of the portrait onto the doll's head and hides the
   doll's own wider jaw; its number is the slimming of the jaw (0 looked too broad to the user, 0.2 too slim).
   `prompts/hair_girld.txt` ("a real photograph", skin pores, single hairs) at denoise 0.82 paints it, the user chose
   seed 8. `girld/golden.py` gives hair and skin the portrait's measured colours, `girld/real_head.py` lays it on.
   The old outline is wider than this hair and left a straight edge beside the plait: `girld/touch.py` cuts it back.

## Photographic heads for girla, girlb and girlc, sleeves and armour (2026-12-21)

After girld the user wanted the other three heads photographic too; outfit and body stay. From this folder:

1. `python head_in.py <name> <dir>` puts the portrait's face and hairline onto the doll's head (960x1320). It reads the
   installed body: use the layers of commit `7113deb7dc`. girla takes `--doll`: from her portrait every head came out
   broad and dark ("wrong direction", the user), her own doll's slimmer face was wanted.
2. `python qwen_edit.py <out> prompts/photo_<name>.txt <in> --seed N --denoise F`. Chosen by the user: girlb seed 1 and
   girlc seed 4 (0.82), girla seed 22 (0.86). 0.80 stays painted.
3. `python head_on.py <name> <painted> <in> <out body.png>` lays the head on: registered by edges, trimmed to the
   painted hair, neck matched to the doll's skin at the collar, rim of the hair healed.
4. `python sleeve_short.py <girlc|girld> <body> <out>` shortens the sleeve so it ends under the mail sleeves. Only for
   the old long sleeve, never twice.
5. `python underlap.py <row> <layer dir> <out body.png>`, last: the body's skin runs on under the arm layers. Without it
   the scaled doll shows a thin dark line across the arm at the elbow. `check_doll.py` measures it as `gap`.

Armour: `armour_sheet.py` draws dolls in armour as the game does, `armour_fit.py` counts strips of outfit beside every
armour and looks for a better shift. Ten women's armours stood wrong in `item_visuals.txt` (873, 874, 1306, 1670, 1675,
1676, 1679, 1680, 2027, 2042; the old dolls showed the same strips). The four plates are narrower than the body, a
narrow strip stays.

girlb's neck had a dent and a dark crease under the hair on the left: `girlb/neck.py` (once, on the body of commit
`f2bf066b6d`).

## Finished dolls: Qwen originals and comparison (2026-12-23)

Every accepted doll keeps its sources in `dolls/<name>/` (tracked with `git add -f`; `level_generation` images are
otherwise local), so a later change of resolution or model can start again from them:
- `qwen_pose_a.png`, `qwen_pose_bc.png`: the chosen Qwen paintings at full resolution, as Qwen returned them (the
  magenta backdrop pass and the fit onto the outline come after). girlc's pose A is the boots pass (`A_L`), which
  holds the tunic painting; girld's legs come from `qwen_legs.png` (see its step 2).
- `comparison.png`: MM6 | MMMerge (as installed at `57ca766bf1`) | OpenYAMM, pose A, made by
  `python compare_sheet.py <row> dolls/<name>/comparison.png` (the user wants it for every new doll).

| Doll | Row | Pose A | Poses B/C |
| --- | --- | --- | --- |
| girla | 39 | `work/girla_mm6/A2_s2.png` | `work/girla_mm6/C_s3.png` |
| girlb | 41 | `work/girlb_mm6/A_s3.png` | `work/girlb_mm6/C_s4.png` |
| girlc | 43 | `work/girlc_mm6/A_L.png` | `work/girlc_mm6/C2_s1.png` |
| girld | 45 | `work/girld_mm6/G_s1.png` (legs `A_s4.png`) | `work/girld_mm6/BC_s2.png` |
| malea | 38 | `work/men_mm6/malea/test_q/qA_s1.png` | `work/men_mm6/malea/test_q/qC_s1.png` |
| maleb | 40 | `work/men_mm6/maleb/test_q/q_s1.png` | `work/men_mm6/maleb/test_q/qC_s1.png` |
| malec | 42 | `work/men_mm6/malec/test_q/qA_s1.png` | `work/men_mm6/malec/test_q/qC_s1.png` |
| maled | 46 | `work/men_mm6/maled/test_q/qA_s1.png` | `work/men_mm6/maled/test_q/qC_s1.png` |
| malee | 47 | `work/men_mm6/malee/test_q/qA_s1.png` | `work/men_mm6/malee/test_q/qC_s1.png` |
| malef | 48 | `work/men_mm6/malef/test_q/qA_s1.png` | `work/men_mm6/malef/test_q/qC_s1.png` |
| maleg | 49 | `work/men_mm6/maleg/test_q/qA_s2.png` | `work/men_mm6/maleg/test_q/qC_s2.png` |
| maleh | 44 | `work/men_mm6/maleh/test_q/qA_s1.png` | `work/men_mm6/maleh/test_q/qC_s1.png` |

## Checking a doll before review (2026-12-20)

`python check_doll.py <row> <layer dir> [--sheet out.png]` measures what the reviews kept finding: pixels outside the
masks, the elbow seam (dotted line, dark rim, tone step), grey backdrop at the outline, holes, the hand ghost on the hip
in B/C, and outline stairs (shoulders to elbows and all arm layers). Limits are calibrated on the accepted girla and
girlb; exit code 1 when one is over. The sheet zooms into the biggest flagged places. A doll is shown to the user
only after it passes and after zooming into the in-game capture of all five setups.
Generic fixes, no boxes: `elbow_seam.py <row> <dir>` (from the table geometry), `fill_holes.py <dir>`.

## girla in MM6's own style (accepted 2026-12-22)

The user wanted MM6's original clothing on the dolls (`work/mm6_orig/`: the GOG `icons.lod` dolls, magenta backdrop),
while outline, position and gaze stay the MMerge doll's (masks and armour art fit those). Portraits do not change.
girla's scripts are in `girla_mm6/`, work in `work/girla_mm6/` (row 39).

1. Outfit: `prompts/girla_mm6_v2.txt` on pose A with the MM6 doll and arm as images 2 and 3, seed 2, then
   `prompts/backdrop_magenta.txt` and `fit_warp.py --rigid` onto the pose masks (`girla_mm6/masks.py`). Red velvet
   skirt panels with studded leather strips, close-fitting forearms with leather strips, puffed upper arms. The hem
   is straight: `girla_mm6/hem_cut.py` at pose-A row 925 (the legs' gap in the mask starts at 940), then
   `prompts/hem_straight_girla.txt` 0.75 seed 2. Poses B and C from one Qwen pose (seeds that dropped the raised fist
   were rejected); `poses.py cut ... --suffix _<v> --head-rows 0`.
2. Head: the portrait's face pixel for pixel, the hair from the MM6 doll's own head (Qwen invented every face and hair
   it was asked to draw). `girla_mm6/mm6_head_on.py work/mm6_orig/grlabod.png <in_poseA> <mask_A> <out> --eyes 404,128
   --xknots 315,404,499.5` lays the MM6 head on pose A (scaled at the eyes, the hair stretched to fill the outline on
   both sides), `prompts/mm6head_girla.txt` denoise 0.6 seed 1 repaints it, rows above 330 are blended into pose A and
   cut again. Then `girla_mm6/portrait_head.py <cut body> girla01.png <out> --scale 0.575 --drop 9.3 --shift-x 4.67
   --face-only --over <installed body>`: 0.575 is about 7.5 head heights; the MMerge eye middle is 4.7 px left of the
   outline's head middle (its head is turned), the frontal face sits over the neck.
3. Hands: where a repaint shrank or smeared a hand, `girla_mm6/hand_from.py <layer> <earlier layer> <out> --from-row Y
   --alpha` takes the hand below the cuff from the doll of `43f4cca3d9` (same outline), colour-matched (lho row 100,
   rhd 84, lhd and lhu 88). The hip ghost in B/C: `prompts/hip_girla_mm6.txt` through `girla_mm6/hip_in.py` and
   `pose_repaint.py 39 <dir> B <qwen> --box 160,290,300,470 --write 200,370,270,440 --only bod`.
4. The standing leg read as too thin ("normally drawn from the front"): its outer half was nearly backdrop-dark.
   `girla_mm6/leg_lift.py` lights it across its silhouette, `prompts/leg_front_girla.txt` 0.55 seed 4 repaints it
   (`pose_repaint.py ... A --box 120,360,270,710 --write 186,414,264,664 --only bod`), `girla_mm6/kneecap.py --at
   221.5,510 --size 6.5 --gain 1.0` models a front-facing kneecap (Qwen always drew the knee in profile). Slimming the
   other leg instead was rejected.
5. `underlap.py`, `fill_holes.py --row 39`, `soft_edge.py`, `check_doll.py` green, `all_poses.sh 39 <out.png>`.
6. Hip hand, after the commit (the copied hand had a claw-like finger strand from the old mask and pixel steps):
   `prompts/hand_rest_l.txt` 0.7 seed 1 repaints it relaxed (0.7 and 0.8 at seed 1 gave the same picture), merged so
   the alpha only shrinks, `girla_mm6/hand_soften.py --from-row 96` smooths the outline over the body (`soft_edge.py`
   leaves joints opaque) and `girla_mm6/finger_smooth.py --box 6,112,22,132 --fit-from 115 --tip 1.6` redraws the
   thin index finger as a smooth tapering shape with a round tip: blurring it instead cut the tip off.

## girlb in MM6's own style (accepted 2026-12-22)

Same rules as girla: MM6's clothing, the MMerge outline, the portrait unchanged (`girlb01.png` is the face pixel for
pixel). Scripts in `girlb_mm6/` (and girla's in `girla_mm6/`), work in `work/girlb_mm6/` (row 41), final layers in
`work/girlb_mm6/fin`.

1. Outfit: `prompts/girlb_mm6.txt` on pose A with `ref_mm6.png` and `ref_mm6_arm.png`, seed 3 (red-brown tooled
   bodice with a bare midriff, scale-lappet skirt, sandals; the boots and the recoloured leather were rejected), then
   `backdrop_magenta.txt` and `fit_warp.py --rigid 380,125,60,85`. Poses B and C: the same prompt on in_poseC, seed 4
   (its narrow studded cuffs match pose A), fitted onto mask_B and mask_C with `--rigid 316,125,60,85`.
2. Head: `girla_mm6/mm6_head_on.py work/mm6_orig/grlbbod.png <pose A> <mask_A> <out> --eyes 403.5,130 --xknots
   312,403.5,492 --mm6-eyes 65.5,26 --edges 45,89 --hair dark --lock 50,66,66,0.3`, `prompts/mm6head_girlb.txt` 0.6
   seed 2 (a bob with bangs; the long strand over the shoulder was rejected), cut, then `girla_mm6/portrait_head.py
   <body> girlb01.png <out> --scale 0.575 --drop 0 --doll-eyes 67.5,61 --portrait-eyes 56.5,76 --chin 152 --band 0,0
   --face-only` and `girlb_mm6/hair_match.py`: Qwen's hair came out blue, it takes the portrait's colours.
3. Hands: the open hand (rhd, row 88) and the fists in B/C (lhu, lhd, row 84; the thumb lies on the far side of a
   grip) from `43f4cca3d9` with `girla_mm6/hand_from.py --alpha`. The hip hand (lho) was too narrow: widened up to
   main's silhouette (it may grow over the body, not into the backdrop), `prompts/hand_hip_girlb.txt` 0.75 seed 3,
   `hand_merge.py` and `girlb_mm6/hand_fit_right.py` (moves the hand left, row by row, into the allowed outline). Its
   cuff: `prompts/cuff_girlb.txt` 0.7 seed 2, only the lower half merged (the upper one changed the forearm's tone).
4. Elbow of the hanging arm in B/C: `girlb_mm6/joint_fade.py --arm-at 258,296 --body-at 120,94 --rows 16` on lhu and
   lhd (layer points are doubled on the canvas), then `elbow_seam.py`.
5. Hip in B/C (the hip hand painted into the skirt): `girlb_mm6/hip_in.py` + `prompts/hip_girlb_mm6.txt`, then
   `prompts/hip_clean_girlb.txt` 0.75 seed 2, both through `pose_repaint.py 41 <dir> B ... --only bod`.
6. Skirt, right side (the user wanted it to fall straight): `girlb_mm6/skirt_straight.py --rows 368,432` (right edge
   straight down from the widest row, inside main's silhouette), `girlb_mm6/skirt_tail.py --box 224,420,256,448
   --ref-row 449` (the tail down the thigh becomes leg), `prompts/hem_right_girlb.txt` 0.6 seed 3,
   `girlb_mm6/corner_taper.py`, then a level hem over the right leg: `girlb_mm6/hem_level_right.py --cols 198,247
   --top 404 --hem 424 --ref-row 442 --edge 246` and `prompts/hem_level_right_girlb.txt` 0.7 seed 1, each repaint
   followed by `girlb_mm6/backdrop_cut.py`. Levelling the left side too (a shorter skirt) was rejected.
7. Grey backdrop between bodice and left arm in A: `repair_colour.py 41 <dir> --key rhd|bod --box 134,272,146,290
   --bad notred` (a wider box takes gold off the bodice). `fill_holes.py`, `check_doll.py` green, `all_poses.sh 41`.

## girlc in MM6's own style (accepted 2026-12-23)

Same rules as girla and girlb. Scripts in `girlc_mm6/` (and girla's and girlb's), work in `work/girlc_mm6/` (row 43),
final layers in `work/girlc_mm6/c6a`.

1. Outfit: `prompts/girlc_mm6.txt` on pose A with `ref_mm6.png` and `ref_mm6_arm.png`, 0.9 seed 2 (royal blue satin
   tunic with a gold and blue checkered trim, studded belt, blue trousers). Boots: the shafts painted over first, then
   `prompts/legs2_girlc_mm6.txt` 0.75 seed 2 (short plum boots; `legs_girlc_mm6.txt` was the first try). Poses B and
   C: `prompts/girlc_mm6_bc.txt` on in_poseC with the finished pose A as image 2, seed 1. Hip in B/C:
   `girlb_mm6/hip_in.py --row 43` and `prompts/hip_girlc_mm6.txt` 0.7.
2. Head: `girla_mm6/mm6_head_on.py work/mm6_orig/grlcbod.png ... --hair auburn --scale 1.1` (the user picked 1.1 from
   1.0-1.3; MM6's own proportion 1.32 was "viel zu groß"), `prompts/mm6head_girlc.txt` 0.6, `girla_mm6/portrait_head.py
   <body> girlc01.png <out> --scale 0.6325 --drop 0 --doll-eyes 66,58.6 --portrait-eyes 57.7,74 --chin 136 --band 0,0
   --face-only` and `girlb_mm6/hair_match.py --mode auburn` with the MM6 doll as reference (hair "wie MM6"). In review
   the head went to 95 %: `girlc_mm6/head_scale_fill.py --scale 0.95 --centre 66,96 --full 92 --base 99` (about the
   chin; the hair band is stretched so it still fills the outline, the necklace rows stay), the face laid on again
   sharp with `--scale 0.6009 --doll-eyes 66,60.47`.
3. Skin and neck: `girlc_mm6/skin_match.py <dir> girlc01.png grlc --face 66,69.6,21,30 --body-box 50,108,85,150` gives
   every layer the portrait's skin hue. The neck is as wide as the portrait's: 28-29 px in rows 98-124, centred under
   the face middle 66 (`girlc_mm6/neck_widen.py --rows 98,124 --width 29 --centre 66 --ease 5`; a narrower neck made the
   head look shifted right). Its left edge runs as one curve from the jaw to the collar (`girlc_mm6/neck_edge.py
   --edge "86:49 ... 115:51" --cut-until 100`), the hair beside it is `prompts/neck_side_girlc.txt` 0.8 seed 2 laid in
   with `girlc_mm6/merge_left.py --box 32,76,72,124 --keep 41,78,48,94` (face and earring stay pixel for pixel), then
   `girlc_mm6/edge_clean.py --rows 86,111` (one edge line with rim light). The choker of gold beads under the chin is
   `prompts/choker_girlc_mm6.txt` 0.6 seed 2, `girlc_mm6/neck_tone.py` evens the skin under it. A wider neck needs a
   wider chain: `girlc_mm6/chain_mirror.py --axis 66.5` copies its right half mirrored to the left; the middle beads
   were redrawn by hand as 2x2 with their lower rim line.
4. Arms and hands: the forearms take the upper arm's skin (`girlc_mm6/arm_match.py 43 <dir> --hue`). Hands below the
   wrist come from girla's accepted layers (`ad5a8236ec`): rhd and lho `girla_mm6/hand_from.py --alpha`, the fists
   lhd/lhu with `girlc_mm6/wrist_blend.py` (no step at the wrist), the raised fist (rhu/rhb)
   `girlc_mm6/raised_fist.py --arm-gain 1.6,1.65,1.5 --fade 42,52` and `wrist_blend.py --side left --rows 38,20 --limit
   <MMerge rhu>`. Hip hand (lho): only the fingers were too short, the back of the hand fits:
   `girlc_mm6/finger_stretch.py --knuckles 106 --scale 1.3 --from-x 7`, the thumb tip rounded and the dark crease at
   the hand's edge lightened by hand. The forearm edges are smooth curves (`girlc_mm6/edge_aa.py`; the same on girla's
   and girlb's lho, where the mask's own kink showed as stairs), the elbow seam `girlc_mm6/elbow_join.py --offset
   114,202` (lho) and `138,202` (lhd, lhu): a colour join over the top rows at full alpha (an alpha fade fails
   check_doll's gap and step).
5. Clothing: the belt's silver stripes run on to both ends (`girlc_mm6/stripe_extend.py`, bod `--from 32,237 --to
   27`, `--from 91,218 --to 95 --slope -0.3`, the lower one `--from 95,230.6 --to 100 --slope -0.35`), grey flecks
   beside the last stud removed by hand. The checkered trim's grey blotches: `girlc_mm6/trim_fix.py`; its dark gold
   outer edge line has to run unbroken (a 1 px nub or a near-black stretch reads as a gap; set by hand in rows
   364-376).
6. `check_doll.py` green except stairs 116: the narrow background gaps between tunic and hip forearm and between thumb
   and fingers. The user wants them open (filling them with a shadow was rejected). `all_poses.sh 43`. A hair lock over
   the right shoulder was not made.

## girld in MM6's own style (accepted 2026-12-23)

Same rules as girla to girlc, but the head stays Qwen's: the outfit is MM6's original, so no portrait step. Scripts in
`girld_mm6/`, work in `work/girld_mm6/` (row 45), final layers in `work/girld_mm6/h6`. The user's rule for this doll:
steer the first painting (input guide and prompt) instead of fixing it afterwards.

1. Size: with the head touching the frame's top edge Qwen painted the figure smaller, and `fit_warp.py` stretched it
   back (it kinked the round bust, dented the hem and shrank the face by 11 %). The magenta backdrop pass (denoise
   1.0) squeezed it by another 6 %. So `girld_mm6/pad_frame.py pad` gives every pose input and mask a grey margin
   (32 px at the sides, 64 px at top and bottom; masks `--fill 0`), and `fit_warp.py --grey` finds the figure on
   Qwen's own grey backdrop, with no magenta pass. `--rigid` can now be given more than once: face and bust. The fit
   scale is then about 1.01/0.99.
2. Outfit: `prompts/girld_mm6_v3.txt` on pose A, 0.9 seed 4. The first prompt said "puffed sleeves", but MM6's
   sleeves are straight. This painting gave only the legs (breeches, ankle sandals): fitted with the legs' gap closed
   (`girld_mm6/fit_mask.py`, `fitD_s4`). `girld_mm6/skirt_guide.py in_poseA mask_A installed <out> --legs fitD_s4`
   paints a short guide skirt into pose A over those legs; padded, it is the input for `prompts/girld_mm6_v4.txt` with
   `ref_mm6.png` and `ref_mm6_arm.png`, 0.9 seed 1. At other seeds and with similar prompts, Qwen copied MM6's fists
   from image 2.
3. Hem: Qwen always paints the hem straight across the legs' gap, and fitting that onto the mask dents it there
   ("deine Transformation macht dort eine Delle"). A prompt for a curved hem did not work. Instead
   `girld_mm6/hem_wave.py <fit on the closed mask> <fit on the real mask> maskP_A <out> --left-depth 40
   --right-depth 30` keeps Qwen's hem from the fit with the gap closed (`fit_mask.py maskP_A --rows 1030,1095 --cols
   402,482`) and lifts it into a soft arch with its top over the gap, as on MM6's doll. The legs below the arch come
   from the fit on the real mask. The user picked the depths from a row of variants. Then `pad_frame.py crop` gives
   pose A.
4. Poses B and C: `prompts/girld_mm6_bc.txt` on the padded in_poseC with pose A as image 2, 0.9 seed 2, fitted onto
   mask_B and mask_C with `--grey --rigid 311,214,60,85 --rigid 233,504,75,90` (pose A's ellipses, moved by the
   boxes' 99 px). B and C give only the arms and the hip under pose A's hand; legs and hem come from A.
   `poses.py cut 45 installed poses g1 --suffix _g1 --head-rows 0`.
5. Hands: the hip hand (lho) is girla's accepted relaxed hand (`a702108b96`), taken with `girla_mm6/hand_from.py
   --from-row 96 --alpha --match-rows 96,102`; the hanging fists (lhu, lhd) are girla's too (`--from-row 86 --alpha`,
   then one gain per channel to the hip hand's skin). Hip in B/C: `girlb_mm6/hip_in.py --row 45 --skin 55,80,92,146`,
   `prompts/hip_girld_mm6.txt` 0.75 seed 1, `pose_repaint.py 45 <dir> B ... --box 160,290,300,470 --write
   200,360,256,442 --feather 4 --only bod`. Seven orange pixels on bod (x 112-118, y 315-321) were set to the median of
   their green neighbours. `underlap.py`, `fill_holes.py --row 45`, `soft_edge.py`. The hanging arm in B/C starts
   under the sleeve, so `girlc_mm6/arm_match.py` finds no body skin above it, and Qwen had painted it paler:
   `girld_mm6/arm_tone.py <lhu|lhd> <lho> --until 60 --ease 10` gives it the tone of the same arm in pose A.
6. Review round (the user's marks on the all-poses picture):
   - Cuffs: Qwen's cuffs on the left arm (lho, lhu, lhd) reached down to the wrist; the user wanted them where the right
     arm's sits, "wie links". `girld_mm6/cuff_short.py --band 46,82 --to 37,66 --skin 28,35 --hand 87` (lhu, lhd) and
     `--band 46,95 --to 45,74 --skin 36,43 --hand 97` (lho) moves the cuff up, a little shorter, with skin below.
   - Arms: that guide, `girld_mm6/pose_crop.py` of each pose's box 200,240,310,440 and `prompts/arm_hip_girld_mm6.txt`
     (A) or `arm_fist_girld_mm6.txt` (B, C), 0.6 seed 1. A first (`--write 222,250,306,440 --only lho`, then
     `--write 238,262,306,312` for the body under the sleeve: a dark smudge in A, a pale rectangle in B/C), then B and
     C repainted from that (`--write 240,280,306,440 --only lhu|lhd`).
   - Raised fist: a hard line across the back of the hand. Under rhb, rhu still had the installed doll's pale colours,
     which showed through rhb's soft edge next to a weapon. `prompts/fist_raised_girld_mm6.txt` 0.6 seed 1 on B's box
     20,250,170,340 (`--write 20,250,141,340`), then rhu takes rhb's colours wherever rhb has alpha.
   - Waist: the body's left side was one straight vertical line in B/C. `girld_mm6/waist_curve.py --rows 212,256
     --depth 4` moves it inward along a sine (only inward; the rim shading moves with it).
   - Hem end under the hip hand: a thick gold block with a dark notch. `girld_mm6/hem_end.py --cols 94,120 --fit 80,99
     --col-feather 5` continues the hem along its line, `prompts/hip_girld_mm6.txt` 0.55 seed 1 through
     `pose_repaint.py ... B --write 208,402,246,444 --only bod`.
   - Then `underlap.py`, `fill_holes.py --row 45`, `elbow_seam.py`, `check_doll.py`, `all_poses.sh 45` (`h3`).
7. Second review round:
   - The cuffs differed between A and B/C ("das geht nicht"); B/C's was the right one. `girld_mm6/band_copy.py lho lhu
     --rows 44,74 --from 39,66` copies it onto the hip arm row by row across the arm; lhd takes lhu's arm rows 0-84
     (same alpha), so B and C are the same too.
   - Under the sleeve the body's skin beside the hanging arm's top showed in B/C as a darker strip with a corner (it
     was painted for A's arm). `girld_mm6/arm_top_from.py 45 <dir> lhu|lhd lho --full 8 --fade 18` gives lhu's and
     lhd's top rows pose A's colours (lho, same outline there), easing out at lho's narrower right rim.
   - The bust was cut off by a vertical line in B/C ("die Brust ist immer noch abgeschnitten"): the body's left
     outline runs straight in rows 232-264 (A's sleeve hides its end). `girld_mm6/waist_curve.py --points
     "134:15,138:15.5,142:14.5,146:13,150:11.8,154:10.8,158:10.3,162:10.6,166:11.8,170:14,174:16.5,178:18.5,182:20.3"`
     rounds its lower curve (layer rows and columns, inward only).
   - `underlap.py`, `fill_holes.py --row 45`, `elbow_seam.py`; `check_doll.py 45` is green (stairs 90), then
     `all_poses.sh 45` (`h4`).
8. Third review round (`girld_mm6/round3.sh`, h4 and h3's body to `h5`). The user found a new corner where round 2's
   bust curve ended, the template's own corner under the bust still there, and crooked cuffs ("schief am Arm"):
   - Body from h3, round 2's curve dropped. `girld_mm6/waist_curve.py` now sets edges to a fraction of a pixel and
     can work on a right edge (`--side right --near X`). Left side: one curve from the bust's widest row round into
     the raised forearm (rows 160-191); rows 192-210 stay, as A's sleeve and B/C's forearm cover them, and the body's
     dark rim must stay under the arm ends there (moving it showed as a black line beside them). Below the forearm
     the waist (rows 212-248). Right side: the waist's V just under the top, rounded (rows 190-230).
   - Cuffs: `girld_mm6/band_wrap.py` takes lhu's cuff, straightens it between its four rim lines and puts it square
     to each arm's fitted axis, with bare skin first where the old cuff was and the arm's own shading across the
     band (on the hip arm a bright rim end against the dark-shaded outline read as a corner). lhd takes lhu's rows
     0-84. The pale skin line under the cuff is gone in all poses.
   - The raised forearm's top met the body in a 1 px step (rhu rows 2-3 had been made opaque): the installed doll's
     soft ramp there. `underlap.py`.
   - `check_doll.py` has a new check, corner: sharp bends in the body's own outline between the arms' tops and the
     hip hand, away from the arms (the outline turns by more than 25 degrees over 3 and over 6 rows on each side).
     It finds h4's two bust corners; h5 has none. It also flags the template's corners that girla, girlb (bust) and
     girlc (right waist) still have. `check_doll.py 45` green (stairs 72), `all_poses.sh 45` (`h5`).
9. Fourth review round (`girld_mm6/round4.sh`, h5 and h3's body to `h6`). The user: the left bust in B/C is no small
   corner, "da fehlt richtig viel". The original outline cut the bust's lower half off along a diagonal (rows
   170-192), where pose A's hanging arm lies over the body; Qwen's B/C painting (`BC_s2`) had the bust round down to
   the forearm. So the outline grows past the original there, and only there: `waist_curve.py --outward`
   stretches the first `--width` px of each row out to the curve, so the dark rim moves with the edge. The bust stays
   near its widest column (x 9) and rounds into the raised forearm (rows 167-193, up to 9 px past the old edge).
   Pose A's arm covers it but for 4 px beside the sleeve, which make the sleeve's side smoother. `check_doll.py
   --grow x0,y0,x1,y1` names the canvas box where the outline may grow and reports those pixels as grown:
   `check_doll.py 45 work/girld_mm6/h6 --grow 124,258,146,292` (grown: A 4, B 124).
   The user's next marks, on the same round:
   - The stretch bent the pleats sideways. Qwen repainted the top on pose B (`girld_mm6/pose_crop.py ... B
     work/girld_mm6/r4/in_bustB.png --box 96,190,236,330`, `prompts/bust_girld_mm6.txt`; the user picked 0.7 seed 1
     from 0.55/0.7 x seeds 1-2): `pose_repaint.py ... --write 114,232,206,288 --only bod`, both breasts up to the
     sleeve so they match, the braid's tip kept as it was (its pixels restored).
   - A dark vertical line where the arms end: the body kept pose A's black outline right under the arm layers'
     last column, and the game's scaling let it through. `girld_mm6/under_fill.py` gives it the hem's and the
     skin's colours. The ends were still straight vertical cuts (dark arm skin against the light belly): with
     `girld_mm6/edge_over.py` the raised forearm (B, C) goes behind the body, whose outline runs from the bust over
     the hem's end down to the waist with the waist's own rim; the body's pixel on that outline is opaque where the
     forearm lies behind it (else the backdrop showed through, check_doll's pinhole). In A, `waist_curve.py --side
     right` on rhd rounds the hanging arm's inner side from the sleeve into its diagonal (an armpit). The tool once
     made a hole in the hem opaque without a colour (a black dot): pixels it uncovers take their right neighbour's.
   - In A a light spot beside the sleeve and a colour edge to the belly: rhd still carried pose A's own painting of
     the body next to the arm (the old bust's bright green, darker belly skin and hem), which now stood against the
     repainted bust and the lighter belly. `girld_mm6/layer_cut.py` cuts rhd along the sleeve's own right edge
     (body rows 171-207, `--offset 70,-170`), and `waist_curve.py --side right` rounds the armpit from row 207 on.
     The sleeve's top still lay over the grown bust (its old painting: big sequins, a light strip of the bust's rim
     beside it). `girld_mm6/arm_behind.py` puts rhd behind the body in rows 170-192 (where the body is opaque the arm
     goes, at the body's soft edge its pixel becomes the body's edge over the arm), so the sleeve comes out from under
     the bust's curve and A shows the same bust edge as B and C.
   `check_doll.py 45 work/girld_mm6/h6 --grow 124,258,146,292` green (outside 0, pinhole 0, stairs 69, corner 0),
   `all_poses.sh 45`. Final layers: `work/girld_mm6/h6`.

## After the merge: portrait hair and face, helms (maintainer, 2026-12-23)

The maintainer's review of PR #228 wanted the heads closer to the portraits, and helms that fit.

- `python portrait_heads.py <out dir>` makes the installed `grlcbod.png` and `grldbod.png` from the bodies of commit
  `85ccbb3f2e`, with the portraits' own pixels and no image model. girlc has the portrait's dark brown, full hair
  instead of MM6's auburn (the long locks are recoloured to match). girld has the portrait's face inside her painted
  hair and beads, toned to her skin. `check_doll.py`: girld green; girlc as before (stairs 115, corner 9).
- The heads of girla, girlb and girlc sit lower and further right than the MMMerge heads the helms were fitted to, so
  helms covered half the face. `complex_item_picture_offsets.txt` shifts all 85 helms (engine, MM9, Xeen, Hesper) for
  character_data rows 39 (5, 6), 41 (5, 7) and 43 (4, 6). A new helm needs a row for each of the three. girld's head is
  where the old one was and needs none.
- `conform.py` takes the original pieces from commit `57ca766bf1`: `main` holds the new dolls since the merge.

## The men in MM6's own style: variant sheets (2026-12-23)

Not used in the end: the user chose the route of the next section on 2026-12-24.

The eight men (rows 38 malea, 40 maleb, 42 malec, 44 maleh, 46 maled, 47 malee, 48 malef, 49 maleg) get MM6's
original clothing on the MMerge outline, as the women did, and a head painted by Qwen after the portrait (the user's
choice for the men; not the portrait's face pixel for pixel). On the user's word this pass makes only variant sheets
to pick from: nothing is fitted to the layers or installed yet. Scripts in `men_mm6/`, work in `work/men_mm6/male<m>/`.
The MM6 originals are `mlabod`..`mlhbod` and `ml?arm1`/`ml?arm2` of the local MM6 `data/icons.lod` (malec's key colour
is cyan, the others magenta), copied to `work/mm6_orig/`. The old unreviewed men's pass of 2026-12-19 (the modified
`male*` and `ml?bod` layers in icons_x2) is kept in `work/men_old_pass_20261219/`.

1. `men_mm6/setup.sh`: the MMerge layers (as installed at `57ca766bf1`) into `mmerge/`, `poses.py compose`, `girla_mm6/masks.py`, inputs
   and masks padded with `girld_mm6/pad_frame.py`; `men_mm6/make_refs.py` the references (MM6 doll, its upper body,
   arm2, head, and portrait frame 01 enlarged 4x on grey); `men_mm6/face_box.py` and `men_mm6/parts.py` the rigid
   ellipses of face, hands and feet (`face_rigid.json`, `parts_rigid.json`).
2. Outfit: img2img at 0.85-0.9 straightened the men's bent-knee stance in every seed (0.8 changed nothing), so the
   outfit is an edit at denoise 1.0: `prompts/male<m>_mm6_edit.txt` ("Change only the clothing of the man in image 1.
   Keep his ... exact pose and stance ..."), image 2 the MM6 doll (seeds 1-2) or its upper body (seeds 3-4), image 3
   the MM6 arm, on `inP_A_soft2.png` (6x box down and up, blur 1.5: on the plain input Qwen copied the pixel stairs).
   `men_mm6/run_outfits.sh`. The prompts were checked against each MM6 doll and now ask for no floor shadow.
3. Fit: `fit_warp.py --grey --no-shadow` with `--rigid` for the face, both hands and both feet (`men_mm6/fit_all.sh`);
   bending them onto MMerge's jagged hands and feet smeared them. `--no-shadow` drops Qwen's floor shadow (it had
   been fitted into the standing shin): in the lowest 30 % everything more than 14 px outside the target, and nearer
   only the blue-grey shadow colour. Colour alone took black and teal shoes and light blue stockings for shadow.
   `--free-out` keeps the painting's own silhouette, so the sheets show hands and feet in their painted shape (feet
   cut to 8 px around the outline, where the floor's last specks lie).
4. Head: asked to paint the portrait's man, Qwen invented a younger, prettier one with blue eyes. So the portrait
   itself (face and hair, frame 01) is laid on the doll first, scaled by the eye distance x0.95 onto the doll's eye
   middle (`men_mm6/head_in.py`, eyes read off grids in `eyes.json`), and Qwen only blends it in
   (`prompts/men_head_blend.txt`, image 2 the portrait, denoise 1.0, seeds 1-4). With the MM6 doll's head as image 3
   (`men_head_blend_mm6.txt`) Qwen took its blue eyes even when told not to. `men_mm6/head_lay.py` puts the painted head
   back (fading out over the neck, the body painting's pixels where Qwen's light backdrop reaches in). Head 0 is the
   portrait laid on without Qwen. `men_mm6/run_heads.sh` (heads on outfit variant 1).
5. Sheets: `men_mm6/outfit_sheet.py` (MM6 | MMerge now | variants 1-4 on the outline) and `men_mm6/head_sheet.py`
   (portrait | MM6 doll | MMerge now | heads 0-4, cut to the outline), copies in `work/men_mm6/tafeln/`.

## The men, final route: MMerge's own doll painted finer (2026-12-25)

The user dropped the variant sheets above for a simpler idea: MMerge's own doll and clothing stay, Qwen only improves
the quality, and the face is the original portrait's. maleb went first (accepted 2026-12-25), the other seven follow by
a slightly better way. Work in `work/men_mm6/male<m>/`, layers in its `layers_own/`, settings in
`men_mm6/own_outline.json`.

1. `men_mm6/setup.sh` (step 1 above) and `men_mm6/head_place.py` (where the portrait sits), then
   `men_mm6/run_quality.sh [letters]` (needs ComfyUI): the portrait laid on the smoothed poses A and C, then
   `prompts/men_quality_only.txt`, edit at denoise 1.0. `men_mm6/no_strip.py` first takes a grey-violet rest of maleb's
   vest out of the inputs of malea, malec, maled and maleh (it is in MMerge's own arm layers, and Qwen painted it as a
   strap).
2. `bash men_mm6/build_aligned.sh <letter> [seed A] [seed C]`, seed 1 for all but maleg (`g 2 2`: seed 1 gave his
   leather cuirass a white shine). It runs
   - `men_mm6/align.py`: Qwen's painting laid back onto its input by patch matching, about 0.5-1 px off afterwards.
     Head, arms and clothing then lie on the layers, so nothing has to be moved by hand.
   - `men_mm6/quality_pose.py <m> <pose> ... --chroma 14 --depth 12`: the leg outline (with the defaults malef's light
     boots and malec's shoes were cut away as floor).
   - `men_mm6/own_outline.py`: the figure along Qwen's own outline; inside the hair and jaw line the portrait's face.
     Qwen's hair, ears, neck and collar stay: the whole portrait laid over them showed as a double jaw and double ears.
   - `men_mm6/build.sh`: cut into layers, body edge under the arm (`vest_edge.py`), raised arm (`sword_arm.py`), joins,
     `elbow_stub.py`, `check_doll.py`. malee also gets `sword_bracer.py`: Qwen's pose C lost the copper ornament of
     his bracer, so the raised arm (rhu) takes the hanging arm's (lhu) (added after the merge of PR #245).
3. maleb is older than `align.py`; his head is the portrait alone and his arms are moved by hand. His pose C:
   `python men_mm6/parts_c.py`, `men_mm6/flat_backdrop.py` on `test_q/qC_s1.png` into `final/C2_s1.png`,
   `python men_mm6/pose_c.py b 1`. Then `python men_mm6/own_outline.py b work/men_mm6/maleb/test_q/q_s1.png` and
   `T=work/men_mm6/maleb/template bash men_mm6/build.sh b work/men_mm6/maleb/layers_own`.

What went wrong on the way and is worth knowing for a next doll:
- Qwen repeats weak marks of the input as hard ones: a fold in the hanging upper arm became a second piece of skin
  (`arm_fold`), a faint shadow at the knee a slit (`scratches`), the sleeve got lacing too small to survive (`cuff`).
- The two paintings are lit differently. The strip that the hanging arm hides comes from pose C, so it is only as wide
  as the arm covers and takes pose A's brightness; at 11 px it cut malec's white stripe off.
- Look at the result on a light backdrop as well as a dark one, and at poses B and C at the elbow.
- `check_doll.py` stays red for the men on real material: finger outlines (stairs), belt, sleeve and hip corners
  (corner), metal, grey leather and the headband (grey), bracer rims (seam). maleb was accepted with the same marks.
- Captures of several men at once: `BIN=build/game/<copy>.exe bash all_poses.sh ...`, each run with its own copy.
