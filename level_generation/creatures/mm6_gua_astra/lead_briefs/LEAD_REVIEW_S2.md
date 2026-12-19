# Lead review of stages 1b and 2 (Claude, 2026-12-18)

Accepted: the coif drape, shoulders, trousers, shoes, the rig, all eleven clips, the grips, the halberd carry, the hem
and the fall. The lead rendered Death, Dead, Walk2, Jog and Attack coloured by part: the mail stays over the trousers
everywhere. Moving the clavicles to Spine2 is right; keep it. The two grip and stride caveats are accepted as reported
(the lead re-measures strides before the install).

## Before the UV freeze (small, no other geometry changes)

1. **Studs** read as small spikes in the outline (`clay_06`, `clay_08`). Make them low round domes again, at the lowest
   cost that does it, and keep LOD0 ≤ 12,000 triangles.
2. **Coif folds** beside the bib zigzag at jaw height (`s2/heads.png`). Smooth them into one soft curve.
3. Re-run the bind checks, the head gate and the contact gate on the changed parts. Then freeze geometry and weights.

## Then stage 3 (UVs and Meshy textures) of `BRIEF.md`, completely

- **The V at the neck is skin.** The faces labelled `Collar` show bare neck in the sprite and in masters 00 and 01.
  Paint them as skin, matching the face and the arms.
- **Sets.** Head set (1K): helmet, coif, face, eyes. Body set (2K): the rest. Coif and hauberk are the same mail:
  same ring size in world units, same colour, value and gloss on both sides of their seam. Check it in a close-up.
- **Mail.** It must read as rings at 3 m and up close, hanging in rows, not smooth leather, noise or scales, and not
  stretched over shoulders and hips. The lining and the hem binding are dark mail or leather, never a bright line.
- **Trousers.** Plain cloth: no painted mail, seam lines or bright chart rims (the installed guard had cyan streaks).
- **Face.** Calm and alert, not frowning: natural brows, brown eyes looking straight ahead, no dark outline round
  the lids.
- **Metal.** Dark worn iron dome, rim and nasal; brass strips and studs as in 06–10.
- **Tiers.** Ramps on sleeves, trousers and mail, starting from the approved `gua_ramps.json` with ranges refitted to
  your paint. The mail ramp must cover the coif in the head set too. Tier A is blue sleeves, teal trousers, bronze
  mail. B is green sleeves, grey-green trousers. C is red sleeves, dark red-brown trousers. Compare each with
  `mm6_gua/native_variants/guasta*_748|749|750.png`.
- **Meshy.** One body and one head draw; one re-draw per set only if a paint is clearly broken, and say why. 60 credits
  in total. On HTTP 402 stop and report. Record task ids and credits; release the claim at the end.
- **Known faults from pfem to check yourself:** a visible seam between the head and body sets, skin tone that differs
  between face, neck and arms, ragged band edges, flat dark shoes.

**Look.** Lit renders in pose, not only the A-pose: Standing with the halberd for all three tiers (front,
three-quarter, back), close-ups of head, neck seam, hands and hem, and one row at 3, 6 and 12 m beside the installed
guard in the same light. Compare with the masters and the native sprites side by side, at full size.

Write `review/STAGE3_REPORT.md` and stop before stage 4.
