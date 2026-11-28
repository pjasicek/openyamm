# Codex brief: HD reference views for the Hesper Brood (hh_brood), a NEW creature design

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_brood_claude/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy.

Use your built-in image generation. Attached inputs, in order:
1. `source/concept_lineup.png` — the approved Hesper creature line-up: the MATERIAL and PALETTE authority (purple-black
   triangular chitin plates, dark red-maroon flesh, bone-ivory horns/spikes/claws, ember-orange glowing fissures). The
   Brood is NOT in this painting; do not copy any of those creatures' shapes. The grey human silhouette at the left is
   1.8 m tall for scale. Dark background and floor glow are not part of anything.
2. `source/concept_d04_spawning_pits.png` — the Brood's home (the spawning pits: glossy purple-black eggs, bone
   catwalks, red flesh walls, ember glow). Mood and materials only.
3. (Phase 2 only) `references_hd/00_three_quarter.png`, the frozen primary.

## Phases
- **Phase 1 (this run unless told otherwise): generate ONLY `00_three_quarter.png`.** At most one corrective
  regeneration. Then stop.
- **Phase 2 (separate run):** with 00 as input 1, generate `01_front.png`, `02_back.png`, `03_left.png`,
  `04_right.png` so all five show the SAME creature, SAME pose, SAME proportions. At most one corrective regeneration
  per view.

## Deliverables
Transparent background, **1536 x 1024 landscape**, unresized returns, one creature per image:
- `00_three_quarter.png` — front three-quarter (body turned about 35 degrees from the camera so the front and its left
  side are visible), camera at about the creature's chest height, slightly above.
- `01_front.png` front; `02_back.png` back; `03_left.png` pure side view: the creature faces the image's LEFT edge
  and its own LEFT legs and scythe are nearest the camera; `04_right.png` pure side view: the creature faces the
  image's RIGHT edge and its own RIGHT legs and scythe are nearest the camera.
- `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded runs) and,
  after phase 2, a `selected_views_review.png` contact sheet.

## Prompt content (adapt per view)
TASK CONTEXT — FANTASY GAME CREATURE 3D MODELLING REFERENCE: a clean high-definition turnaround reference of a
Kreegan hive creature, "the Brood", for a 3D modeller, in the exact materials and palette of the attached concept
line-up (Might and Magic VI Kreegan / Heroes III Inferno demons). ONE complete creature, centred, generous margins,
near-orthographic camera, transparent background, no floor, no shadow, no scenery, no text, no glow halo or sparks
outside the body. Even soft neutral studio light (no dramatic lighting, no rim light, no coloured light on the
surfaces) that still shows form. Credible fully three-dimensional sculpt, semi-realistic game materials, sharp fine
detail, big readable shapes.

Identity: a lean, fast INSECTOID hive predator, the size of a crouching man (head crest about 1.4 m above the ground,
body about 1.8 m long from the head to the abdomen tip). Hunched, slender, wasp-and-mantis-like, NOT bulky.
- **Thorax and head:** a raised, forward-leaning armoured thorax; on a short neck an EYELESS, elongated chitin skull
  shaped like a narrow wedge with a swept-back bone crest on top (the crest is the highest point of the creature).
  No eyes at all. Under the skull, two pairs of curved bone MANDIBLES framing a glistening dark red MAW with small
  bone teeth; the maw is slightly open.
- **Scything forelimbs (2):** from the upper thorax two long raised forelimbs like a mantis's, chitin-plated upper
  arm and forearm ending in a long curved bone-ivory SCYTHE BLADE with a serrated inner edge. Pose: held up and out to
  the sides at about shoulder height, elbows bent, the blades curving forward and down, clearly separated from the
  head, the body and the legs by air gaps.
- **Walking legs (4):** two pairs of long thin DIGITIGRADE legs (thigh, a backward-bent hock, long shin) attached at
  the rear of the thorax / front of the abdomen; each ends in a pointed bone foot with two short claw toes. Pose: a
  neutral SPLAYED STAR STANCE — front pair angled forward-outward, rear pair angled backward-outward, every leg
  separated from every other leg and from the body by clear air gaps, ALL FOUR FEET ON ONE FLAT GROUND PLANE.
- **Abdomen:** behind the legs a segmented, tapering abdomen of overlapping chitin rings, held low and level behind
  the creature (not touching the ground), ending in a short bone spike.
- **Materials and colour:** purple-black near-black TRIANGULAR CHITIN PLATES (oily sheen, slightly violet highlights)
  over DARK RED-MAROON FLESH visible at the joints, the neck, the underside and between the abdomen rings; small BONE
  SPIKES along the spine ridge, at the elbows and on the abdomen segments; horns/crest, mandibles, scythes, spikes and
  claws ivory-bone with darker roots. Faint thin EMBER-ORANGE glowing SEAMS between some plates (thorax sides,
  abdomen rings) and a faint orange glow deep in the maw: painted into the surface, not light spilled around.

Do NOT: add eyes, wings, a tail other than the abdomen spike, extra legs or arms (exactly 4 walking legs + 2 scythe
forelimbs), armour pieces, weapons, clothing; do not make it fat, bulky or humanoid; no human face; do not change the
palette; do not crop the scythes, crest, feet or the abdomen; no light halos, smoke or particles; legs must not cross
or touch each other.

## Checks per image (re-run before selecting)
Exactly 4 walking legs + 2 scythe forelimbs, all separated by air gaps; all four feet on one ground plane; no eyes;
mandibles + maw visible from the front; segmented abdomen behind; whole creature in frame; transparent background;
1536 x 1024; in phase 2 the same pose, proportions and colours as the primary; in 03/04 the correct side facing the
camera.
