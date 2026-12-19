# Lead review of stage 3 (Claude, 2026-12-19), and the order for stage 3b and stage 4

Good, keep: hair front, tier colours and mask, clasp, belts, buckles, scabbard, hands, sword design, UVs, seams, all clips (except point 1). **20 of 60 credits used; no further Meshy job.** Everything below is a local correction on your 4K sources, replayed by script. The game's light decides in the end: I install, measure and send exact factors.

## A. Stage 3b

1. **Front panel in Standing is a square box** (`tier_*`, `lineup`): the hem is cut flat across above the knees. In master 01, in your own `standing.png` of stage 1b and in the sprite it **tapers to a rounded tip** at the knee. The cloth solve of the clip pulls the tip in or spreads the lower corners. In Standing, Fidget, the walks and the standing parts of all clips it hangs as in
   the bind pose and only the motion bends it. Outline gate against `noblsta0` at three heights, 5 %. This is the only clip change; run the stage 2 gates again for it.
2. **Skin is too dark and brown** beside mage, cleric and the sprite (light, weathered, a little pink). Raise face, neck by about 25 % in value, hue about 20-24°, saturation about 0.42-0.48; cheeks lightly rosy. The grey-brown dirt in the cheeks and round the mouth out: the hollow comes from the geometry. Age lines stay, fine and soft. One skin colour down to the collar.
3. **Eyes** glow turquoise. Grey-green, saturation 0.25 at most, darker rim, dark pupil, small highlight, white of the eye slightly grey, upper lid shadow.
4. **Hair is wire wool.** Patches of cross-hatched white scribble at both sides of the crown and above the temples (`head_pairs` 08 and 10, `above_colour`), strands everywhere of the same thin white. Rebuild the hair's fine layer: strands in 6-12 mm locks along the ridges, long and calm, two to three silver tones, half the present contrast, darker between
   locks, brighter on ridges; no crossing lines, no seams. The sprite's hair is almost smooth. Moustache in the same silver, slightly darker underneath; now it is white and the brightest thing on him.
5. **Cord** reads as a barber's pole. Master 06 and the sprite: a fine twisted cord. Pitch 18-20 mm instead of 38, off-white (about 205 sRGB) and charcoal (about 45), white share 60 %, each strand rounded by shading, slight irregularity. Must not shimmer at 4-8 m: mips go to an even light grey.
6. **Gold is orange.** Sprite and masters are yellower: hue 44-48°, saturation 0.60-0.70, with light and dark places, on body and sword. The sword's guard and pommel carry blurred blotches: smooth shading instead, pommel without visible facets. **No gold edge on the gauntlet cuffs**: the sprite has plain leather; make it a folded leather edge.
7. **Cloth grain** looks like pebbled leather: round dimples 8-15 mm across, the same everywhere. Wool: short directional fibres 2-5 mm, plus soft mottling of 3-6 cm; tunic finer and calmer than the cape (3-4 % against 4-6 %).
8. **Tunic A** is raspberry pink. Sprite burgundy 349/57/45: value 59 down to about 50, keep the hue. B and C stay.
9. **Armhole:** the dark sleeve pokes into the tunic as a jagged tooth at both sides of the chest (`clasp` lower left, `tier_A` front). Draw the border as one smooth curve round the shoulder, in mask and colour, with a narrow shadow and a hem line on the tunic side.
10. **Red inlay** is signal red; the sprite's is dull rust: hue 10-14°, saturation 0.65, value 0.50, a little worn.
11. **Boots and gloves:** less red and darker shoes (value −20 %), gloves as they are but hue 25-28°, saturation −15 %, lighter knuckles and seams. **Steel** is flat grey with clouds: one calm light-to-dark run across the greave, bright ridge, darker at the rim, a few fine scratches.
12. **Instep plate** still floats like a roof over the shoe (`greaves`, middle and right). Move its vertices onto the instep, gap 2 mm at most, curved across; UVs stay.
13. **Embroidery at the sides** of the collar is stretched into flames: map it by arc length so that the vine has the same proportions as in front.

## B. Stage 4, right after it

As in `BRIEF.md`: LODs about 5,000 / 2,200 / 1,200 with shadow LODs, sword LODs, textures at the sizes and formats of your guard and mage, `export/mm6_nobl_astra.glb` and `export/mm6_nobl_sword_astra.glb`, three variants, floor audit, gait gate with `--candidate`, reimport parity, viewer checked with `claude_shared/check_viewer.mjs`, proposed binding (names, impact, strides, look nodes, `upper_body_root`).
Far levels: area means per region within 3 % of LOD0, silhouettes of head, capelet, cape and sword kept; the moustache, gold edges, cord and sword belt still readable at LOD2. Render all levels side by side at their switching distances, standing and at 0.60 s of the Attack. No torn cape, no open hems, no skin through the hair.
**Do not install.** Pictures as in stage 3 (old ones to `review/before_3b/`), `review/STAGE4_REPORT.md` with one line per point above, then stop.
