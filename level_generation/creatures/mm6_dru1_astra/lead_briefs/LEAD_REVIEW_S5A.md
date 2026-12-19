# The user's verdict on v4 (2026-12-19) and the order for round 5a: elbows, chin and mouth, chest

v4 is installed. The user looked at her in the game (`review/lead_s5/user_v4.png`, with arrows) and said:
1. "arms - I dont think they are properly aligned at the elbow joint."
2. "face, chin + mouth - not sure about that, compare with e.g. new sorpigal peasant female one"
3. "she doesnt have visible chest/breasts, its flat-ish."

The user is right on all three. My own comparison: `review/lead_s5/cmp_body.png` and `cmp_head.png` (rows: her textured, peasant woman `mm6_pfem` textured, then both in clay; Standing, front / 40° / side), made by `review/inputs/lead_s5_probe.py`. Open them, the user's picture and masters 01, 03, 04, 06, 07, 08 first.

## 1. Arms and elbows
Measured in Standing, left arm: joints x 0.157 (shoulder), 0.186 (elbow), 0.185 (wrist). From z 1.14 to 1.06 the arm is one even tube, centre x 0.187, 73 mm wide: no elbow, no forearm muscle. The bracer's upper rim (z about 1.05) reaches x 0.149 to 0.235: flush on the inside, 11 mm out on the outside, its centre 5 mm
beside the arm. Below it the outer line runs back in. So the forearm looks like a separate part pushed outwards on the arm.
- Model a real elbow: the arm narrows above it, a hint of the two bone points and the crease, then the forearm swells **above** the bracer rim and tapers to the wrist, as in 01 and 03.
- Bracer and both gold rims concentric with the forearm: the gap to the skin equal all round (4-6 mm), following the forearm's taper, no one-sided flare. Same for the armlet.
- A natural carrying angle: seen from the front, upper arm, elbow and forearm make one soft line, the forearm 5-10° outwards from the elbow, a slight bend (10-18°) seen from the side. Do it in the mesh and weights where you can. If the pose must change, put the same constant offset into every clip that starts or ends in Standing, and
  repeat the contact and motion checks; do not weaken Attack or Cast.
- **Gate**, every clip at half frames: centres of the arm's cross-sections within 4 mm of the shoulder-elbow-wrist line outside the 40 mm round the elbow; rim centre within 2 mm of the forearm's centre there; no step in the outline except the rim's own thickness. Report v4 beside the new one: v4 must fail.

## 2. Chin, mouth, jaw
Ratios from the front pictures, mine by eye, measure them again: mouth width / face width 0.32, against 0.37 in 06 and 0.38 in pfem. Lower lip to chin / eyes to chin 0.23, against 0.27 and 0.28. In profile the chin falls back, and the line under the jaw runs almost straight into the neck, like a double chin; pfem and 08 have a
firm chin, the groove under the lip and a clear corner between jaw and neck. Together it makes a child's pout on a fighter's face.
- Widen the mouth to 0.36-0.38, level corners, fuller calm lips, no pout. Lengthen the lower face to 0.27, chin about 4-8 mm further forward, groove under the lip, a firm jaw line from chin to the corner below the ear, underside of the jaw rising clearly to the throat. Still the woman of 06, stern, not pfem's copy.
- At the jaw, between cheek and hair, a small flap of skin shows (`cmp_head.png` first picture, right of the chin; the user's two upper arrows point at this area). Find what it is and remove it. The hair touches the jaw line cleanly on both sides, no gap and no ragged edge there.
- The neck carries a visible shadow edge under the jaw from the form itself, not from paint.
- The paint moves with the vertices: check lips, nostrils and lids for stretch. Repair small places from the existing maps. No Meshy in this round; if you think that a new head draw is needed, say so and stop.
- **Gate:** the two ratios within 0.015 of 06, profile of nose tip to throat within 3 mm of 08 and 10, LOD1 and LOD2 show the same mouth and chin.

## 3. Chest
From the side the bodice is nearly a straight board. In 03 and 04 the bust line clearly stands in front of the waist, about 20-25 mm before the belt's upper edge by my reading, and 01 shows the form under the scales and in the neckline. She is a grown, athletic woman: give her the natural, modest bust of the masters, carried by the armour.
- Form first in bodice and skin together: fullest point at the masters' height, a soft underside that runs into the ribs, a shallow hollow at the breastbone in the V. No two balls, no exaggeration, nothing more uncovered than in 01: neckline and armhole keep their course.
- The scale rows follow the form. Texel density there within 15 % of now, no stretched studs.
- The front hair lies on the new form (gap ≤ 5 mm, no cut), and the arms keep clear of it in Attack, Cast, Hit and Death.
- It must read in the game from the front, where the user stands: shading on the form at 2-3 m, not only the outline from the side.
- **Gate:** side outline from collarbone to belt within 6 px of 03 and 04, chest depth at the fullest point and at the waist reported for v4, masters and new.

## How
Work as a displacement of v4's vertices, with UVs, textures, triangles and everything I accepted kept where no point above touches it (cloak, hood, hair front, boots, belt, hands, clips). Carry it to LOD1-3 and the shadow meshes. Extra loops at the elbow only if you must; ceiling 12,600 triangles at LOD0.
Judge by eye before numbers, in this order: the user's camera (front, 2 m, eye height 1.7 m, looking slightly down), then 40° and side, always **beside v4, the master and pfem in the same light**. Ask: would this user draw the same arrows again? If yes, go on working.

**Deliver** `work/s5a/candidate.glb` (all LODs and clips, game ready) and `review/s5a/`: `user_view.png` (v4 / new / pfem, textured, at the user's camera), `head.png` (front, 40°, side: 06-08 / v4 / new / pfem, textured and clay), `torso.png` (front, 40°, side: master / v4 / new, textured and clay), `arms.png` (front, side, back in Standing,
plus the extremes of Walking, Attack, Cast, Hit: v4 above new), the measurements, the gait and contact gates. `review/STAGE5_REPORT.md`, short, with what is still weak. Keep v4 as `export/mm6_dru1_astra_v4.glb`; do not write over `export/mm6_dru1_astra.glb`. No install, no Meshy, nothing outside this folder. Then stop for my review.
