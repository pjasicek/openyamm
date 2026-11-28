# Map-2 Kreegan machines (lane V-C2, sub-agent V-C2-machine)

H-4 rework of accepted old machines for Hesper map 2 (Vharakesh, D08-D14). Rules: `level_generation/projects/hesper_hive/
lanes/V-C2_brief.md` (on K7b_brief.md), scope and palette `lanes/V-C2.md`, rulings H-3, H-4, H-73, H-74, H-77, H-81,
H-82. Old projects stay untouched; their exports are copied into `source/` (sha256 in `source/SHA256SUMS`).

| Descriptor (id) | Runtime GLB | Old source | Route |
| --- | --- | --- | --- |
| `HH Siege Turret A` (10190) | `hh_siege_turret.glb` | `hes_sentinel_codex` sentinel (= the old Throne Turret) | new layout, Codex masters, one 4K paint |
| `HH Lightning Turret B` (10191) | `hh_lightning_turret.glb` | `hh_derelict_claude` `hh_sentinel_corrupt.glb` (already H-4) | ruling H-81/82: pale Ancient alloy, cold blue light, chitin grafts; renamed variants + a `Charge` clip; no paint |
| `HH Bulwark C` (10192) | `hh_bulwark.glb` | `hes_bulwark_codex` | new layout, masters, one 4K paint; coupled cable mesh and `Coupled_*` clips dropped (map 2's Bulwark walks) |
| `HH Great Cannon` (10193) | `hh_great_cannon.glb` | `hes_machines_claude` Test Emplacement (= the rigged `hes_ion_cannon_codex` cannon with its charge-glow layers) | new layout, masters, one 4K paint, larger binding scale |
| `HH Capacitor Column A` (10200) | `hh_capacitor_column.glb` | `hes_machines_claude` capacitor column | new layout, masters, one 4K paint, arc socket |
| `HH Throne Conduit B` (10201) | `hh_throne_conduit.glb` | `hes_machines_claude` throne conduit | new layout, masters, one 4K paint, link socket |

## Siege Turret pick (by look)

Painting `concept/map2/art/l08_gun_ridges.webp`: a mound of overlapping spiky chitin plates with one bone barrel. The
sentinel (dome base of plates, finned head, twin barrels, its own base so no mount decoration) is the closest; the
Ward Turret, Gate Bastion and Starport Turret are colony prefab heads on separate mounts; the Test Emplacement is the
Great Cannon's body. The Lightning Turret shares the sentinel shape but reads apart by its pale alloy, grafts and blue
light (H-81/82) and they never share a dungeon (D10 against D08/D11/ridges).

## Pipeline (`scripts/`)

`machines.py` registry. Per model `<m>` in siege, column, conduit, cannon, bulwark:
1. `bl.sh layout.py <m> <m>_v1 [uv_atlas options json]`: uv_atlas layout on the visible faces of the source mesh
   (glow copies `_Dark`/`_Hot` take their twin's UVs), `work/<m>_v1/{layout.npz,layout.json,rigged.blend}`.
2. `freeze.py <m>_v1`: overlap check, `paint.glb` (visible faces only, neutral), texture_quality gate.
3. `bl.sh guides.py <m>_v1 references_hd/<m>/guides`; `briefs.py <m>` writes the Codex brief, prints the command.
4. `retexture.py <m>`: one Meshy 4K retexture (SPENDING.md row under the lock).
5. `scripts/chain.sh <m> <layout> [ao|compose|finish]`: `bake_ao.py` -> `compose.py` (graded 2K colour, ORM, normal,
   emission and R chitin / G bone / B sinew mask, one identity variant, gutter fill last) -> `finish.py` (`export.py`
   in Blender: materials `HM_<m>_Body/_Energy/_Dark/_Hot`, sockets; `prepare_actor_glb`, `lods.py`,
   `region_variants`, `emission.py`, `lod_repair` far LODs) -> `export/<stem>.glb`.
6. `floor_fix.py --raise Hit --raise Death` on column and conduit (base copies in `work/floor_fix_base/`), then
   `level_generation/projects/hesper_hive/tools/kc_apply.py build <stem>.glb && ... install <stem>.glb`, then
   `hh_standins_map2/make_binding.py` and `hesper_hive/build.py`.
7. `scripts/floor_check.py <kc build>`, `scripts/review_models.py` (viewer), `kc_capture.py outside|inside --families
   machines2` (in-game line-up in `output/hesper_hive/KC/ingame/<setting>/01-machines2.png`).

Lightning Turret: `python3 scripts/lightning.py` (after any re-export of hh_sentinel_corrupt.glb), then kc_apply.

## State (update per step)

| Model | Layout (gate) | Masters | Paint | Compose | Export/LODs | Installed |
| --- | --- | --- | --- | --- | --- | --- |
| siege | siege_v2 PASS 70.8 % / spread 1.15 / frag 2.6 % / stretch 1.23 | done | hm2_siege_retex_v1 | done | far r30_16 accepted | yes, bound |
| column | column_v1 PASS 74.4 / 1.21 / 0.7 / 1.28 | done | hm2_column_retex_v1 | done | far r25_12 accepted; floor_fix --raise Hit, Death | yes, bound |
| conduit | conduit_v1 PASS 70.2 / 1.19 / 1.4 / 1.26 | done | hm2_conduit_retex_v1 | done | far c45_30 accepted; floor_fix --raise Hit, Death | yes, bound |
| cannon | cannon_v2 PASS 68.7 / 1.13 / 2.6 / 1.24 | done | hm2_cannon_retex_v1 | done | far r25_12 accepted | yes, bound |
| bulwark | bulwark_v2 PASS 71.2 / 1.19 / 0.0 / 1.26 (1 face relocated) | done (see note) | hm2_bulwark_retex_v1 | done | far r30_16 accepted | yes, bound |
| lightning | (C2's: 71.9 / 1.17 / 2.6 / 1.26) | - | - | - | C2's | yes, bound |

Note (bulwark): Codex rewrote its five masters 6 s after the retexture was submitted; the paint used the earlier
selected set I reviewed (sha256 in `creature_3d_progress.json`, job `hm2_bulwark_retex_v1`); the files now on disk are
Codex's last revision.

Resume: `scripts/finish.py <m> <layout> --from <step>`; job logs in `work/*.log`. Meshy: 50 credits (five 4K
retextures), lease `hesper:hh_machines2` released. In game: `review/ingame/kreegfall_machines2.png` (Kreegfall,
after the glow fix except the cannon's ring dim) and `review/ingame/d04_machines2.png` (D04); masters
`review/masters_sheet.png`. kc_capture needed `KC_BINARY=output/hesper_hive/KU/bin/openyamm` on 2026-11-25 22:30:
build-hesper (22:31) failed to parse implant 11405 (another lane's data).

## DECIDE (cheaper-to-undo choices taken)

- Siege Turret body = the sentinel (closest to l08_gun_ridges, own base); shares its silhouette with the Lightning
  Turret (C2's grafted sentinel), told apart by colour, grafts and light, never in the same dungeon.
- Great Cannon at scale 160 (4.7 m tall, 9.6 m long) against the row's 320 height: a "great" gun on the rim; one
  binding number to change. Row size correction in `proposal_monsters.yml`.
- Bulwark without the D7 coupled cables (map 2's Bulwark walks); `export/hh_bulwark.glb` has only the mobile clips.
- Machine glow: Kreegan green (H-81); the conduit keeps the Hierarch's violet-white (unique, H-77 allows violet).

## Gates

- Layouts: `work/<layout>/quality.json` (table above). Winding (`check_winding.py` on the kc_apply builds): 0 inverted
  closed parts on every model. Floor (`scripts/floor_check.py`, `review/floor.json`, model metres): every clip's lowest
  point >= -1 cm (the conduit's source floor sits at -1 cm = -0.8 units at scale 80); the column's and conduit's
  Hit/Death shudder dipped 4 cm into the floor, lifted with `floor_fix.py --raise Hit --raise Death`
  (`work/floor_fix_base/` holds the pre-fix exports). Corpses rest on the floor.
- Meshes, rigs and clips are the old accepted ones (old contact/aim gates stand: sentinel barrel look -4..+30, cannon
  head -5..+25, Bulwark contacts and foot plants in `hes_bulwark_codex/review/`). Death clips 1.17-1.4 s (KS median
  1.3 s): no `death_rate`; siege turret, cannon, column and Bulwark add `death_effect: explosion` (the burst).
- Viewer `review/viewer/` (`scripts/review_models.py`, from the kc_apply builds): `check_viewer.mjs` 30 switches, no
  console errors.

## Requests

- **V-W (rows):** `proposal_monsters.yml`: heights/radii for the real bodies (Great Cannon 470/300 at scale 160,
  Bulwark 384/200, column radius 120). Descriptors and ids as in `world/source/monsters.yml` (10190-10193,
  10200-10201); bindings in `binding.yml`.
- **V-D1 / K10 Lua, D08 heal arcs (H-74):** every few seconds (proposal 4 s) each living `HH Capacitor Column A` heals
  the Forgemaster (e.g. 2 % of his max HP) and draws a green arc from its socket `Socket_Arc` (binding socket name
  `arc`, at the column's top centre, 4.25 m up at scale 140) to the Forgemaster's chest. Proposed Lua (D08 map
  script): a timer over the room's column actors -> `if alive(col) and alive(fm) then heal(fm, pct) ; fx.arc(col,
  'arc', fm, 'chest', {0.61, 1.0, 0.23}) end`; colour #9cff3a. The column has no attack clip; `Hit` flickers its cells,
  `Death` shorts them out (dark), so a dead column visibly stops arcing.
- **V-D2 / K10, D13 conduit link:** `HH Throne Conduit B` socket `link` (`Socket_Link`, the crown node's top) for the
  Hierarch's shield-link beam (shields.yml `requires_link`); violet-white glow; Death cuts the glow (dark core).
- **V-D1, D10 warning glow:** nothing to script: `HH Lightning Turret B` binds `Charge` (1.35 s) as its attack; the
  engine's charge glow grows at sockets `muzzle_upper`/`muzzle_lower` from the clip's start to the release at 1.017 s
  (white-blue [214, 236, 255], glow_scale 1.8). V-W: the Air bolt every 4 s = attack recovery about 2.6 s after the
  1.35 s clip. If D10 wants the warning without a shot (Ward III cascade), `perform{clip='Charge'}` plays it.

## Log

- 2026-11-26 (V-C2b): glass depth for the Capacitor Column (VD3: flat lime cells): `scripts/glass_depth.py`
  patches `export/hh_capacitor_column.glb` in place (Energy materials take the painted base colour and a derived glow
  map; old export `work/before_glass/`), kc_apply build + install; capture `output/hesper_hive/V-C2/rooms/d08_column_vd3/`.

- 2026-11-25: all five paints composed, exported, far LODs accepted, installed through kc_apply and bound; viewer 40
  switches clean. First in-game line-up (Kreegfall): the cannon's resting `_Energy` glow drowned its wind-up, so the
  resting strength is 0.3 (column 0.6, others 0.8; `finish.py` ENERGY, export patched in place, reinstalled).

- 2026-11-25: Lightning Turret built (`lightning.py`), kc_apply skin `lt_b`, installed, bound; stand-ins regenerated,
  build.py clean. Siege and column layouts gated, masters (Codex) accepted by eye, paints 2 x 10 credits.

## V-W answers (2026-11-25)

- Rows: Bulwark 384/200, Great Cannon 470/300, Capacitor Column radius 120 taken into `world/source/monsters.yml`
  (Siege Turret, Lightning Turret, Throne Conduit already matched).
- D08 arcs: `Hesper.forgeHeal()` (world Lua, run by the Forgemaster's behaviour every 4 s, no map script needed) heals
  1 % of his HP per living column (2 columns: 2 %) and draws `openyamm:fx/arc_beam` from 4.2 m over each column (the
  `arc` socket's height) to his chest; Lua has no socket-to-socket beam, so the points are the actors' positions.
- D13 link and D10 warning: nothing in Lua (the shield link and the charge glow are the engine's).
