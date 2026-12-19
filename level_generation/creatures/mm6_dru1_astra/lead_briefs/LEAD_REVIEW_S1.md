# Lead review of stage 1 (Claude, 2026-12-18), and the order for stage 1b and the donor audition (2a)

**Good, keep:** height and proportions, round irises and lids, nose, brows, lip shape, belt with medallion, welded arm and torso, separate fingers, panel as its own layer, broad cloak folds and closed
hem, boots with cuff point, zero intersections, the review sheets and `gates.py`.

**Not accepted yet.** All gates pass, but in the pictures she has a square jaw on a pipe neck, two ropes for hair and boards on her shoulders. Several of these are the faults the user disliked in the installed model
(`review/ingame/before/`). Fix 1b first, then do 2a in the same run, then stop. UVs are not frozen, no Meshy, no install.

**Triangles:** 11,956 of 12,000 are used. Hair needs about 2,000 (now 1,338). Take it from what nobody sees: torso skin under bodice, belt and hip piece, legs inside the boots, cloak and hood lining high up, the backs of studs and gold rims.
Do not take it from face, hands or shoulder rings.

## Stage 1b: head (`clay_06`, `head_pairs`, `busts`, `close`)

1. **Jaw.** Your own table shows it: 40 mm below the nose 50.7 against 44 mm in 06, at 45 mm 46.6 against 38. In `close.png` at 0° the lower face is a box as wide as the cheeks. Taper from the cheekbone to a firm, narrower chin as in 06. The forward fullness at 40-70 mm
   depth stays. **Gate:** the last two rows within ±3 mm of 06, the other rows within ±3 mm too, and the perspective pictures beside pfem and fmp again.
2. **Mouth.** The corners end in small hooked dents that give her a smirk (`clay_06`, `close` ±25°). Soft corners, level line, full lower lip.
3. **Neck.** A straight pipe, nearly as wide as the jaw. Narrow it under the jaw, let it widen into the trapezius, with a hint of the two neck muscles and the pit between the collarbones. Clear shadow edge between jaw and neck.
4. **Hair.** The worst point. Two smooth ropes hang free in front of the hood: the neck and the hood lining show between face and hair (`clay_06` both sides, `busts` top row), the profile shows bare neck behind a thin strand (`clay_08`, `10`), and the ends are forked like roots.
   - From 06/07/08: the mass starts at the parting, rises a little, sweeps over the temple **touching the face** to about mouth height, then broadens to 1.4-1.6 times its width on the chest. It fills the space from cheek to hood lining. In profile it covers the side of the neck completely from jaw to cloak.
   - Broad S-waves, 5-7 ridges per side that all flow the same way and change width, offset between neighbours; the outer contour waves too. Ends: three or four soft points of different length per side, flat and turned in, never a fork.
   - It lies on collarbone and bodice (gap ≤ 5 mm) instead of standing off.
   - **Gate:** rays from the 06 and 08 cameras: no neck or lining pixel between face edge and hair above the torc in 06, and none between hair and hood in 08/10. Hair area in 06 within 8 % of the master's hair mask.
5. **Hairline.** The small triangular step at the top of the forehead looks like a cap. Widow's peak and two arching wings growing from the skin, as in 06.
6. **Crown.** A black wedge between hair and hood rim at the top (`clay_06`, `close`). The user already complained about a black area there. Raise the hair or lower the lining until it touches: at most 4 mm air at the rim.
7. **Hood.** Corners at the lower front are cut off at right angles; in 06 the edge runs round in a soft bow, goes lower (clay ends about 12 px higher at 627 px) and tucks in behind the hair. The back is an inflated bag with a flat bottom: from 08/10/02 it needs a slightly pointed back, two or three diagonal drape
   folds from the crown to the nape, and cloth that narrows into the gather on the cloak. Rolled edge 8-10 mm, round.

## Stage 1b: body

8. **Cloak on the shoulders** (`clay_00`, `busts`, `cloak`, `neck_*`). Two flat boards with sharp corners stick out behind the shoulders, with a black gap under them; seen from the side the cloak hangs from the board behind her back. In 01/03 the cloth comes out from under the hood, lies **on** the trapezius and the top of the
   deltoid, and its front edge runs from the collarbone over the shoulder and down behind the arm in one soft curve. The upper arm stays visible as in 01. No corner, no ledge. **Gate:** cloth within 4-12 mm of skin or bodice over the whole top of the shoulder, outline of `clay_02` and `clay_03` there within 6 px of the master, no
   dihedral over 35° at the shoulder.
9. **Shoulders** (`shoulders`). Hanging: the top of the arm is a knob above a pinched armpit. Overhead: arms grow out of the ribs, with no deltoid and a dent above. Build concentric deltoid rings over the joint, a proper front and back armpit fold, trapezius slope. In the trials the **clavicle lifts 25-30°** in the overhead pose and 10° at 70°.
   Her hands go up in every spell, so this is the pose the player sees most.
10. **Bodice edges.** The V neckline is a zigzag near the top (`busts` 2, `cloak` top right) and the armhole is cut as a staircase (`shoulders` side view, `under_cloak`). The material border must follow edge loops: one clean V as in 01, one smooth armhole, 3-4 mm raised garment edge.
11. **Hip piece.** It flares out below the belt like stiff shorts with a step at each side, and its back edge is a staircase (`under_cloak`, `hips`). Lay it on the body, 3-5 mm thick, with one smooth curved edge following the cut line of 01/03, closed and modest at the back.
12. **Fingers.** All four fingers are pinched to half their width where they leave the palm (`hands`): they look like beads on sticks. The base of a finger is its **widest** part; webbing sits at about a third of the first phalanx. The ends are pointed: round them. Palm: thumb pad, little-finger pad, hollow.
    The thumb leaves the side of the palm with a hard corner: give it a broad root. **Gate:** width at the base ≥ width at the middle knuckle ≥ width at the last joint, for every finger.
13. **Legs.** The knee is a cone going into the boot (`clay_01`, `hips`). Kneecap, hollow at the back, calf beginning above the cuff as in 01/02. With the knee at 90° the front collapses into a ball: more rings there.
14. **Boots.** The heel is a loose round peg and the sole a bent plank with air under it (`boots`). From 02/03: a low **block heel** as wide as the sole and flush with the back, sole flat from ball to toe, rounded toe, shaped instep. The cuff stands off like a bucket: closer to the leg, 8-10 mm at most. Round studs (domes, ≥ 8 segments).
15. **Rims of belt, armlets and bracers** are polygon outlines at 1 m; smooth them where the silhouette shows. The armlet scroll is a tiny square sign: a wide running scroll round the band as in 01, or leave it to the texture entirely.
16. **Neck trials.** With the head pitched forward the cloak becomes a chimney behind the neck, and hair strands stretch like straps across the chest (`neck_right` rows 3-4, `neck_left` row 2). The hood's nape cloth needs length: let it fall over the gather by 6-8 cm and grade its weights head, neck, upper spine, so it slides over
    the cloak. Hair: rigid to chin height, blend over 10-12 cm, then chest; more rings there. Judge **45° yaw / 20° pitch** as "must look right" and 60° / 35° as "no hole, no tear". The binding may be lowered to 45/20 at the install.

Repeat all gates and add the new ones. Replace the pictures (old ones to `review/before_1b/`). IoU may fall by 0.01 where a point above needs it; the eye wins. Then open `close.png`, `clay_00` and `head_pairs.png` and ask: is this the woman of the masters, and would she hold up beside pfem? If not, go round again before 2a.

## Stage 2a: donor audition (Attack and Cast only)

Her joints are settled by 1b, so start the motion now, with rough automatic weights and the cloak as a simple lagging chain. Final weights and the cloth solve come in stage 2.

1. Build the production skeleton of the brief (names, fingers, twists, sockets).
2. Retarget **Attack**: `evilsorcerer` AttackRanged, `ebora` AttackRanged, `lich` AttackMelee. **Cast**: `evilsorcerer` AttackRanged2, `lich` AttackRanged, `monk` AttackRanged2. Trimmed as the brief's table says. The Evil Sorcerer is the user's wish: the others win only if they are clearly stronger on her body.
3. For each: one strip sheet with donor / hers / installed under each other (12 frames, front and side), an mp4 at game speed from 5 m at the player's eye, and the numbers of `review/inputs/motion_strength.py` beside donor and installed clip.
4. State which you would take and why. Chest travel and twist ≥ 85 % of the donor; feet planted; hands open towards the enemy at the impact.

Deliver `review/STAGE1B_REPORT.md` (short: gates, pictures, audition table, what is still weak). Then stop.
