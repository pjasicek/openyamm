# Lead review of stage 2c and release of stages 3 and 4 (Claude, 2026-12-19)

**Accepted and frozen: geometry, rig, clips, UVs, first region masks.** Hair and hands are right now. Do stage 3 (paint, nine looks) and stage 4 (runtime GLB as a candidate) in this run, then stop. No install, nothing outside this project except the workspace claim.

## A. Meshy

- Claim as in `BRIEF.md`, stage 3, budget 60. One body job and one head job from the prepared requests; **start both at the same time if the wrapper allows it**. While they run, write the ramp, gutter, LOD and export scripts and test them with flat colours.
- A second attempt only for a fault you cannot correct locally, and only within the 60 credits; say which fault. HTTP 402: stop everything and report. Release the claim at the end. Write down the credits used.
- Keep the raw results untouched in `textures/raw/`. First step after the download: raw paint on the model, unlit, body and head, `review/raw_paint.png`.

## B. Paint and looks

1. **Same man as 06-08 and 10**, calm. Remove the painted forehead furrows and brow creases. Irises brown, whites not glowing, upper lid line dark, lips natural. Neck, face, ears, forearms and hands have one skin colour (difference of the medians at most 4 %), no visible seam at the collar or wrist.
2. **Beard:** soft, hairy edge to the cheek and under the lip in paint **and mask** (blend 4 to 8 mm on the face, broken by hairs). Skin shows through at the edge in every look. The small hair-coloured patches on the ears (`regions.png`, Head) go: ears are skin.
3. **Hair:** strands along the flow, darker in the valleys and at the roots, finer towards the lower edge. Its value range must work under a black, a red, a blonde and a white ramp. Black hair shows form and a sheen; white hair shows strands and is not a white cap.
   The lower edge has to look like hair, not like scallops: dark gaps between strands at the notches, strands ending at different heights.
4. **Tunic:** woven wool with visible grain, stitched band, cuff and hem, sleeve and side seams. Folds at 0.70-1.20 of the median. **No dark patches, no stains, no painted shadow that does not follow a fold.** Tabs, hem insides and cuff linings take the tier's colour; none on brass, belt, skin or trousers.
5. Trousers warm grey-beige wool (sprite), not white; belt warm brown leather, holes dark; shoes brown; brass gold in paint with metallic 0, no green specks (the old one has them); buckle steel.
6. **Nine looks** from the palettes 353-361, checked against `native_tiers.png`. Brows follow the beard but never lighter than 60 % of the hair's value in the blonde and the white looks, so that the face keeps its eyes.
   The old model got two wrong: `bb` has a blonde beard like his hair, not a grey stubble; `cc` a white-grey beard.
   Look-to-look the tunic's folds and grain must stay visible in near black (`bb`), dark brown (`bc`) and cream (`ca`).
7. Gutter re-fill with `gutter_fill.py` last. Body 2K, head 1K, 4K paint downsampled once. Targets of `claude_shared/TEXTURE_QUALITY_PASS.md` met and listed.

**Brightness in the game** (Rec. 709 luma 0-255, sunlit front; old model in `review/inputs/luma_before.txt`). Choose the ramps so that these come out, starting from how the installed model's base colours relate to its measured values:

| | aa | ab | ac | ba | bb | bc | ca | cb | cc |
|---|---|---|---|---|---|---|---|---|---|
| Tunic | 95-110 | 85-100 | 50-65 | 95-112 | 42-55 | 55-68 | 180-200 | 120-138 | 85-100 |
| Hair | 24-36 | 24-36 | 75-92 | 85-100 | 165-190 | 135-160 | 60-76 | 70-86 | 190-215 |

Cheek 120-140 in all nine, forearm 120-142. Fine grain of the tunic 4-6 %.

## C. Runtime candidate

As in `BRIEF.md`, stage 4: `export/mm7_m352_astra.glb`, node `M352`, variants `m352_aa` ... `m352_cc` on every primitive, seven clips with the exact names, LOD0-3 and shadow LODs.
- LODs through the `lod_repair_claude` chain: head outline, hair edge, hands and tabs stay readable; no head bob against LOD0; far levels with area-averaged maps, region means within 3 % of LOD0 in **every** look.
- Floor audit, gait gate (`--world mm7 --model mm7_m352.glb --candidate`), reimport parity of all clips, contacts re-checked on the reimported file, file size against the installed model.
- Viewer with nine looks, seven clips and LOD switch, checked with `claude_shared/check_viewer.mjs`; close its browser on every exit path.
- Binding proposal: strides 1.25 and 1.833333, `look` 45/20, and whatever else has to change; everything else as installed.

## D. Pictures

- `review/nine_front.png`, `review/nine_back.png`: all nine looks, body at least 700 px high, engine-like light (key from the front side, sky fill).
- `review/nine_heads.png`: nine heads, front and three-quarter, 500 px each.
- `review/paint_pairs.png`: look `aa` beside masters 00-04 and 06-10.
- `review/close_paint.png`: `aa`, `bb`, `cc` from 1.0 m and 1.5 m at eye height, front and 25° to both sides.
- `review/details_paint.png`: collar, cuff with hand, buckle and strap, tabs, knee, shoe, hair from behind in `aa`, `bb`, `cc`.
- `review/lods.png`: the four levels side by side, large and at the distance where they appear; `review/raw_paint.png`.

Open every one of them at full size beside master and sprite before you report. Run independent jobs side by side where the memory rules allow; repeat no gate that this stage cannot affect.
Write `review/STAGE3_REPORT.md` and `review/STAGE4_REPORT.md`. Stop.
