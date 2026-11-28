# Codex brief: HD reference views for the Hesper Pyre-Gog (hh_pyregog)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_pyregog_claude/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy.

Use your built-in image generation. Attached inputs, in order:
1. `source/concept_crop.png` — the approved concept painting of the Pyre-Gog (enlarged crop of a creature line-up).
   Design, anatomy, palette and material authority. The dark background, the floor, the sparks and the partial
   creatures at the edges are NOT part of the creature.
2. `source/concept_lineup.png` — the whole line-up for scale and the shared materials (purple-black chitin, red
   flesh, bone-coloured horns and claws, ember glow). The Pyre-Gog is the squat hunched fire-caster holding a
   burning orb, second from the left (about the grey human's chest height when hunched). Ignore the other creatures.
3. (Phase 2 only) `references_hd/00_three_quarter.png`, the frozen primary.

## Phases
- **Phase 1 (this run unless told otherwise): generate ONLY `00_three_quarter.png`.** At most one corrective
  regeneration. Then stop.
- **Phase 2 (separate run):** with 00 as input 1 (plus the concept crop), generate `01_front.png`, `02_back.png`,
  `03_left.png`, `04_right.png`, so all five show the SAME creature, SAME pose, SAME proportions. At most one
  corrective regeneration per view.

## Deliverables
Transparent background, **1024 x 1024 square** (the body is squat and wide), unresized returns, one creature per
image:
- `00_three_quarter.png` — front three-quarter (body turned about 35 degrees from the camera, front and one side
  visible), camera at chest height, slightly above.
- `01_front.png` front; `02_back.png` back; `03_left.png` pure side view with the creature's LEFT side nearest the
  camera (its left arm in front); `04_right.png` pure side view with its RIGHT side nearest the camera.
- `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded runs) and,
  after phase 2, a `selected_views_review.png` contact sheet.

## Prompt content (adapt per view)
TASK CONTEXT — FANTASY GAME CREATURE 3D MODELLING REFERENCE: a faithful high-definition rendering of the SUPPLIED
CONCEPT creature (the Pyre-Gog) as a clean turnaround reference for 3D modelling. Not a new design. ONE complete
creature, full body from horn tips to toe claws, centred, generous margins, near-orthographic camera, transparent
background, no floor, no shadow, no scenery, no text. Even soft neutral studio light (no dramatic lighting, no rim
light, no orange light cast from a fireball) that still shows form. Beautifully detailed, credible fully
three-dimensional sculpt with semi-realistic game materials, sharp fine detail.

Identity (from the concept): a squat, heavy, hunched demonic fire-caster, broad and thick-limbed, short bowed
legs, long powerful arms. Skin: dark red flesh with sinewy, ropy muscle texture and a fine network of thin glowing
orange EMBER veins on the chest, belly and inner arms (painted into the skin; no light spilling around). Heavy
purple-black CHITIN PLATES with a faint triangular tessellated pattern: big layered pauldrons on both shoulders,
plates over the back and the crown of the head, forearm guards with short bone spikes, plates on the shins, and a
hanging chitin loin flap at the front of the hips. Head: low-slung, set forward between the shoulders, a wide
fanged mouth with many long bone-coloured teeth, a ragged beard-like fringe of fleshy tendrils under the jaw with
ember glow between them, small glowing orange-yellow eyes under a heavy brow, TWO thick curved bone-coloured horns
rising from the sides of the head and curving up and forward. Hands: big, three thick clawed fingers and one thumb,
long hooked bone-coloured claws, digits clearly separated. Feet: broad, three thick toes with big bone-coloured claws.

Pose (identical in all five views): standing on both feet, hunched as in the concept but with the head and chest
clearly visible, head looking forward. ARMS in an A-pose, held about 35 degrees away from the body, elbows softly
bent, both hands OPEN and EMPTY with the fingers spread apart and the claws visible, palms facing down/back. The
burning orb of the concept is NOT in this reference (it becomes a separate model): the hands hold nothing. Legs
apart with a clear gap between the thighs, both feet flat on an imaginary ground. The loin flap hangs straight
down between the legs without touching them.

Do NOT: add an orb, fireball, fire, weapons, clothing, jewellery, extra limbs, a tail, wings, extra horns; do not
change the colours (dark red flesh, ember-orange veins, purple-black chitin, bone-coloured horns, teeth and
claws); do not crop horns, hands or feet; no light halos, smoke or particles.

## Checks per image (re-run before selecting)
Horns, both hands and both feet inside the frame; hands open and empty; two horns; three fingers + thumb per hand,
separated; three toes per foot; pauldrons on both shoulders; loin flap clear of the legs; ember veins visible;
transparent background; 1024 x 1024; same pose/proportions as the primary; in 03/04 the correct side nearest the
camera.
