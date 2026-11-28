# Codex brief: HD masters for the Overseer's two held weapons (hellworld look)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_overseer_claude/references_hd/weapons/`.
No other files, no builds, no Meshy. These masters drive a Meshy RETEXTURE of existing 3D weapon models whose shape is
final: each image must show exactly the rendered weapon's shape from the same camera, painted in the new look.

## Inputs (attached, in this order)
1. `guides/collar_rod_left.png` - collar prod, side view (shape authority). 2. `guides/collar_rod_tq.png` - collar
prod, three-quarter. 3. `guides/collar_rod_front.png` - collar prod seen end-on from its head.
4. `guides/pulse_pistol_left.png` - pistol, side. 5. `guides/pulse_pistol_right.png` - pistol, other side.
6. `guides/pulse_pistol_tq.png` - pistol, three-quarter. 7. `guides/pulse_pistol_front.png` - pistol end-on.
8. `level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png` - STYLE AND PALETTE AUTHORITY (dark
purple-black chitin tessellated in small triangles, weathered bone, red flesh, thin ember-orange glowing cracks).
The renders' colours (ivory, brass, gold, orange-peach cores) are the old look and are replaced.

## Deliverables (transparent background, 1024 x 1024, unresized returns; same camera as the input render)
Collar prod (a kennel-master's long staff with a clamp head for catching hound collars): `collar_rod/01_side.png`
(input 1), `collar_rod/02_three_quarter.png` (input 2), `collar_rod/03_end.png` (input 3), `collar_rod/04_side_other.png`
(input 1 mirrored: the other side of the same prod).
Pistol: `pulse_pistol/01_side.png` (input 4), `pulse_pistol/02_side_other.png` (input 5),
`pulse_pistol/03_three_quarter.png` (input 6), `pulse_pistol/04_end.png` (input 7).
Generate each weapon's side view first, then the others with it as an extra input. At most one corrective
regeneration per view. Write `generation_runs.json` (id, prompt, inputs with sha256, output, selected, reason) and
`selected_views_review.png`.

## Materials
- Collar prod: shaft near-black chitin with a purple cast, bone rings at the joints, grip wrapped in dark oxblood
  leather; the clamp head two jaws of near-black triangle-tessellated chitin with bone teeth/edges; the core between
  the jaws a glowing ember-orange energy cell; thin ember seams on the head only.
- Pistol: housing near-black purple chitin plates tessellated in triangles, bone side plates and trigger, dark
  oxblood leather grip, the cells/coils glowing ember orange, the muzzle ring bone.
Even neutral studio light, no coloured lighting. Do NOT change the shape, add parts, use gold, brass, blue, cyan or
white porcelain, or make the whole weapon glow.
