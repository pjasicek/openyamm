# Lead review: the ballooning sword shoulder (2026-12-19)

The user's in-game screenshot of the installed model (stage 5 + 5b, sha256 `9efd41e3…`):
`review/user/shoulder_20261219.png`. Two guards in the Attack follow-through, seen from the front and above: the
sword-arm shoulder and upper arm swell into a huge flat slab, about as wide as a thigh, with a hard crease line across
the top of the arm (the user's arrows). It reads as a deformation fault, not as anatomy.

Do this as **stage 6, skin weights only**, on the installed GLB (`work/s5b` export). No clip, geometry, UV or map
changes, except the one allowed in point 4 below.

## What the lead measured

Tools are in `review/inputs/`:

- `stretch_spots.py <glb> <clip> <time>`: the triangles within 25 cm of the right shoulder, ranked by area growth
  from bind, with their weights;
- `cap_weights_side.py <glb> <clip> <time> <R|L>`: shoulder vertices in bands along the upper arm, with their
  clavicle, arm-chain and spine weights and their lag behind a rigid upper arm;
- `helper_probe.py <glb>`: the helper bones, their weights and which clips key them;
- `shoulder_views.sh`: zoomed frames with bad triangles in red, in `review/shoulder_lead/` (`new_yaw0.6.png`,
  `old_yaw0.6.png` and `new_085_big.png`).

The faults:

1. **Hard weight seams.** 4,941 of the 5,991 LOD0 vertices have a single influence; at the right shoulder 219 of
   327. The shoulder cap and armpit change from R Clavicle 1.0 to R UpperArm_0 1.0 between neighbouring vertices.
   At Attack 0.85 s, 147 triangles within 25 cm of the right shoulder grow more than 2×, 53 more than 4× and 13 more
   than 10×. The worst is ×105, about 10 cm below the joint at the front of the armpit. The crease the user marked is
   this seam. It is the same at stage 4c, so the reduction did not cause it.
2. **Clavicle weight runs too far down the arm.** The R Clavicle weight is still 0.36-0.45 between 0.15 and 0.60 of
   the upper-arm length below the joint, on both sides. The donor dookmilitia blends from about 0.5 at the joint to
   0.25 by 0.3 of the length, and has **0** beyond that. When the arm swings across the chest, those vertices stay
   with the collarbone, so the deltoid flattens into a slab.
3. **The R UpperArm_0..3 helpers turn hard against their parent in Attack:** 116°, 90°, 50° and 17° of local
   rotation. At 0.85 s the vertices weighted to them sit 13-19 cm from where a rigid upper arm would carry them
   (upper arm 20 cm). In your report, say what this chain is for, and whether that motion is meant. If it is a twist
   or deltoid helper, its turn must not throw skin off the arm.

## Targets

1. **Smooth skin weights on the skin and soft parts of both shoulders and armpits:** the deltoid, the armpit, the
   top of the chest and back near the arm, and the mail and leather edge riding on the shoulder.
   - Two to four influences per vertex in the blend zone, from about 0.3 of the arm length above the joint to 0.3
     below it.
   - No step bigger than 0.25 between neighbouring vertices' weights on any one bone.
   - Clavicle weight 0 from 0.35 of the arm length below the joint, as on the donor.
   - Plates and other rigid parts stay single-bone, as the brief asks (vambraces, gauntlets, helmet, knee guards,
     belt plates).
2. **Gates, on both shoulders and in every clip, at 60 fps:**
   - no shoulder triangle (within 25 cm of either joint) grows more than 3× from bind;
   - at most 10 grow more than 2× in any frame;
   - the upper-arm cross-section in three bands keeps 0.8-1.25× of its bind width;
   - the armpit stays closed when the arm is raised in Attack, and the left arm when it is thrown out, with no
     background showing through;
   - no new skin poking through the mail or tabard.

   If a natural armpit stretch with the arm raised overhead cannot meet the 2× count, report the triangles and the
   frame, with a picture. Do not tear the weights apart to pass it.
3. **Weights go to LOD1-3 and all four shadow meshes the same way.** Same triangle counts (10,560, 4,998, 2,020,
   1,202). Same UVs and textures; the UV audit passes.
4. **The clips stay as they are.** The only change allowed: if the follow-through still shows a crease after the
   weights are fixed, the right clavicle in Attack may lift or turn forward by up to 15° from 0.75 to 1.00 s. That
   must stay within the stage 5b strength and arm traces (`arm_trace.py`).
5. **All stage 2 and 5b gates again:** blade contacts, grip, wrists, jumps, floor, plate rigidity and the gait gate.

## Pictures

- Textured, from the user's angle (front-right of the guard, 35-45° above), at Attack 0.75, 0.85, 0.95 and 1.10 s,
  for tiers A and B. Before and after, side by side, at 2× and full size of the shoulder.
- The same view at Attack 0.40 s (arm raised) and the left arm thrown out (0.55 s).
- The `stretch_spots.py` table before and after, at Attack 0.85 s, for both shoulders, and the per-clip maximum.
- One in-game fight candidate run, with 2× crops of the follow-through, close to the user's shot.

Stop with `review/STAGE6_REPORT.md`. Do not install.
