# brute_goblin close-up review

Tiers `rob_brute_goblin_a_installed` and `_b_installed`. Every panel of all 14 sheets was read; raw panels opened for
the grip at Attack contact (sideA, axial), Walking sideB, head back (A), head front (B), L hand outer (A) and Dead
right. Numbers come from read-only scripts in `review_work/` run on the viewer GLB (same body as the engine copy,
sha256 deea339f…): `finger_keys.py` (finger keys per clip), `node_keys.py` (Sword and hand keys, finger skin weights)
and `pose_heights.py` (the mesh skinned at a clip time, heights above the floor).

**The capture lane's note, corrected.** "At Attack contact the mace lies across open fingers": the fingers are not
opened by the Attack clip. All 15 right-finger joints carry the same constant key in every clip (Attack included),
Sword is rigid on B_R_Hand in every clip, and the finger vertices are weighted only to the finger joints and
B_R_Hand. The hand is the same fist at every time. That fist is loose: a hook grip whose fingers wrap only 116-159°
of the haft (grip audit `goblin_flail.txt`), with the haft sitting in the finger curl about 3.6 cm off the palm and
the fingertips never closing over its front. From the back of the hand (Standing, Walking, Hit) it reads as a closed
fist. Seen from the palm side, as the sideA and axial cameras see it at the Attack contact, the haft looks as if it
lies across open fingers. The grip audit passes because its limits allow this wrap. The fault is real (row 1), but
it is the fist shape, not the Attack clip.

Not reported (accepted in the README): mesh, skin, clips and LODs kept from `mm7_m246` (the topknot, the single
spiked pauldron, the boots, and B's spiked band in place of Maestro's gold helmet and pauldrons); the ball resting in
Dead (it rests on its own handle, gap 1 mm, not floating); the 7 Hit-L sampling rows.

| # | Severity | Tier(s) | Sheet, panel | What | Likely cause | Fix |
|---|---|---|---|---|---|---|
| 1 | visible, **fixed (F1, export c7f30976bc92: fist re-solved with the haft placed in the palm channel; grip gate front cover 32.6 -> 38.4 %, fails the new limit 35 before, passes after on 706/706 held frames; wraps 157/131/140 (the asked 200 deg is not reachable without the fingers entering the haft); proof fix_F1/)** | A, B | grip, Attack contact sideA and axial (raw); hands, R hand front and top | Loose hook grip: the flail's haft sits in the bent fingers 3-4 cm off the palm, and the fingertips do not close over it. Seen from the palm side (the Attack contact), the haft seems to lie across open, straight fingers; from the back it passes for a fist | prop binding (fist solve g3a) | Re-solve the right fist tighter with `rise_of_baa/scripts/fist_solve_rob.py --keep-motion` (haft pressed into the palm, index-ring wrap at least 200°, thumb over the index, as done for the crusader). The fingers are one constant pose in all clips, so one solve fixes all ten clips; then rerun `restore_rest.py` and the grip audit with a wrap limit that would have failed this one |
| 2 | visible | A, B | motion_misc, Death end (2.2 s) and Dead (quarter, right; raw `dead_right`) | The corpse is propped on its topknot: only the hair and head touch the floor (y 0), the left arm is 7 cm up, the torso 11 cm, the pelvis 21 cm and the feet 13-16 cm. The topknot bends under the head like a stand, so the body hovers | clip (the same numbers in the base `mm7_m246` Dead, so the installed MM7 Goblin has it too) | Re-key Dead and the last Death frames so the back, pelvis and heels lie on the floor and the head turns to the side, letting the topknot lie flat beside it (or swing it back on a hair joint, if one is added); rerun the floor gate on both clips **fixed (F1, F2 and F5, 0470fb64). Torso 0.31 cm, pelvis 1.87 cm and heels on the floor. The final poses match. See fix_F2_grounded.** |
| 3 | visible | A | hands, L hand outer/front and R hand front (raw `handL_outer`); grip, Standing sideB | The leather of the bracer is painted onto the bare hands: a stitched leather panel runs from the wrist over the back of the left hand, and brown leather blotches cover the fingers of both hands. Maestro's xm1073 has bare grey-green hands | paint | Mask the hand charts below the bracer's cuff as skin in `tier_regions.py`, re-fill them from the forearm's skin (nearest-texel) and rerun `finalize_maps.py` for tier A **fixed (F1, F2 and F5, 0470fb64). Both hand islands take B's bare skin, matched to A's palm and mapped to the skin ramp. See fix_F5near.** |
| 4 | visible | B | head, front and quarter (raw `head_front`) | The tusks are painted skin colour: two flesh bumps at the mouth corners, where tier A has white tusks | paint | Paint the tusk texels ivory (copy tier A's tusk texels into tier B's base colour at the same UVs) **fixed (F1, F2 and F5, 0470fb64). Transferred 1,211 ivory texels from A using the shared layout.** |
| 5 | minor | A, B | head, back (raw `head_back`) | The hair mass behind the head, between the topknot and the side hair, is a glossy, smeared dark sheet with stretched streaks, unlike the hair strands around it | paint / UV | Re-fill that chart from the side hair's strand texture, or rotate its UVs to follow the strands |

Clean otherwise: no tears or grafts at the neck, wrists or boots; the chain and ball follow the swing with no
link through the body; the Attack arc carries the haft from the wrist without bending; the feet stay on the floor
at Standing and Walking.
