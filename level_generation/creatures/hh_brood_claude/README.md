# hh_brood_claude: the Brood, the Brood Mother and the egg cluster (Hesper map 1, lane K7b)

Owner: K7b-brood (sub-agent of lane K7b, `level_generation/projects/hesper_hive/lanes/K7b.md`; brief
`lanes/K7b_brief.md`). Identity `hesper:hh_brood`, Meshy workspace budget 350 credits.
Lease released 2026-11-25 (token was `e9e49f6cbda04033b2df87d871f7c78a`; claim a new one to spend again).

## Scope

| Model | Route | Descriptors |
| --- | --- | --- |
| `hh_brood.glb` | NEW body (DECISIONS H-47): Codex HD masters -> Meshy Smart Topology -> own rig + procedural clips | `HH Brood A/B/C/D` (monsters.yml family `brood`, block 10080) |
| `hh_brood.glb` + `hh_brood_eggsac.glb` | stand-in boss (H-47): the Brood body x3 with an egg-sac attachment on its own socket | `HH Brood Mother` (boss id 10089) |
| `hh_egg_cluster_actor.glb` | new stationary actor (H-52), as the spawn pod (H-5): intact clutch + burst husk on two bones | `HH Egg Cluster A` (block 10100) |

## Layout

- `references_hd/` Brood HD masters (Codex, brief `references_hd/CODEX_BRIEF.md`).
- `eggs/` the prop pipeline copied from lane M (`level_generation/props/hh_kit_claude/scripts`, paths adapted):
  `eggs/props.json` (hh_egg_cluster, hh_egg_cluster_burst, hh_brood_eggsac), masters in
  `eggs/meshy/<prop>/references_hd/`, work in `eggs/work/<prop>/`, exports in `eggs/export/`. Its Meshy jobs run
  through this project's lease (`eggs/scripts/meshy_job.sh`; requests in `requests/`, returns in `meshy/<job>/`;
  `eggs/meshy/meshy` is a symlink to `../../meshy`).
- `scripts/` Brood body: cleanup, rig, clips, UV, paint, export.
- Scratch: `output/hesper_hive/K7b/brood/`.

## State

2026-11-25: **installed, bound and captured** (Brood A/B/C/D, the Brood Mother stand-in, the egg cluster).
Meshy 60 of 350 credits (four Smart Topology 20, four 4K paints 40; all in SPENDING.md). KD stand-ins for `HH Brood *`,
`HH Brood Mother` and `HH Egg Cluster A` removed from `hh_standins_kd/make_binding.py`; build.py merged our rows.

| Model (source `assets_source/worlds/hesper/models/`) | LODs (tris) | Gates |
| --- | --- | --- |
| `hh_brood.glb` (body, 5 skins A/B/C/D/mother) | 6,958 / 3,477 / 1,240 / 397 | atlas 69.8 %, non-head spread 1.21 (head 1.6x), fragments 0.7 %, stretch p90 1.22; winding 0; lod_repair r35_20 accepted; floor audit ok; emission 2.99 % |
| `hh_brood_eggsac.glb` (Mother attachment on `Socket_Sac`) | 2,400 / 1,200 / 599 / 288 | atlas 77.9 %, spread 1.12, fragments 0 %, stretch 1.17; winding 0 |
| `hh_egg_cluster_actor.glb` (intact 3,197 + husk 3,200, two bones) | far LODs by lod_repair (Standing c35_20, Dead r30_16) | intact atlas 69.7 %, spread 1.13, fragments 0.3 %, stretch 1.14; husk 72.9 % / 1.17 / 0.1 % / 1.2; winding 0; floor ok |

### Brood body

- Masters `references_hd/` (Codex, 1536x1024): an eyeless insectoid, 4 digitigrade legs + 2 bone scythe forelimbs,
  mandibles, segmented abdomen, ember seams. Smart Topology 12k -> `scripts/step1.py` (crest 1.40 m, abdomen x0.72)
  -> `scripts/rig.py` (decimate to 6,958, 31 bones: Body root, Abd1-5, Chest/Neck/Head, Mandible_L/R, scythes
  Shoulder/Forearm/Blade, legs Thigh/Shin/Foot x4, Socket_Mouth, Socket_Sac; heat weights + rigid Meshy pieces:
  lower legs on Shin/Foot, mandibles, spikes copy the nearest main vertex) -> `scripts/uv.py` (uv_atlas defaults,
  head 1.6x) -> `scripts/anim.py` (procedural, 30 fps) -> `scripts/knee_blend.py` (knee junction weights) ->
  `scripts/export_skeleton.py` (mesh node `BroodBody`: the root bone is `Body`) -> `scripts/paint.py brood_paint_v1`
  (2K colour, rest-space Voronoi ember cracks on thorax/abdomen flesh: the paint had almost none; ramps for 5 skins)
  -> `scripts/build_runtime.sh` (material, prepare, LOD0/1, region_variants, emission per skin) -> lod_repair
  (`k7b_brood`, r35_20) -> `export/hh_brood.glb`.
- Clips: Standing 2.4, Walking 0.8 (stride 0.80 m, diagonal trot, footholds planned under 0.955 of the leg chain),
  Running 0.6 (stride 1.35), Attack 1.0 (rears up, both scythes hack down, impact 0.50), Spit 1.1 (head back,
  mandibles wide, thrust, release 0.60 from Socket_Mouth), Hit 0.5, Death 1.5 (falls onto its side, legs curl,
  grounded exactly from 1.1 s), Dead 1.0, Fidget 2.4 (head cock, mandible taste, blade scrape). `work/clips.json`:
  feet planted (tip miss 0 mm), body never under the floor; the attack/spit/hit keep the feet on the floor except
  a lowest point up to 2.5 cm (claw tips partly on the shin bone). Socket_Sac pulses (scale 1-1.07) in every clip.
- Skins (ramps on flesh / chitin / seams; emission colour per skin): A Brood Spawn ember orange, B Warrior darker
  crimson + yellow-hot seams, C Stalker ashen violet + sickly green, D (keeper, scale 236) mauve flesh + acid
  yellow-green, Brood Mother deep crimson + black chitin + acid green (her own ramp).
- Scales (crest 1.40 m x scale = units): A 100 (140), B 108, C 115, D 236 (330), Mother 300 (420).

### Brood Mother (stand-in, H-47)

The Brood body x3 (`skin: hh_brood_mother`) with `hh_brood_eggsac.glb` on `Socket_Sac` (child of Abd2): the sac
(Codex masters + Meshy, translucent red membrane, amber eggs, orange pulse emission) is baked into socket space by
`scripts/make_sac_attachment.py` and pulses with the socket's scale keys. Since H-62 (2026-11-25) it is 1.5 m long
(was 0.86 m lying flat behind the thorax, hidden from the front): neck at Blender (0, 0.06, 0.78), the swollen end
raised 38 degrees toward the back, top 1.80 m standing (crest 1.40 m; 2.03 m at the Attack rear-up), about 0.87 m
wide, so from the front it rises over and beside the head; and the whole membrane glows ember (the eggs' red_membrane
transmission at weight 0.45 over the paint's hot spots, `membrane` in `eggs/props.json`, `eggs/scripts/maps.py`; the
paint's own hot spots covered 1.7 % of the texels, now about 75 % glow faintly). `scripts/sac_death_keys.py` (run on the body after
lod_repair) keys Socket_Sac in Death/Dead: the sac swings about its neck toward the floor from 0.45 s and rests on it
(lowest point exactly 0) from 1.1 s and in Dead (the corpse lies propped on its legs, abdomen about 0.9 m up).
`scripts/sac_check.py` is the gate (every key of every clip: sac above the floor in living clips, on it in Dead, no leg
or scythe vertex inside the sac; `work/sac_check.json`). The Mother's `height` in monsters.yml is 540 (sac top standing).
Logged as a stand-in: a dedicated Mother body (bloated abdomen, ovipositor, bigger head) would replace it.

### Egg cluster (H-52)

`eggs/` (lane M's prop pipeline copied): intact clutch and burst husk (two Meshy models, each its own 4K paint), the
intact clutch has glowing tips (emission, pulse .35/2.4 s; since H-61 a weaker sickly yellow-green, colour
[165, 190, 85] strength 1.3 in `eggs/props.json`, was [150, 255, 60] x 1.5), the husk none. `eggs/scripts/build_egg_actor.py`
puts both on two bones (scale swaps, as `hh_spawn_pod_actor`): Standing/Walking 2.6 (breathing), Fidget 1.2 (shudder),
**Hatch 2.4** (swell and shudder, shells split at 0.70 s (husk in), a new clutch swells back 1.4-2.4 s; bound as role
`hatch`), Hit 0.5, Death 0.6 (swell, burst: clutch out, husk in at 0.27-0.33 s), Dead (husk only: green emission off).

### H-61 / H-62 rebuild (2026-11-25, no new credits)

- H-61: `scripts/paint.py` LOOK: C, D and the Mother's seams are a weak sickly yellow-green (light end hue ~74 degrees,
  saturation ~.55; D/Mother seams keep a dark flesh colour except at the hottest crack cores, `SEAM_POWER` 2.4);
  flesh dark maroon, chitin near-black purple. `scripts/build_runtime.sh`: emission C .34,.46,.08; D .24,.33,.06 and
  Mother .26,.35,.065 with the mask raised to the power 3 (a second `emission.py` pass per material; footprint 3.0 % ->
  0.7 %). A and B unchanged. Lane KC (H-77) then sets the bound tier ramps after export (see the end of this file);
  C/D/Mother keep these seam ramps and glows there (KC's BILE `#9eb550` is this hue).
- H-62: the egg sac above; second pass `scripts/chain6.sh` (sac maps with the membrane glow -> sac export -> socket
  bake at pitch 38 -> death keys on the accepted far-LOD body -> sac gate), then `kc_apply.py build/install
  hh_brood.glb` and `install_model.py export/hh_brood_eggsac.glb`.
- Chain: `scripts/chain5.sh` (paint -> runtime -> lod_repair run `k7b_brood_h61b`, r35_20 accepted -> sac ->
  sac death keys -> `export/hh_brood.glb`; egg cluster maps -> actor -> LODs). `FROM_LODS=1` skips paint/runtime.
  Install: the body only through KC's `kc_apply.py build/install hh_brood.glb`; the sac and the egg actor (not in KC's
  list) with `tools/install_model.py ... --world hesper --root output/hesper_hive/root`.
- Sheets: `review/ingame/outside_sheet_v2.jpg`, `inside_sheet_v2.jpg`, before/after `h61_h62_before_after.jpg`
  (`scripts/ingame_sheets.py`; old shots kept in `output/hesper_hive/K7b/brood/h61_backup/ingame/`).

## Checks and known items

- Viewer (`review/viewer/`, `tools/run_creature_review.py ... check`): 5 skins x 9 clips, 45 switched, 0 console
  errors; stills `review/shots/`, `review/gallery.jpg`.
- In game (`scripts/capture_brood.py brood`, New Sorpigal and Agar's through the root): `review/ingame/outside|inside/`
  (spawn, warrior, stalker, keeper, mother, egg cluster), sheets `review/ingame/outside_sheet.jpg`, `inside_sheet.jpg`;
  0 model load failures.
- Floor audit (`floor_audit.audit` on this binding): all 6 ok; `work/floor_audit.json`.
- Detached parts (`work/detached.json`): the rear lower legs part from the thigh up to 13.8 mm (RR) / 8.5 mm (RL) at
  full Running swing (rigid Meshy shin pieces; `knee_blend.py` helped little); the two shoulder spikes sit 4-6 mm
  off the body in the bind pose (Meshy geometry). Known, not fixed.
- Dead state of the egg cluster not seen in game: `actor kill` in a screenshot tour killed the actors (death sounds)
  but no actor, Brood or lane M's spawn pod either, left its living pose during the tour
  (`output/hesper_hive/K7b/brood/deadtest/`). The GLB keys the swap (PodMesh hidden in Dead, HuskMesh drawn).

## Requests (for K10 / the D04 builder)

- Hatch waves (D04 PLAN "The boss" step 3 and the Spawning Hall): give `HH Egg Cluster A` a behaviour that plays the
  hatch clip when it hatches, e.g. `worlds/hesper/behaviors/egg_cluster.lua`:
  `return Behavior.define{onTimer = {hatch = function(self, s) self:perform{clip = 'hatch', seconds = 2.4,
  fallback = 'fidget'}; self:summon(10080, 2, 160) end}}` with the map script (or onStart) starting the `hatch`
  timer every 12 s while `in_pit` is set; the summon at 0.7 s matches the split (start the summon from a 0.7 s timer
  if the order matters).
- A burst effect on the cluster's death (as the spawn pods): optional `death_effect` or an `effect` at onDeath.
- Brood acid spit: rows D and the boss carry `missile: Water`; the release is at Socket_Mouth, 0.60 s into Spit. A
  sickly-green acid projectile look (not the blue Water bolt) would match; K10's call.
- `HH Brood A/B/C` have no missile but their binding maps attack_ranged to Spit (harmless).

## DECIDE

- Brood design (no concept existed): proposed in the masters; tier looks as above; the Mother as the H-47 stand-in.
- Abdomen shortened to 0.72 of the Smart Topology return (the model's was longer than the master's).

## Log

- 2026-11-25: read the brief and playbooks; design per K7b brief (insectoid, 4 digitigrade legs + 2 scythe
  forelimbs, eyeless skull, mandibles, segmented abdomen, ember seams).
- 2026-11-25: masters (Codex), four Smart Topology + four 4K paints (60 credits), Brood rig/clips/paint/runtime,
  egg cluster actor, egg sac attachment; installed into output/hesper_hive/root, binding.yml, KD stand-ins dropped,
  build.py, viewer check, in-game captures. Lease released.
- 2026-11-25: H-61 (weaker yellow-green bile on C/D/Mother and the egg cluster, D/Mother deep-crack glow only) and
  H-62 (egg sac 1.5 m rising 38 degrees over the abdomen, membrane glow, slumps onto the floor in death); chain5, sac gate PASS, winding 0,
  viewer 45/45 0 errors; sac + egg actor installed, body rebuilt and installed through kc_apply.py (H-77 tiers kept), build.py, in-game
  sheets v2 (tiers A-D/Mother match lanes/KC.md).

## Tier colours since 2026-11-25 (lane KC, DECISIONS H-77)

The ramps and glow colours of the skins the Hesper game binds are set after export by
`level_generation/projects/hesper_hive/tools/kc_apply.py` (SKINS), which also renormalises the shared HSD body mask
and gives the Pit Lord armour its pl_a/pl_b/pl_c variants. After re-exporting a model listed there, run
`kc_apply.py build <model>` and `kc_apply.py install <model>` instead of installing the export directly, or the
installed tiers fall back to the old red ramps.
