# Lead review of stage 1b (m342), 2026-12-19

**Stage 1b accepted** with the two small fixes in part A. Then do **stage 2** of `BRIEF.md` (part B adds to it). Write `review/STAGE2_REPORT.md` and stop. No UVs yet.

The head IoU in 06/07 is waived: the narrower hair is my ruling. Report instead the face-and-neck IoU on 06/07/08/10 (hair masked out of both), target 0.93.

## Good, keep it

Hair width and the seven waves at the back, the level mouth and lip heights, the eyes, the neck, the ring grommets and cord, the curled hands, the ankle shoes, the smooth hem and the
16-24-sided sleeves.

## A. Fixes before the rig

1. **Shoulder caps are still covered** (`s1b/shoulders.png` front and three-quarter, `s1b/details.png` gathered sleeve). The white puff still rises over the top of the shoulder
   outside the strap; in master 01 there is bare skin from the strap to the shoulder point and the chemise begins on the side of the arm. Gate, in the front and three-quarter
   views at eye level: skin visible between the strap and the sleeve at least 25 mm wide; the top of the white cloth on the arm's outer side at least 35 mm below the highest
   skin point of the shoulder. Keep the welded armhole and the raised-arm trials.
2. **Hard hairline** (`s1b/head_compare.png` 06, 07, 35° above): the hair shell meets the forehead and temples with a visible step, like a wig rim, and the crown has small lumps
   (`details.png` back waves, top). Let the shell thin down into the skin over the last 10-15 mm of the hairline (step at most 1.5 mm at the skin), and smooth the crown into the
   centre parting with broad strands flowing back from it. Dihedral gates as before.

## B. Stage 2 notes (in addition to the brief)

- **Hair weights:** only the crown, the temples and the hair over the ears are 100 % `FHP Head`. Below the nape the hair hangs on its own chains, which follow the upper spine
  (`FHP Spine2`/clavicles) more than the head, as the MM7 man's supports under the spine. Then `turns.png` must show the long back hair staying on the back when she looks 60°
  aside, and `claude_shared/look_check.py` the face, ears and hoops rigid.
- **Skirts:** use `peasantf1`'s skirt chains (`xfr*`, `xrt*`, `xbk*` and their `_a` partners) for the overskirt; the slit's two edges ride on the front chains of their own side,
  so the slit opens with the stride. The petticoat follows the legs more closely than the overskirt. In the Death, the legs come up and the skirt falls over them, then lies on them.
- **Dagger:** its own joint hanging from the belt at her left hip, lagging a little behind the pelvis, never through the overskirt or the left hand.
- **Auditions** at 4-6 m on her own body: `Jog` hof Running against ebora Running; `Hit` hof Hit against pf Wince2; `Death` hof Death against pf Die1; `Fidget` hof Fidget against
  pf Fidget3. One strip sheet per clip with rows sprite / first donor / second donor / installed / yours, and your choice with one reason.
- `Walk2` and `Walking` are the same clip (two names). The hof Hit must be shortened to at most 0.75 s with the arms-out beat inside the first 0.35 s.
- Strength table (donor, installed, yours) per clip, wrist gate, jump probe, feet probe, floor, contacts at half frames, Death and Dead from nine views at 3, 4 and 5 m, gait gate
  with the candidate, and the turntable, mp4s and line-up as in the brief.
