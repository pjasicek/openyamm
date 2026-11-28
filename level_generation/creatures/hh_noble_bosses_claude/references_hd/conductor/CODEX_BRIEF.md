# Codex brief: HD masters for the Conductor (a Kreegan Noble storm-priest boss) (hellworld look, lane V-C2)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_noble_bosses_claude/references_hd/conductor/`.
Do not edit any other file, do not run builds, do not call Meshy. Use your built-in image generation tool.

These masters drive a Meshy RETEXTURE of an EXISTING 3D model whose shape is final (only its armour plates are
repainted from them). The images must show exactly the model's shape, pose and parts (inputs 1-5) painted in the new
material look (input 6).

## Inputs (attached, in this order)
1. `references_hd/conductor/guides/mesh_front.png` - render of the existing 3D model, front. SHAPE AUTHORITY.
2. `references_hd/conductor/guides/mesh_left.png` - the creature's LEFT side (faces image-left). SHAPE AUTHORITY.
3. `references_hd/conductor/guides/mesh_back.png` - back. SHAPE AUTHORITY.
4. `references_hd/conductor/guides/mesh_right.png` - the creature's RIGHT side (faces image-right). SHAPE AUTHORITY.
5. `references_hd/conductor/guides/mesh_tq.png` - front three-quarter. SHAPE AUTHORITY.
6. `level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png` - STYLE AND PALETTE AUTHORITY for the
   hellworld Kreegan materials (tessellated chitin, veined flesh, bone horns, thin ember seams).
7. `design/kreegan_world/concepts/monsters/boss_conductor.png` - this boss's armour DESIGN: shape language only, its colours are replaced as below.
The renders' colours are the OLD look and are replaced.

## Deliverables (transparent background, 1024 x 1536 portrait, unresized returns)
| File | View | Matches input |
|---|---|---|
| `00_three_quarter.png` | front three-quarter (generate FIRST) | 5 |
| `01_front.png` | front | 1 |
| `02_back.png` | back | 3 |
| `03_left.png` | creature's left side (faces image-left) | 2 |
| `04_right.png` | creature's right side (faces image-right) | 4 |
Generate 01-04 with the selected 00 as an additional input so all five are the SAME creature. At most one corrective
regeneration per view. Also write `generation_runs.json` (id, prompt, inputs, output path, selected flag) and a
`selected_views_review.png` contact sheet of the five selected views.

## Prompt content (adapt per view)
TASK CONTEXT - GAME ASSET TEXTURE REFERENCE: repaint the EXACT 3D model shown in the render (same silhouette, pose,
proportions, same parts in the same places) in a new hellish aristocratic material look, as a reference for texturing
that model. Not a new design. ONE complete creature, full body head-to-talons plus the wings, centred, generous
margins, near-orthographic camera, transparent background, no floor, no shadow, no scenery, no text. Even soft neutral
studio light (no dramatic or coloured lighting, no rim light) that still shows form. Semi-realistic hand-painted game
materials with crisp fine detail, in the style of input 6.

The model (keep all of it): a tall gaunt winged demon storm-priest wearing a fitted carapace armour shell (breastplate with a throat node, long tabards, pauldrons, bracers with arm cables and glowing plugs, greaves); small horned head with a grinning toothed mouth, bat wings.

Materials and colours (the new look, all views):
- ARMOUR SHELL (the important part): antique old gold metal, tarnished and darkened in recesses and engraved grooves, brighter worn edges, fine engraved filigree and bevelled triangle facets; near-black lacquer bands along plate borders; thin pale-lilac / violet glowing lines along a few plate joints, the throat node and the plugs glowing white-lilac.
- Cables: near-black rubbery cables with antique-gold bands.
- Spikes, horns, claws, talons, teeth: weathered bone.
- Skin: pale lilac-grey flesh with darker violet-grey veins and a fine stippled hide.
- Wings: membrane dusky lilac-grey with darker veins; wing bones near-black chitin.
- Eyes: glowing white-lilac.
Do NOT: change the shape, pose or proportions; add or remove parts; add weapons (hands empty); add a tail; use blue,
cyan or green; make the shell glow all over; crop wings or talons.

## Per-image checks (re-run before selecting)
Matches its render's silhouette and pose; every armour plate of the render present and in the same place; the shell materials and colours above; bone spikes; transparent background; nothing cropped.
