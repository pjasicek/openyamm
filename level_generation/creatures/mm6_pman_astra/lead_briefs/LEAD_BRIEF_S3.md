# Lead: stage 2b accepted, go on to stage 3 (Claude, 2026-12-18)

Head, shoulders, hands, Death and Dead are accepted. Geometry, weights and clips are final; freeze them. Do **stage 3** of
`BRIEF.md` (UVs, Meshy, post, three tiers) and stop before stage 4.

## Points that decide this stage

1. **Hair.** The clay gives only the big locks; the paint must give the strands: wavy copper-auburn as in masters 06–10, flow
   following the locks from the whorl to fringe, sides and nape, darker roots and gaps, soft highlights. Not a brown cap,
   not a knitted pattern. Paint the outline as hair too: hairline, sideburn and nape fade into skin with short painted
   strands over the geometric edge, so that no polygon edge shows at 2 m.
2. **Face.** Calm and friendly. No painted frown, forehead lines or dark eye sockets from the masters (they are there: remove
   them), brows soft-edged and no darker than the hair's shadows, grey-blue irises with a small highlight, natural lips, a
   light stubble shade on jaw and upper lip that does not read as dirt or a beard.
3. **One skin.** Face, ears, neck, V opening, forearms and hands the same warm light tan, no seam where the two sets meet, no
   orange. Gate: mean colour on both sides of the set border within 3 sRGB levels per channel; hands against face
   within 8.
4. **Tunic.** Woven wool with a visible but fine weave that does not shimmer, seams at shoulder, centre, collar and hem with
   stitches, light wear at hem and slits, soft folds over the belt. No mottled camouflage from the master's green.
5. **Trousers** warm cream wool, not white and not shiny; folds soft, no light bands. **Leather** (arm bands, belt, shoes) brown
   with worn edges and stitches, arm bands darker and redder as on the sprite. **Buckle** aged brass.
6. **Tiers.** Only the tunic changes: A green, B charcoal slate, C muted red, ramps from the native pixels (798/799/800). The trim,
   hem edge, slit edges and inside of the tunic take the tier colour too: the installed man shows a green patch inside the
   hem of the grey and red tiers (`review/ingame/before/02-near.png`).
7. **Brightness.** Measure the tunic per tier in `review/ingame/before/01-close.png` (fixed crops on the chest, Rec.709 luma, as
   your guard's `game_mail.py` did) and write the numbers down as the targets for stage 4. Judge your own lit renders
   beside the woman's and the guard's final models in the same light, not alone.

Meshy rules as in `BRIEF.md`: claim first, body and head retexture at 4K on the frozen UVs, 60 credits at most, release at the
end, stop on HTTP 402.

## Deliver

`review/s3/`: all three tiers front, three-quarter, side and back; head front, three-quarter, both profiles and back at 1254 px;
the same head at 2 m and 4 m from the party's eye height; both hands; belt and arm band close-up; hem and slits from
behind; shoes; `head_pairs.png` (your head beside the colour masters); a line-up of the three tiers beside the native
sprites; a line-up with the woman and the guard. `review/STAGE3_REPORT.md` with the gates. Look at everything at full size and
fix what is wrong first. Stop.
