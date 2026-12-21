# MM6 doll heads (2026-12-19)

The twelve original MM6 player dolls (character_data rows 38-49, layer sets `mla*`..`grld*` in
`assets_dev/engine/icons_x2/`) get heads that match their portraits, as `girle` got in `mm6_heather_pc_20261217`.
Only the head, hair and neck are repainted; the outfit, arms and alpha below the cut stay the original pixels.

Model: Qwen-Image-Edit-2511 (Q4_K_M GGUF) with the Lightning 4-step LoRA in a local ComfyUI (`qwen_edit.py` talks to
it on 127.0.0.1:8188).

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

## girla's portrait (2026-12-21)

`python face_frames.py <out dir>` gives the 56 frames `girla01`–`girla56` the younger skin of frame 01's retouch
(`work/girla_face/master.png`, `prompts/girla_face_soft.txt`, seed 1, denoise 0.7). Qwen on every frame lost blinks,
tears and wounds, so only frame 01 is painted; the others get its colour mapping and an edge-preserving smoothing on the
skin. Eyes and teeth keep the original's pixels, lips 60 % of them (all of them look purple beside the lighter
skin; the user, on frame 05: whites and lips must not change). Stone (12) stays, poisoned (08), wounded (09), bruised (11) and flushed (54) keep their colour in part. After
installing: `tools/cook_ui_textures.py`, again with `--profile android`, then `--verify`. On Windows the tool
needs a stand-in for `fcntl`, `--cooker build/game/openyamm_model_texture_cook.exe` and the MSYS2 DLLs on PATH.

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

Portrait: frame 01 is `prompts/girld_face_soft.txt`, denoise 0.85, seed 2 (the user's choice), laid over the original by
`girld/register_face.py`. Moving only its colours onto the other frames (as for girla) did not look like her, so
`face_paint.py <dir>` paints every frame with the same prompt, seed and denoise plus one sentence on the expression, and
`girld/frames.py` lays each painting over its original frame, with the original's alpha. What needed more:
- The enlarged originals show the gazes of 16 to 20 wrongly (19 even squints): right, up, right, left, down in the MM6
  bitmaps and in `PortraitId`. The prompt says where iris and white sit; 18 borrows the eyes of 16.
- 4, 11, 31, 33, 35, 37 to 39, 43, 47, 55 and 56 looked drawn (the user): they start from the original in the
  new skin colours (`nNN.png`) at denoise 0.82 with the words "a real photograph".
- 53 and 54 keep the original's squeezed eyes, Qwen always opens them. 8 (poisoned) is toned down to a pale olive.
Frame 12 (stone) is unchanged.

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

### Portraits to match (girla, girlb, girlc)

1. `prompts/portrait_<girl>.txt` with frame 01 and a close-up of the new doll head gives the master painting (denoise
   0.9; girla seed 1, girlb seed 4, girlc seed 3, chosen by the user). For girlb the close-up was softened first
   (scaled down to a quarter and up again), otherwise drawn hair lines came along. Grey gaps between hair and
   neck are darkened in it.
2. `python portrait_paint.py <girl> <master> <out dir> [frames] [--seed N]` paints the other frames with the words of
   `<girl>/expressions.py`. The originals differ from woman to woman, so look at her own 56 frames before writing them.
   Straight heads are edits of the master, only the expression changes. Tilted heads (POSED, MARKS) start from a
   finished frame; TILT frames change the angle of view. 18, 26 and 28 are mirrored.
3. `python portrait_frames.py <girl> <master> <paintings> <out dir>` cuts them to the oval of the originals; straight
   frames share the master's place and outline, so nothing jumps. It also computes 08 (part of the poison tint), 11 (04
   plus the original's bruises), 12 (stone) and 36 (another frame moved down).
   The oval is all the originals' outlines together: a single one has notches that cut into the new hair (girla 38).
   Settings in `expressions.py` for girlc: NECK makes the head a little smaller and lifts it, so that her long neck and
   the choker fit into the oval (moving the choker up made the neck too short for the user); LOOSE fills the gaps of
   loose hair at the rim; HOME frames keep the master's shoulders.
4. `python girlb/shaped.py <master> <paintings>` shapes 14 and 21 (bitten lip), which Qwen could not paint.
   girlc: her master got looser hair and the choker (`prompts/portrait_girlc_hair.txt`,
   `prompts/portrait_girlc_choker.txt`), then `python girlc/skin.py <painting> <master>` took out a yellow
   cast; `python girlc/blend.py <master> <paintings>` puts 16, 30, 39, 43, 51 and 52 together from several
   paintings (Qwen lowers a single raised eyebrow again).

This replaces `face_frames.py`. The chosen paintings come from several rounds of wording and seeds (girlb's 17 and 47
are put together from two), so a new run gives similar pictures, not the same ones; the installed frames are the
reference. Taste of the user: little poison green, few sores but clearly ill, thin natural tears, no teeth on a bitten
lip, a beaten face must look hurt.

## Checking a doll before review (2026-12-20)

`python check_doll.py <row> <layer dir> [--sheet out.png]` measures what the reviews kept finding: pixels outside the
masks, the elbow seam (dotted line, dark rim, tone step), grey backdrop at the outline, holes, the hand ghost on the hip
in B/C, and outline stairs (shoulders to elbows and all arm layers). Limits are calibrated on the accepted girla and
girlb; exit code 1 when one is over. The sheet zooms into the biggest flagged places. A doll is shown to the user
only after it passes and after zooming into the in-game capture of all five setups.
Generic fixes, no boxes: `elbow_seam.py <row> <dir>` (from the table geometry), `fill_holes.py <dir>`.
