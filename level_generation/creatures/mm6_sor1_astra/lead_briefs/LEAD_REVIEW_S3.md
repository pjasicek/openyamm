# Lead review of stage 3, and go on to stage 4 (Claude, 2026-12-19)

Very good: hair and beard strands, brocade, necklace, jewel, gold hue, lining, navy trousers, shoes, three clear tiers, calm cloth, Death and the Strike's timing. **Accepted except for the points below.** Fix those first, then do stage 4 in the same round. No new Meshy task: the remaining faults are local, and Meshy's raw paints are good sources.

## Fix first

1. **Face: he lost his character** (`head_06`, `raw_final`, `distance`). The raw paint and the old model are a stern, dangerous sorcerer; the corrected face is blank and tired. The brows are cut-out bars with square inner ends and jagged pixel edges, set too high over the eyes; the iris is a flat brown disc, the lids have a hard drawn line.
   Go back to the **raw paint's brows, lids and eye sockets** and correct only: the two steep furrows over the nose and the forehead lines to about 25 % of their strength, irises brown instead of grey-blue. Brows tapered at both ends, drawn in hairs, inner ends low and close to the lid, as 06. The upper lid shades the iris' top third, the white is a little
   darker than now, one small catchlight per eye. Cold, sure, attentive: at 2 m and 4 m he must look at you like the sprite does.
2. **Shoulder wings in Strike** (`Strike.png`, `armholes_Strike`, 0.333 s). They flip over backwards and hang in the air on a thin root like bat wings, the far tips 15 cm off the sleeve. The gate only measured the root. A wing is a stiff cloth crest on the **shoulder cap**: it follows the clavicle and at most a third of the arm's lift, its tip stays up and outwards
   (within 35° of its direction in Standing, measured in the chest's frame), and both ends stay at the armhole within 15 mm. Where the raised sleeve would cut through, the wing leans inwards or lies against the sleeve. Same gate in all ten clips; only wing joints' keys change. Show both wings front, side and back at the apex of Strike, Attack and Cast.
3. **Skin outside the collar** (`head_07`, `head_08`, `armholes_Cast` 180°): a skin-coloured triangle below the collar's front corner on the shoulder, and light slivers with a black dot along the collar's foot at the back. Everything outside and behind the collar's foot is robe in the tier's colour. Inside the opening it is skin.
4. **Throat:** a dotted line and a step in tone run across the collarbone (the set border), and black dots sit under the jaw on his right. One even skin, no line at 1254 px.
5. **Folds.** At 3–5 m the skirt is one flat sheet, the sprite has long clear folds. Deepen the painted shading along the **modelled** folds: range 0.62–1.22 of the median on the skirt, 0.70–1.20 on chest and sleeves, soft, no new folds against the geometry. At the belt the gathers go darker.
6. **Purple** is greyer than the sprite. Saturation of C up to the sprite's lit cloth (about 80,50,125 in hue and saturation), luma as agreed.
7. **Staff.** The zigzag rings on the claw look like corrugated card: replace by carving along the prongs (grooves, a ring at the swelling, darker gaps), prong tips rounded in shading and darker. The ruby's pole shows a star and it has two window highlights: one soft highlight, deep red edge, brighter core, no radial lines.
   Shaft a little less orange, more golden brown with darker grain and two or three turned rings painted in.
8. **Bracers** look like cracked mud. Halve the contrast of the cells and add a scroll or leaf line as on master 01, darker at the rims. **Belt strap** darker brown (it reads orange), so that the gold rosettes stand out.
9. **Hands:** the normal map gives them lizard skin. Reduce its strength by half there, keep knuckles and nails.

Re-run the UV-independent gates, refresh the affected `s3/` pictures (old ones to `review/before_4/`).

## Stage 4

As `BRIEF.md`. Points learnt from the finished characters:
- Exports: `export/mm6_sor1_astra.glb` (node `Sorcerer`, ten clips, variants `sor1_a/b/c`, LODs and shadow LODs) and `export/mm6_sor1_staff_astra.glb` (node `B_Staff` frame as the old file, variants of the same names for the foot cap, LODs). Compare both with `work/before_install/` and list every difference in nodes, sockets, clips, variants and materials.
- Use the engine's own matching and attachment rules (look at the guard's and cleric's exports). The three tiers' Standing height must come out equal within 1 unit and between 175 and 200 units at scale 106.121 (body without staff).
- **Levels planned from LOD0, not cut from cut levels:** LOD1 4,500–5,200, LOD2 1,900–2,400, LOD3 1,000–1,250, with separate shares for head, right fist, collar, wings and robe. Must survive at LOD3: brocade bands, belt, gold rims, collar outline, closed fist. Compare posed renders at the switch sizes (450, 180, 72 px), also in Walking, Attack and Dead.
  LOD2 and LOD3 use area-averaged patterns, mean colour per region within 3 % of LOD0; no head bob, no popping staff, no crossed hem.
- Metallic 0 everywhere. Brightness under the game's light by the house's preview to the targets in `BRIEF.md`; note that earlier characters came out **darker** in the game than in the preview, above all skin and hair.
- `look_check.py` in Standing, Walking, Attack, Cast, Fidget with the collar; say if 60°/35° is too much and which limits are clean. `lead_wrist_gate.py`, `gait_gate.py --world mm6 --model mm6_sor1.glb --candidate export/mm6_sor1_astra.glb` for both rulesets with strides 1.560 and 2.280. Events: Attack 0.750 left palm, Strike 0.600, Cast 0.850 staff head.
- Viewer with staff, tiers, clips and levels, checked with `claude_shared/check_viewer.mjs`, no helper process left behind.
- `review/ACTORS_ROWS.yml`: the three complete rows you propose for `assets_dev/worlds/mm6/models/actors.yml` (read it, do not write it): clips with `attack_melee: Strike`, `attack_ranged: Attack`, cast `Cast`, node names, sockets, strides, events; a release socket is allowed for ranged and cast, not for melee.

## Deliver

`review/s4/`: heads at 1254 px and from 1.3, 2 and 4 m; both wings as above; all tiers under the game's light beside old model and sprite; LOD comparison at switch size; hands, staff head, bracers; line-up. `review/STAGE4_REPORT.md` with gates, sizes, triangles per level, differences and open doubts. Look at every picture at full size.
Heavy Blender runs through `tools/heavy.sh 16`. Nothing outside the project folder, no install. Stop.
