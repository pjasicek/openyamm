# Third batch (lead C), started 2026-12-24: what changed since BATCH2_NOTES.md

**HOLD, the user, 2026-12-24: `mm7_m222`, `mm7_m410`, `mm8_m432`, `mm8_m460` and `mm8_m456` stay out of `assets_dev` until the user says so.** No `install_model.py`, no rows in `actors.yml`, no GLB in `assets_source/worlds/*/models/`. The lead's word alone is not enough. Candidates stay in the project folders; game pictures only with the candidate mounted from there (`candidate.sh`, `ingame.py --cand`).

Characters: `mm7_m222`, `mm7_m410`, `mm8_m432`, `mm8_m460`, `mm8_m456`. Binding for their workers. `BRIEF.md`, `ASTRA_TIPS.md` and `BATCH2_NOTES.md` stay binding too; where they contradict this file, this file wins.
Your own task and every review: `lead_messages/<model>.md`.

- **Two other leads work at the same time.** Leave these alone: `mm7_m294`, `mm6_thf`, `mm8_m444`, `mm7_m226`, `mm8_m472`, `mm7_m218`, `mm8_m656`, `mm7_m154`, `mm7_m422`, `mm8_m416`, `attack_review/` and the viewer. Copying a script out of a
  finished project into yours is fine. Slots of `heavy3.sh` and `on_server.sh` are shared. Install only after your lead's word.
- **The weapon must go AT the victim.** On 24 December the user rejected two attacks that had passed every gate: the elf's spear lay 80 degrees off the line to the victim until three frames before the hit, the mercenary's blade
  pointed 77 degrees sideways across his own body at the hit. The victim is the player, straight ahead. So for every attack:
  - Per frame: angle between the weapon and straight ahead, speed of the tip towards the victim, distance of the tip in front of the body. Method: `attack_review/trace.py` (first line = usage; it reads installed models, so copy and adapt it).
  - A thrust points at the victim well before the hit and moves along its own length. A cut comes from above or from the side, crosses the middle line in front of the body at the hit, with the tip well in front and still moving fast.
  - Film the hit frame and two frames on both sides of it **from the front at the player's eye height**, and at game speed (tip 8). Say in the report what the player sees.
  - Where the sprite's attack does not read as an attack on the victim, choose the readable one and say so. The sprite gives the character of the move, not a wrong direction.
- **Look at the raw native bitmaps enlarged** before anything else, not only at the HD masters: the masters drop and swap details. The lead's sheets are in `<model>_opus/review/lead_native/` (stand, head, attack, misc, tiers where the palettes were
  at hand; gamma lifted by 1.4). The raw bitmap decides, then the task, then masters and brief.
- **Head turn at STOP A:** all corners of the look limits in Standing, walk, attack and fidget, before the UV freeze: chin, beard, hair, helmet and plume against collar, shoulder plates, hands and weapon.
- **Far levels and shadows at once,** no separate round: LOD0 at most 12,000; LOD1 about 4,800-5,000; LOD2 about 1,900-2,200; LOD3 about 1,000-1,300. Shadow meshes are light outlines of their own, about 1,600 / 1,250 / 850 / 500 or lower, not copies of the
  body. Methods and lessons: `REDUCTION_BATCH2.md`, `lead_messages/reduction_leadB.md`. Look at LOD2 from behind, at both sides of the head and at the face at two times size (a mouth can turn into a dark blot like a beard).
- **Hanging cloth, hair and tassets:** body through cloth from all sides and from above on every frame; in the late frames of the attack look for corners that stand up like spikes.
- **Disk is 96 % full.** One reused folder for films, delete your own numbered frames by literal path once a sheet is made, no copies of GLB or npz you can rebuild. Keep `work/before_install/`.
- **Regression cases:** never edit `HeadlessOutdoorDiagnostics.cpp`. Write node names, clip lengths, strides and blow times into the README under "For the lead: regression case".
- **Session limits:** keep `README.md` and `HANDOFF.md` of the project current after each step, so that a new agent can go on.
- **Knees over planted feet (lead A, 24 December; the user saw it):** with own keys on hips or trunk the knees keep the donor's direction and swing sideways while the feet stand. In attack, hit, cast and fidget measure per frame the knee's direction against the foot's (seen from above) and keep the
  difference small and steady. `mm8_m656_opus/scripts/plant.py` has an optional `knee=` for it; copy it.
- **Sprite and model at equal height, side by side, at STOP A (lead C, 24 December).** Two of five characters reached the painted stop with a head 10 to 12 % too small, shoulders 8 to 15 % too wide and (dragon hunter) a crouch deeper than the sprite's; every single picture looked fine on its own. Scale both figures to the same height, put
  them next to each other (front and side) and measure head height, shoulder width, belt and knee height as parts of the total before the shape is accepted.
- **Energy of a blow (lead C, 25 December; the user rejected three attacks that every gate had passed):** run `attack_review/energy.py` on every attack and read the columns: hips, chest, upper arm, blade peak one after the other, the tip peaks on the hit frame or one before, no stop between wind-up and cut, the blade runs on after the hit
  and never rests pointing at the camera in front of the groin. Hand and forearm at least 8 cm from the head. Free elbow below its shoulder. Elbow never further in than its shoulder joint (`attack_review/arm_in_body.py`). A good example: `mm8_m432_opus`.- **An approved example of an attack:** `mm8_m456_opus/review/attack2/attack_old_new.mp4` (the user, 25 December: "very good"). Made by changing the donor (one library cut up to the hit, a second one for the follow-through, own keys for step, hips, chest and free arm), not by correcting the old one; `mm8_m456_opus/scripts/blow.py` checks the points.

- **Arm out of its armhole (lead C, 25 December):** armour with round armholes shows its hollow inside as soon as an arm crosses the chest; no number of ours notices it. Film every attack and cast in the viewer from front, both three-quarters (`quarter`, `quarter2`) and both sides (`side`, `side2`) and look at the shoulders close up. Cure: less crossing in the clip, and a closed dark shoulder ball under the armour.
