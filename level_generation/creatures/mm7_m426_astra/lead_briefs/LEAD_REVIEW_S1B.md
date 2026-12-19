# Lead review of stage 1b (Claude, 2026-12-19) — fix part A, then do stage 2 (rig and clips), then stop

A great step: one full head of hair, real folds and flutes, chest form, the tear-shaped opening, feet with heels, the soft armpits. Keep all of that, and the proportions, the layers and the calm mouth.
Part A is short and comes **before** the weights, because it changes the surface. Keep today's pictures in `review/before_2/`.

## A. Shape fixes (measured by the lead in `review/inputs/s1b_slices.txt`)

1. **Collar: two humps.** Its top **rises outwards**, from z 1441 at |x| 50 to 1480 at |x| 140, and stands on the shoulders like two faceted pads (`s1b/front`, `s1b/back`, `s1b/costume` "Collar", "Roll under hair"). In 01, 02 and the sprite it is highest **beside the neck** and slopes down with the trapezius to the shoulder.
   Gate: top height falls steadily from |x| 65 to |x| 170, by at least 30 mm; nowhere more than 30 mm above the skin below it; no corner over 20° in its outline from front and back; no dark gap between roll and skin at −45°, 0° and +45°. From behind it is one soft rope that passes under the hair.
2. **Hair over the roll.** The back line stands still (+8, +5 mm per 40 mm from 1480 to 1440), then jumps +35 and +25 mm: an S-kink and a hanging sack (`s1b/side`, `hair` 03 and 04). Lowering the collar gives the room. Gate: from 1560 to 1320 no step over 20 mm per 40 mm and no change from one step to the next over 10 mm.
   The tip ends round and lies against the cloak, not cut off flat like a spoon (`s1b/side`). The sides at |x| 50–75 stay within 10 mm of the cloak (now up to 16).
3. **Hairline** (06): two lobes with a notch, like a heart. One soft arch with a small peak pointing **down**, temples running back. The front edge is slightly ragged by 3–5 mm with the locks, not a cut line.
4. **Chin and nose**: the chin shows a hard-edged polygon with a notch (`s1b/front`, `close` 0°): round it. The nose tip still has a flat facet below and in front: round tip, wings.
5. **Bodice under the arm**: the edge runs into a horizontal step with a flat white flap (`s1b/costume` "Bodice", "Shoulder / overhead", "wide"). One descending curve, piping of constant width (9–11 mm) round to the back.
6. **Hands.** The palm is still a flat board with a corner at the base, and the fingers look short beside 01. Palm 6–8 mm shorter and 4–5 mm narrower, fingers 6–8 % longer, round tips (thumb and little finger now end in claws), the corner below the little finger gone. In the fist the fingers touch each other and their tips reach the palm.
7. **Wand head.** The wings look like two cut tubes with crown spikes. Each tapers to **one** outward-curving tip; the scallops (2–3) lie along the **outer edge**, the ribs run from the root to the scallop points. The crystal is taller than wide with a pointed top and flat facets, not a ball.

Re-run the stage 1 gates and trials. Ceiling 12,000. Deliver `review/s2/shape.png`: before / after / master for each of the seven points, at least 500 px per cell. **Look at it. If collar or hair still differ plainly, correct them before you bind.**

## B. Stage 2: rig and clips — `BRIEF.md`, complete. Besides the brief

**The Lich King is the user's choice for attack, cast and rig; Ebora is their idea for the walk.** Work from the GLBs' clips, not from pictures. Render `review/s2/donors.png` first: donor (mirrored where the table says so) and Warlock side by side, at least eight frames, for every clip. If the donor is recognisable in hers at 4–6 m, it is right.

- **Posture.** The Lich King stoops with bent knees and a hanging head. Transfer his movement, not his base pose: she is upright and proud, chest open, chin level, knees ≤ 8° in Standing. No man's wide-legged stance.
- **Standing** must match `m426sa0`–`4`: wand in front of the left hip, crystal up and inward to chest height, right arm relaxed beside the gown, weight on one leg. Visible breath, a slow weight shift; never frozen, never swaying like a ship.
- **Attack** is what the player sees most, always from the front. Read as three beats: coil (wand behind and low, right arm out at the target), whip overhead, strike level at the target with a rise on the toes. Shoulder twist ≥ 65° and chest travel above the old model's 11/20/51 cm. The crystal is the fastest point and passes the release level with her chest, pointing at the target within 10°.
- **Cast**: she gathers (wand drawn in, trunk turned, knees giving), then lunges and thrusts the wand up and out; right hand open beside her, not limp. It must look different from Attack at the first glance. Shoulder twist ≥ 35°, chest travel ≥ 20 cm forward; release 0.8 s ± 0.05.
- **Head**: in both, the face stays on the target from the start to the release (turn ≤ 15°, tilt ≤ 10° off it), as the user asked. Neither the arm nor the wand covers the face for more than 20 % of the frames from the front.
- **Walking**: audition Ebora, Evil Sorcerer and the mirrored Lich King on her body at 1.90 m/s and show all three (`review/s2/walk_audition.png` and one strip each). I expect Ebora's hips and foot line with a longer step and 30–40° of shoulder twist. If you blend, blend whole-body phase-aligned clips, never single limbs. The wand hand swings less, it does not stand still.
- **Jog**: 3.8 m/s, trunk 8–12° forward, both feet off the floor once per step, cloak and hair streaming behind, gown pushed by the knees and never a board.
- **Hit**: readable in the first 0.15 s. **Death**: thrown back as in `m426d*`; hips, then shoulders, then head reach the floor one after the other, a small bounce of the arms, no plank and no floating. The wand leaves the hand or lies flat beside it, never through the floor or her leg. The gown covers her legs decently in every frame of Death and Dead.
- **Fidget**: fingers pass **along** the hair behind the right ear and do not enter head or hair; elbow bent, wrist within its range.
- **Feet** are bare and always seen: no sliding in Standing, Attack, Cast (≤ 1 cm while planted), soles flat when they carry weight, toes bend at push-off. One toe joint per foot.
- **Hair chain**: 4–5 joints; the fall slides on the cloak in every clip, in Jog and Death it may lift, then settles. Head cap, ears, earrings 100 % head.
- **Cloth**: the gown's hem lags 2–4 frames behind the legs; the cloak's front borders keep their width (±15 %). In Attack the cloak opens behind the coil and never wraps the wand arm. No stretch over 1.15 in the cloth over the knees, no pleat turned inside out.
- **Collar, chain, bow and armband** move with the skin beneath; the bow never sinks in or hovers over 6 mm.

**Joints** ≤ 116, better ≤ 105. Report the split.

**Report for each clip**: length, release time, root speed and stride, the line of `motion_strength.py` for her, the old model and the donor, the surviving share of the donor's trunk travel and twist, contacts, floor, look. Name every clip that falls short, also if a gate passes.

**Deliver**: `review/STAGE2_REPORT.md`; `review/s2/` with the pictures above; per clip a strip from front, side and back with at least 10 frames and cells of at least 300 px; `review/s2/sprite_rows.png` (her frames beside the sprite's rows); Standing turntable; hands and feet close up in Standing, Attack at release, Walking; a preview GLB without textures in `work/` that the lead can sample (30 fps, clips named as in the table).
Look at every strip at full size yourself before you report. No UVs, no Meshy, no writes to `assets_*`, no install. Then stop.
