# Lead review: the Attack sword arm (2026-12-19)

The user asked whether the sword arm moves naturally in Attack. The wind-up is right: the sword goes over the head
with the blade behind it (0.30-0.45 s), as in the sprite. The way down and the end are not. The lead's traces of the
installed clip and of its donor:

- `review/attack_lead/attack_yaw0_grid.png` (front) and `attack_yaw1.571_grid.png` (side), 16 frames each;
- `review/inputs/arm_trace.py <glb> <clip>`: the right wrist relative to the right shoulder (÷ head-joint height), the
  elbow angle, the wrist speed and the trunk yaw;
- `review/inputs/attack_trace.py`: the sword tip and blade direction.

Do this as **stage 5b, Attack only**, after stage 5. No geometry, weights, maps or other clips.

## Faults

1. **The arm straightens forward before the blow, with the blade upright** (0.45-0.65 s). The elbow opens to 168° with
   the wrist at shoulder height in front (f +0.30, u +0.11 H), and the blade points straight up (0.65 s: up 0.95).
   The blade only comes down in the last 0.1 s, by a wrist flick. In the side view it reads as holding a torch forward,
   then a snap.
2. **The elbow folds through and after the blow.** It goes 152° (0.65) → 91° (0.75, impact) → 42° (0.90): the fist is
   pulled into his own chest while the trunk twists +42° → −52° (94°). The cut is yanked back to the body instead of
   driven out and down. The donor clansoldier never goes below 113° (143° at its strike) and turns 64° in all.
3. **The wrist stops dead:** 11 m/s at 0.75 s, then 2 m/s at 0.80 s. Give it a short, soft follow-through.
4. **The left arm is held stiffly straight out to the side** from 0.40 to 0.90 s. Keep the sprite's open left arm out
   for balance, but let it move: about 15-25° of give with the trunk, the elbow slightly bent (150-165°), leading
   a little before the blow and dropping after it.

## Targets

- **Keep:** the wind-up through 0.45 s, the lunge and step, the blow at 0.75 ± 0.05 s, the clip length, the start and
  end poses, the arm-clearance and grip gates of stage 2, and floor contact.
- **0.45 → 0.75 s, one continuous arc over the top:**
  - the hand stays high, at or above the helmet rim, until about 0.60 s;
  - the blade passes vertical no earlier than 0.62 s;
  - shoulder and elbow drive together: the elbow opens from about 105° to **140-160° at impact**;
  - the wrist ends in front at about chest to belly height (u −0.05 to −0.20 H);
  - the blade is about horizontal at impact, then follows through down and to his left.
- **0.75 → 0.95 s:**
  - the elbow stays at or above 110°;
  - the wrist slows over 3-5 frames at 60 fps (no frame-to-frame drop above 50 %), and the hand ends low in front on
    his left at hip height, not at the chest;
  - trunk yaw at most 70° in all.
- **Recovery 0.95 → 1.467 s:** smooth back to the guard, with no second peak in wrist speed above the recovery's
  first one.
- Use the donor's right-arm shape as the reference for the strike and follow-through (`mm9_clansoldier.glb`
  AttackMelee: 0.25-0.45 s of that clip, retimed onto 0.62-0.95 s here). Do not compose it from typed poses.

## Gates and pictures

- `arm_trace.py` and `attack_trace.py` tables before and after.
- The stage 2 contacts: blade against arms, chest, head and legs in every frame.
- Grip, wrists, the jump check (`lead_jumps.py`) and floor.
- Front and side 16-frame grids as above, plus the blade-traced sheet.
- An in-game fight candidate run with 2× crops at the wind-up, impact and follow-through.

Stop with `review/STAGE5B_REPORT.md`. Do not install.
