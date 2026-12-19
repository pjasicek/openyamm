# Lead: stage 2b accepted, go on to stage 3 (Claude, 2026-12-18)

Body, hands, hem, gait, fall, corpse and all nine clips are accepted. Two small moves of existing vertices first (same topology and weights), then freeze geometry, weights and clips:
1. **Forehead** (`clay_06`, `s2/standing_front`): two vertical ridges run from the inner brows up the forehead and read as a frown. Smooth them into one calm surface.
2. **Nape** (`clay_08`, `clay_09`): the hair ends in a flat shelf, its underside cut level. Round it in towards the neck.
Re-run the head, bind and contact gates on the touched parts. Then do **stage 3** of `BRIEF.md` (UVs, Meshy, post, three tiers) and stop before stage 4.

## Points that decide this stage

1. **Hair.** The clay has only big groups: the paint must give the strands of masters 06–10, flowing from the parting over the wings, over the ears and down to the nape; honey brown, darker roots and gaps, soft highlights. Paint short strands over the
   geometric edge at forehead, sideburn and nape so that no polygon edge shows at 2 m. Not a cap, not a knitted pattern, hue and value as the masters and the sprite (not orange).
2. **Face.** Calm priest of about 35. The masters frown: remove furrows, glabella lines and dark sockets. Soft brows no darker than the hair's shadows, blue-grey irises looking straight ahead, natural lips, clean-shaven with at most a faint shade.
3. **One skin** over face, ears, neck and both hands: warm light tan of the masters. Colour on both sides of the set border within 3 sRGB levels per channel, hands against face within 8. Knuckles slightly redder, nails hinted; no salmon fingers.
4. **Cloak.** Heavy wool with a fine weave that does not shimmer. One uninterrupted cloth from collar to hem: **no painted cape line or seam across the back.** Broad fold shading only where the geometry folds. The inside clearly darker, same hue, with form, never flat black.
5. **Tunic.** Slightly finer cloth, stitched hem and slits, gathered cuffs, soft folds. Nothing grey or unpainted under the arms, on the flanks and on the back under the cloak: check it with the arms raised as in Attack and Cast and with the cloak hidden.
6. **Trim.** Piping, symbol, hem edge and slit edges are one clean trim colour with a small highlight, no ragged band edges, no thin black lines.
7. **Metal and leather.** Cuffs and buckle worn gold with darker recesses, not yellow plastic. Belt saddle brown with worn edges, holes and stitches, not orange. Boots soft leather in the tier's leg colour with a dark sole, trousers plain cloth in the same hue, a little lighter.
8. **Staff** (its own small set or a corner of the body set, as the old one does it; say which): upper part worn gold, lower shaft **brown wood** with grain along its length, gold foot. The gold matches the cuffs.
9. **Tiers** from the native pixels (674/675/676), all against `mm6_cle/native_variants/clesta0–4`: **A** green tunic, rust cloak, trim green, legs and boots **yellow-olive, not the tunic's green**; **B** blue tunic, pale grey cloak, navy trim and legs; **C** tan tunic,
   bright red cloak, white trim, near-white pinkish legs and boots. So at least tunic, cloak, trim and legs each need their own ramp: four regions. If the engine's mask has only three channels (check `CLAUDE_CREATURE_TEXTURES.md`), report how you solved it
   (for example an extra material for one region) before you pay for it in draw calls. Insides and edges take the tier colour too.
10. **Brightness.** Measure the installed model in `review/ingame/before/01-close.png` at fixed crops on tunic, bib and face per tier and write the numbers down as targets for stage 4 (the lead read tunic A 92, B 74, C 110; bib A 111, B 177, C 59).
    Judge your renders beside pfem, pman and gua in the same light, not alone.

Meshy rules as in `BRIEF.md`: claim first (`--identity mm6:cle_astra --budget 60`), one body and one head retexture at 4K on frozen UVs, a re-draw only if a paint is clearly broken, release at the end, stop on HTTP 402. Keep task ids and credits in the report.

## Deliver

`review/s3/`: all three tiers in Standing with the staff (front, three-quarter, side, back); head front, three-quarter, both profiles, back at 1254 px; the same head at 2 m and 4 m from the party's eye height; both hands; belt and cuffs; symbol and bib; hem and cloak inside;
boots; staff; Attack and Cast at the release (front, side, back); `head_pairs.png` beside the colour masters; the tiers beside the native sprites; a line-up with pfem, pman and gua. `review/STAGE3_REPORT.md` with the gates. Look at everything at full size and fix what is
wrong first. Nothing outside the project folder, no install. Stop.
