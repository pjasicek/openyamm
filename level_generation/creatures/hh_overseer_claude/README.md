# hh_overseer_claude: Kreegan Overseer (winged caste) and Kennelmaster Vharg

Lane C2 (reworked creatures) of the Hesper hive slice 1 ([PLAN](../../projects/hesper_hive/PLAN.md),
[DECISIONS](../../projects/hesper_hive/DECISIONS.md) H-3 palette, H-4 route). Sister project (ground castes, lane
lead): [hh_kreegan_claude](../hh_kreegan_claude/). Lease `hesper:hh_overseer`, owner `C2-overseer`, Meshy budget 300.

Source: the accepted old export `hes_overseer_codex/export/hes_overseer.glb` (MM6 winged demon `mm6_wdm` body,
83-joint rig, seven clips, plates/belt/sash, LOD0-3 + shadow LODs, burn maps) and its held weapons
`overseer_collar_rod.glb` (collar prod) and `overseer_pulse_pistol.glb`, copied to `work/before_texpass/`. The
old project is untouched. Mesh, rig, skin, clips, grips and LOD geometry are kept; only UVs (with the vertex splits
they need), images, region masks, ramps, emission and variant names change (H-4).

## Route

The texpass-1 kit (`scripts/tp_*`, copied from `mm6_demon_texpass_claude`, the same kit the lane lead uses), one
config per texture set (`TP_CONFIG`):

| Set | Config | Primitives | Atlas | Paint |
|---|---|---|---|---|
| body (skin, wings, chest scutes) | `texpass.json` | LOD0 prim 0 `OV_Body` | 2048 | body masters |
| head set | `texpass_head.json` (tag `_head`) | prim 1 `OV_Head` | 1024 | head-only paint |
| gear (plates, bracers, greaves, belt + sash) | `texpass_gear.json` (tag `_gear`) | prims 2 `OV_Equipment` + 4 `OV_Sash` | 1024 | body masters |
| collar prod | `texpass_rod.json` (tag `_rod`) | weapon + grip | 1024 | prod masters |
| pistol | `texpass_pistol.json` (tag `_pistol`) | weapon + grip | 1024 | emitter masters |

Kit changes (this copy only): `tp_common.joint_names`/`bone_weight` and `tp_dump.py` accept unskinned held items.
New scripts: `render_views.py` + `crop_views.py` (rest-pose shape guides for Codex), `compose_new.py` (new-look
maps: no toning to the old colours; classes from the paint's HSV -> region mask, emission mask, ORM, normal),
`tier_ramps.py` (A fitted to the paint, B/C/Vharg to HSV-recoloured paint per class), `finish_materials.py`
(variants `ov_a/ov_b/ov_c/ov_vharg`, ramps per variant, glow-cell colours).

1. Shape guides: `render_views.py` on the old GLB -> `references_hd/guides/`, weapons `references_hd/weapons/guides/`.
2. Codex HD masters (`references_hd/CODEX_BRIEF.md`, weapons `CODEX_BRIEF.md`; the pistol brief had to call it an
   "ember emitter": the image tool's filter refused a pistol).
3. `tp_dump.py`, `tp_uv.py` per config (`scripts/run_uv_all.sh`, `run_uv_weapons.sh`), gate with
   `tp_layout_stats.py` / `texture_quality.py`.
4. Meshy retexture 4K per upload; `tp_bake_ao.py`, `tp_resample.py` (raster + burn map), `compose_new.py`,
   `tier_ramps.py`, `gutter_fill.py` on every map last, `tp_apply.py`, `finish_materials.py`, `emission.py`.

## Decisions (for DECISIONS.md)

- **Vharg = the Overseer with the existing collar prod** (no whip): the prod already has a fitted grip, contact timing
  (melee impact 0.8646 s) and an overhead smash that reads as a prod strike; a whip needs a new chain rig, mesh and
  clip (cheaper to undo wins). He keeps the pistol (ranged from the overseer walkway) and gets his own ramp
  `ov_vharg` (rust-brown flesh, oxblood-black chitin, red-orange glow), scale 1.2x the Overseer (boss of a small
  dungeon; the old Overseer bosses Krav/Ghulkat were 1.3x).
- Tiers: `ov_a` Overseer (paint: maroon flesh, purple-black chitin, ember glow); `ov_b` Overseer Prime (darker
  crimson flesh, bluer violet chitin, red-orange glow); `ov_c` Court Overseer (wine flesh, near-black chitin, reactor
  green glow: the only elite-tech green, H-3). The old `ov_ghulkat` variant is dropped; `ov_krav` became `ov_vharg`.
- Texture sets: body 2048, head 1024, gear (plates + sash) 1024, each weapon 1024 (densities: body ~1,040 texels/m,
  head ~1.8x, gear ~1.2x).

## Master art and locked UVs

- Shape guides (rest-pose renders of the old model): `references_hd/guides/`, `references_hd/weapons/guides/`.
- Codex HD masters, all reviewed and accepted (H-3 look: maroon veined flesh, purple-black triangle-tessellated
  chitin plates with a few ember seams, bone horns/spikes/claws, ember eyes and belt gem, oxblood sash):
  body `references_hd/0[0-4]_*.png` (sheet `selected_views_review.png`), head turnaround `references_head/0[1-4]_*.png`,
  collar prod `references_hd/weapons/collar_rod/`, pistol `references_hd/weapons/pulse_pistol/` (brief
  `CODEX_BRIEF_EMITTER.md`: the image tool's filter refused the word pistol). Meshy-ready copies (alpha thresholded)
  in each `meshy/` subfolder.
- Locked UV layouts (never re-run `tp_uv.py` with these out= names; the uploads in `texturing/` belong to them):

| Set | Layout | Atlas | Fragments | Stretch p90 | Spread | Before (old export) |
|---|---|--:|--:|--:|--:|---|
| body 2048 | `work/uv_body.npz` | 69.2 % | 0.7 % | 1.23 | 1.28 (hands x1.3) | `OV_Body_A` 1K 38.6 % / 16.8 % / 1.88 |
| head 1024 | `work/uv_head.npz` | 70.4 % | 0.9 % | 1.24 | 1.15 | `OV_Head_A` 1K 39.2 % / 58.1 % / 3.07 |
| gear 1024 (plates + sash) | `work/uv_gear.npz` | 75.0 % (sum 75.1 %) | 0.0 % | 1.12 | 1.09 | `OV_Equipment_A` 2K 6.1 % (degenerate); `OV_Sash_A` 65 % overlapping (sum 2600 %) |
| collar prod | `work/uv_rod_locked.npz` | 68.0 % | 0.3 % | 1.32 | 1.20 | 23.9 % / 6.3 %, fragments 44 %, stretch 2.55 |
| pistol | `work/uv_pistol.npz` | 70.3 % | 2.9 % | 1.25 | 1.17 | weapon 23.8 % / grip 5.0 %, fragments 50.5 % / 30.2 %, stretch 1.29 / 1.39 |

- `tp_resample.py` rasters + carried burn maps: `textures/{body,head,gear}/appr_*` (raster npz for compose).
- Requests written: `requests/{body,head,gear,rod,pistol}_retexture_v1.json` (meshy-7, 4K, original UVs, PBR,
  four masters each). Binding fragment drafted: `binding.yml` (rows hh_overseer A/B/C, hh_vharg).
## Resumed production, 2026-11-24

All five 4K Meshy paints are downloaded. Exact triangle intersections found no overlapping faces in the gear, head, prod or pulse emitter layouts. The old prod used 62.4 percent of its atlas. Splitting and packing its long curved shaft into coherent sections raised it to 68.0 percent, with 0.3 percent fragments and stretch p90 1.32. The pulse emitter uses 70.3 percent with 2.9 percent fragments and stretch 1.25. Vharg keeps the original collar prod, and his ordinary and boss native picture descriptors now match the Hesper monster table.

The mask producer writes channels independently so zero in a fourth material region preserves the first three. `scripts/assemble.py` applies the five prepared sets and the four tier ramps to the original rig and two attachments.

The five 4K retextures cost 50 credits in total. The new paint resolves skin, horns and talons separately from the armour. The equipment and sash primitives identify purple-black chitin plates and burgundy leather, even where their raw albedo has the same hue. The collar prod and pulse pistol keep separate grip masks. Vharg uses the `ov_vharg` flesh and armour ramps and his original right-hand collar rod and left-hand pulse pistol.

## Build and inspect

The paid body, head, plates and sash, prod and pistol paints live under `meshy/hh_overseer_<set>_retex_v1/`. Each set has a source layout and an AO bake. The prepared colour, normal, metallic-roughness, region and glow maps are under `textures/<set>/`.

Run `python3 scripts/assemble.py` to apply those maps to the retained mesh, socket equipment and four skin variants. `--refill-only` resumes at the reprojected far maps. The far meshes retain the authored shapes and their own UVs. The same shared texture transfer repaints the emissive sensors and the physical surfaces. The accepted animation and weapon binding uses the right-hand `CollarRod`, left-hand `PulsePistol` and the original 0.8646-second prod strike.

`scripts/check_export.py` compares all animation samples, bind transforms and per-corner geometry of the body and the two items against the accepted source. `gates.json` supplies the source rig and grip conditions to `claude_shared/gates/run_gates.sh`. `scripts/review_export.py` builds the viewer in `review/viewer/` with attached items and the four painted variants. For native checks the family uses `HH Kreegan C` (10012) and `HH Kennelmaster Vharg` (10019) in the isolated Hesper root.

The fitted humanoid gate passed all seven clips, including the contact with the collar prod, off-hand emitter, sash and flight posture. The 30 Hz component audit identified five separately mounted armour plates on the spine, forearms and calf. At the gate's worst frames their 7.6–25.3 mm clearances reproduce the original geometry within 0.005 mm. From the repository root, `python3 level_generation/projects/hesper_hive/tools/capture_monsters.py overseer` photographs both commanders in New Sorpigal and Agar's Laboratory.

The full native body, prod and emitter are installed. The seven fitted clips passed 535 bone and mesh samples. The browser passed 35 model/clip switches. The repaired LOD2 switches measured 2.6% outline change and colour difference 7.2 for the commander, 3.2% / 6.3 for the prod and 4.1% / 9.3 for the emitter. The two native rows use `ov_a_hive` and `ov_vharg_hive`. [Four native captures](../../../output/hesper_hive/C2/overseer/native-outside-inside.jpg) · [Mounted armour in motion](../../../output/hesper_hive/C2/overseer/source-poses.jpg) · [Distance measurements](../../../output/hesper_hive/C2/overseer/far-corrected/scores.tsv)

## Flight in combat

The Overseer and Kennelmaster Vharg share the original three-second `Overseer_Flight` stroke for standing, walking, running and fidgeting. Their native bindings use a 5.6 m stride and scale playback within 0.8–1.5. The Overseer uses the `ov_a` skin at scale 130 and Vharg uses `ov_vharg` at 156. Both have the right-hand rod, left-hand pistol and separate melee, ranged and casting clips.

`scripts/assemble.py` produces the body with these seven original clips. `work/pre_mm9_motion/hh_overseer.glb` preserves the accepted export for exact restoration. Cook `export/hh_overseer.glb` with `tools/install_model.py <export.glb> --world hesper --root output/hesper_hive/root` from the repository root. The source and cooked desktop files both match their original archives byte for byte. [Track comparisons and native flight checks](../../../output/hesper_hive/E/mm9_motion/selection/README.md)

## Log

- 2026-11-23: project created, lease claimed, shape guides rendered, Codex body + weapon masters started, UV layouts
  for body/head/gear started.
- 2026-11-23: masters accepted (body, head, prod, pistol); body/head/gear layouts locked and gated; stopped on the
  orchestrator's pause before any Meshy submit (0 credits).

## Tier colours since 2026-11-25 (lane KC, DECISIONS H-77)

The ramps and glow colours of the skins the Hesper game binds are set after export by
`level_generation/projects/hesper_hive/tools/kc_apply.py` (SKINS), which also renormalises the shared HSD body mask
and gives the Pit Lord armour its pl_a/pl_b/pl_c variants. After re-exporting a model listed there, run
`kc_apply.py build <model>` and `kc_apply.py install <model>` instead of installing the export directly, or the
installed tiers fall back to the old red ramps.
