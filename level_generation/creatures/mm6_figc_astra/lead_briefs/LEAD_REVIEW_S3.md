# Lead review, stages 2b and 3 → small stage 3b (paint only), then stage 4

**2b accepted.** Weight in the chop, the collapse at the knees, the hanging tabard, the clean hems and the shoulder plates on the corpse all hold.
Geometry, weights, clips and UVs stay frozen. **Stage 3 accepted as a base:** same man, right age, good mail, colours on the correct sides, the red edge
under the shoulder plates is right (sprite). Part A is local paint and ramp work, **no further Meshy job**. Then part B in the same round.

## A. Stage 3b

Compare with `references_hd/01_front.png`, `06`, `07` and the sprites at full size, side by side.

1. **Steel looks like cracked leather.** The helmet has a net of dark cracks with pores (`s3/head.png`), the backs of the greaves a pebbled skin (`s3/a.png`, back).
   Remove both from colour, normal and ORM. Wanted: smooth dull worn steel, broad soft tone changes, a few fine scratches, darker at edges and rivets.
   Helmet, shoulder plates, vambraces, greaves and sabatons must look like one metal.
2. **Serpent.** It reads as a worm with a round stump. Follow the master's outline: thick coil, the tail rising to a thin hook, and at the lower right end
   a wedge **head** with jaw line and eye. Iron grey and darker than now (sprite: dark grey on the cloth), a thin dark contour, stitched relief. On C the sprite's is
   dull old gold: give it that through the trim ramp on C only if the masks allow it without touching A and B; otherwise keep grey on all tiers and say so.
3. **Belt** is bright orange-brown. Master and sprite: dark, nearly black-brown leather. The same for the leg straps, a little lighter.
4. **Sash** is pale pastel. Sprite: a muted slate lilac. About 40 % darker and greyer, with fold shading.
5. **Horns** are cream. Master 01, 06: dark brown horn, lighter towards the tip, with growth rings.
6. **Cloth colours are too bright and clean.** Aim at the sprite's deeper tones, medians before lighting about: A ochre 138,84,14, A red 100,22,24; B right wine-red
   102,14,26, left 84,16,20 so the two halves can be told apart; C right deep red-orange 170,44,10 (now salmon in the light), C left 82,18,78. Highlights may not turn pink
   or salmon: keep roughness high and specular low on cloth. Trims: A dark olive-brown as master 01, C a dull dark gold, not yellow.
7. **The light seam between the two reds on B**, front and back: fix the mask meeting (the weights must add up to 1 across the split). Check A and C there too.
8. **Dashed dark-gold teeth along the rear edges of the greaves** (`s3/legs.png`): mail or strap paint on the trim. Make it one clean edge.
9. **Face:** the mouth is one hard black line; soften it and give it corners and a lower-lip shadow. Iris darker brown, not amber. Keep the rest.

## B. Stage 4, as in `BRIEF.md`

- One GLB `export/mm6_figc_astra.glb`: node `FighterChain`, LOD0–3 and shadow LODs, variants `figc_a/b/c`, the installed clip names and durations. Axe and shield files unchanged.
- **Targets in the game's light** (Rec.709 luma at the `before/01-close.png` camera): shoulder steel 95–110, sleeve mail 50–65, ochre 80–95, A red 26–34, B right 32–40,
  B left 20–28, C orange 75–90, greave 70–85. **Skin:** the old face is only 52 / 47 / 38 (A / B / C) with hands 82 / 74 / 70, saturation 0.53 and 0.41. The new face should come near
  the hands: 65–80, saturation 0.40–0.50. Use your Blender-to-game ratios from the installed model to predict them, and print the prediction per material.
- LOD2 and LOD3: averaged mail with LOD0's mean; horns, shield arm, axe hand and the colour split must survive. Same colour mean per region within 5 %.
- Checks: winding, floor audit, `gait_gate.py --world mm6 --model mm6_figc.glb --candidate export/mm6_figc_astra.glb`, reimport, joints ≤ 110 with all 58 installed names, influences ≤ 4,
  LOD0 ≤ 12,000 triangles, half-frame contacts on the exported file.
- The viewer with axe and shield on their joints, checked with `claude_shared/check_viewer.mjs`. `NOTES.md` with the replay steps. A list of binding values that must change (best: none).
- **No install, nothing written outside this folder.**

End with `review/STAGE4_REPORT.md`: first 3b with before/after pairs for each point, then stage 4 with numbers, LOD pictures at their real distances and open problems. Then stop.
