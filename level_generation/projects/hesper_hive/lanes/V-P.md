# Lane V-P: map-2 props (Vharakesh dressing)

Owner: a Claude agent of the map-2 program (MAP2_PLAN.md). Project: `level_generation/props/hh_kit3_claude/` (K6's
route of `hh_kit2_claude`, scripts copied; registry `props.json`; Meshy workspace `hh_kit3_claude/meshy`, identity
`hesper:hh-kit3`, budget 800 credits). Bindings in `hh_kit3_claude/binding.yml` (read by `world/tools/build_world.py`
on the next `build.py`); collision proxies by `scripts/collision.py` into `world/models/collision/`.

## State

2026-11-26: done. 26 Meshy models (20 map-2 props, the brood heart and its husk, 4 D11 set pieces) plus 3 second
paints (torn banner, dead Demon Gate; the burst heart is the actor's second mesh), all UV'd, painted at 4K and
finished on the texture quality pass route, LODs 0.5/0.25/0.12 (the actor's by `build_actor_lods` + LOD repair),
winding clean, installed with `tools/install_model.py --root output/hesper_hive/root`, bound (32 decorations
outdoor and indoor, rows 3061-3096, 7 of them scaled copies) and in the root after `build.py`. Collision proxies
(`scripts/collision.py`) for 19 models. Credits: 395 of the lane's 800 (52 jobs, all logged in SPENDING.md).
Contact sheet: `output/hesper_hive/V-P/v-p-props.jpg` (concept crop | five views per prop).

**For V-O (2026-11-26):** all names in "List for V-O" are bound and in the root, including `hh_horn_lantern` (3089),
`hh_war_cart` (3093), `hh_rubble_heap` (3090) and `hh_coil_stone_split` (3094).
**For V-D1:** all six D11 set pieces are bound and in the root (table below; V-D1 told, with the gate's opening).

Layouts accepted outside the gate (measured, never hidden): `hh_horn_lantern` fragments 4.2 % (three layouts; thin
lattice), `hh_coil_stone_split` atlas 62.5 % (best of four), `hh_demon_gate` (and its dead paint) atlas 59 % (two
layouts; thin horns round an open ring). Chitin regraded to near-black purple (map 1's `chitin_grade.py`, H-77) on
the chitin growth, the brood cage and spawning cradle plinths, the crown spikes' base, the Demon Gate, the siege
engine and the war cart.

## Reused from map 1 (no new model)

| Need | Map-1 decoration | Notes |
| --- | --- | --- |
| Hornholt braziers / fire bowls | `hh_horn_fire_bowl`, `hh_fire_bowl_bright` | H-80: reuse |
| Hornholt casks | `hh_ichor_cask_<stat>` | H-80: reuse |
| Burnt camp tent | `hh_brood_tent_burnt` | H-80: reuse |
| Palisade, kennels | `hh_horn_palisade`, `hh_bone_kennel` | Hornholt edges, Harrower/Hellmaw kennels |
| Lightning circle scorch | `hh_glass_shards` (V-O's ring) | ring of coil stones added inside it |
| Glass and basalt scatter | `hh_glass_spire(_tall)`, `hh_glass_shards`, `hh_basalt_talus` | Glass Teeth, cliffs |
| Rib arches, skulls | `hh_rib_arch_*`, `hh_beast_skull(_large)` | Shelf bones |
| Ancient console, locker | `hh_ancient_console`, `hh_weapon_locker` | Ruins of the Eaten interiors/edges |

## New props

See "List for V-O" (map 2) and "D11 set pieces" below; registry and measures in `hh_kit3_claude/props.json` and `work/<prop>/quality.json`.

## List for V-O

Decoration names as bound in `hh_kit3_claude/binding.yml` (sizes width x depth x height in metres, 80 units per
metre; "model" = a collision proxy, `collision_scatter: true`, so scattered placements block too). Cells on the 160
grid as in V-O's gen.py. Sound points (geysers, lava falls) stay V-O's, per V-AU.

| Name | Size (m) | Collision | Suggested places |
| --- | --- | --- | --- |
| `hh_geyser_vent` | 5.5 x 5.5 x 1.6, steam card, orange light 520 | model | the eight `GEYSERS` points (replaces `hh_imp_vent` there; the eruption stays `Hesper.GEYSERS`) |
| `hh_geyser_vent_large` | 8.5 x 8.5 x 2.5 | model | two or three at the field's edge (54-70 x 62-84) off the path, e.g. (55, 81), (69, 63) |
| `hh_fumarole` | 3.7 x 3.7 x 0.9, steam card | none (walk over) | 10-15 scattered on the sulphur terraces and the field fringe (48-76 x 58-90), none on roads |
| `hh_ruin_pylon` / `_tall` | 4.5 x 4.4 x 6.5 / 7.8 x 7.7 x 11.2, blue light | model | Ruins of the Eaten round `lm_ruins_core` (72, 105.7): 4-6 normal + 2 tall on the approach (l05) and by the Archive spire (88, 120) |
| `hh_ruin_tower_tip` | 5.8 x 2.0 x 2.5 | model | 3 lying in the Ruins (fallen tops of the towers), one across the runoff's bank |
| `hh_ruin_panel` | 3.9 x 2.4 x 1.9 | model | 6-8 in the Ruins and along the Ruins road, tilted against the towers |
| `hh_bonegilt_debris` | 3.7 x 3.7 x 1.1 | radius | 4-6 at the Archive spire plaza and on the Forsaken Palace ledge (114, 29.5) |
| `hh_war_banner` (+ `hh_war_banner_torn` at the raze) | 3.2 x 1.7 x 6.8 | model | Hornholt: pairs along the avenue (102, 77) -> (102, 69.5) every ~1.5 cells, the square's four corners (98/106, 64.5/69.5), both sides of the gatehouse (102, 77.5); face the avenue |
| `hh_weapon_rack` | 3.7 x 1.8 x 2.6 | model | by the barracks doors (85.5, 48), (93.5, 66), (91, 62.5) and two at the muster in the square |
| `hh_brood_cage` | 3.4 x 2.9 x 3.5, orange light 300 | model | at the brood spires' feet (rows_hornholt spire_1..6) and two by the kennels (115.5, 57.5) |
| `hh_horn_lantern` | ~3 x 3 x 4.8, light 900 | model | Hornholt's avenue and ring lane every ~3 cells; the gatehouse; the vault court corners (97.9/106.1, 60.7/64) |
| `hh_war_cart` | ~5 x 2.5 x 2.5 | model | 2 inside the gatehouse yard, 1-2 by the vault court, 1 at the Hellforge shelf (34-40, 64-71) |
| `hh_rubble_heap` | ~5 x 5 x 1.8, ember light | model | Hornholt raze only (hidden until `raze`): beside each razed hall, 8-10 in all |
| `hh_coil_stone` / `_tall`, `hh_coil_stone_split` | 2.5 x 2.8 x 5.5 / 3.9 x 4.3 x 8.5 / ~2.4 x 2.9, green light | model | lightning circles: inside each `LIGHTNING_CIRCLES` ring at ~0.85 r, 6 stones per big circle ((52, 46) r 3), 4 per small one, one split stone and one tall per circle, facing the centre |
| `hh_crown_spikes` / `_large` / `_giant` | 5.3 x 4.3 x 5.2 / 10 x 8.3 x 10 / 17.5 x 14.5 x 17.5 | model | the Crown: along the rim lane and the pass approaches (l09), giant ones flanking each pass mouth outside the curtains; the Brood Throne shaft head (120, 42) |
| `hh_chitin_growth` / `_large` | 5.0 x 5.0 x 3.2 / 10.5 x 10.5 x 6.8 | model | the caldera floor round the hive-ship (97-111 x 37-56) and the crater bowl, the Demon Gate approach (80-93 x 36-46.5) |
| `hh_egg_clutch` / `_large` (+ `hh_egg_husks` at the raze) | 3.6 x 3.4 x 1.6 / 6 x 5.8 x 2.8 | radius | round the hive-ship hull, the shaft head, and Hornholt's spire feet (swap to husks at `raze` / the spire's death) |

Reused from map 1 in the same places: `hh_horn_fire_bowl` / `hh_fire_bowl_bright` in Hornholt's square and the
gatehouse, `hh_brood_tent(_burnt)` at the Shelf camp, `hh_glass_shards` round the lightning circles.

The brood heart is an actor, not a decoration: `worlds/hesper/models/hh_brood_heart_actor.glb` (heart + burst husk,
clips Standing/Walking heartbeat, Fidget, Hit, Death, Dead, scale 80) for V-W's `HH Brood Heart 1-6`
(`creatures/hh_map2_vw/binding.yml`, now the egg cluster at 175).

## D11 set pieces for V-D1 (orchestrator, 2026-11-25)

Decoration names (rows in Hesper's range once bound; sizes in game units; origin bottom centre, front glTF +Z).
Pairs are separate models/rows for the Lua to swap (hide one, show the other).

| Name | What | Size | Collision |
| --- | --- | --- | --- |
| `hh_spawn_cradle` (bound, 3092) | spawning cradle: chitin bowl in bone claws, green bile eggs (yard ranks, Cradle Hall, Hatchery) | ~360 x 200, 200 high | model |
| `hh_anchor_horn` (bound, 3087) | anchor horn, intact (glowing veins); stands in the lava socket | 896 high, ~192 root | model |
| `hh_anchor_horn_broken` (bound, 3088) | anchor horn snapped, cold, chunks at its foot | ~380 high | model |
| `hh_demon_gate` (bound, 3095) | the gate ring and horn crown, open centre for V-D1's portal surface | 2048 high, 2633 wide, 1072 deep; opening ~1136 x 1250, centre 757 above the base | model |
| `hh_demon_gate_dead` (bound, 3096) | the same ring dead (cold, cracked, sooted; same mesh, second paint) | as above | model (same proxy) |
| `hh_siege_engine` (bound, 3091) | Kreegan siege engine (catapult crab with bone spoon arm), dressing | ~480 long, 300 high | model |

## Design calls (sent to the orchestrator; cheapest-to-undo option taken meanwhile)

- The Demon Gate's dead state is a second paint of the intact mesh (cold, cracked), not a broken shape: 10 credits,
  same collision, and the portal hole stays where V-D1's surface is. A collapsed shape (horns fallen) would be a new
  Meshy model (15) if the finale wants it.

## Log

- 2026-11-25: project, registry, lease (budget 800); masters started.
- 2026-11-25 23:xx: 20 Codex master sets (+ torn banner views), 20 Smart Topology, first paints. The orchestrator's
  "Two slots per lane" rule: V-P had queued a Blender job per prop and held all five hive slots; the queued ones were
  stopped (own checked PIDs). Since then every V-P heavy job goes through `scripts/vp_slot.sh` (two V-P locks in
  `work/locks/`, then `tools/slot.sh`), and `scripts/batch_run.sh prep|finish <props>` runs each Blender stage once
  over a list of props (`scripts/batch.py`). Layouts re-laid (gate fails, never painted): horn lantern (stretch 1.56,
  fragments 4.5 %), war cart (fragments 5.8 %), split coil stone (atlas 54 %), rubble (fragments 7.8 %).
- 2026-11-26: D11 set pieces (orchestrator): cradle, anchor horn and its broken twin, siege engine, the Demon Gate
  (master regenerated without the stepped dais the first one had) and its dead paint; brood heart actor; chitin
  regrades; all bound, collision proxies, `build.py`; V-D1 and V-O told.

## Open items

- (lane VD3, 2026-11-26) `hh_demon_gate_dead` is installed from `hh_demon_gate_fallen` with a lane pressed through
  the heap to D11's Hold (`scripts/gate_lane.py`, height 1420); its proxy comes from output/hesper_hive/VD3/gate/proxy.py
  (a rerun of scripts/collision.py would close the lane).

- V-W: point `HH Brood Heart 1-6` (`creatures/hh_map2_vw/binding.yml`) at `hh_brood_heart_actor.glb`, scale 80, clips
  Standing/Walking/Hit/Death/Dead/Fidget (sent to the orchestrator; V-W's file not edited).
- In-game captures of the props at fighting distance under Vharakesh's storm and eclipse skies once V-O and V-D1
  have placed them (emission strengths, the geyser/fumarole steam cards, the lantern glow).
- The Meshy lease `hesper:hh-kit3` is still held (405 credits left in the lane budget) for fixes after the captures.
