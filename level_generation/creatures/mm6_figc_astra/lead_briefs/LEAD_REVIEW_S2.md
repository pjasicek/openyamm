# Lead review, stage 2 → small stage 2b, then stage 3

**Stage 2 accepted as a base.** Right: both grips, the shield held in front of his left side, the axe clear of shield, plate and horn, the level
shoulders, the head look, the softened mouth, the knee cop, the clean hems in bind. Head, hands and outline are good enough to freeze.
What is left is body language: the arms act and the trunk and legs stand still. Do part A first, then part B in the same round.

## A. Stage 2b (clips and three mesh details, before any UV)

1. **Attack is stiff** (`s2/Attack.png`). Hips, knees and feet are the same in all six frames and the chest barely turns, so a heavy axe is swung
   by one arm. Wind-up: chest and pelvis turn to his right, weight on the right leg. Blow: they unwind to the left, the trunk leans forward,
   the hips drop, weight goes to the left leg. Then recover. Gate: chest yaw range ≥ 35° over the clip, of which the pelvis gives ≥ 10°; trunk lean at
   0.85–0.95 s 12–20° forward of Standing; hips drop 3–6 cm. Feet stay planted (slide ≤ 1 cm; a heel may lift). Eyes stay on the target within 15°.
   Keep impact at 0.85 s, the edge and direction results, and zero penetrations.
2. **Death falls like a plank** (`s2/Death.png`, 0.98–1.37 s): straight knees, rigid trunk. He should be hit, stagger or sag, knees fold, seat
   reaches the floor first, then back, then head and arms, with a small settle. Gate: both knees ≥ 60° at some moment between 0.8 and 1.5 s; the
   pelvis reaches the floor ≥ 0.15 s before the helmet; no limb moves in lockstep with the trunk. Keep the drops of axe and shield, the
   duration, the last pose equal to `Dead`, and the floor contacts.
3. **Jog and Sprint run bolt upright with frozen arms.** Trunk lean about 5–7° in Jog and 9–13° in Sprint (head level, eyes ahead), chest
   counter-turn to the pelvis of 6–12° peak to peak, and a small pump of the axe arm (10–20° at the shoulder) with a smaller one in the shield.
   Walking and Running: the same at about half. Keep stride, floor and gait gate results.
4. **The tabard stands off the legs like a tent in Standing** (`s2/turn.png`, 90° and 270°). The front panel's hem floats well ahead of the knee
   and the back panel sticks out behind. Cloth hangs: it lies on the thigh and drops from there. Gate in Standing, Fidget, Hit and Attack: front hem ≤ 4 cm
   clear of the thigh, cop or shin below it, back panel within 8° of vertical below the seat. In the runs it may fly, but not as a flat board: a curve
   with its tip lagging.
5. **Torn hem when the knee lifts** (`s2/knees.png`, Sprint 0°): the right front panel ends in a spike and notches although the bind hem is clean.
   The chain shears it. Give the hem rows weights that are smooth across the panel. Gate: adjacent hem height step ≤ 10 mm and no corner
   < 60° in any sampled pose of any clip.
6. **A straight horizontal line across the throat** in the new `compare_06_head_front` and `compare_07` (about 5 cm under the chin), not there in 1b. If it
   is a set or material border, put it where the mail collar really ends or under the jaw. If it is a normal split, remove it.
7. **Dead:** the two shoulder plates stand upright beside the head like wings (`s2/Dead_nine.png`, 0°, 120°). Let them lie back towards the chest and
   upper arm, without cutting the body.

Redo only the strips that change, rerun all gates, and put the results in a section "2b" of `STAGE2_REPORT.md`, with old and new side by side for
Attack, Death, Sprint and the Standing side view. Open them yourself. If one gate fights another, the better-looking result wins: write down which and why.

## B. Stage 3 (UVs, Meshy, textures), as in `BRIEF.md`

Start only when A holds. 60 Meshy credits at most, normally 20. HTTP 402: stop and report. Nothing gets installed.

- **Face.** In clay he reads young. The paint gives him his age, as in masters 06–10: weathered skin, light crow's feet, stubble, a slightly darker eye
  socket. No painted frown, no dirt, no red lips. One skin colour on face and hands.
- **Chest.** Crisp serpent, centred on the slit and upright. Its place in UV space needs enough texels: ≥ 1.3 times the body mean there.
- **Cloth.** Fold shading soft, along the folds in the mesh; the mesh folds are faint on purpose. No painted muscles.
- **Mail.** Same ring size on collar, sleeves and hose; no stretch at the armhole; the armhole inside and the inside of the collar are dark mail, not skin.
- **Steel.** Dull mid-grey and the same on all tiers, matched to the axe and shield he carries. Show him with both in every picture.
- **Trims.** The plate edges you separated in clay are the tier trims (olive-brown, maroon, dull gold). No thin black lines beside them.
- **Sabatons.** The lames must read as steel plates with worn edges, no white trainer sole: the sole edge is dark leather.
- **Leather, sash, scabbard.** Belt brown, sash lilac, scabbard dark, as the sprite.
- Compare with the native sprites of all three tiers in one sheet, left and right colours checked against palette 212, 211 and 210.

Finish with `review/STAGE3_REPORT.md`: credits used, atlas numbers, the pictures of the brief, open problems. Then stop for review.
