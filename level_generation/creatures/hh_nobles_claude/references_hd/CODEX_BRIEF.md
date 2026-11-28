# Codex brief: HD masters for the Hesper Kreegan Noble carapace (hellworld look, lane V-C2)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_nobles_claude/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy. Use your built-in image generation tool.

These masters drive a Meshy RETEXTURE of an EXISTING 3D model whose shape is final (only its armour plates are
repainted from them). The images must show exactly the model's shape, pose and parts (inputs 1-5) painted in the new
material look (input 6).

## Inputs (attached, in this order)
1. `references_hd/guides/mesh_front.png` - render of the existing 3D model, front. SHAPE AUTHORITY.
2. `references_hd/guides/mesh_left.png` - the creature's LEFT side (faces image-left). SHAPE AUTHORITY.
3. `references_hd/guides/mesh_back.png` - back. SHAPE AUTHORITY.
4. `references_hd/guides/mesh_right.png` - the creature's RIGHT side (faces image-right). SHAPE AUTHORITY.
5. `references_hd/guides/mesh_tq.png` - front three-quarter. SHAPE AUTHORITY.
6. `level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png` - STYLE AND PALETTE AUTHORITY for the
   hellworld Kreegan materials (tessellated chitin, veined flesh, bone horns, thin ember seams).
7. `design/kreegan_world/concepts/monsters/fam_nobles.png` - the Noble caste's armour DESIGN (gold carapace plates
   with bone spikes over the winged body): shape language only, its colours are replaced as below.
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

The model (keep all of it): a tall gaunt winged demon aristocrat wearing a fitted carapace armour of many plates: a
V-shaped breastplate, a spine plate, a belt, long pointed front and back tabards hanging between the legs, hip leaves,
thigh plates, knee shields, greaves, big pauldrons each with two curved spikes, upper-arm plates and spiked bracers;
small horned head with a grinning toothed mouth, bat wings.

Materials and colours (the new look, all views):
- ARMOUR PLATES (the important part, they are what gets textured): antique old gold metal - a mid-value tarnished
  gold, darkened and almost brown-black in the recesses and engraved grooves, brighter worn gold on raised edges and
  ridges; each plate has fine engraved filigree lines and is subdivided into bevelled triangle facets like input 6's
  chitin; a thin near-black lacquer band along every plate border. A FEW thin ember-orange glowing seams along plate
  joints (sparse, thin lines, not everywhere). Avoid bright yellow, avoid chrome, avoid flat colour.
- Spikes on pauldrons and bracers, horns, claws, talons, teeth: weathered bone (warm off-white to tan, darker at the
  base), not polished ivory.
- Skin (head, neck, arms, legs, hands, feet): pale ash-grey flesh with darker grey veins and a fine stippled hide.
- Wings: membrane dark ash-grey with darker veins; wing bones near-black chitin.
- Eyes: glowing ember orange.
Do NOT: change the shape, pose or proportions; add or remove parts; add weapons (hands empty); add a tail; use blue,
cyan, green or bright violet; make the plates glow all over; crop wings or talons.

## Per-image checks (re-run before selecting)
Matches its render's silhouette and pose; every armour plate of the render present and in the same place; antique gold
(tarnished, mid-value, dark recesses) plates with engraved facets and dark borders; sparse thin ember seams; bone
spikes; ash-grey flesh; transparent background; nothing cropped.
