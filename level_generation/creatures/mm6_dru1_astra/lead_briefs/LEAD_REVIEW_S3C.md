# Lead review of stage 3B (Claude, 2026-12-19): one small paint list, then stage 4 in the same run, then stop

**Accepted and frozen:** geometry, hair shape and ends, skeleton, nine clips, both UV sets, weights, region mask, tier hues, scales, gold, cloak, hands, the skin's mean, 20 credits used. She is a person now. My checks of `work/stage3_candidate.glb`: gait gate PASSED
with stride 1.22 / run 2.17 for all tiers in Standard and MAW (`review/lead_s3b/gait.txt`); head turns clean up to 60° (`review/lead_s3b/look.png`).

## A. Paint list, textures only (`review/lead_s3b/faults.png`: my render of the front, the shoulder, your portrait)

1. **Top of the hair reads as carved wood:** closed rings and a knot above the parting, and eye-shaped knots at both temples. Strands never close into rings. They leave the parting line sideways and run along the ridges; the parting itself is one thin dark line from the peak to the back. Take
   strands from good places of the draw and lay them along the guide curves (u direction). Same at the two temple knots. Elsewhere leave the hair alone.
2. **Hair tone:** your lamp shows ginger, the shared light the right brown. The texture decides: hue 18-22°, saturation about 0.36-0.40 in the game, as 06, dark cool brown. Do not add red.
3. **Eyes:** she stares. Upper lid line darker and thicker towards the outer corner (2 px at 1K), a soft shadow of the lid over the upper quarter of white and iris, so that the lid covers the top of the iris; whites 0.65-0.72, warm; iris a little darker and greyer green as in 06. Brows: darker, soft at the inner end, some single hairs instead of a cut-out shape.
4. **Mouth:** small red dots at both corners and a thin line running out of her left corner: remove. The lower lip's light patch sits off-centre: centre it. A faint flush on the cheeks and nose tip from 06, at most 4 % in hue and luma.
5. **Neck:** a short dark scratch under the chin at her right (portrait, 25°): remove.
6. **Skin of shoulders, upper arms, thighs:** a pattern of small light worms and dots, regular like reptile skin (`faults.png`, middle). Remove this band (2-8 mm) and keep the broad variation and the finest grain. Spread of the thigh may fall to 5.
7. **Boots:** the front seam is a double dark stripe about 8 mm wide; make it one 2 mm line. The light blotches on the cuffs at half strength.

Deliver `review/s3c/`: `face.png`, `busts.png`, `look.png`, `boots.png`, `shoulder.png`, `sprites.png`. Look at full size.

## B. Stage 4 of `BRIEF.md`

- `export/mm6_dru1_astra.glb` after the engine contract: node `Druidess`, variants `dru1_a/b/c`, nine clips with the accepted lengths, sockets, LOD0 as it is (12,276 triangles are accepted), LOD1 / 2 / 3 about 5,000 / 2,200 / 1,200 plus shadow LODs.
- **LODs planned from LOD0, not blindly reduced:** face, hood opening, both hair locks, belt, panel, armlets, bracers, boot cuffs and the free cloak with its lining stay readable in LOD2 at its real distance; LOD3 keeps the silhouette with hood, cloak, bare legs and boots. No holes between neck and hood, no limb through the cloak in Walking, Jog and Attack in any LOD.
- Far levels: area-averaged colour, normal and ORM; studs, strands and wool fade out; mean colour per region and tier within 3 % of LOD0. Pictures of each LOD at its distance and close, all three tiers.
- Backface rule: cloak and hood with their lining as closed thickness where you modelled it; winding check with the tool named in `BRIEF.md`.
- Re-import and prove parity with the master in all nine clips; floor, weights, variants, names, lengths, gait gate with `--candidate` on the export.
- **Brightness in the game** decides; targets as in `LEAD_REVIEW_S3A.md` B.7, hair 80-92 / 0.34-0.40, face 128-140 / 0.36-0.42 in tier A. Print the prediction. Keep paint, LOD textures and export one replayable command, because a colour round after the game check is likely.
- Review viewer as for fmp, checked with `claude_shared/check_viewer.mjs`; leave no server or browser running.
- Proposed `actors.yml` binding in `review/STAGE4_REPORT.md` with these values: stride 1.22, run stride 2.17, Attack impact 0.700, Cast impact 0.833, look 45° yaw / 20° pitch. Do not edit the file.

Order: do B's geometry (LOD meshes) while nothing in A is open, so that textures run only once. Independent light checks may run side by side, each heavy one through `tools/heavy.sh 16`, at most three at once. Re-render only what changed.

No install, no Meshy, nothing outside this folder, except: release the workspace claim at the end (20 of 60 credits). Write `review/STAGE4_REPORT.md` (short, with what is still weak). Stop.
