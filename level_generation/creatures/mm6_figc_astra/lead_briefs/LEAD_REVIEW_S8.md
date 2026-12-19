# Stage 8: the axe chops down

Stage 7 is accepted and installed (`ed57abde…`), except the Attack. The user's picture: `review/motion_fault/user_axe_sideways.png`. "Its finishing badly angled, not like the downward slash, more to the side, like he's not trying to slice
with the sharp edge." They are right, and my choice of donor was wrong: the clan soldier cuts flat across with a sword. `python3 review/motion_fault/axe_path.py` (run here), installed model:

| | blow 0.850 s | 0.883 s | 0.95–1.2 s |
|---|---|---|---|
| head travels | 66° sideways, only 28° down | | |
| haft points (0 = ahead, − = out to his right) | **−59°** | −37° | **−41° to −53°** |
| blade off its path | 1° | **50°** | flat of the blade shown to the player |

## What it must be

The original (`review/motion_fault/native_attack.png`): axe up beside the right shoulder, chop down, and the axe ends **in front of him**, never out to his right.

**Donor: `mm9_dwarf` `AttackMelee`** (1.5 s, hand peak 24.7 m/s at 0.43 s), `review/motion_fault/chop_donors.png`, last two rows: hammer over the shoulder, the whole body thrown down, weapon straight ahead at the end.
Take trunk, pelvis, knees, neck, clavicle and axe arm from him, by directions, not positions (he is squat). `mm9_skeleton` `AttackMelee` (rows 1–2, 91 % down) shows the straighter arm path; use its arm if the dwarf's drifts too far across.
`review/motion_fault/donor_chop.py` (run from the repository root) has the numbers of all donors. The shield arm stays as it is now, opening enough to let the axe pass; take nothing from the dwarf's empty left hand.

Targets in `axe_path.py`:
1. **Path:** from 0.80 to 0.90 s the head moves mostly down and forward: at 0.850 s at least 45° down, sideways part at most 35 % of the speed. Slightly toward his left is fine, as in the original.
2. **Haft:** yaw within ±20° from 0.80 to 1.10 s and within ±30° until 1.25 s. Pitch near level at the blow, below level by 0.90 s. The head finishes between his right shoulder line and his middle, at thigh to knee height, about an arm and a haft ahead.
3. **Edge:** blade at most 15° off its path at every sample from 0.78 to 0.90 s, and the cutting edge faces down (pitch ≤ −45°) from 0.87 to 1.10 s. From the player's eye the axe is seen on its edge after the blow, not its flat.
4. **Recovery:** he draws the axe back along the plane of the chop, then turns it into Standing after 1.25 s.
5. Energy stays: blow at 0.85 s, no dip before it, hand ≥ 14 m/s, head ≥ 18 m/s, trunk bend ≥ stage 7's, deeper knees than now. Feet do not slide.
6. Wrist: get the line from shoulder, elbow and forearm first. The haft may lie diagonally in the palm (up to 20°, fingers closed on it), and for 0.75–1.10 s the wrist may bend up to 35° toward the little finger: that is how a chop is made. Elsewhere the gate as before.
7. The axe must clear the shield, knee and tabard. Move shield or knee, do not turn the axe aside.

## Proof

- Strip of 12 frames, front and side: dwarf / installed / new, plus the native row. Player's camera (eye height, 1.5 m, straight ahead) at 0.80, 0.85, 0.90, 0.97, 1.05 and 1.20 s, old beside new.
- `axe_path.py`, `axe_edge.py`, `plate_sync.py`, wrist gate, and all stage 7 gates for the Attack. Every other clip, the meshes and maps byte-equal. LOD ladder 0.25/0.20.
- Export to `export/mm6_figc_astra.glb`. **No Meshy, no install, nothing written outside this folder.** Report `review/STAGE8_REPORT.md`, then stop.
