# Rise of Baa close-up audit, 2026-12-12 (rob_audit)

Captured from each family's review viewer (`<project>/review/viewer/`, the installed model with its props as bound), headless Chrome, 800x800 per shot. Raw shots: `<family>/<tier>/raw/*.jpg`; plan with every camera: `<family>/plan.json`. Scripts: `scripts/` (`run_all.py` reruns everything; `run_family.py <family>` one family; captures resume, delete a tier's `raw/` to redo it).

Sheets per tier: head (front, quarter, right, back at Standing 0, 800 px panels), hands (both forearms front/left/right/back, each hand front/outer/back/top), grip (each held prop, each hand within 12 cm of it: sideA, sideB, distal, axial at Standing 0, Walking mid, Attack contact, Hit mid), feet (front and right, Standing 0 and Walking mid), body (front, quarter, back, right), attack_strip (8 even times, quarter and right, fixed camera), motion_misc (Death last frame, Dead, Walking 4 times from the right, then wings/tail/cloth/tentacles/cage at Standing 0 and the Attack contact). A label "turned N deg" means the planned view was blocked by another body part and the camera was turned round the subject.

## Notes on the capture

- **Frustum culling (viewer fault, not a model fault).** The review viewers merge held props into the skinned LOD0
  mesh as extra primitives. three.js culls each skinned primitive by the bounding sphere of the pose it was first
  drawn in, so in a close-up a prop vanishes once the hand has swung away from where it stood at load (the troll's
  club disappeared from its fist at the Attack contact frame). Every sheet here was captured with culling turned off
  on the model (`capture.mjs` patches the served `review.js`; nothing on disk changes). The review viewers themselves
  still have the fault, so a prop missing from a close-up in a review viewer is not evidence by itself.
- **Props missing from the review viewers.** The review viewers of winged_priest (crescents on Socket_Back),
  crusader (sword), troll (club), wraith (dagger) and gorgon (bow and arrow) do not show the props their bindings
  attach. These families were captured from audit copies under `<family>/viewer/` with the bound props added the
  same way the other viewers add theirs (`scripts/make_viewer.py`; `AUDIT_COPY.json` lists what was added).
- **dire_wolf** reuses mm8_wolf; it was captured from that project's review viewer without a lease (the project has
  no progress file of its own).
- **plate_woman** is superseded by plate_woman_n; it is captured as installed, with plate_woman_n's clip bindings.
- **fire_elemental** `*_body` tiers are the body without the flame shell, shown by the review viewer as separate
  entries; they are captured as extra tiers.
- Props that have no geometry in the viewer GLB get no grip shots: winged_priest's Staff joint and water_spirit's Bow
  joint carry nothing.
- Families without foot joints (archpriest, eye, water_spirit, gorgon, wraith, ancient_vampire) get feet shots of
  the lowest 18 % of the body with the floor.
- Where a label says "turned N deg: view blocked", the named view was hidden behind other parts and the camera was
  turned about the vertical axis until the subject was clear; "partly behind other parts" means no turn cleared it.

## imp

Project `rob_imp_claude/n`; run: ok.

- **imp_a** (attack AttackMelee contact 0.442 s, contact (bindings impact); walking Walking):
  - head: `imp/imp_a_head.jpg` (4 panels)
  - hands: `imp/imp_a_hands.jpg` (12 panels)
  - feet: `imp/imp_a_feet.jpg` (4 panels)
  - body: `imp/imp_a_body.jpg` (4 panels)
  - attack_strip: `imp/imp_a_attack_strip.jpg` (16 panels)
  - motion_misc: `imp/imp_a_motion_misc.jpg` (16 panels)

## devil

Project `rob_devil_claude`; run: ok.

- **dv_a** (attack AttackMelee contact 0.48 s, contact (bindings impact); walking Walking):
  - head: `devil/dv_a_head.jpg` (4 panels)
  - hands: `devil/dv_a_hands.jpg` (12 panels)
  - grip: `devil/dv_a_grip.jpg` (16 panels)
  - feet: `devil/dv_a_feet.jpg` (4 panels)
  - body: `devil/dv_a_body.jpg` (4 panels)
  - attack_strip: `devil/dv_a_attack_strip.jpg` (16 panels)
  - motion_misc: `devil/dv_a_motion_misc.jpg` (8 panels)

- **dv_b** (attack AttackMelee contact 0.48 s, contact (bindings impact); walking Walking):
  - head: `devil/dv_b_head.jpg` (4 panels)
  - hands: `devil/dv_b_hands.jpg` (12 panels)
  - grip: `devil/dv_b_grip.jpg` (16 panels)
  - feet: `devil/dv_b_feet.jpg` (4 panels)
  - body: `devil/dv_b_body.jpg` (4 panels)
  - attack_strip: `devil/dv_b_attack_strip.jpg` (16 panels)
  - motion_misc: `devil/dv_b_motion_misc.jpg` (8 panels)

- **dv_c** (attack AttackMelee contact 0.48 s, contact (bindings impact); walking Walking):
  - head: `devil/dv_c_head.jpg` (4 panels)
  - hands: `devil/dv_c_hands.jpg` (12 panels)
  - grip: `devil/dv_c_grip.jpg` (16 panels)
  - feet: `devil/dv_c_feet.jpg` (4 panels)
  - body: `devil/dv_c_body.jpg` (4 panels)
  - attack_strip: `devil/dv_c_attack_strip.jpg` (16 panels)
  - motion_misc: `devil/dv_c_motion_misc.jpg` (8 panels)

## horned_demon

Project `rob_horned_demon_claude`; run: ok.

- **hd_a** (attack AttackMelee contact 0.433 s, contact (bindings impact); walking Walking):
  - head: `horned_demon/hd_a_head.jpg` (4 panels)
  - hands: `horned_demon/hd_a_hands.jpg` (12 panels)
  - feet: `horned_demon/hd_a_feet.jpg` (4 panels)
  - body: `horned_demon/hd_a_body.jpg` (4 panels)
  - attack_strip: `horned_demon/hd_a_attack_strip.jpg` (16 panels)
  - motion_misc: `horned_demon/hd_a_motion_misc.jpg` (12 panels)

- **hd_b** (attack AttackMelee contact 0.433 s, contact (bindings impact); walking Walking):
  - head: `horned_demon/hd_b_head.jpg` (4 panels)
  - hands: `horned_demon/hd_b_hands.jpg` (12 panels)
  - feet: `horned_demon/hd_b_feet.jpg` (4 panels)
  - body: `horned_demon/hd_b_body.jpg` (4 panels)
  - attack_strip: `horned_demon/hd_b_attack_strip.jpg` (16 panels)
  - motion_misc: `horned_demon/hd_b_motion_misc.jpg` (12 panels)

- **hd_c** (attack AttackMelee contact 0.433 s, contact (bindings impact); walking Walking):
  - head: `horned_demon/hd_c_head.jpg` (4 panels)
  - hands: `horned_demon/hd_c_hands.jpg` (12 panels)
  - feet: `horned_demon/hd_c_feet.jpg` (4 panels)
  - body: `horned_demon/hd_c_body.jpg` (4 panels)
  - attack_strip: `horned_demon/hd_c_attack_strip.jpg` (16 panels)
  - motion_misc: `horned_demon/hd_c_motion_misc.jpg` (12 panels)

## archpriest

Project `rob_archpriest_claude`; run: skipped: lease held.

No sheets.

## spider

Project `rob_spider_claude/n`; run: ok.

- **spider_a** (attack Attack contact 0.442 s, contact (bindings impact); walking Walk2):
  - head: `spider/spider_a_head.jpg` (4 panels)
  - feet: `spider/spider_a_feet.jpg` (4 panels)
  - body: `spider/spider_a_body.jpg` (4 panels)
  - attack_strip: `spider/spider_a_attack_strip.jpg` (16 panels)
  - motion_misc: `spider/spider_a_motion_misc.jpg` (8 panels)
  - note: no forearm/hand joints: no arm close-ups

- **spider_b** (attack Attack contact 0.442 s, contact (bindings impact); walking Walk2):
  - head: `spider/spider_b_head.jpg` (4 panels)
  - feet: `spider/spider_b_feet.jpg` (4 panels)
  - body: `spider/spider_b_body.jpg` (4 panels)
  - attack_strip: `spider/spider_b_attack_strip.jpg` (16 panels)
  - motion_misc: `spider/spider_b_motion_misc.jpg` (8 panels)
  - note: no forearm/hand joints: no arm close-ups

- **spider_c** (attack Attack contact 0.442 s, contact (bindings impact); walking Walk2):
  - head: `spider/spider_c_head.jpg` (4 panels)
  - feet: `spider/spider_c_feet.jpg` (4 panels)
  - body: `spider/spider_c_body.jpg` (4 panels)
  - attack_strip: `spider/spider_c_attack_strip.jpg` (16 panels)
  - motion_misc: `spider/spider_c_motion_misc.jpg` (8 panels)
  - note: no forearm/hand joints: no arm close-ups

## fire_elemental

Project `rob_fire_elemental_claude`; run: ok.

- **rob_a** (attack Attack contact 0.303 s, contact (bindings impact); walking Walking):
  - head: `fire_elemental/rob_a_head.jpg` (4 panels)
  - hands: `fire_elemental/rob_a_hands.jpg` (12 panels)
  - feet: `fire_elemental/rob_a_feet.jpg` (4 panels)
  - body: `fire_elemental/rob_a_body.jpg` (4 panels)
  - attack_strip: `fire_elemental/rob_a_attack_strip.jpg` (16 panels)
  - motion_misc: `fire_elemental/rob_a_motion_misc.jpg` (12 panels)

- **rob_b** (attack Attack contact 0.303 s, contact (bindings impact); walking Walking):
  - head: `fire_elemental/rob_b_head.jpg` (4 panels)
  - hands: `fire_elemental/rob_b_hands.jpg` (12 panels)
  - feet: `fire_elemental/rob_b_feet.jpg` (4 panels)
  - body: `fire_elemental/rob_b_body.jpg` (4 panels)
  - attack_strip: `fire_elemental/rob_b_attack_strip.jpg` (16 panels)
  - motion_misc: `fire_elemental/rob_b_motion_misc.jpg` (12 panels)

- **rob_c** (attack Attack contact 0.303 s, contact (bindings impact); walking Walking):
  - head: `fire_elemental/rob_c_head.jpg` (4 panels)
  - hands: `fire_elemental/rob_c_hands.jpg` (12 panels)
  - feet: `fire_elemental/rob_c_feet.jpg` (4 panels)
  - body: `fire_elemental/rob_c_body.jpg` (4 panels)
  - attack_strip: `fire_elemental/rob_c_attack_strip.jpg` (16 panels)
  - motion_misc: `fire_elemental/rob_c_motion_misc.jpg` (12 panels)

- **rob_a_body** (attack Attack contact 0.303 s, contact (bindings impact); walking Walking):
  - head: `fire_elemental/rob_a_body_head.jpg` (4 panels)
  - hands: `fire_elemental/rob_a_body_hands.jpg` (12 panels)
  - feet: `fire_elemental/rob_a_body_feet.jpg` (4 panels)
  - body: `fire_elemental/rob_a_body_body.jpg` (4 panels)
  - attack_strip: `fire_elemental/rob_a_body_attack_strip.jpg` (16 panels)
  - motion_misc: `fire_elemental/rob_a_body_motion_misc.jpg` (12 panels)

- **rob_b_body** (attack Attack contact 0.303 s, contact (bindings impact); walking Walking):
  - head: `fire_elemental/rob_b_body_head.jpg` (4 panels)
  - hands: `fire_elemental/rob_b_body_hands.jpg` (12 panels)
  - feet: `fire_elemental/rob_b_body_feet.jpg` (4 panels)
  - body: `fire_elemental/rob_b_body_body.jpg` (4 panels)
  - attack_strip: `fire_elemental/rob_b_body_attack_strip.jpg` (16 panels)
  - motion_misc: `fire_elemental/rob_b_body_motion_misc.jpg` (12 panels)

- **rob_c_body** (attack Attack contact 0.303 s, contact (bindings impact); walking Walking):
  - head: `fire_elemental/rob_c_body_head.jpg` (4 panels)
  - hands: `fire_elemental/rob_c_body_hands.jpg` (12 panels)
  - feet: `fire_elemental/rob_c_body_feet.jpg` (4 panels)
  - body: `fire_elemental/rob_c_body_body.jpg` (4 panels)
  - attack_strip: `fire_elemental/rob_c_body_attack_strip.jpg` (16 panels)
  - motion_misc: `fire_elemental/rob_c_body_motion_misc.jpg` (12 panels)

## plate_woman_n

Project `rob_plate_woman_n_claude`; run: ok.

- **pw_a_installed** (attack AttackMelee contact 0.333 s, contact (bindings impact); walking Walking):
  - head: `plate_woman_n/pw_a_installed_head.jpg` (4 panels)
  - hands: `plate_woman_n/pw_a_installed_hands.jpg` (12 panels)
  - grip: `plate_woman_n/pw_a_installed_grip.jpg` (16 panels)
  - feet: `plate_woman_n/pw_a_installed_feet.jpg` (4 panels)
  - body: `plate_woman_n/pw_a_installed_body.jpg` (4 panels)
  - attack_strip: `plate_woman_n/pw_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `plate_woman_n/pw_a_installed_motion_misc.jpg` (8 panels)

- **pw_b_installed** (attack AttackMelee contact 0.333 s, contact (bindings impact); walking Walking):
  - head: `plate_woman_n/pw_b_installed_head.jpg` (4 panels)
  - hands: `plate_woman_n/pw_b_installed_hands.jpg` (12 panels)
  - grip: `plate_woman_n/pw_b_installed_grip.jpg` (16 panels)
  - feet: `plate_woman_n/pw_b_installed_feet.jpg` (4 panels)
  - body: `plate_woman_n/pw_b_installed_body.jpg` (4 panels)
  - attack_strip: `plate_woman_n/pw_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `plate_woman_n/pw_b_installed_motion_misc.jpg` (8 panels)

- **pw_c_installed** (attack AttackMelee contact 0.333 s, contact (bindings impact); walking Walking):
  - head: `plate_woman_n/pw_c_installed_head.jpg` (4 panels)
  - hands: `plate_woman_n/pw_c_installed_hands.jpg` (12 panels)
  - grip: `plate_woman_n/pw_c_installed_grip.jpg` (16 panels)
  - feet: `plate_woman_n/pw_c_installed_feet.jpg` (4 panels)
  - body: `plate_woman_n/pw_c_installed_body.jpg` (4 panels)
  - attack_strip: `plate_woman_n/pw_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `plate_woman_n/pw_c_installed_motion_misc.jpg` (8 panels)

## bear

Project `rob_bear_claude`; run: ok.

- **bear** (attack AttackMelee contact 0.45 s, contact (bindings impact); walking Walking):
  - head: `bear/bear_head.jpg` (4 panels)
  - hands: `bear/bear_hands.jpg` (12 panels)
  - feet: `bear/bear_feet.jpg` (4 panels)
  - body: `bear/bear_body.jpg` (4 panels)
  - attack_strip: `bear/bear_attack_strip.jpg` (16 panels)
  - motion_misc: `bear/bear_motion_misc.jpg` (12 panels)

## archdevil

Project `rob_archdevil_claude`; run: ok.

- **ad_a** (attack AttackMelee contact 0.341 s, contact (bindings impact); walking Walking):
  - head: `archdevil/ad_a_head.jpg` (4 panels)
  - hands: `archdevil/ad_a_hands.jpg` (12 panels)
  - feet: `archdevil/ad_a_feet.jpg` (4 panels)
  - body: `archdevil/ad_a_body.jpg` (4 panels)
  - attack_strip: `archdevil/ad_a_attack_strip.jpg` (16 panels)
  - motion_misc: `archdevil/ad_a_motion_misc.jpg` (12 panels)

## executioner

Project `rob_executioner_claude`; run: ok.

- **ex_a** (attack AttackMelee contact 0.341 s, contact (bindings impact); walking Walking):
  - head: `executioner/ex_a_head.jpg` (4 panels)
  - hands: `executioner/ex_a_hands.jpg` (12 panels)
  - grip: `executioner/ex_a_grip.jpg` (16 panels)
  - feet: `executioner/ex_a_feet.jpg` (4 panels)
  - body: `executioner/ex_a_body.jpg` (4 panels)
  - attack_strip: `executioner/ex_a_attack_strip.jpg` (16 panels)
  - motion_misc: `executioner/ex_a_motion_misc.jpg` (8 panels)

- **ex_b** (attack AttackMelee contact 0.341 s, contact (bindings impact); walking Walking):
  - head: `executioner/ex_b_head.jpg` (4 panels)
  - hands: `executioner/ex_b_hands.jpg` (12 panels)
  - grip: `executioner/ex_b_grip.jpg` (16 panels)
  - feet: `executioner/ex_b_feet.jpg` (4 panels)
  - body: `executioner/ex_b_body.jpg` (4 panels)
  - attack_strip: `executioner/ex_b_attack_strip.jpg` (16 panels)
  - motion_misc: `executioner/ex_b_motion_misc.jpg` (8 panels)

- **ex_c** (attack AttackMelee contact 0.341 s, contact (bindings impact); walking Walking):
  - head: `executioner/ex_c_head.jpg` (4 panels)
  - hands: `executioner/ex_c_hands.jpg` (12 panels)
  - grip: `executioner/ex_c_grip.jpg` (16 panels)
  - feet: `executioner/ex_c_feet.jpg` (4 panels)
  - body: `executioner/ex_c_body.jpg` (4 panels)
  - attack_strip: `executioner/ex_c_attack_strip.jpg` (16 panels)
  - motion_misc: `executioner/ex_c_motion_misc.jpg` (8 panels)

## winged_priest

Project `rob_winged_priest_claude`; run: ok.

- **rob_a** (attack Attack contact 0.541 s, contact (bindings impact); walking Walking):
  - head: `winged_priest/rob_a_head.jpg` (4 panels)
  - hands: `winged_priest/rob_a_hands.jpg` (12 panels)
  - feet: `winged_priest/rob_a_feet.jpg` (4 panels)
  - body: `winged_priest/rob_a_body.jpg` (4 panels)
  - attack_strip: `winged_priest/rob_a_attack_strip.jpg` (16 panels)
  - motion_misc: `winged_priest/rob_a_motion_misc.jpg` (16 panels)
  - note: prop joint Staff has no visible geometry at the grip moments

- **rob_b** (attack Attack contact 0.541 s, contact (bindings impact); walking Walking):
  - head: `winged_priest/rob_b_head.jpg` (4 panels)
  - hands: `winged_priest/rob_b_hands.jpg` (12 panels)
  - feet: `winged_priest/rob_b_feet.jpg` (4 panels)
  - body: `winged_priest/rob_b_body.jpg` (4 panels)
  - attack_strip: `winged_priest/rob_b_attack_strip.jpg` (16 panels)
  - motion_misc: `winged_priest/rob_b_motion_misc.jpg` (16 panels)
  - note: prop joint Staff has no visible geometry at the grip moments

- **rob_c** (attack Attack contact 0.541 s, contact (bindings impact); walking Walking):
  - head: `winged_priest/rob_c_head.jpg` (4 panels)
  - hands: `winged_priest/rob_c_hands.jpg` (12 panels)
  - feet: `winged_priest/rob_c_feet.jpg` (4 panels)
  - body: `winged_priest/rob_c_body.jpg` (4 panels)
  - attack_strip: `winged_priest/rob_c_attack_strip.jpg` (16 panels)
  - motion_misc: `winged_priest/rob_c_motion_misc.jpg` (16 panels)
  - note: prop joint Staff has no visible geometry at the grip moments

## blooddrinker

Project `rob_blooddrinker_claude`; run: ok.

- **a_installed** (attack Attack contact 1.482 s, contact (bindings impact); walking Walk2):
  - head: `blooddrinker/a_installed_head.jpg` (4 panels)
  - hands: `blooddrinker/a_installed_hands.jpg` (12 panels)
  - feet: `blooddrinker/a_installed_feet.jpg` (4 panels)
  - body: `blooddrinker/a_installed_body.jpg` (4 panels)
  - attack_strip: `blooddrinker/a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `blooddrinker/a_installed_motion_misc.jpg` (12 panels)

## eye

Project `rob_eye_claude`; run: ok.

- **eye_a_installed** (attack AttackMelee contact 0.471 s, contact (bindings impact); walking Walking):
  - head: `eye/eye_a_installed_head.jpg` (4 panels)
  - feet: `eye/eye_a_installed_feet.jpg` (4 panels)
  - body: `eye/eye_a_installed_body.jpg` (4 panels)
  - attack_strip: `eye/eye_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `eye/eye_a_installed_motion_misc.jpg` (12 panels)
  - note: no forearm/hand joints: no arm close-ups
  - note: no foot joints: feet framed from the lowest 18% of the body

- **eye_b_installed** (attack AttackMelee contact 0.471 s, contact (bindings impact); walking Walking):
  - head: `eye/eye_b_installed_head.jpg` (4 panels)
  - feet: `eye/eye_b_installed_feet.jpg` (4 panels)
  - body: `eye/eye_b_installed_body.jpg` (4 panels)
  - attack_strip: `eye/eye_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `eye/eye_b_installed_motion_misc.jpg` (12 panels)
  - note: no forearm/hand joints: no arm close-ups
  - note: no foot joints: feet framed from the lowest 18% of the body

- **eye_c_installed** (attack AttackMelee contact 0.471 s, contact (bindings impact); walking Walking):
  - head: `eye/eye_c_installed_head.jpg` (4 panels)
  - feet: `eye/eye_c_installed_feet.jpg` (4 panels)
  - body: `eye/eye_c_installed_body.jpg` (4 panels)
  - attack_strip: `eye/eye_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `eye/eye_c_installed_motion_misc.jpg` (12 panels)
  - note: no forearm/hand joints: no arm close-ups
  - note: no foot joints: feet framed from the lowest 18% of the body

## manticore

Project `rob_manticore_claude`; run: ok.

- **ma_a_installed** (attack Attack contact 0.656 s, contact (bindings impact); walking Walk2):
  - head: `manticore/ma_a_installed_head.jpg` (4 panels)
  - hands: `manticore/ma_a_installed_hands.jpg` (12 panels)
  - feet: `manticore/ma_a_installed_feet.jpg` (4 panels)
  - body: `manticore/ma_a_installed_body.jpg` (4 panels)
  - attack_strip: `manticore/ma_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `manticore/ma_a_installed_motion_misc.jpg` (16 panels)

- **ma_b_installed** (attack Attack contact 0.656 s, contact (bindings impact); walking Walk2):
  - head: `manticore/ma_b_installed_head.jpg` (4 panels)
  - hands: `manticore/ma_b_installed_hands.jpg` (12 panels)
  - feet: `manticore/ma_b_installed_feet.jpg` (4 panels)
  - body: `manticore/ma_b_installed_body.jpg` (4 panels)
  - attack_strip: `manticore/ma_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `manticore/ma_b_installed_motion_misc.jpg` (16 panels)

- **ma_c_installed** (attack Attack contact 0.656 s, contact (bindings impact); walking Walk2):
  - head: `manticore/ma_c_installed_head.jpg` (4 panels)
  - hands: `manticore/ma_c_installed_hands.jpg` (12 panels)
  - feet: `manticore/ma_c_installed_feet.jpg` (4 panels)
  - body: `manticore/ma_c_installed_body.jpg` (4 panels)
  - attack_strip: `manticore/ma_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `manticore/ma_c_installed_motion_misc.jpg` (16 panels)

## water_spirit

Project `rob_water_spirit_claude`; run: ok.

- **a_installed** (attack Attack contact 1.0 s, contact (bindings impact); walking Walking):
  - head: `water_spirit/a_installed_head.jpg` (4 panels)
  - hands: `water_spirit/a_installed_hands.jpg` (12 panels)
  - feet: `water_spirit/a_installed_feet.jpg` (4 panels)
  - body: `water_spirit/a_installed_body.jpg` (4 panels)
  - attack_strip: `water_spirit/a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `water_spirit/a_installed_motion_misc.jpg` (12 panels)
  - note: prop joint Bow has no visible geometry at the grip moments
  - note: no foot joints: feet framed from the lowest 18% of the body

- **b_installed** (attack Attack contact 1.0 s, contact (bindings impact); walking Walking):
  - head: `water_spirit/b_installed_head.jpg` (4 panels)
  - hands: `water_spirit/b_installed_hands.jpg` (12 panels)
  - feet: `water_spirit/b_installed_feet.jpg` (4 panels)
  - body: `water_spirit/b_installed_body.jpg` (4 panels)
  - attack_strip: `water_spirit/b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `water_spirit/b_installed_motion_misc.jpg` (12 panels)
  - note: prop joint Bow has no visible geometry at the grip moments
  - note: no foot joints: feet framed from the lowest 18% of the body

- **c_installed** (attack Attack contact 1.0 s, contact (bindings impact); walking Walking):
  - head: `water_spirit/c_installed_head.jpg` (4 panels)
  - hands: `water_spirit/c_installed_hands.jpg` (12 panels)
  - feet: `water_spirit/c_installed_feet.jpg` (4 panels)
  - body: `water_spirit/c_installed_body.jpg` (4 panels)
  - attack_strip: `water_spirit/c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `water_spirit/c_installed_motion_misc.jpg` (12 panels)
  - note: prop joint Bow has no visible geometry at the grip moments
  - note: no foot joints: feet framed from the lowest 18% of the body

## magog

Project `rob_magog_claude`; run: ok.

- **mg_a_installed** (attack AttackMelee2 contact 0.4 s, contact (bindings impact); walking Walking):
  - head: `magog/mg_a_installed_head.jpg` (4 panels)
  - hands: `magog/mg_a_installed_hands.jpg` (12 panels)
  - feet: `magog/mg_a_installed_feet.jpg` (4 panels)
  - body: `magog/mg_a_installed_body.jpg` (4 panels)
  - attack_strip: `magog/mg_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `magog/mg_a_installed_motion_misc.jpg` (12 panels)

- **mg_b_installed** (attack AttackMelee2 contact 0.4 s, contact (bindings impact); walking Walking):
  - head: `magog/mg_b_installed_head.jpg` (4 panels)
  - hands: `magog/mg_b_installed_hands.jpg` (12 panels)
  - feet: `magog/mg_b_installed_feet.jpg` (4 panels)
  - body: `magog/mg_b_installed_body.jpg` (4 panels)
  - attack_strip: `magog/mg_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `magog/mg_b_installed_motion_misc.jpg` (12 panels)

- **mg_c_installed** (attack AttackMelee2 contact 0.4 s, contact (bindings impact); walking Walking):
  - head: `magog/mg_c_installed_head.jpg` (4 panels)
  - hands: `magog/mg_c_installed_hands.jpg` (12 panels)
  - feet: `magog/mg_c_installed_feet.jpg` (4 panels)
  - body: `magog/mg_c_installed_body.jpg` (4 panels)
  - attack_strip: `magog/mg_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `magog/mg_c_installed_motion_misc.jpg` (12 panels)

## dire_wolf

Project `rob_dire_wolf_claude`; run: ok.

- **wolf_a_base** (attack Attack contact 0.875 s, contact (bindings impact); walking Walk2):
  - head: `dire_wolf/wolf_a_base_head.jpg` (4 panels)
  - hands: `dire_wolf/wolf_a_base_hands.jpg` (12 panels)
  - feet: `dire_wolf/wolf_a_base_feet.jpg` (4 panels)
  - body: `dire_wolf/wolf_a_base_body.jpg` (4 panels)
  - attack_strip: `dire_wolf/wolf_a_base_attack_strip.jpg` (16 panels)
  - motion_misc: `dire_wolf/wolf_a_base_motion_misc.jpg` (12 panels)

## cerberus

Project `rob_cerberus_claude`; run: ok.

- **rob_cerberus_a_installed** (attack Bite contact 0.72 s, contact (bindings impact); walking Walking):
  - head: `cerberus/rob_cerberus_a_installed_head.jpg` (4 panels)
  - hands: `cerberus/rob_cerberus_a_installed_hands.jpg` (12 panels)
  - feet: `cerberus/rob_cerberus_a_installed_feet.jpg` (4 panels)
  - body: `cerberus/rob_cerberus_a_installed_body.jpg` (4 panels)
  - attack_strip: `cerberus/rob_cerberus_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `cerberus/rob_cerberus_a_installed_motion_misc.jpg` (12 panels)

## soldier

Project `rob_soldier_claude`; run: ok.

- **rob_soldier_a_installed** (attack AttackThrust contact 0.351 s, contact (bindings impact); walking Walk2):
  - head: `soldier/rob_soldier_a_installed_head.jpg` (4 panels)
  - hands: `soldier/rob_soldier_a_installed_hands.jpg` (12 panels)
  - grip: `soldier/rob_soldier_a_installed_grip.jpg` (20 panels)
  - feet: `soldier/rob_soldier_a_installed_feet.jpg` (4 panels)
  - body: `soldier/rob_soldier_a_installed_body.jpg` (4 panels)
  - attack_strip: `soldier/rob_soldier_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `soldier/rob_soldier_a_installed_motion_misc.jpg` (12 panels)

- **rob_soldier_b_installed** (attack Attack contact 0.351 s, contact (bindings impact); walking Walk2):
  - head: `soldier/rob_soldier_b_installed_head.jpg` (4 panels)
  - hands: `soldier/rob_soldier_b_installed_hands.jpg` (12 panels)
  - grip: `soldier/rob_soldier_b_installed_grip.jpg` (16 panels)
  - feet: `soldier/rob_soldier_b_installed_feet.jpg` (4 panels)
  - body: `soldier/rob_soldier_b_installed_body.jpg` (4 panels)
  - attack_strip: `soldier/rob_soldier_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `soldier/rob_soldier_b_installed_motion_misc.jpg` (12 panels)

- **rob_soldier_c_installed** (attack Attack contact 0.351 s, contact (bindings impact); walking Walk2):
  - head: `soldier/rob_soldier_c_installed_head.jpg` (4 panels)
  - hands: `soldier/rob_soldier_c_installed_hands.jpg` (12 panels)
  - grip: `soldier/rob_soldier_c_installed_grip.jpg` (16 panels)
  - feet: `soldier/rob_soldier_c_installed_feet.jpg` (4 panels)
  - body: `soldier/rob_soldier_c_installed_body.jpg` (4 panels)
  - attack_strip: `soldier/rob_soldier_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `soldier/rob_soldier_c_installed_motion_misc.jpg` (12 panels)

## crusader

Project `rob_crusader_claude`; run: ok.

- **rob_crusader_a_installed** (attack Attack contact 0.854 s, contact (bindings impact); walking Walking):
  - head: `crusader/rob_crusader_a_installed_head.jpg` (4 panels)
  - hands: `crusader/rob_crusader_a_installed_hands.jpg` (12 panels)
  - grip: `crusader/rob_crusader_a_installed_grip.jpg` (16 panels)
  - feet: `crusader/rob_crusader_a_installed_feet.jpg` (4 panels)
  - body: `crusader/rob_crusader_a_installed_body.jpg` (4 panels)
  - attack_strip: `crusader/rob_crusader_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `crusader/rob_crusader_a_installed_motion_misc.jpg` (8 panels)

## swordsman

Project `rob_swordsman_claude`; run: ok.

- **rob_swordsman_a_installed** (attack Attack contact 0.75 s, contact (bindings impact); walking Walking):
  - head: `swordsman/rob_swordsman_a_installed_head.jpg` (4 panels)
  - hands: `swordsman/rob_swordsman_a_installed_hands.jpg` (12 panels)
  - grip: `swordsman/rob_swordsman_a_installed_grip.jpg` (16 panels)
  - feet: `swordsman/rob_swordsman_a_installed_feet.jpg` (4 panels)
  - body: `swordsman/rob_swordsman_a_installed_body.jpg` (4 panels)
  - attack_strip: `swordsman/rob_swordsman_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `swordsman/rob_swordsman_a_installed_motion_misc.jpg` (8 panels)

- **rob_swordsman_b_installed** (attack Attack contact 0.75 s, contact (bindings impact); walking Walking):
  - head: `swordsman/rob_swordsman_b_installed_head.jpg` (4 panels)
  - hands: `swordsman/rob_swordsman_b_installed_hands.jpg` (12 panels)
  - grip: `swordsman/rob_swordsman_b_installed_grip.jpg` (16 panels)
  - feet: `swordsman/rob_swordsman_b_installed_feet.jpg` (4 panels)
  - body: `swordsman/rob_swordsman_b_installed_body.jpg` (4 panels)
  - attack_strip: `swordsman/rob_swordsman_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `swordsman/rob_swordsman_b_installed_motion_misc.jpg` (8 panels)

## plate_woman

Project `rob_plate_woman_claude`; run: ok.

- **rob_plate_woman_a_installed** (attack Attack contact 0.9 s, mid (no bindings impact for this clip); walking Walking):
  - head: `plate_woman/rob_plate_woman_a_installed_head.jpg` (4 panels)
  - hands: `plate_woman/rob_plate_woman_a_installed_hands.jpg` (12 panels)
  - grip: `plate_woman/rob_plate_woman_a_installed_grip.jpg` (16 panels)
  - feet: `plate_woman/rob_plate_woman_a_installed_feet.jpg` (4 panels)
  - body: `plate_woman/rob_plate_woman_a_installed_body.jpg` (4 panels)
  - attack_strip: `plate_woman/rob_plate_woman_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `plate_woman/rob_plate_woman_a_installed_motion_misc.jpg` (8 panels)

- **rob_plate_woman_b_installed** (attack Attack contact 0.9 s, mid (no bindings impact for this clip); walking Walking):
  - head: `plate_woman/rob_plate_woman_b_installed_head.jpg` (4 panels)
  - hands: `plate_woman/rob_plate_woman_b_installed_hands.jpg` (12 panels)
  - grip: `plate_woman/rob_plate_woman_b_installed_grip.jpg` (16 panels)
  - feet: `plate_woman/rob_plate_woman_b_installed_feet.jpg` (4 panels)
  - body: `plate_woman/rob_plate_woman_b_installed_body.jpg` (4 panels)
  - attack_strip: `plate_woman/rob_plate_woman_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `plate_woman/rob_plate_woman_b_installed_motion_misc.jpg` (8 panels)

- **rob_plate_woman_c_installed** (attack Attack contact 0.9 s, mid (no bindings impact for this clip); walking Walking):
  - head: `plate_woman/rob_plate_woman_c_installed_head.jpg` (4 panels)
  - hands: `plate_woman/rob_plate_woman_c_installed_hands.jpg` (12 panels)
  - grip: `plate_woman/rob_plate_woman_c_installed_grip.jpg` (16 panels)
  - feet: `plate_woman/rob_plate_woman_c_installed_feet.jpg` (4 panels)
  - body: `plate_woman/rob_plate_woman_c_installed_body.jpg` (4 panels)
  - attack_strip: `plate_woman/rob_plate_woman_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `plate_woman/rob_plate_woman_c_installed_motion_misc.jpg` (8 panels)

## dwarf

Project `rob_dwarf_claude`; run: ok.

- **rob_dwarf_a_installed** (attack Attack contact 1.0 s, contact (bindings impact); walking Walk2):
  - head: `dwarf/rob_dwarf_a_installed_head.jpg` (4 panels)
  - hands: `dwarf/rob_dwarf_a_installed_hands.jpg` (12 panels)
  - grip: `dwarf/rob_dwarf_a_installed_grip.jpg` (16 panels)
  - feet: `dwarf/rob_dwarf_a_installed_feet.jpg` (4 panels)
  - body: `dwarf/rob_dwarf_a_installed_body.jpg` (4 panels)
  - attack_strip: `dwarf/rob_dwarf_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `dwarf/rob_dwarf_a_installed_motion_misc.jpg` (8 panels)

- **rob_dwarf_b_installed** (attack Attack contact 1.0 s, contact (bindings impact); walking Walk2):
  - head: `dwarf/rob_dwarf_b_installed_head.jpg` (4 panels)
  - hands: `dwarf/rob_dwarf_b_installed_hands.jpg` (12 panels)
  - grip: `dwarf/rob_dwarf_b_installed_grip.jpg` (16 panels)
  - feet: `dwarf/rob_dwarf_b_installed_feet.jpg` (4 panels)
  - body: `dwarf/rob_dwarf_b_installed_body.jpg` (4 panels)
  - attack_strip: `dwarf/rob_dwarf_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `dwarf/rob_dwarf_b_installed_motion_misc.jpg` (8 panels)

- **rob_dwarf_c_installed** (attack Attack contact 1.0 s, contact (bindings impact); walking Walk2):
  - head: `dwarf/rob_dwarf_c_installed_head.jpg` (4 panels)
  - hands: `dwarf/rob_dwarf_c_installed_hands.jpg` (12 panels)
  - grip: `dwarf/rob_dwarf_c_installed_grip.jpg` (16 panels)
  - feet: `dwarf/rob_dwarf_c_installed_feet.jpg` (4 panels)
  - body: `dwarf/rob_dwarf_c_installed_body.jpg` (4 panels)
  - attack_strip: `dwarf/rob_dwarf_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `dwarf/rob_dwarf_c_installed_motion_misc.jpg` (8 panels)

## druid

Project `rob_druid_claude`; run: ok.

- **rob_druid_a_installed** (attack Attack contact 0.731 s, contact (bindings impact); walking Walk2):
  - head: `druid/rob_druid_a_installed_head.jpg` (4 panels)
  - hands: `druid/rob_druid_a_installed_hands.jpg` (12 panels)
  - grip: `druid/rob_druid_a_installed_grip.jpg` (20 panels)
  - feet: `druid/rob_druid_a_installed_feet.jpg` (4 panels)
  - body: `druid/rob_druid_a_installed_body.jpg` (4 panels)
  - attack_strip: `druid/rob_druid_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `druid/rob_druid_a_installed_motion_misc.jpg` (8 panels)

- **rob_druid_b_installed** (attack Attack contact 0.731 s, contact (bindings impact); walking Walk2):
  - head: `druid/rob_druid_b_installed_head.jpg` (4 panels)
  - hands: `druid/rob_druid_b_installed_hands.jpg` (12 panels)
  - grip: `druid/rob_druid_b_installed_grip.jpg` (20 panels)
  - feet: `druid/rob_druid_b_installed_feet.jpg` (4 panels)
  - body: `druid/rob_druid_b_installed_body.jpg` (4 panels)
  - attack_strip: `druid/rob_druid_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `druid/rob_druid_b_installed_motion_misc.jpg` (8 panels)

- **rob_druid_c_installed** (attack Attack contact 0.731 s, contact (bindings impact); walking Walk2):
  - head: `druid/rob_druid_c_installed_head.jpg` (4 panels)
  - hands: `druid/rob_druid_c_installed_hands.jpg` (12 panels)
  - grip: `druid/rob_druid_c_installed_grip.jpg` (20 panels)
  - feet: `druid/rob_druid_c_installed_feet.jpg` (4 panels)
  - body: `druid/rob_druid_c_installed_body.jpg` (4 panels)
  - attack_strip: `druid/rob_druid_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `druid/rob_druid_c_installed_motion_misc.jpg` (8 panels)

## brute_goblin

Project `rob_brute_goblin_claude`; run: ok.

- **rob_brute_goblin_a_installed** (attack Attack contact 1.1 s, contact (bindings impact); walking Walking):
  - head: `brute_goblin/rob_brute_goblin_a_installed_head.jpg` (4 panels)
  - hands: `brute_goblin/rob_brute_goblin_a_installed_hands.jpg` (12 panels)
  - grip: `brute_goblin/rob_brute_goblin_a_installed_grip.jpg` (16 panels)
  - feet: `brute_goblin/rob_brute_goblin_a_installed_feet.jpg` (4 panels)
  - body: `brute_goblin/rob_brute_goblin_a_installed_body.jpg` (4 panels)
  - attack_strip: `brute_goblin/rob_brute_goblin_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `brute_goblin/rob_brute_goblin_a_installed_motion_misc.jpg` (8 panels)

- **rob_brute_goblin_b_installed** (attack Attack contact 1.1 s, contact (bindings impact); walking Walking):
  - head: `brute_goblin/rob_brute_goblin_b_installed_head.jpg` (4 panels)
  - hands: `brute_goblin/rob_brute_goblin_b_installed_hands.jpg` (12 panels)
  - grip: `brute_goblin/rob_brute_goblin_b_installed_grip.jpg` (16 panels)
  - feet: `brute_goblin/rob_brute_goblin_b_installed_feet.jpg` (4 panels)
  - body: `brute_goblin/rob_brute_goblin_b_installed_body.jpg` (4 panels)
  - attack_strip: `brute_goblin/rob_brute_goblin_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `brute_goblin/rob_brute_goblin_b_installed_motion_misc.jpg` (8 panels)

## servant

Project `rob_servant_claude`; run: ok.

- **rob_servant_a_installed** (attack Attack contact 0.583 s, contact (bindings impact); walking Walking):
  - head: `servant/rob_servant_a_installed_head.jpg` (4 panels)
  - hands: `servant/rob_servant_a_installed_hands.jpg` (12 panels)
  - grip: `servant/rob_servant_a_installed_grip.jpg` (16 panels)
  - feet: `servant/rob_servant_a_installed_feet.jpg` (4 panels)
  - body: `servant/rob_servant_a_installed_body.jpg` (4 panels)
  - attack_strip: `servant/rob_servant_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `servant/rob_servant_a_installed_motion_misc.jpg` (12 panels)

## recruit

Project `rob_recruit_claude`; run: ok.

- **rob_recruit_a_installed** (attack Attack contact 1.032 s, contact (bindings impact); walking Walking):
  - head: `recruit/rob_recruit_a_installed_head.jpg` (4 panels)
  - hands: `recruit/rob_recruit_a_installed_hands.jpg` (12 panels)
  - grip: `recruit/rob_recruit_a_installed_grip.jpg` (16 panels)
  - feet: `recruit/rob_recruit_a_installed_feet.jpg` (4 panels)
  - body: `recruit/rob_recruit_a_installed_body.jpg` (4 panels)
  - attack_strip: `recruit/rob_recruit_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `recruit/rob_recruit_a_installed_motion_misc.jpg` (8 panels)

- **rob_recruit_b_installed** (attack Attack contact 1.032 s, contact (bindings impact); walking Walking):
  - head: `recruit/rob_recruit_b_installed_head.jpg` (4 panels)
  - hands: `recruit/rob_recruit_b_installed_hands.jpg` (12 panels)
  - grip: `recruit/rob_recruit_b_installed_grip.jpg` (16 panels)
  - feet: `recruit/rob_recruit_b_installed_feet.jpg` (4 panels)
  - body: `recruit/rob_recruit_b_installed_body.jpg` (4 panels)
  - attack_strip: `recruit/rob_recruit_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `recruit/rob_recruit_b_installed_motion_misc.jpg` (8 panels)

- **rob_recruit_c_installed** (attack Attack contact 1.032 s, contact (bindings impact); walking Walking):
  - head: `recruit/rob_recruit_c_installed_head.jpg` (4 panels)
  - hands: `recruit/rob_recruit_c_installed_hands.jpg` (12 panels)
  - grip: `recruit/rob_recruit_c_installed_grip.jpg` (16 panels)
  - feet: `recruit/rob_recruit_c_installed_feet.jpg` (4 panels)
  - body: `recruit/rob_recruit_c_installed_body.jpg` (4 panels)
  - attack_strip: `recruit/rob_recruit_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `recruit/rob_recruit_c_installed_motion_misc.jpg` (8 panels)

## devotee

Project `rob_devotee_claude`; run: ok.

- **rob_devotee_a_installed** (attack Attack contact 1.43 s, contact (bindings impact); walking Walking):
  - head: `devotee/rob_devotee_a_installed_head.jpg` (4 panels)
  - hands: `devotee/rob_devotee_a_installed_hands.jpg` (12 panels)
  - grip: `devotee/rob_devotee_a_installed_grip.jpg` (16 panels)
  - feet: `devotee/rob_devotee_a_installed_feet.jpg` (4 panels)
  - body: `devotee/rob_devotee_a_installed_body.jpg` (4 panels)
  - attack_strip: `devotee/rob_devotee_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `devotee/rob_devotee_a_installed_motion_misc.jpg` (12 panels)

## crossbowman

Project `rob_crossbowman_claude`; run: ok.

- **rob_crossbowman_a_installed** (attack Attack contact 0.567 s, contact (bindings impact); walking Walking):
  - head: `crossbowman/rob_crossbowman_a_installed_head.jpg` (4 panels)
  - hands: `crossbowman/rob_crossbowman_a_installed_hands.jpg` (12 panels)
  - grip: `crossbowman/rob_crossbowman_a_installed_grip.jpg` (32 panels)
  - feet: `crossbowman/rob_crossbowman_a_installed_feet.jpg` (4 panels)
  - body: `crossbowman/rob_crossbowman_a_installed_body.jpg` (4 panels)
  - attack_strip: `crossbowman/rob_crossbowman_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `crossbowman/rob_crossbowman_a_installed_motion_misc.jpg` (8 panels)

- **rob_crossbowman_b_installed** (attack Attack contact 0.567 s, contact (bindings impact); walking Walking):
  - head: `crossbowman/rob_crossbowman_b_installed_head.jpg` (4 panels)
  - hands: `crossbowman/rob_crossbowman_b_installed_hands.jpg` (12 panels)
  - grip: `crossbowman/rob_crossbowman_b_installed_grip.jpg` (32 panels)
  - feet: `crossbowman/rob_crossbowman_b_installed_feet.jpg` (4 panels)
  - body: `crossbowman/rob_crossbowman_b_installed_body.jpg` (4 panels)
  - attack_strip: `crossbowman/rob_crossbowman_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `crossbowman/rob_crossbowman_b_installed_motion_misc.jpg` (8 panels)

- **rob_crossbowman_c_installed** (attack Attack contact 0.567 s, contact (bindings impact); walking Walking):
  - head: `crossbowman/rob_crossbowman_c_installed_head.jpg` (4 panels)
  - hands: `crossbowman/rob_crossbowman_c_installed_hands.jpg` (12 panels)
  - grip: `crossbowman/rob_crossbowman_c_installed_grip.jpg` (32 panels)
  - feet: `crossbowman/rob_crossbowman_c_installed_feet.jpg` (4 panels)
  - body: `crossbowman/rob_crossbowman_c_installed_body.jpg` (4 panels)
  - attack_strip: `crossbowman/rob_crossbowman_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `crossbowman/rob_crossbowman_c_installed_motion_misc.jpg` (8 panels)

## troll

Project `rob_troll_claude`; run: ok.

- **rob_troll_a_installed** (attack Attack contact 1.11 s, contact (bindings impact); walking Walk2):
  - head: `troll/rob_troll_a_installed_head.jpg` (4 panels)
  - hands: `troll/rob_troll_a_installed_hands.jpg` (12 panels)
  - grip: `troll/rob_troll_a_installed_grip.jpg` (16 panels)
  - feet: `troll/rob_troll_a_installed_feet.jpg` (4 panels)
  - body: `troll/rob_troll_a_installed_body.jpg` (4 panels)
  - attack_strip: `troll/rob_troll_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `troll/rob_troll_a_installed_motion_misc.jpg` (12 panels)

- **rob_troll_b_installed** (attack Attack contact 1.11 s, contact (bindings impact); walking Walk2):
  - head: `troll/rob_troll_b_installed_head.jpg` (4 panels)
  - hands: `troll/rob_troll_b_installed_hands.jpg` (12 panels)
  - grip: `troll/rob_troll_b_installed_grip.jpg` (16 panels)
  - feet: `troll/rob_troll_b_installed_feet.jpg` (4 panels)
  - body: `troll/rob_troll_b_installed_body.jpg` (4 panels)
  - attack_strip: `troll/rob_troll_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `troll/rob_troll_b_installed_motion_misc.jpg` (12 panels)

- **rob_troll_c_installed** (attack Attack contact 1.11 s, contact (bindings impact); walking Walk2):
  - head: `troll/rob_troll_c_installed_head.jpg` (4 panels)
  - hands: `troll/rob_troll_c_installed_hands.jpg` (12 panels)
  - grip: `troll/rob_troll_c_installed_grip.jpg` (16 panels)
  - feet: `troll/rob_troll_c_installed_feet.jpg` (4 panels)
  - body: `troll/rob_troll_c_installed_body.jpg` (4 panels)
  - attack_strip: `troll/rob_troll_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `troll/rob_troll_c_installed_motion_misc.jpg` (12 panels)

## wraith

Project `rob_wraith_claude`; run: ok.

- **rob_wraith_a_installed** (attack Attack contact 0.862 s, contact (bindings impact); walking Walking):
  - head: `wraith/rob_wraith_a_installed_head.jpg` (4 panels)
  - hands: `wraith/rob_wraith_a_installed_hands.jpg` (12 panels)
  - grip: `wraith/rob_wraith_a_installed_grip.jpg` (16 panels)
  - feet: `wraith/rob_wraith_a_installed_feet.jpg` (4 panels)
  - body: `wraith/rob_wraith_a_installed_body.jpg` (4 panels)
  - attack_strip: `wraith/rob_wraith_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `wraith/rob_wraith_a_installed_motion_misc.jpg` (12 panels)
  - note: no foot joints: feet framed from the lowest 18% of the body

- **rob_wraith_b_installed** (attack Attack contact 0.862 s, contact (bindings impact); walking Walking):
  - head: `wraith/rob_wraith_b_installed_head.jpg` (4 panels)
  - hands: `wraith/rob_wraith_b_installed_hands.jpg` (12 panels)
  - grip: `wraith/rob_wraith_b_installed_grip.jpg` (16 panels)
  - feet: `wraith/rob_wraith_b_installed_feet.jpg` (4 panels)
  - body: `wraith/rob_wraith_b_installed_body.jpg` (4 panels)
  - attack_strip: `wraith/rob_wraith_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `wraith/rob_wraith_b_installed_motion_misc.jpg` (12 panels)
  - note: no foot joints: feet framed from the lowest 18% of the body

- **rob_wraith_c_installed** (attack Attack contact 0.862 s, contact (bindings impact); walking Walking):
  - head: `wraith/rob_wraith_c_installed_head.jpg` (4 panels)
  - hands: `wraith/rob_wraith_c_installed_hands.jpg` (12 panels)
  - grip: `wraith/rob_wraith_c_installed_grip.jpg` (16 panels)
  - feet: `wraith/rob_wraith_c_installed_feet.jpg` (4 panels)
  - body: `wraith/rob_wraith_c_installed_body.jpg` (4 panels)
  - attack_strip: `wraith/rob_wraith_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `wraith/rob_wraith_c_installed_motion_misc.jpg` (12 panels)
  - note: no foot joints: feet framed from the lowest 18% of the body

## crimson_lord

Project `rob_crimson_lord_claude`; run: ok.

- **rob_crimson_lord_a_installed** (attack Attack contact 1.047 s, contact (bindings impact); walking Walking):
  - head: `crimson_lord/rob_crimson_lord_a_installed_head.jpg` (4 panels)
  - hands: `crimson_lord/rob_crimson_lord_a_installed_hands.jpg` (12 panels)
  - feet: `crimson_lord/rob_crimson_lord_a_installed_feet.jpg` (4 panels)
  - body: `crimson_lord/rob_crimson_lord_a_installed_body.jpg` (4 panels)
  - attack_strip: `crimson_lord/rob_crimson_lord_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `crimson_lord/rob_crimson_lord_a_installed_motion_misc.jpg` (12 panels)

## gorgon

Project `rob_gorgon_claude`; run: ok.

- **rob_gorgon_a_installed** (attack Attack contact 1.0 s, contact (bindings impact); walking Walking):
  - head: `gorgon/rob_gorgon_a_installed_head.jpg` (4 panels)
  - hands: `gorgon/rob_gorgon_a_installed_hands.jpg` (12 panels)
  - grip: `gorgon/rob_gorgon_a_installed_grip.jpg` (16 panels)
  - feet: `gorgon/rob_gorgon_a_installed_feet.jpg` (4 panels)
  - body: `gorgon/rob_gorgon_a_installed_body.jpg` (4 panels)
  - attack_strip: `gorgon/rob_gorgon_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `gorgon/rob_gorgon_a_installed_motion_misc.jpg` (12 panels)
  - note: no foot joints: feet framed from the lowest 18% of the body

- **rob_gorgon_b_installed** (attack Attack contact 1.0 s, contact (bindings impact); walking Walking):
  - head: `gorgon/rob_gorgon_b_installed_head.jpg` (4 panels)
  - hands: `gorgon/rob_gorgon_b_installed_hands.jpg` (12 panels)
  - grip: `gorgon/rob_gorgon_b_installed_grip.jpg` (16 panels)
  - feet: `gorgon/rob_gorgon_b_installed_feet.jpg` (4 panels)
  - body: `gorgon/rob_gorgon_b_installed_body.jpg` (4 panels)
  - attack_strip: `gorgon/rob_gorgon_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `gorgon/rob_gorgon_b_installed_motion_misc.jpg` (12 panels)
  - note: no foot joints: feet framed from the lowest 18% of the body

- **rob_gorgon_c_installed** (attack Attack contact 1.0 s, contact (bindings impact); walking Walking):
  - head: `gorgon/rob_gorgon_c_installed_head.jpg` (4 panels)
  - hands: `gorgon/rob_gorgon_c_installed_hands.jpg` (12 panels)
  - grip: `gorgon/rob_gorgon_c_installed_grip.jpg` (16 panels)
  - feet: `gorgon/rob_gorgon_c_installed_feet.jpg` (4 panels)
  - body: `gorgon/rob_gorgon_c_installed_body.jpg` (4 panels)
  - attack_strip: `gorgon/rob_gorgon_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `gorgon/rob_gorgon_c_installed_motion_misc.jpg` (12 panels)
  - note: no foot joints: feet framed from the lowest 18% of the body

## ancient_vampire

Project `rob_ancient_vampire_claude`; run: ok.

- **rob_ancient_vampire_a_installed** (attack AttackMelee contact 0.333 s, contact (bindings impact); walking Walking):
  - head: `ancient_vampire/rob_ancient_vampire_a_installed_head.jpg` (4 panels)
  - hands: `ancient_vampire/rob_ancient_vampire_a_installed_hands.jpg` (12 panels)
  - feet: `ancient_vampire/rob_ancient_vampire_a_installed_feet.jpg` (4 panels)
  - body: `ancient_vampire/rob_ancient_vampire_a_installed_body.jpg` (4 panels)
  - attack_strip: `ancient_vampire/rob_ancient_vampire_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `ancient_vampire/rob_ancient_vampire_a_installed_motion_misc.jpg` (12 panels)
  - note: no foot joints: feet framed from the lowest 18% of the body

## outlaw

Project `rob_outlaw_claude`; run: ok.

- **rob_outlaw_a_installed** (attack Attack contact 0.375 s, contact (bindings impact); walking Walk2):
  - head: `outlaw/rob_outlaw_a_installed_head.jpg` (4 panels)
  - hands: `outlaw/rob_outlaw_a_installed_hands.jpg` (12 panels)
  - grip: `outlaw/rob_outlaw_a_installed_grip.jpg` (8 panels)
  - feet: `outlaw/rob_outlaw_a_installed_feet.jpg` (4 panels)
  - body: `outlaw/rob_outlaw_a_installed_body.jpg` (4 panels)
  - attack_strip: `outlaw/rob_outlaw_a_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `outlaw/rob_outlaw_a_installed_motion_misc.jpg` (12 panels)

- **rob_outlaw_b_installed** (attack Attack contact 0.375 s, contact (bindings impact); walking Walk2):
  - head: `outlaw/rob_outlaw_b_installed_head.jpg` (4 panels)
  - hands: `outlaw/rob_outlaw_b_installed_hands.jpg` (12 panels)
  - grip: `outlaw/rob_outlaw_b_installed_grip.jpg` (8 panels)
  - feet: `outlaw/rob_outlaw_b_installed_feet.jpg` (4 panels)
  - body: `outlaw/rob_outlaw_b_installed_body.jpg` (4 panels)
  - attack_strip: `outlaw/rob_outlaw_b_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `outlaw/rob_outlaw_b_installed_motion_misc.jpg` (12 panels)

- **rob_outlaw_c_installed** (attack Attack contact 0.375 s, contact (bindings impact); walking Walk2):
  - head: `outlaw/rob_outlaw_c_installed_head.jpg` (4 panels)
  - hands: `outlaw/rob_outlaw_c_installed_hands.jpg` (12 panels)
  - grip: `outlaw/rob_outlaw_c_installed_grip.jpg` (8 panels)
  - feet: `outlaw/rob_outlaw_c_installed_feet.jpg` (4 panels)
  - body: `outlaw/rob_outlaw_c_installed_body.jpg` (4 panels)
  - attack_strip: `outlaw/rob_outlaw_c_installed_attack_strip.jpg` (16 panels)
  - motion_misc: `outlaw/rob_outlaw_c_installed_motion_misc.jpg` (12 panels)

