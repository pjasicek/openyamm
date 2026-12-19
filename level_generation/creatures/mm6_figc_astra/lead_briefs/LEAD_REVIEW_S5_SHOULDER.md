# Stage 5: both arms are not attached to the body (found by the user in the game)

Open `review/shoulder_fault/user_attack.png` first. With the axe raised the sleeve ends as a closed tube in the air beside the chest, the landscape shows between
arm and body, and the shoulder plate floats beside the neck with its dark inside open to the viewer. The user rejects this, rightly.

**Cause, measured on the export** (`python3 review/shoulder_fault/gap.py`, run in this folder). Each arm is its own closed shell (1,166 and 1,170 vertices). It never touches the
torso in any pose of any clip: smallest distance 7.6 mm (right) and 8.3 mm (left) in bind, up to 15.1 and 17.1 mm in Attack. Plate to arm: up to 52 mm right, 35 mm left in
Attack, 45 mm left in Hit. The zero-penetration gate pushed the sleeve out of the shoulder. **That gate was my mistake at a joint.** It is withdrawn between arm, torso, armhole
and shoulder plate; it stays for weapon, shield, sword, hands, head and legs.

## What to build

1. **One mail shirt.** Collar, shoulder, armpit and sleeve become one welded surface on both sides: a real shoulder (deltoid form) that runs into the chest and the back under the tabard,
   with edge loops round the joint and a fold of spare mail in the armpit. No end cap, no hidden second tube. The tabard's armhole lies over it as cloth.
2. **Weights** blend clavicle, spine and upper arm over the shoulder, so the raised arm lifts the shoulder and draws the side of the chest with it. Remove the helper that slides the
   sleeve root if it is no longer needed, but keep every one of the 58 installed joint names.
3. **Shoulder plate** rests on the shoulder: it follows clavicle and part of the upper arm, its neck edge stays on the collar, its outer part tips up with the arm. From the front, three-quarter
   and side at party eye height its dark inside must not open like a hole; give the inside dark mail or lining where it can be seen at all.
4. **Attack:** if the arm needs it, raise the clavicle and turn the trunk more and lift the upper arm a little less. Impact 0.85 s, the edge results and the shield clearance stay.
5. LOD0 stays ≤ 12,000 triangles: take what you need from faces nobody sees (the old caps, under the plates). All LODs and shadow LODs get the joined shoulder.
6. **UVs and paint:** keep every existing chart and its paint. New faces use the freed area of the old caps or free atlas space, painted with your own mail (`mail.py`), same ring size, no seam
   of tone at the old border. **No Meshy.** Keep the 4c shoulder steel.

## Gates (both sides, every clip, half frames)

- Topology: no shell made only of arm; a walk over the mesh from sleeve to chest exists at each LOD. Print it.
- `gap.py`, adapted to the new mesh: sleeve and torso joined, no open border in the shoulder; edge stretch p99 ≤ 1.7 in the shoulder zone, no flipped or collapsed faces.
- Plate: neck edge ≤ 15 mm from the collar, underside ≤ 25 mm above the mail over the top of the shoulder, at every half frame. It may sink under the surface by up to 5 mm where it is not seen.
- **See-through test:** render silhouettes of the body with everything else hidden, from 16 directions at eye height and 4 from above, for Attack every 0.05 s and the other clips every 0.1 s. No
  background may show between sleeve, chest, collar and plate except the open armpit below the arm.
- Look: big crops (≥ 700 px for the shoulder) of both shoulders, front, three-quarter, side, back and above, for Attack 0.30, 0.45, 0.60, 0.75, 0.85, 1.0 s, Hit 0.17 s, Death 0.6, 1.0, 1.4 s,
  Dead, Sprint and Standing, **textured and with gear**. Judge them by one question: is this an arm that grows out of a body? Open each yourself.
- Everything from stage 4 again: gait gate, floor, winding, variants, contacts (with the exception above), reimport, LOD means, viewer. The rest of the body unchanged: say which vertices moved.

Export to `export/mm6_figc_astra.glb`. **No install, nothing written outside this folder.** Report: `review/STAGE5_REPORT.md`, with the user's camera first (Attack from the front, C tier,
arm raised), old beside new. Then stop.
