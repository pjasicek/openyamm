# Lead review of stage 1b (Claude, 2026-12-19)

**Accepted, keep:** the level mouth, the jaw and nose bridge (she no longer reads as pfem's sister), the side hair ending at the temple, the necklace on the lowered
scoop with skin above it, the sleeve bells with their folds and drooping point, the cowl's three folds (a big step), the bead size and spacing, the body, hands, shoes,
cord, height, and the clean mesh. The donor sheet is very good work.

Do **part A** (last shape fixes), then **stage 2** (part B) in the same round. Stop at the end of stage 2.

## A. Shape fixes (before the rig; small)

1. **The eyes look half closed.** `face_three.png`, `close.png` at 1.0 m: the upper lid covers the iris to its middle and the eye looks down and sleepy; master 07 looks out
   with the lid covering only the iris top (about a fifth). The brow ridge and the orbital rim are flat, so the eye has no socket. **Fix:** raise the upper lid margin
   1.0-1.5 mm at the iris centre (lid covers 15-25 % of the iris height), keep the crease; give the brow ridge 1.5-2 mm more forward form over the outer two thirds and a
   soft socket shadow between brow and lid. **Gate:** iris-under-lid share in the front view 15-25 %, both eyes; I look at `face_three.png` again.
2. **The lips are thin.** Master 06/07: full lips, the lower one clearly fuller, a defined upper-lip bow. **Fix:** upper lip 1 mm and lower lip 1.5 mm more volume
   forward, the bow and philtrum columns modelled; corners stay level (gate of S1 fault 1 still holds).
3. **The fringe is a visor with stripes.** `head_pairs.png` rows 3 and 5 (profile): the hair stands off the forehead like a cap brim; `face_three.png`: the twelve grooves
   shade as hard radial stripes. Master 08/10: the fringe lies on the forehead and the crown hair hugs the skull under the hood. **Fix:** fringe edge within 3 mm of the
   forehead skin, crown hair 6-10 mm off the skull; grooves rounded and shallow (1.0-1.5 mm, smooth normals across them), so they read as soft locks, not facets.
4. **The beads still read as gems at 1 m.** `face_three.png`: heptagonal outlines. **Fix:** 48 triangles for each of the 26 beads at the face opening (the necklace may stay
   at 32); take the triangles from the legs above the ankle and the cord. LOD0 ≤ 12,000.
5. **The cowl folds are horizontal rolls.** `head_pairs.png` row 1: three parallel bands. Master 06: each fold sags lower in the middle than at the shoulders (a U), and the
   folds cross a little. **Fix:** each fold's centre 25-50 mm lower than its ends, different from fold to fold; the back (row 4) gets two soft vertical folds over the nape
   into the rounded end.
6. **The skirt flutes are too faint.** `hem.png`, `body.png`: narrow faceted ridges that vanish in front light. Master 00-04: round tube folds that make the hem's outline wavy
   from the front and the side. **Fix:** 8-10 rounded flutes, alternating convex tube and soft valley, 40-60 mm deep at the hem, the hem outline visibly wavy at the sides in
   front and side views, smooth normals (no ridge facets). **Gate:** depth table at 0.05, 0.3 and 0.6 m.

## B. Stage 2: rig and clips

Skeleton as the brief (MM9 townswoman, `B_Spine`, `B_Neck`, `B_Head`). Donors, my choice from `s2/donors.png`:

| Clip | Donor | Notes |
|---|---|---|
| `Standing` 2.5 s | `peasantf1` Standing | upright, still; add the breath only from the donor; feet close, arms beside the thighs, sleeves hanging close |
| `Walk2`, `Walking` 1.0 s | `peasantf1` Walking, eased to 1.0 s | the same clip under both names |
| `Jog` 0.70-0.77 s | `ebora` Running | keep the lean, knee drive and arm swing; **flat feet** (no high-heel ankle: sole within 10° of flat at contact), lateral pelvis travel at most 3 cm, the skirt lifted by the knees |
| `Hit` 0.875 s | `nobleman` Hit, shortened | arms thrown wide, chest and head back, forward again; keep its speed (hands 6-7 m/s) |
| `Fidget` about 3.0 s | `peasantf1` Conv1, **mirrored** (left leads) | keep its trunk, head turn and weight; **the hands go onto the hips** (on the cord, fingers forward, thumbs back) on the donor's arm timing: left first, right 0.3-0.5 s later, hold, then down; no hand in the skirt |
| `Death` 1.867 s | `peasantf1` Death | arms rise together, she falls on her back; the gown settles over the legs |
| `Dead` 1.0 s | last pose of Death | held |

Gates as the brief's stage 2 (arm and hand gate, contacts at half frames, wrists, feet in every clip, joins, shoulders level, floor ±2 cm, no sliding foot, look_check,
Death/Dead from nine views), plus:
- **Sleeves under gravity:** in every pose the bell points down from the forearm within 30° of vertical unless the arm moves fast; overhead and in Hit no horn shapes (`arms.png`).
- **Skirt and hands:** no hand, sleeve or cord end pushes the skirt chains outward in Standing, Fidget or Hit (the old robe bulged at the hips: `mm7_m372_texpass_claude/README.md`, round 3).
- **Veil:** the back point and cowl follow the head and chest, no gap between cowl and gown at 60° head turns, no chin through the cowl.
- **Gait gate:** `claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m372.glb --candidate <your export>` passes for Walk2 and Jog.
- **Strength:** yours at least the installed woman's in every clip (`motion_strength.py` on `work/before_install/mm7_m372.glb`).

Deliver `review/STAGE2_REPORT.md`, the part A pictures refreshed (`head_pairs.png`, `face_three.png`, `close.png`, `hem.png`, `body.png`), strips of every clip (rows sprite /
donor / installed / yours, front and side, Standing and the gaits from behind too), an mp4 per clip, `look_check` sheet, the corpse views, the line-up. Then stop.
