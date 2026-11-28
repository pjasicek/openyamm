# hh_harrower_claude: Harrowers A-C and Huntmaster Vreth (lane V-C2, Hesper map 2)

H-4 rework of `../hes_harrower_codex/` (untouched; accepted exports copied to `work/before_texpass/`). Rules:
`level_generation/projects/hesper_hive/lanes/V-C2_brief.md` (+ `K7b_brief.md`), lane record `lanes/V-C2.md`; colours
H-82 (tawny hide, black hunter's stripes, carmine only on cloth). Lease `hesper:hh_harrower`, owner `V-C2-demon`,
Meshy budget 140 (token in `work/LEASE.txt`). Sister project and shared scripts: `../hh_lancer_claude/`.

Meshes, rig, clips (12 bound + 18 compatibility), grips, warglaives and event times are kept. Only UVs (with vertex
splits), images, region masks, ramps and emission change.

## Texture sets

| Set | Config | Source | Route |
| --- | --- | --- | --- |
| body | `texpass_body.json` | hes_harrower prims 0 (skin, all 7,770) + 3 (claws) | carried from `hh_kreegan_claude` (9,262 of 9,262 triangles exact), no paint; mask channel A = hunter stripes (`scripts/stripes.py`, 3D bands, limbs all round, back/flanks on the torso) |
| gear | `texpass_gear.json` (parts `texpass_p_*.json`) | prims 4 plates, 6 cloth, 8 mantle (upright) + cap, crest, trophies, Vreth crest and trophies | one atlas 75.3 %, one 4K paint; cloth/mantle alpha carried from the old torn maps (`carry_alpha.py`) |
| blades | `texpass_blades.json` | harrower and Vreth warglaives (left) | one atlas 64.3 % (long crescents; as K7a's hv_blade 63.2 %), one 4K paint |

Right-side parts (cap_r, blade_r, Vreth blade_r) take their left twin's layout through the mirrored rest pose
(`scripts/mirror_layout.py`, ICP residual: blades 0.0 mm, cap median 9.9 mm). Mask channels: body R flesh, G harness,
B chitin, A stripes; gear R plate, G cloth, B mantle; blades R metal.

## Silhouette line for Vreth (none in MAP2_CREATURES.md "Boss silhouettes")

| Boss | Base, scale | Silhouette |
| --- | --- | --- |
| Huntmaster Vreth | Harrower x1.35 | a long stepped warglaive in each fist, a fanned bone crest, a trophy rack of skulls on his back over an ivory/black banded mantle to the floor (his alone), wingless (the court Nobles are winged); black hide with ivory stripes against Harrower C's pale bone |

## Tier colours (kc_apply.py HARROWER_SKINS, H-82)

hhw_a tawny hide, black stripes, chitin plates, carmine cloth, ember glow; hhw_b dark umber-black hide with ochre
stripes, darker cloth, yellow-hot; hhw_c pale bone hide, faint umber stripes, gilded plates, bright carmine cloth,
white-gold; hhw_boss (Vreth) soot-black hide with ivory stripes, ivory/black mantle, violet glow, blades white-hot.

## Build

`scripts/assemble.py [model]` (tp_apply per set -> far_project -> finish_materials `--stripe 1.0` -> export/), then
`kc_apply.py build|install hh_harrower.glb hh_harrower_cap_l.glb hh_harrower_cap_r.glb hh_harrower_crest.glb
hh_harrower_trophies.glb hh_vreth_crest.glb hh_vreth_trophies.glb hh_harrower_blade_l.glb hh_harrower_blade_r.glb
hh_vreth_blade_l.glb hh_vreth_blade_r.glb`.

## State

2026-11-25: installed through kc_apply into `output/hesper_hive/root` (hh_harrower, caps, crests, trophies, both
warglaive pairs; sources in `assets_source/worlds/hesper/models/`); `binding.yml` merged by build.py. Winding 0 on
all eleven exports. Sheets: `review/harrower_family_v1.png` (tiers, software preview; it ignores the mantle's factor
alpha, so A-C show the boss-only mantle there), `review/silhouette_vreth.png`. In-game captures:
`output/hesper_hive/KC/ingame/{outside,inside}/` (kc_capture.py family `harrowers`). Meshy 20 of 140 credits.

## In-game (Kreegfall, kc_capture.py outside harrowers)

`output/hesper_hive/KC/ingame/outside/02-harrowers.png`: Vreth reads apart (size, dark hide, violet glow, longer
blades). Under Kreegfall's red sky the tawny hide of A-C reads red-brown, and the stripes do not show at that
distance (indoors in D04, `.../inside/02-harrowers.png`, the same): H-82 asks for tawny clearly lighter than the Lancer umber, so TAWNY/stripe keys in kc_apply.py
`HARROWER_SKINS` likely need a lighter, yellower key (gain about 1.8) and a stronger stripe contrast; judge under
Vharakesh's sky (lead). Lease released.

## Next

- (demonfix3, done) Harrower 12/12 and Vreth 12/12 (own `Vreth_*` clips), installed 09:54; see that section.
  Remaining: a three.js viewer pass of both (only numpy 48 fps trace sheets so far) and an in-game recapture (lead).

0. (lead) Retune HARROWER_SKINS (above), kc build/install hh_harrower.glb, recapture.
1. AO bakes -> recompose gear/blades -> assemble -> kc build/install (look only).
2. Shared gates (helper run; see its section below when present); stripe strength judged in-game (H-82).

## Gates (V-C2b demonfix3, 2026-11-26, sub-agent V-C2b-demon)

Brief `level_generation/projects/hesper_hive/lanes/V-C2b_demon_brief.md`; tools and logs in
`output/hesper_hive/V-C2/demonfix3/` (see `../hh_lancer_claude/README.md` same section). Gate runner:
`output/hesper_hive/V-C2/demonfix2/tools/gate_all.sh <run> harrower|vreth`.

State found (demonfix2, not in this README before): export 02:31 used grip polish v1, gate r1 0/12 (L grip gap 24.7 mm
in every clip: v1's little finger never reached, R pen 3.28). Polish v2 (`grip_polish_harrower_v2.json` ->
`work/grip_polish_hh_harrower_v2.json`, 03:21: L pen 18.65 -> 0.29 with a 17 mm push over five attack/run poses, every
digit <= 1.9 mm; R 13.85 -> 1.84) was never applied.

Done (export `export/hh_harrower.glb`, 42 animations: 30 as before + 12 `Vreth_*` copies):
- Harrower: `motion_fix_harrower.json` solved with polish v2 (fist pushed 17 mm out of the handle over five attack/run
  poses, every finger re-curled); spec otherwise unchanged (neck bumps, head_fix, Attack2 L upper-arm bump).
- Vreth: his own clip copies `Vreth_*` (motion_fix `rename`), fists on his own warglaives: `grip_polish_vreth_v3.json`
  (align_from the Harrower v2 fists, same push poses, new `palm_pull_mm` 0.8: v2 left the palms 3.6 / 8.9 mm off) ->
  `work/grip_polish_hh_vreth_v3.json` (L pen 4.9 -> 0.27, palm gap 1.9; R pen 7.7 -> 0.27, palm 0.6);
  `motion_fix_vreth.json` mirrors the Harrower spec plus one more L upper-arm bump in Attack2 (0.40-0.62 s, -8 deg
  about the chest X axis: his longer L warglaive swept 11 mm into the R calf at 0.50 s; candidates probed with
  `output/hesper_hive/V-C2/demonfix3/tools/vbump.sh`: -6 deg already clear). It writes
  `work/motion_fix_hh_harrower_vreth.npz`, applied after the Harrower npz (assemble.py).
- `binding.yml`: Vreth's clips, run and script clips point at `Vreth_*` (switched at install time).

Installed 2026-11-26 09:54 through kc_apply (`hh_harrower.glb`, with the lead's retuned HARROWER_SKINS); winding 0;
make_binding + build.py re-run (no warnings; root actors.yml binds Vreth_*); windowed `hh_vharakesh.odm` load: no
'load failed'. Death clips unchanged in timing: death_rate kept (tiers 1.6 -> ~1.3 s, Vreth 1.3 -> ~1.6 s).
Open questions: Vreth as clip copies in the shared GLB (+12 animations) instead of a body copy; his Attack2 L arm
lowered 8 deg at 0.40-0.62 s (gesture kept; judge in the viewer).

| Model | Clips passing (accepted exceptions applied) round 1 | demonfix2 r1 | demonfix3 |
|---|---|---|---|
| hh_harrower | 0/12 | 0/12 | 12/12 (run r2) |
| Huntmaster Vreth (`Vreth_*`, own blades) | 0/12 (Harrower clips) | not gated | 12/12 (run r3; r2 11/12: Attack2 blade in calf) |

Accepted exceptions still in force (gsum2.py; worst LOD0 values, both models): stance (rest heel 46 mm, sole tilt 8.2,
staggered foot yaw 68-72), gait (walk lift 231 mm, knee 83, run contact 28 %, flight 85 mm, run foot yaw 178 =
in-place inference), library attack motion (angular acceleration up to 170,000 deg/s2 in Attack, rotation step 130 deg
on a finger bone = the hand's own whip in Attack, 60 in Attack2, upper-arm roll 90/96/74 in Attack/Attack2/
ChargeStrike). Outside the four allowed kinds: blow-timing semantics (blow_time_error 0.09/0.29 s, blow speed
fraction 0.69-0.71: the gate takes the first target-pointing speed peak, these combos cut two to three times; event
times kept as authored).
Reports: `output/hesper_hive/V-C2/demonfix2/gates/{harrower_r2,vreth_r3}.sum`, `.../hh_harrower/r2/gates.md`,
`.../hh_vreth/r3/gates.md`. Trace sheets (48 fps, every bound clip, numpy render of the posed LOD0 + blades):
`review/trace_r2/trace_Harrower_*_front.png`.

## Gates (V-C2 demonfix, 2026-11-26)

Fix (animation channels only, no Blender): `../hh_lancer_claude/scripts/motion_fix.py solve motion_fix_harrower.json`
reads `work/pre_motionfix/hh_harrower.glb` and writes `work/motion_fix_hh_harrower.npz`; `scripts/assemble.py`
now ends the body with `motion_fix.py apply`. Blades keep their authored world paths; the hands move:
- L fist: canonical solved fist on the Harrower warglaive handle (knuckle line along the grip axis, wrist turned
  7.8 deg, palm depth where the palm skin clears, every finger curled about the handle axis to contact, thumb
  across); one fist in all 12 clips, arm by two-bone IK with a true elbow hinge.
- R fist: authored placement kept (it already touched), each finger re-solved within +-25 deg of its curl to remove
  the thumb/finger penetration.
- Head into the shoulders: neck pitch bumps (sin^2 eased) Attack 0.08-0.40 s +16 deg, Attack2 0.25-0.62 s +22 deg,
  ChargeStrike 0.0-0.42 s -28 deg (directions from gate-exact candidate probes, `scripts/../../hh_lancer_claude/
  scripts/bl_contacts.py`: Attack 12.7 -> 2.2 mm at +15, Attack2 16.4 -> 10.0 at +15, ChargeStrike 25.4 -> 15.9 at -15).
- Vreth: shares the body, so its blades must fit the Harrower fist. `scripts/align_vreth_blade.py` (rigid fit of
  the Vreth blade into the fist) needed 30 deg (L) and 94 deg (R) turns: REJECTED (`work/vreth_align_*.rejected.json`,
  exports unchanged; assemble.py applies an accepted `work/vreth_align_<l|r>.json` only). Vreth's grip numbers below.

Gate runs: before 0/12 (Harrower) and 0/12 (Vreth blades), `output/hesper_hive/V-C2/demon/gates/`. After (run5,
`output/hesper_hive/V-C2/demonfix/gates/hh_harrower/run5/gates.md`): 0/12 clips, but every digit and the palm now
touch both blades in all clips (grip gaps pass), fist penetration L 18.7 -> 6.85 mm, R 8.9 -> 5.95 mm (still over
3); head into shoulders Attack 12.7 -> pass, Attack2 16.4 -> 12.2, ChargeStrike 25.4 -> 24.8 (the neck bump did not
work there: needs a clavicle/arm fix); Attack2 blade into body 2.05 (unchanged). NEW regressions from the L-hand IK:
Attack L elbow hyperextension 20.9 deg, Attack2 L wrist roll 45.7 (limit 45): fix before calling this done.
Vreth blades with the same fists: L 20-44 mm off (blade handle sits elsewhere), R index 23.7 off, thumb 8.8 mm in:
still open (not re-gated). Accepted exceptions as before the fix: staggered stance and toe stance (foot yaw 58-72,
heel 46 mm), gait limits, library attack accelerations and finger snaps, blow-timing semantics, LOD ratios.

## Shared gates (V-C2 helper, before the demonfix)

2026-11-25, `claude_shared/gates/run_gates.sh` on the 12 bound clips. The input is a copy of `hh_harrower.glb`
(`49e8de8f…`) with the 18 unbound clips removed from the JSON chunk; its binary chunk is byte-identical. Configs:
`gates.json` (`hh_harrower_blade_l/r.glb` on `Blade_L`/`Blade_R`, one per hand) and `gates_vreth.json` (the
`hh_vreth_blade_l/r` pair). Reports: `output/hesper_hive/V-C2/demon/gates/hh_harrower/run2/gates.md|json`,
`.../hh_vreth/run2/gates.md|json`. Floor audit: `.../gates/floor/harrower_floor.json`.

Each grip surface is the part of the blade the fist covers in more than half of all living samples (within 1.5 cm,
bounds plus 5 mm), with the grip point at its centroid. Each blade's own frame differs: the left handle runs along
raw Z and the right along raw X. edge_axis is the glow-strip side, at right angles to the long axis (L
[0.56, −0.82, 0.14], R [−0.13, −0.65, −0.75]); the tip is the default farthest vertex. Impacts are 0.5 (Attack) and
0.4 (Attack2). Both hands hold in every clip, including Death and Dead (checked: under 6 mm throughout). cloth is []
because the skirt and mantle are open single-sheet strips (96 and 80 boundary edges) that the gate cannot treat as a
shell, so they stay with the old cloth gates. A head-obstacle region (spine, clavicles, arms) follows the hh_overseer
pattern. Sole band and thresholds keep their defaults.

| Model | Clip | Verdict | FAIL rows | Arm p99 | Hand stretch max | Wrist flex deg | Arm-body mm | Prop-body mm | Grip gap mm | Grip pen mm | Sole floor mm |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| hh_harrower | Harrower_Attack | FAIL | 219 | 1.849 | 3.44 | 55.3 | 0.0 | 0.0 | 0.2 | 18.7 | 1.2 |
| hh_harrower | Harrower_Attack2 | FAIL | 211 | 1.825 | 3.44 | 55.0 | 0.0 | 2.0 | 0.2 | 18.7 | 0.0 |
| hh_harrower | Harrower_ChargeStrike | FAIL | 98 | 1.559 | 3.44 | 21.8 | 0.0 | 0.0 | 0.2 | 18.7 | 0.0 |
| hh_harrower | Harrower_Dead | FAIL | 8 | 1.566 | 3.44 | 29.9 | 0.0 | 0.0 | 0.2 | 18.7 | 0.0 |
| hh_harrower | Harrower_Death | FAIL | 8 | 1.566 | 3.44 | 31.9 | 0.0 | 0.0 | 0.2 | 18.7 | 0.0 |
| hh_harrower | Harrower_Fidget | FAIL | 31+1U | 1.564 | 3.44 | 30.7 | 0.0 | 0.0 | 0.2 | 18.7 | 0.0 |
| hh_harrower | Harrower_Hit | FAIL | 16 | 1.592 | 3.44 | 32.9 | 0.0 | 0.0 | 0.2 | 18.7 | 0.0 |
| hh_harrower | Harrower_Roar | FAIL | 8 | 1.612 | 3.44 | 30.9 | 0.0 | 0.0 | 0.2 | 18.7 | 0.0 |
| hh_harrower | Harrower_Running | FAIL | 24 | 1.549 | 3.44 | 33.8 | 0.0 | 0.0 | 0.2 | 18.7 | 0.0 |
| hh_harrower | Harrower_Spent | FAIL | 8 | 1.553 | 3.44 | 28.8 | 0.0 | 0.0 | 0.2 | 18.7 | 0.6 |
| hh_harrower | Harrower_Standing | FAIL | 31+1U | 1.537 | 3.44 | 24.3 | 0.0 | 0.0 | 0.2 | 18.7 | 0.0 |
| hh_harrower | Harrower_Walking | FAIL | 32 | 1.564 | 3.44 | 30.2 | 0.0 | 0.0 | 0.2 | 18.7 | 1.3 |
| hh_harrower | static (weights, LODs, ramps) | FAIL | 6 | | | | | | | | |
| hh_harrower + Vreth blades | Harrower_Attack | FAIL | 228 | 1.849 | 3.44 | 55.3 | 0.0 | 0.0 | 10.4 | 14.5 | 1.2 |
| hh_harrower + Vreth blades | Harrower_Attack2 | FAIL | 218 | 1.825 | 3.44 | 55.0 | 0.0 | 0.0 | 10.4 | 14.5 | 0.0 |
| hh_harrower + Vreth blades | Harrower_ChargeStrike | FAIL | 107 | 1.559 | 3.44 | 21.8 | 0.0 | 0.0 | 10.4 | 14.5 | 0.0 |
| hh_harrower + Vreth blades | Harrower_Dead | FAIL | 17 | 1.566 | 3.44 | 29.9 | 0.0 | 0.0 | 10.4 | 14.5 | 0.0 |
| hh_harrower + Vreth blades | Harrower_Death | FAIL | 17 | 1.566 | 3.44 | 31.9 | 0.0 | 0.0 | 10.4 | 14.5 | 0.0 |
| hh_harrower + Vreth blades | Harrower_Fidget | FAIL | 40+1U | 1.564 | 3.44 | 30.7 | 0.0 | 0.0 | 10.4 | 14.5 | 0.0 |
| hh_harrower + Vreth blades | Harrower_Hit | FAIL | 25 | 1.592 | 3.44 | 32.9 | 0.0 | 0.0 | 10.4 | 14.5 | 0.0 |
| hh_harrower + Vreth blades | Harrower_Roar | FAIL | 17 | 1.612 | 3.44 | 30.9 | 0.0 | 0.0 | 10.4 | 14.5 | 0.0 |
| hh_harrower + Vreth blades | Harrower_Running | FAIL | 33 | 1.549 | 3.44 | 33.8 | 0.0 | 0.0 | 10.4 | 14.5 | 0.0 |
| hh_harrower + Vreth blades | Harrower_Spent | FAIL | 17 | 1.553 | 3.44 | 28.8 | 0.0 | 0.0 | 10.4 | 14.5 | 0.6 |
| hh_harrower + Vreth blades | Harrower_Standing | FAIL | 40+1U | 1.537 | 3.44 | 24.3 | 0.0 | 0.0 | 10.4 | 14.5 | 0.0 |
| hh_harrower + Vreth blades | Harrower_Walking | FAIL | 41 | 1.564 | 3.44 | 30.2 | 0.0 | 0.0 | 10.4 | 14.5 | 1.3 |
| hh_harrower + Vreth blades | static (weights, LODs, ramps) | FAIL | 6 | | | | | | | | |

Floor audit (world units, tolerance 2.5): every binding passes. Standing +0.06…+0.14, walking −0.20…+0.50, living
lowest −1.3 to −1.75 (Vreth), corpses 0.0. Attachments are all above the floor: blades at least +1.8 (attack),
crests +1.7 in the corpse, trophies +30, caps +18.

Remaining FAILs (LOD0 unless noted; t in s):

- **Real, grips:** the L fist sits 18.7 mm inside the Harrower blade's handle (and 14.5 mm for Vreth's). This is a
  constant rigid offset in every clip, where the fist rings meet the handle. Vreth's R index finger floats 10.4 mm off
  its blade (whole-blade check 10.3 mm, so it is not the region). The Harrower R digits are within 0.2 mm.
- **Real, head into collar:** the head goes into the clavicle/shoulder skin by 12.7 mm (Attack t=0.229), 16.4 mm
  (Attack2 t=0.437) and 25.4 mm (ChargeStrike t=0.208). The nearest obstacle vertices are on B_L/R_Clavicle.
- **Real, blade contact:** Attack2's left blade enters the body by 2.05 mm at t=0.458 (6.6 mm on LOD1). No Vreth
  blade touches the body.
- **Real, rig motion (library attacks):** angular acceleration is 169,700°/s² in Attack (L hand t=0.375) and
  99,300°/s² in Attack2 (R hand t=0.104); Hit, ChargeStrike and Death reach 30,000–36,000°/s². The rotation step is
  129.5° on B_L_Finger11 (Attack t=0.396, a finger snap) and 59.8° on B_R_Finger0.002 (Attack2 t=0.125). Upper-arm
  roll reaches 89.8° R (Attack t=0.375), 95.5° L (Attack2 t=0.292) and 73.7° L (ChargeStrike). Arm p99 is 1.85 on
  LOD0 (2.19 on LOD3).
- **Stance and gait style:** both feet are yawed 58° in a staggered stance (bone check), so foot_yaw reads 68–72°
  in Standing/Fidget. The rest heel is 46 mm up (crouched toe stance) and the sole tilts 8.2°. Walking knee is 83°
  and lift 231 mm. The run has 28 % contact and 81 mm flight, and its foot yaw is 178° (in-place travel inference).
- **Semantics:** blow timing reads 0.094 s (Attack) and 0.285 s (Attack2) because the gate takes the first
  target-pointing speed peak, while these combos cut 2–3 times (README "Library attacks"). Attack's
  blow_speed_fraction is 0.69 / 0.70 (Vreth). LOD ratios follow the accepted plan: body LOD2 0.40, blades 0.40.
  rest_sole_tilt is UNVERIFIED on LOD3 because its sole patch is degenerate.

No blade passes through the floor, and no corpse floats or sinks.
