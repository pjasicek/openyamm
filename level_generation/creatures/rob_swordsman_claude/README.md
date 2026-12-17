# rob_swordsman: Swordsman / Templar of Baa (Rise of Baa 720-721, lane L7)

## F1 and F5 after the release

The gauntlet stays closed in Attack. Cleaned the mail, tabard panels and visor trim. The earlier fist-only
solve left the fingertips short. The new fingers close around the original sword. See scripts/seat_thumb.py,
work/paint_far.glb and work/fingers/fist_l160seat.glb. The combined result is in
work/fingers/fist_seatpaint.glb.

Source 6aabfd7c. Runtime fd60e01f.
Winding and desktop and Android textures checked. Active actor validation refused no models.
The viewer passed all 20 switches. The composite viewer passed. Logs under
`rob_wraith_claude/work/install_batch.RtEoKGnU/` in the creatures directory.

Earlier build notes refer to their individual revisions.

R route ([ORCHESTRATOR.md](../rise_of_baa/ORCHESTRATOR.md) §4.4) on the installed MM7 Swordsman
(`assets_source/worlds/mm7/models/mm7_m406.glb`, sha256 664a1624…, equal to `mm7_m406_rework_codex/export/`; copies
in `work/before/`, `base/`, `work/before_texpass/`). Mesh, skin, sockets, clips and LODs stay the base's; each tier
gets its own 4K Meshy retexture on the base's own layout, with a region mask and ramps from the new paint on top.
Skins `rob_swordsman_a/_b` (KHR variants renamed from `m406_a/_b`; the base's third variant `m406_c` is dropped: the
family has two tiers). Maestro sets: A `xm1061` (720), B `xm1062` (721). Masters by L1 in `references_hd/` (A) and
`references_hd/tier_b/` (B), see `references_hd/TIERS.md`.

## State (2026-12-11): installed

Installed on the coordinator's word ("install rob_swordsman"): `assets_source/engine/models/rob_swordsman.glb`
(sha256 7c4ebb7e…), cooked into `assets_dev`. Review viewer rebuilt from the engine copy
(`rob_swordsman_{a,b}_installed`); composite row in `../rise_of_baa/viewer/families.json` (check_composite: 30
families, exit 0); draft bindings in `../rise_of_baa/bindings_draft.yml` (`# >>> L7 swordsman`: 720 scale 119.0
height 176 radius 53; 721 scale 111.6 height 165 radius 45). Lease `engine:rob_swordsman` released.

Accepted departures (coordinator, the base's own): no plume, the skullcap helm with a face plate, bare arms on the
Swordsman (A), no shield on the Templar (B). The base sword on both tiers.

How it was made:
- Meshy `retexture_body_a_v1` and `retexture_body_b_v1` (10 credits each) on the base's own layout (`work/uv_keep.npz`).
  B's masters' magenta specks in 02 cleaned first (`scripts/b02_specks.py`, 3,147 pixels, `requests/masters_b_src/`).
- `compose_tier.py`, then `grade_steel.py a 68 0.75 10` and `grade_steel.py b 62 1.0 10` (Meshy's steel comes out
  near-white): value against Maestro (`value_vs_maestro.py`) A 0.89, B 1.01 (Maestro/ours, torso and legs).
- B: Meshy painted red lips and a black mouth on the closed visor; `scripts/texel_fill.py` (box in bind-pose metres,
  hue or dark mask, nearest-texel fill) removed them (`lips`, `lips2`, `lips3`, `mouth`).
- A: `scripts/helmet_fix.py` (helmet seam). Regions (`scripts/tier_regions.json`): A blue cloth from the masters,
  white cloth, steel, belt; B the same with magenta cloth.
- Far LODs: `lod_repair_claude` r25_12 accepted (renders 1.3 / 6.2 / 7.1 against LOD0, as the installed base); the
  final paint went into that step by `scripts/swap_lod0_maps.py`, then `fix_variant_maps.py --all`
  (`work/rebuild_lodkept.sh`).
- Gates (`review/gates/final/`): winding 0; texture quality 65.4 % / 1.22 / 0.3 %; reduction_uv LOD1 330 escaping (as
  before); shared gates equal to the base but for the dropped variants 7/8; arm and hand gate identical to the base;
  grip gate (`scripts/grip_sheet.py`, `review/grip/grip_a.png`): 0 mm over the back of the hand, thumb on the handle;
  check_viewer clean.

## Region plan (each tier its own paint and mask; ramps fit the new paint, matched to the tier's masters)

The base material keeps `openyamm_specular_mask`: R of metal/roughness is a specular mask, so `compose_tier.py`
writes R = 64 + 140 x Meshy's metallic (steel 204, cloth and skin 64; the base's 5/95 % are 64/204), G = roughness
(floor 128), B = 0.

| Tier | Region 1 | Region 2 | Region 3 | Region 4 |
|---|---|---|---|---|
| A Swordsman | blue cloth (tabard halves, chevrons' ground; hue 210-250) | white cloth (tabard, low saturation, not metallic, tabard heights) | steel (helmet, greaves, gauntlets; Meshy metallic) | belt (red-brown leather) |
| B Templar | magenta cloth (hue 300-345, griffin) | white cloth | steel plate (Meshy metallic) | belt |

Skin, beard and coif mail stay outside the mask (identity). The selection script supports y, |x|, hue, saturation,
value and Meshy's metallic (`scripts/tier_regions.py`, `scripts/tier_regions.json` written when the paint is back).

## Props (as planned before the paint; the coordinator kept the base sword and no shield)

- A: the base sword `mm7_m406_sword.glb` (Maestro's A sword is a plain steel arming sword).
- B: Maestro's Templar has a gold-hilted sword and a round bronze shield on the left arm. Sword: a gold hilt by a
  region recolour of a copy of the base sword (0 credits). Shield: the base has no left-hand or forearm socket and its
  clips swing the left hand free; an installed shield (`mm6_figc_shield.glb`, `mm7_m150_shield.glb`) would need a new
  socket node on `Bip01 L Forearm` and the arm and hand gate on every clip. Proposed: leave the shield out unless the
  orchestrator wants it.

## Scripts (`scripts/`)

From `rob_soldier_claude/scripts` (the R pilot), generalised through `rob.json` (layout, upload, base normal, map
sizes, tiers, variants): `compose_tier.py`, `tier_regions.py`, `finalize_maps.py`, `prep_masters.py`; the texpass
toolkit (`dump.py`, `apply.py`, `bake_ao.py`, `tp.py`, …, config `texpass.json`); new: `copy_base.sh`,
`keep_layout.py`, `extract_images.py` (base maps into `base/textures/`), `submit_bodies.sh`.

## Audit lane F1 (2026-12-12): stopped half done

Work in `work/fingers/` (not in export/, nothing installed). State, candidates and the next commands: `rise_of_baa/handoff_20261212/F1.md`.
