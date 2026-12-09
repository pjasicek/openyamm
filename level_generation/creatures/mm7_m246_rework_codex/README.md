# MM7 Goblin Fighter · A12

**Closed December 3, 2026.** The user selected the original Goblin, Hobgoblin and Goblin Lord. The installed body, original broadsword, all three full binding rows and 15 linked texture sidecars match the pre-pilot snapshot. Both review candidates are archived privately. [Production verification](review/original-preserved.json).

**Private candidate. Hold installation.** This is one LoMM-based fit for global IDs 271 Goblin, 272 Hobgoblin and 273 Goblin Lord. The production body and broadsword remain the rollback controls. [Decision](REPORT.md) · [Reviewer’s evidence](http://127.0.0.1:8912/level_generation/creatures/mm7_m246_rework_codex/review/evidence.html) · [Interactive comparison](http://127.0.0.1:8912/level_generation/creatures/mm7_m246_rework_codex/review/viewer/?t=.15&role=standing#mm7_m246)

## Review

Select a tier and clip in the viewer. Scrubbing aligns both GLBs with the descriptor-timed native sprite. “Mesh” selects the actual colour or shadow chain, including the matching sword LOD. “Grip,” “crest” and “head close-up” use common cameras. Native sprites have their original baked light and discrete angles. The two 3D views share illumination and camera. The evidence page includes stills and MP4s for review without WebGL.

| Evidence | Contents |
|---|---|
| [Visual review](review/INSPECTION.md) | Three-tier close-ups, ground contact, engine attack and fall, body and sword at distance |
| [Handoff verification](review/handoff.json) | Served GLB hashes, mounted manifests, media hashes, recorded frame counts and link status |
| [Measurements](review/MEASUREMENTS.md) | Source and fitted motion, phase, contact duration, actual vertex ID, stride, floor, crown/plume, pelvis/chest/wrist, speed and jerk |
| [Overhead chop tracks](review/chop.json) | Loaded boot patches, left step, right heel, knee, pelvis, chest, head, shoulder-to-hip span and real blade coordinates |
| [Blade and guard](review/after/detail-contacts.json) | Closed-blade parity, exact triangle separation over the historical fall window, finger/guard, boot/opposite thigh, panel/thigh and stud tracking |
| [Body, sword and all-clip gates](review/after/shared/gates.md) | Calibrated elbow axes, finger curls, individual digit gap, weighted palm, arm and wrist pose, foot, winding-related topology and posed LOD checks |
| [Installed comparison gates](review/before/shared/gates.md) | The same tests and thresholds on the immutable original. Fail counts include repeated checks on colour and shadow levels |
| [Range sheets and footage](review/evidence.html) | Three-tier native/old/new sheets, indoor/outdoor game frames, 30 fps gameplay, actual colour and shadow levels at 450/180/72 px |
| [Archive comparison](review/donor-actions.jpg) | MM7 attack frames and original LoMM skeleton poses with RHand1, LHand1 and right foot |
| [Source and cook receipts](review/checksums.json) | Hashes for both private mounts, body/weapon, 15 desktop texture sidecars, production, backed-up rows and stock REZ entry |

## Fit and scope

The fit starts at the installed source body `1b905907…` and the stock reader’s non-SAVE `MODELS/GOBLIN` payload in `reference/legends_of_mm/Data/MODELS.REZ` (985,190 bytes, 68 nodes, 17 clips). Conversion mirrors the archive to MM7 handedness. The build asserts the archive’s RHand1 and MM7’s right fist are on the same anatomical side and that the Sword socket is parented to that hand. [Archive metadata](work/donor.json) · [Preflight bodies](work/preflight-bodies.jpg) · [Fit receipt](review/fit.json)

LoMM provides core parentage, fitted axes, the gait knee planes and contributions from Stand, Wince2 and Fidget2. Its WAttack1 at 433 ms, HAttack1 at 533 ms and HAttack2 at 327 ms respectively cue a right-hand strike, another hand strike and a right kick. The candidate uses the approved MM7 overhead performance and its original duration. The converted Rattack1 hides and then shows a thrown weapon. Both MM7 attack roles instead retain one sword throughout, including the fall and held corpse. There is no release in the installed Death. The weapon origin stays 0.13108 m from the right wrist. The original broadsword measures 1.09 m and uses prop +X for the cutting edge with a 15° roll against the knuckles. Signed +X lead at the event measures 0.43811 installed and 0.43781 fitted. [Original grip specification](../mm7_m246_claude/README.md) · [Measured weapon path](review/after/weapon.json)

The flexible crest retains its original head, spine and clavicle weights. The dense plume-tip/back triangle test reports no crossings at any tested phase or colour LOD. The palette order is 247 olive, 248 blue/teal and 249 red/brown. Both native cloth ramps, protected green hands/skin, helmet, plume, eyes, tusks, beard, mail, belt, bracers, armour and all mesh attributes compare exactly to the installed source at each LOD. The accepted paid UV and paint remain byte-identical. The stance integrates LoMM knees with foot IK over the bound stride. The fall reroutes the held blade around the folding legs. The grip preserves all 30 weighted digit joints. Geometry has 98 near components, including all ten hip panels and 56 identifiable body-mounted spikes/studs below the helmet. The far levels retain the installed simplification. [Protected asset streams](review/protection.json) · [Source and destination roles](integration/)

Only the private candidate changes `upper_body_root` from `B_Spine` to `B_Spine1`. The fitted LoMM lowest spine parents both thighs. The private root selects every original upper-body descendant except the shared waist pivot and excludes the eight leg joints that the old name would also select on this topology. The three changes are verified against the staged input manifest. Scale 110, yaw −π/2, scale references, case-sensitive skins, look angles and nodes, strides, Sword attachment, Attack roles and 1.1 s impact are retained. The merged Attack2 chances are 10/15/25 percent for physical Arrow. The subsequent Use% fields belong to spells. [Original rows](integration/mm7-actors.yml) · [Private rows](integration/mm7-fit-actors.yml)

## Audit result

At 1.1 s the candidate tip is less than 0.001 mm from the original point. It is already rising in both performances. Its +Y velocity is 1.343 m/s, versus 1.341 installed. The cutting-edge velocity and lead through the surrounding five samples are recorded in the measurements. The major downward slice occurs before the gameplay marker. At 0.75 s the pelvis is back at Z 0.024 m. The left heel advances from Z 0.028 to 0.319 m before impact, the pelvis drives forward to 0.193 m, the right heel rises to 45 mm and the left toe patch is within 1 mm of the floor at 1.1 s. The shoulder-to-hip spans are preserved to within 0.003 mm in Attack.

The old open-shell reading reaches 59.754 mm at 0.95333 s, 0.38364 m along the weapon. Actual old blade triangles cross the legs. Through Death frames 27–31, the candidate blade has at least 394 mm clearance from leg triangles over all four colour levels. Wrist/forearm clearance is at least 38.78 mm and head clearance at least 394 mm. Blade parity tests confirm zero sampled interior depth there. The crescent guard is separate geometry. It still intersects the hand, and the Death right wrist reaches 159.9° flexion. Jog, Sprint and raw Running retain genuine blade/limb intersections. Walking and raw Running improve under the loaded-sole test. Jog and Sprint trade smaller airborne gaps for increased slide. The shared per-descriptor floor/stride checks pass despite those absolute sole errors.

The shared audit reports 1,300 failed rows installed and 1,255 fitted, with every applicable check resolved to a result. The generic LOD3 ratio gate flags the existing 1,068/8,603 ratio on both files. The explicit reduction-budget counts pass. The measured near atlas is 57.3% with 1.2% fragments. Existing colour LOD2 and LOD3 atlases measure 36.9% and 27.6%, with 13.8% and 32.8% fragment surface. Source size increases by 27,724 bytes, and desktop body size by 26,696 bytes. Texture sizes and prop cost are unchanged. [All regional measurements](review/MEASUREMENTS.md) · [LOD-image measurements](review/after/lod-images.json)

The independent 513-phase scan reproduced the chase regression on the same loaded toes. Maximum left/right travel within 10 mm of the floor was 115/115 mm Walking, 113/113 mm Jog and 146/143 mm Sprint. On the near mesh the guard newly crosses leg triangles in Walking at 0.915–0.938 s and Jog at 0.279–0.298 s. During Attack the guard crosses hand triangles in 799 of 901 samples, peaking at 39 pairs. On LOD1 the guard crosses the forearm in Death at 0.981 s. The fitted blade tip peaks at 38.21 m/s at 0.997 s, 103 ms before the live impact. [Coordinator’s independent geometry and kinematics](review/COORDINATOR-FIRST-GATE.md)

The three-view culled body switch test passes at 450, 180 and 72 px. Fitted outline errors are 1.3%, 5.0% and 5.6%, against 1.4%, 5.5% and 5.4% installed. The unchanged standalone sword fails at 180 px (6.7% outline, 17.6 colour difference) and at 72 px (31.6%, 25.0). On both models 1.27% of far-shadow samples extend more than one game unit outside the near body. [Installed switch scores](review/before/lod/scores.tsv) · [Fitted switch scores](review/after/lod/scores.tsv) · [Shadow distances](review/after/lod/shadow.json)

## Reproduction

Run from `/home/pjasicek/github/OpenYAMM`. The shared guard acquires one of three heavy slots and then applies the memory cap. The existing project lease supplies the token for headless Blender. All outputs below belong to this project. The default paths use the retained before/candidate workspace. The current review server serves the repository on loopback port 8912.

```bash
p=level_generation/creatures/mm7_m246_rework_codex
guard=output/xeen_model_remake/heavyslot.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export CREATURE_3D_TOKEN="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["token"])' "$p/work/lease.json")"

sha256sum -c "$p/work/before_rework/hashes.txt"
"$guard" 4 bash "$p/scripts/donor.sh"
"$guard" 4 python3 "$p/scripts/donor_review.py"
"$guard" 6 python3 "$p/scripts/stage.py" before
"$guard" 6 bash "$p/scripts/build.sh"
python3 "$p/scripts/configure_gates.py"
bash "$p/scripts/lod_checks.sh"
for side in before after; do
  if [[ $side = before ]]; then
    body=$p/work/before_rework/mm7_m246.glb
    cfg=$p/gates-before.json
  else
    body=$p/export/mm7_m246.glb
    cfg=$p/gates.json
  fi
  "$guard" 4 python3 level_generation/creatures/claude_shared/motion_audit.py "$body" --out "$p/review/$side"
  "$guard" 4 python3 level_generation/creatures/claude_shared/texture_quality.py "$body" --json "$p/review/$side/texture.json"
  "$guard" 4 python3 "$p/scripts/dense.py" "$side"
  "$guard" 4 python3 "$p/scripts/weapon.py" "$side"
  "$guard" 16 tools/run_creature_blender.sh "$p/scripts/contacts.py" "$side"
  "$guard" 16 tools/run_creature_blender.sh "$p/scripts/shared.py" "$body" --config "$cfg" --out "$p/review/$side/shared"
done
"$guard" 16 tools/run_creature_blender.sh "$p/scripts/detail_contacts.py"
"$guard" 3 python3 "$p/scripts/performance.py"
python3 "$p/scripts/verify.py"
python3 "$p/scripts/review_numbers.py"
```

The shared Blender gate exits nonzero on the recorded failures. Both JSON and Markdown reports are complete. The before mount preserves its original full manifest snapshot. Production can change unrelated rows independently. Checks verify all four production asset hashes and the exact three production rows, plus the input manifest checksum for each private overlay.

```bash
"$guard" 6 bash "$p/scripts/regression.sh"
for side in before candidate; do
  "$guard" 6 python3 "$p/scripts/game_lods.py" "$side"
  for place in out in; do
    "$guard" 6 python3 "$p/scripts/game.py" "$side" "$place"
    "$guard" 6 python3 "$p/scripts/phase_game.py" "$side" "$place"
  done
  for action in wander combat maw; do
    "$guard" 6 python3 "$p/scripts/movie.py" "$side" "$action"
  done
done
"$guard" 3 python3 "$p/scripts/game_sheets.py"
url=http://127.0.0.1:8912/level_generation/creatures/mm7_m246_rework_codex/review/viewer/
"$guard" 4 node level_generation/creatures/claude_shared/check_viewer.mjs "${url}?t=.15&role=standing#mm7_m246" 120
"$guard" 5 node "$p/scripts/captures.mjs"
"$guard" 3 python3 "$p/scripts/sheets.py"
python3 "$p/scripts/evidence.py"
"$guard" 3 python3 "$p/scripts/handoff_check.py"
```

The scenario lets 271/272/273 pursue and fight, then holds three fresh spawns at range so their native ability selection can repeatedly choose physical Arrow. It exercises both decisions and impacts. `ActorModel` event time is 1.1 s on the asset timeline. Actual combat traces report 0.617 s in the time-scaled AI action. In-game stills use scripted presentation through the actual bound actors. Wander, pursuit and combat films use the AI. The longer Standard pursuit records physical Attack2 during Jog before closing for Attack1. The MAW trace records Sprint and the moving upper-body Attack overlay. The indoor recordings use a three-quarter facing. Outdoor recordings use the original frontal facing. The forced-LOD arena captures compare all three tiers with shadows on at three camera ranges. [MM7 validator](review/after/mm7-validate.log) · [647-binding regression](review/after/every-binding.log) · [Focused scenario](review/after/summon.log)

## Rollback and ownership

The immutable source and desktop controls are under [work/before_rework](work/before_rework/). [hashes.txt](work/before_rework/hashes.txt) records both installed GLBs in both trees. [actors_entries.yml](work/before_rework/actors_entries.yml) holds the three original rows. Private source, cook, sidecars and mounted rows are inventoried in [the candidate receipt](work/stage/candidate/receipt.json). The earlier interrupted export remains in [the pause checkpoint](work/checkpoint/). No paid job was needed. Production installation, ledger updates and lease release belong to the coordinator.
