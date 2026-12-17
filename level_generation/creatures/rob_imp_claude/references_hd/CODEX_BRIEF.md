# Codex brief: HD master references for the Rise of Baa Imp (`rob_imp`, N)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (an N model, a new mesh; user decision
2026-12-10). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_imp_claude/references_hd/`. Do not
edit any other file (the rest of `rob_imp_claude/` belongs to another lane), do not run builds, do not call Meshy.

Base project: none (new model). Tiers: one monster, one sprite set `xm1076`: one master set (`TIERS.md`).

## Runs

- **RUN 1**: generate ONLY `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (after Claude's gate): `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` with the selected
  `00_three_quarter.png` as input 1, so all five show the same creature, pose and proportions.
- At most ONE corrective regeneration per view. Then select the better draft and stop.

## Inputs

RUN 1:
1. `level_generation/creatures/rise_of_baa/native/xm1076/standing_views.png`: the ORIGINAL five-view sheet of the
   first standing frame, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back.
   Transparent PNG: the empty area (palette index 0) is background, not creature. **Design, anatomy and palette
   authority.** In view 0 the creature faces the camera, so ITS right hand is on the IMAGE LEFT. Views 1-3 turn its
   RIGHT side toward the camera (view 2 shows its right side; it faces image right).
2. `level_generation/creatures/rise_of_baa/native/xm1076/attack_front.png`: view 0 of every attack frame (a claw
   swipe). Shows the face, the wings and the clawed hands from the front again. No weapon.

RUN 2: 1. the selected `references_hd/00_three_quarter.png`; 2. and 3. the two images above.

## Deliverables (transparent background, 1536 x 1024 LANDSCAPE, unresized image-generation returns)

The raised wings are about as wide as the creature is tall, so the canvas is landscape; keep both wing tips, the
feet and the whole tail inside the frame with at least 40 px of margin.

| File | View |
|---|---|
| `00_three_quarter.png` | front-right three-quarter (its right side turned toward the camera, like native view 1), camera at chest height, slightly above |
| `01_front.png` | straight in front; its RIGHT hand on the IMAGE LEFT |
| `02_back.png` | straight behind; its RIGHT hand on the IMAGE RIGHT; wing backs and the tail visible |
| `03_left.png` | pure 90-degree profile of its LEFT side: it faces IMAGE LEFT |
| `04_right.png` | pure 90-degree profile of its RIGHT side: it faces IMAGE RIGHT |

Also write `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet. Keep raw drafts in `references_hd/raw/`.

## Prompt content (adapt per view)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. A faithful high-definition reconstruction of an EXISTING game creature,
a winged imp-gargoyle, from the supplied original low-resolution pre-rendered sprites, as a 3D modelling reference.
Not a new design. ONE complete creature, from the wing tips to the feet plus the whole tail, centred, generous
margins, near-orthographic camera, transparent background, no floor, no shadow, no scenery, no text. Even soft
neutral studio light (no dramatic or coloured light, no rim glow) that still shows form. Credible, fully
three-dimensional sculpt with semi-realistic game materials and sharp fine detail.

Identity (from the native frames):
- A SQUAT, HUNCHED, heavy-limbed gargoyle-like demon: short, stocky and powerful, NOT slender. A broad hunched upper
  back and thick neck that push the head forward and low; a deep chest; a round, slightly pot-bellied smooth belly;
  very thick, long, muscular arms; thick bow-legged legs.
- Skin: dark crimson to red-brown, leathery and SMOOTH with muscle form (no scales), darker in the creases, lighter
  warm orange-red on the belly and chest.
- Head: a wide, low gargoyle head with a heavy brow, small glowing YELLOW-GREEN eyes, a broad wide mouth in a grin
  showing rows of sharp ivory fangs, pointed ears swept back, and TWO short curved horns rising from the top of the
  head and curving back; a few small spikes or frills at the back of the skull.
- Arms and hands: very large, heavy hands with thick fingers ending in long dark curved CLAWS (count the digits as
  in Maestro's frames), fingers clearly separated.
- Legs and feet: thick, bent, slightly bow-legged legs on BROAD HEAVY feet with thick toes and dark claws, standing
  flat on the ground.
- Wings: two large bat WINGS from the upper back: the wing arm goes out sideways at about shoulder height and then
  turns sharply UP, so the wings stand raised high above the head, with long finger bones fanning upward and outward;
  the membranes are thin, red-orange and slightly translucent, darker red-brown along the bones, with ragged scalloped
  trailing edges; a small claw at each wing's top joint.
- Tail: a long, thin, whip-like tail from the base of the spine, hanging down behind and curving forward, its tip
  near the ground beside the feet.
- No clothing, no jewellery, no weapon.

Pose (identical in all five views): its natural hunched standing stance from Maestro's view 0, made symmetric for
modelling: knees slightly bent, feet flat about shoulder width apart with a clear gap between the legs; arms hanging
in a wide A-pose, held clear of the body (a visible gap between each arm and the torso), elbows slightly bent, the
big hands open with the clawed fingers spread and separated; head forward and level, looking ahead; wings raised and
spread as in view 0, not overlapping the body, head or arms; the tail clear of the legs (visible in every view).

Do NOT: make it slender, tall or human-proportioned; add a weapon, a held object, clothing, armour or jewellery; add
extra horns, extra wings or extra limbs; add hooves; close the hands into fists; change colours (crimson red-brown
skin, red-orange wing membranes, yellow-green eyes, ivory fangs, dark claws); add fire, glow, smoke or blood; crop
the wing tips, the feet or the tail.

Checks per image (re-run before selecting): squat hunched heavy build; exactly two short curved horns; yellow-green
eyes; fanged grin; pointed ears; two raised bat wings, both whole and inside the frame; clawed, open, separated
fingers; heavy clawed feet flat on one level; the tail visible and attached at the base of the spine; true
transparent background; 1536 x 1024; for RUN 2, the same pose, proportions and details as the selected 00, and the
side views facing the stated direction.
