# Lead review of stage 3, and go on to stage 4 (Claude, 2026-12-19)

Very good: the face (she looks at you at 2 and 4 m), hairline and strands from the front, calm cloth, keyhole, bow and chain, cloak with its border, armband, wand shaft and wings, three clean tiers without stray marks, one skin tone, UVs, both Meshy draws. The five fixes of 2b are done, also the fall. **Accepted except for the points below.** Fix those first, then do stage 4 in the same round. No new Meshy task: the faults are local and the raw paints are good sources.

## A. Shape and motion first (UVs, triangles and weights stay)

1. **Tiptoe at the strike.** From 0.62 to 1.13 s of Attack **both** heels are up (sole −22° left, −30° right, `review/inputs/s3_feet.txt`, my probe `review/inputs/lead_feet_probe.py`). She strikes from the ground: the front foot stays flat (±2°, ankle within 5 mm of Standing's height) through the whole clip, the rear heel may lift to 15° at most and is down again by 1.0 s.
   Get the reach from hips, knees and trunk: front knee bends, pelvis sinks 3–6 cm and moves forward over the front foot. Crystal at release still ≥ 85 cm before the shoulder, elbow, aim and speed values stay. Cast: rear heel at most 15°.
   **Gate: in Standing, Attack, Cast, Hit and Fidget never both heels up.** Run my probe, put its output into the report.
2. **Head too small, neck too long.** Crown to chin is 14.1 % of the height, master 01 and the sprite have 15.2–15.4 %; from chin to chain 7.8 % against 6.4 %. With the wide shoulders this makes her hulking. Scale head, ears, earrings and hair cap uniformly by **1.07 about the crown** (total height unchanged, the chin sinks about 17 mm),
   the neck's upper rings follow smoothly, its width stays, the hair fall follows at its root and keeps its width and tip. Bind pose of `B_Head` and children corrected accordingly. Then face, hair, collar, chain and the stroke in Fidget are re-gated (contacts, look, wrist). If 1.07 collides with the collar in the look check, 1.05 is the minimum.
   Show `review/s4/proportion.png`: sprite, master 01, before, after, same height.

## B. Paint

3. **Violet is pink.** Skirt B has hue 268–272°, the sprite 245° in the folds and 251° in the light; bodice B 258–263 against 249. Take the ramp from palette 108 itself: hue 246–253° from fold to light, saturation ≥ 0.60 in the light. The skirt must stay apart from the cloak by brightness, as the sprite does it.
   **Red** is salmon: lights at 358–0° and saturation ≥ 0.72, folds going to 350° deep crimson. **Green**: lights as they are, folds slightly towards blue-green (about 140–160°). Luma targets stay.
4. **Skirt form.** A row of round dark blobs lies above the hem (`fabric`, `feet`): soot. And the folds are faint at 3–5 m, where the sprite has long clear ones. Take the blobs out; deepen the shading along the **modelled** folds as continuous lines from belt to hem, range 0.62–1.22, the gathers under the belt darker.
5. **Stepped edges.** The waist cords, the keyhole piping, the gold upper edge and the gold hem have sawtooth borders (`metalwork`, `chest`). Draw these borders from the geometry's lines at 4K with a soft edge of 1–1.5 final texels and reduce once. Gate: no step over 1 texel along them at 2 m.
6. **Light red strips** lie below the cords and below the gold upper edge, and a light triangle under the arm (`chest` −35°, `metalwork` armband): the bodice has one shade there, with at most a soft contact shadow.
7. **Skin weave.** Hands, forearms and feet show a net like lizard skin or cloth (`hands`, `feet`). Remove this periodic pattern from the colour, halve the normal map on skin; keep knuckles, nails, tendons. Hint the nails a little more.
8. **Behind the ears.** Under both earrings sits a smeared brown patch with a hard ragged edge against the neck (`head_pairs` 90°, −90°, −34°). Continue the hair's strands into it, darker, with a soft edge on the skin.
9. **Hair** is a touch too brown and even: hue towards the sprite's red copper (about 14–18°), darker between the big locks and lighter on them, as master 09; from behind it must fall in locks, not in one sheet of parallel lines. Detail stays Meshy's.
10. **Skin** a little paler and rosier than now, towards master 06 and the sprite (hue 14–18°, saturation about 0.38–0.42), all parts equally. Lips a little less dark.
11. **Wand crystal:** a ragged light/dark border runs down the front facet. Every facet has one clean shade, edges light, core brighter. The brown claw roots on the gold socket end in ragged patches: clean edge.

Re-run UV-independent gates, refresh the affected `s3/` pictures (old ones to `review/before_4/`).

## C. Stage 4

As `BRIEF.md`. From the finished characters:
- Exports: `export/mm7_m426_astra.glb` (node `M426`, the nine clips with the installed names, sockets `Socket_Palm_L`, `Socket_Palm_R`, `Socket_Staff_Head`, node `Staff`, variants `m426_a/b/c`, LODs and shadow LODs) and `export/mm7_m426_wand_astra.glb` (node `Staff`, the same variant names, LODs). Compare both with `work/before_install/` and list every difference in nodes, sockets, clips, variants and materials.
  Use the engine's own matching and attachment rules (guard's and cleric's exports). Scale stays 109, yaw offset −1.5708; the three tiers' Standing height equal within 1 unit and within 3 % of the installed one.
- **Levels planned from LOD0, not cut from cut levels:** LOD1 4,500–5,200, LOD2 1,900–2,400, LOD3 1,000–1,250, with separate shares for head and hair, left fist, collar, skirt, cloak, feet. Must survive at LOD3: copper hair outline, keyhole, gold belt, cloak's light border, armband, bare feet, closed fist.
  Compare posed renders at the switch sizes (450, 180, 72 px), also in Walking, Attack and Dead. LOD2 and LOD3 use area-averaged patterns, mean colour per region within 3 % of LOD0; no head bob, no popping wand, no leg or skirt through the cloak.
- Metallic 0 everywhere. Brightness by the house's preview, upper half of the ranges: earlier characters came out **darker** in the game, above all skin and hair.
- `look_check.py` in Standing, Walking, Attack, Cast, Fidget with the collar; say if the installed 50°/25° is clean. `lead_wrist_gate.py`; `gait_gate.py --world mm7 --model mm7_m426.glb --candidate export/mm7_m426_astra.glb` for both rulesets with your strides.
- Viewer with wand, tiers, clips and levels, checked with `claude_shared/check_viewer.mjs`, no helper process left behind.
- `review/ACTORS_ROWS.yml`: the three complete rows you propose for `assets_dev/worlds/mm7/models/actors.yml` (read it, do not write it): as installed, with the new wand file, strides and event times (melee and ranged impact at the strike's release, cast at its release, glow and release at `staff_head`).

## Deliver

`review/s4/`: `proportion.png`; heads at 1254 px and from 1.3, 2 and 4 m; behind the ears; Attack and Cast feet from the side at wind-up, release and recovery; all tiers under the game's light beside old model and sprite; skirt and cords from near; hands, feet, crystal; LOD comparison at switch size; line-up with pfem, fmp, cle. `review/STAGE4_REPORT.md` with gates, sizes, triangles per level, differences and open doubts.
Look at every picture at full size and fix what is wrong before you report. Heavy Blender runs through `tools/heavy.sh 16`. Nothing outside the project folder, no install. Stop.
