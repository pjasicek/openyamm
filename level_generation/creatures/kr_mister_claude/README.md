# kr_mister_claude: the Mister (Kore lane C, line C-17)

Rows 12040-12042 (Mister, Fogger, Rainmaker; 60 x 110, the Rainmaker x 1.1 and D07's, wave 5): a sprayer drone, a
bone-white ceramic dome with one cyan eye, a verdigris rim ring and five hanging spray bells (b01). A new mesh on
Hesper's corrupted drone rig (`hh_drone_corrupt.glb`, 18 bones) with its eight clips (C.md 6.1, "new mesh on a rig
that exists").

## The route (all scripts re-runnable)

| Step | Command | Output |
| --- | --- | --- |
| HD masters | Codex (`references_hd/CODEX_BRIEF.md`, from b01) | `references_hd/00..04_*.png`, `selected_views_review.png` |
| Mesh (paid, 5) | Smart Topology from `00_three_quarter.png` | `meshy/kr_mister_smart_topology_v1/` (5,447 triangles, 284 pieces) |
| Rig (numpy, no Blender) | `python3 scripts/rig.py <st glb> <out> [--layout ... --textures textures]` | the dome on the drone, three bells on the tendon chains, the lens on `Lens` |
| UV layout | `kr_shared/bl.sh kr_mister_claude layout.py <untextured rig glb> layout_v1` (cut_closed, sample_small 24) | `work/layout_v1/` |
| Paint (paid 10, never re-run), AO, compose | `kr_shared/meshy_job.py ... retexture requests/retexture_v1.json 10`, `bl.sh kr_mister_claude bake_ao.py layout_v1`, `scripts/compose.py layout_v1 kr_mister_retex_v1` | `textures/` |
| Runtime | `scripts/runtime.sh` (textured rig, prepare, LODs in a slot, region variants, the eye's emission, the flier hover, winding, binding) | `export/kr_mister.glb`, `binding.yml` |
| Install | `tools/install_model.py export/kr_mister.glb --world kore --root output/kore/root` | |

## The rig (scripts/rig.py)

Our dome scaled 0.551 onto the drone (0.525 model units tall, bottom on the floor at rest; `Body` at the waist band).
The lens (40 triangles of piece 232) on `Lens` with its own material `Mister_Eye`; three bells on the tendon chains
(pipe on `TendonN_1`, neck and bell on `TendonN_2`), so they swing in Hit and droop in Death; the other three bells,
dome, rim, underside and moss on `Body`. `Socket_Muzzle` at the middle bell's mouth (the row's `Water` missile).
Closed parts that wound inward (48 six-triangle moss chips, volume about 0) are turned outward with their layout
corners (`kr_shared/winding.py`).

## Texture

`layout_v1` (paid, never re-run): atlas 75.7 %, spread 1.17, 63 islands, fragments 0.0 %, stretch p90 1.19; 4,155
triangles laid out, the 1,252 moss-strand triangles sampled from the surface beneath (sample_small 24), the lens
collapsed to one flat-colour point. Paint `kr_mister_retex_v1` (meshy-7 4K PBR on the four masters) came back warm (the
verdigris olive grey, the dome tan), so `compose.py` takes regions by value and saturation texel by texel: moss (3.8 %),
shell (31 %, light cream plates with their panel lines), fittings (the rest: rim, bells, pipes, underside). The palette
family `misters` (skins `kr_mister_a/b/c`: bone, ochre cream, slate shells over verdigris, dark bronze and gilt) replaces
the cast. Base 2K graded once, ORM, normal and mask 1K, gutter fill last.

## Binding (scripts/write_binding.py)

From Hesper's "HH Machine A": scale 209.5 for the row's 110 (the build multiplies by size), `upper_body_root: Body`,
`cast: Attack`, the missile leaves `Socket_Muzzle` at 0.292 s of Attack (also melee impact), strides 2.5 / 3.5 model
units (the drone's), Death 1.5 s at death_rate 1.25 (1.2 s).

## Checks (C.md section 7), 2026-12-05 stint 6

- LODs 5,447 / 2,547 / 1,198 / 491 (shadow meshes the same); winding 0.
- Floor (`kr_shared/floor_audit.py`, flier rule): the first install hovered 6.2 units at its lowest; `floor_fix.py
  --hover -0.029547 Death Dead` in `runtime.sh`: living lowest 0.0, corpse 0.0 on all three tiers.
- Actor validation: 174 descriptors, 0 refused (`output/kore/C/validate_actors_s6_2.log`).
- Detached parts (stint 7): the five six-triangle moss chips that rested on other chips 7-14 mm over the dome (the
  audit's plate rule; the contact graph of `kr_shared/chips.py` kept them) collapse by the audit's own part centres
  (`collapse_free_chips(..., points=AUDIT_CHIPS)` in `scripts/rig.py`), 21 chips in all; rebuilt by
  `output/kore/C/mister_chain.sh` (runtime.sh, reinstall 19:1x, audit): **0 visibly detached, 0 out of sight**
  (`output/kore/C/audits/kr_mister_detached.md`); two pivoting nozzle roots lift as a hinge does (accepted).
- **C-17 done** (stint 7); lease released.
