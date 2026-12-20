# Lead review of stage 2 (m342), 2026-12-19

**Accepted:** the shoulder caps and the crown, the rig (116 joints), `Standing`, `Walk2`/`Walking`, `Death`, `Dead`, `Fidget`, the donor choices, the dagger, the skirts and the slit in the gaits,
the corpse views. Proposed strides 1.28 / 1.799 noted.

Do **stage 2b** (part A), then the **UV half of stage 3** (part B). Write `review/STAGE2B_REPORT.md` and stop **before any Meshy submit**: I review the head clay and the UVs first.

## A. Fixes

1. **Side hair stretches like a rubber band in head turns** (`look.png`, frames 2-4, 5-6, 7-8, 11-12). A broad band of hair runs from beside the face down onto the shoulder and stretches
   with the turn. Cause: the hair beside the face blends between `FHP Head` and the spine chains at cheek and jaw height, where it is in view.
   Fix: the hair beside and behind the face is 100 % head down to below the jaw and the ear lobes; the blend to the chains happens behind the neck and the shoulders, where the
   camera does not see it from the front; the chains hang from there. Then set the look limits the model can carry: aim for **45° yaw / 20° pitch** (the MM7 man's), more only if it passes.
   Gate: `claude_shared/look_check.py` sheet with no stretched band; no hair triangle in front of the shoulders' front plane stretched more than 1.4x its rest edge lengths or sheared
   more than 25° at any look sample inside the limits, in Standing and in Walk2; list the limits for the binding.
2. **Dark slits in the hairline** (`look.png` top row and bottom row, above the brows): thin cracks where the front rolls meet the forehead skin; they read as cuts in the game.
   Gate: in the twelve look views and the five head views, no back-facing hair or skin triangle visible and no gap where hair meets skin (render the clay with backfaces in red and show it).
3. **Hit needs the lean back** (`Hit.png`, 90° rows): the sprite throws chest and head far back (`m342na-nc`); yours stays upright from the side. Mix in pf Wince2 (the brief's second
   donor) or the hof clip's own back-bend more strongly: at the arms-out beat chest pitched back at least 15° and head back at least 25° against Standing, feet planted, then forward again
   within the 0.733 s. Keep the arms-out timing (full spread by 0.30 s).
4. **Jog elbows flare out** (`Jog.png`, 0° and 180°): the hof run holds the elbows away from the body like wings. Bring them in: elbows within 10 cm of the ribcage side seen from the front,
   forearms swinging fore and aft past the hips, hands loosely closed; keep the lean, drive and stride. Strength must stay at or above the installed Jog.

Re-run the look, contact, wrist, jump, feet, floor and gait gates on the changed clips and weights; new strips for Hit and Jog with stage 2 beside the new one.

## B. Stage 3, UV half (no Meshy yet)

- **Head clay close-up first** (lesson): `review/s2b/head_clay.png`: her head at 1.0 m and 1.5 m at eye height and from 35° above, front and 25° to both sides, beside pfem, with
  the hair, hairline and hoops; `review/s2b/hands_clay.png`.
- `uv_atlas.unwrap` with the house defaults, density boosts for face, hands, lacing and hoops; `texture_quality.py` (atlas 65 % or more, stretch p90 1.5 at most, fragments 3 % at most);
  a separate 1K head set (face, ears, scalp skin, eyes, mouth, hairline region of the hair, hoops) as pfem and the MM7 man.
- Region mask: dress (bodice, upper-arm bands, overskirt incl. hem return, slit edges and inside), hair (all hair), brows (own channel, follows the hair ramp at about 60 % value);
  sample the mask on the mesh in a picture.
- Prepare the two Meshy requests (body: 01, 03, 02, 04; head: 06, 08, 09, 10) and the neutral upload GLBs with `enable_original_uv`, and check them; **do not claim or submit**.
