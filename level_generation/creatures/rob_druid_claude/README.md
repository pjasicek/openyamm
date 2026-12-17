# rob_druid: Corrupted / Blighted / Fallen Druid (Rise of Baa 712, 713, 714, lane L7)

## F1 contact review and F5 repair

The approved pre-F5 Druid is in `work/resume/pre/rob_druid.glb`, SHA256
`9ec31952…`. Run `bash scripts/f5_build.sh` with the project lease and
`bash scripts/f5_contact.sh` to repeat the contact comparison. No further paid jobs.

- `f5_paint.py` paints the six welded necklace parts on A as leather, gold clasp
  and silver pendant over the chest tattoo. The 2K atlas changes on 7,691 covered
  necklace pixels before padding. On B the original broad luminance ramp was
  treating pale skin highlights as green leaves. Its mask now excludes 20,573
  hand texels, 46,627 foot texels and 44,365 face texels at 1K. The dark green
  eye band and leaf costume keep their original ramp. C is unchanged.
- `rise_of_baa/lanes/b2/b2_lod1.py` moved 362 UV corners in each of the LOD1 colour
  and shadow meshes. The pre-F5 audit recorded 214 escaping triangles at LOD1.
  The new audit records zero on every level. The LOD0 coverage stays 75.4% on 2K,
  density p10/p50/p90 1673/1790/3155, spread 1.89, fragments 1.0%, stretch p90 1.19.
  The 8,616 / 4,285 / 2,148 / 1,061 triangles keep all their original positions.
  `fix_variant_maps.py` uses the r25_12 UV correspondence in
  `lod_repair_claude/work/rob_druid_20261211_123207` for the two far levels.
  Only A base colour and B region mask are replaced. `f5_check.py` verifies every
  other material image, the original animations, skin, normals and weights.
- The F1 close-ups show the fingers resting loosely around the shaft. The trial
  solve in `work/resume/T1*` made contact worse and was discarded. At 48 fps the
  left hand passes every clip that holds the spear. During Attack the left hand's
  maximum offset is 1.24 cm with 0.23 cm sink. The right hand passes all 44 contact
  keys from 0.1881 to 1.0866 s with at most 0.48 cm offset and 0.61 cm sink.
  Its other 24 Attack samples include reaching for and letting go of the shaft.
  The full reports deliberately retain the non-contact frames as failures.
  The motion, existing cuff folds, thumb tip and small bracer and ankle marks remain.
- See `review/gates/f5/` and `work/resume/f5.log` for winding, texture quality, UV,
  shared gates and the per-frame arm, hand and grip comparisons. The before/after
  panels are in `../rise_of_baa/audit_20261212/druid/fix_f5/`. The shared report is
  unchanged from the previous Druid with 7,637 passing, 895 failing, 188 informational,
  91 unverified and 56 inapplicable rows. The hand, arm and grip reports match
  the old values frame for frame. All 33 candidate viewer checks passed. The viewer attaches
  the base prop to Spear in all three tiers. The desktop and Android normal maps
  use the project sidecar settings.

### Installed 2026-12-12

`rise_of_baa/scripts/install_batch.sh` ran `tools/install_model.py --engine`, checked winding and source
identity, cooked Android and verified the desktop and Android cooks. Validation across all worlds
reported 1382 descriptors on 420 models, 0 refused. The viewer rebuilt from installed sources completed 33 clip
switches without a failure. The composite check passed. Receipts in `rob_eye_claude/work/install_batch.BxetDvGo/`.

| Model | Export and installed source SHA256 | Desktop SHA256 |
|---|---|---|
| `rob_druid.glb` | `63b172c316b3d0108648bbd160a82aea8b7194659ed98469e0e97e1c616f5eb3` | `738ab1c80bd040dbad2adea51b281cc51a84eee1de3ebe1955e3b48cfe08d93f` |

The Rise of Baa bindings are still drafts. Earlier builds are recorded below.

## Earlier build history

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed MM7 Elf Spearman
(`assets_source/worlds/mm7/models/mm7_m218.glb`; copies in `work/before/`, `base/`, `work/before_texpass/`). Mesh,
skin, clips and LODs stay the base's; the body gets new UVs (`work/uv_rob1.npz`) and each tier its own 4K Meshy
retexture. Skins `rob_druid_a/_b/_c` (KHR variants renamed from `m218_a/_b/_c`). Maestro sets: A `xm1052` (712),
B `xm1053` (713), C `xm1054` (714). Masters by L1 in `references_hd/`, `references_hd/tier_b/`, `references_hd/tier_c/`.

## State (2026-12-11): installed

Installed on the coordinator's word ("install the druid once its gates match the base"):
`assets_source/engine/models/rob_druid.glb` (sha256 9ec31952…), cooked into `assets_dev`. The spear is the base's
own `worlds/mm7/models/mm7_m218_spear.glb` on node Spear (all three tiers).

Review viewer rebuilt from the engine copy (`review/viewer/`, `rob_druid_{a,b,c}_installed`; check_viewer clean).
Composite row `druid` in `../rise_of_baa/viewer/families.json`. Draft bindings in `../rise_of_baa/bindings_draft.yml`
(`# >>> L7 druid`): 712, 713, 714, MonList height 160 and radius 54 (the Elf Spearman A row's too), so the base's scale
101.49 stays. Lease `engine:rob_druid` released.

How it was made:

- Meshy `retexture_body_{a,b,c}_v1` (10 credits each) on `texturing/uv_rob1_body_upload.glb`; `compose_tier.py`,
  `tier_regions.py` (region mask from the new colours), `finalize_maps.py`; far LODs from `lod_repair_claude`
  (r25_12), `swap_lod0_maps.py`.
- The spear grip (`work/spearfix/`, the final chain in `p2_all.sh`, `p2_rest.sh`, `p2_nudge.sh`):
  - left hand (holds the spear in every clip but the release in Death and Dead): the spear re-keyed in the fist
    (`spear_rekey.py`), Death's release eased (`release_fix.py`), the fist re-solved (`scripts/fist_solve_side.py`,
    little finger's middle joint capped at 70 degrees), the thrust's fastest frames retimed (`timewarp.py`), the arm
    abducted 4.5 degrees round Attack 0.0625 s (`abduct_bump.py`: the fist dipped into the thigh);
  - right hand (the offhand, on the shaft during the thrust, 0.18 to 1.09 s): pinned to the spear, fist solved over
    the whole Attack, its turn eased over four keys either side;
  - `restore_rest.py`: the solves had written the fist pose into the finger nodes' default rotations (and moved
    Spear's default translation). glTF ignores those while a clip plays every channel, but Blender's import takes the
    rest from them, so the shared gates skinned the hand to a wrong rest (hand stretch 7x in Dead and Death). The
    defaults are the base's again;
  - `death_nudge.py -1.5`: Death's first frames with the spear 1.5 mm off the chest (1.2 mm deep; the base 1.4).
- Gates (`review/gates/final/`, `scripts/final_gates.sh`): winding 0; texture quality atlas 75.4 % / stretch p90 1.19
  / fragments 1.0 %; reduction_uv clean; shared gates: 170 rows FAIL→PASS against the base, none worse
  (`work/gates_vs_base_p2n.txt`); check_viewer clean. Grip audit (`../rise_of_baa/grip_audit/runs/druid_{L,R}`):
  left PASS (offset 1.2 cm, sink 0.3) in every clip that holds the spear, right (offhand) PASS in the thrust.
  Close-ups `review/grip/contact_p2/`, `review/grip/right_p2/`.

Triangles: LOD0 8,616, LOD1 4,285, LOD2 2,148, LOD3 1,061 (the base's). Meshy: 30 credits.

Open: the left cuff's edge at the wrist is slightly jagged in the contact palm view (0.731 s); the stretch rows do not
flag it (arm_L and hand_L equal to the base), so it was left.

## Scripts (`scripts/`)

The lane's shared R-route scripts (compose_tier, grade_steel, tier_regions, finalize_maps, apply, add_tiers,
viewer_rob, tier_shots, value_vs_maestro, swap_lod0_maps, final_gates, grip_sheet) and the grip work:
`fist_solve_side.py`, `offhand_fist.py`, `offhand_grip.py`, `shift_prop_in_hand.py`, `spear_rekey.py`,
`cuff_weights.py` (tried, not in the export). Work scripts in `work/spearfix/` (`restore_rest.py`, `death_nudge.py`,
`abduct_bump.py`, `times_check.py`, `diff_dirs.py`), `work/binding.py`, `work/family_row.py`.
