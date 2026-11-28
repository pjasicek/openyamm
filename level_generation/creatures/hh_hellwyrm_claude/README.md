# Hellwyrm family and the Cinder Matriarch (hh_hellwyrm), lane V-C1 (Hesper map 2)

Owner: sub-agent V-C1-wyrm of lane V-C1 (`level_generation/projects/hesper_hive/lanes/V-C1.md`). Rows proposed for V-W:
`HH Hellwyrm A/B/C` 10220-10222 (Whelp 105, Drake 115, Elder 125) and `HH Cinder Matriarch` 10229 (140), D09 and the
Wyrm cliffs. Meshy lease `hesper:hh_hellwyrm` (budget 450), token in `work/LEASE.txt`.

## Route (decision, cheaper to undo)

The MAP2_CREATURES row says "new skin and ramps on the MM9 Dragon King rig". The Dragon King project's working blends
(`mm9_dragonking_claude/work/`) are gone, so a new Meshy body fitted to the MM9 skeleton would redo its whole fit,
weight, jaw-cavity and floor chain. Instead the accepted Dragon King runtime LOD0 (mesh, MM9 113-joint skeleton,
weights, jaw cavity, smooth shading, clips, floor fixes; user-accepted 2026-10-30) is the body:

1. Masters (`references_hd/`, `references_head/`): Codex paint-overs of renders of that mesh (five body views, four
   head views) in the Hesper hellwyrm look (`source/concept_wyrm_crop.png`): purple-black plates, lava cracks,
   crimson membranes, bone horns.
2. New UVs (`scripts/uv_sets.py`, uv_atlas defaults): body set and head set (head under the approved mouth strip,
   whose texels are kept from the Dragon King head maps).
3. One 4K Meshy retexture per set from the masters; compose 2K colour, 1K normal/ORM, region mask (plates, membrane,
   belly) and an emission mask (lava cracks); tiers by ramps (`kc_apply.py`, H-77).
4. Clips: the MM9 ones plus `Bite` (melee) and `TakeOff` (`scripts/clips.py`).
5. Matriarch: the same body scaled, own skin, broken horn crown (`references_crown/`, Meshy part) on `Socket_Crown`.

## State

See `creature_3d_progress.json`. Log below.

## Log

- 2026-11-25: project, lease, renders of the Dragon King mesh, Codex masters (body, head, crown), crown Smart
  Topology (5 credits), crown placed on the brow (`scripts/place_crown.py 3.1 -12 180 0,15.25,2.85`).
- 2026-11-25: layouts (`scripts/uv_sets.py`, PartUV + sparrow, no fallback): body 70.6 % atlas, spread 1.10,
  fragments 1.1 %, stretch p90 1.20; head (with the kept mouth strip) 67.0 %, 1.12, 1.8 %, 1.22 (`texture_quality.py`
  on `export/hh_hellwyrm_grey.glb`); one zero-area head triangle. Crown layout 69.2 %, 1.21, 0.7 %, 1.35.
- Meshy: body_paint_v1 and head_paint_v1 (10 + 10), crown_paint_v1 (10); lane total 35 credits.
- Runtime chain `scripts/build_runtime.sh` (compose -> build_lod0 -> prepare -> build_actor_lods -> region_variants ->
  emission): LOD 12,675 / 6,336 / 2,257 / 735 triangles, then `scripts/far_lods.sh` (lod_repair run v_c1_hellwyrm).
  Compose adds rest-space lava cracks (Voronoi sheet) on the plates and belly: glow 3.8 % of the body atlas, 3.7 % of
  the head. Region shares (body): plates 42 %, membrane 47 %, belly 2 %, bone 6 %.
- Clips (`scripts/clips.py`): Bite (AttackRanged's thrust, neck x1.6, jaw snaps shut 0.38-0.45 s), TakeOff (Land's last
  1.8 s reversed, no XZ drift). Death t90 3.27 s -> death_rate 2.5 (tiers), 2.0 (Matriarch).
- Crown: `scripts/build_crown.py` -> `export/hh_hellwyrm_crown.glb`, 3,892 triangles in the Xheadpiv bind frame.
- Tiers in `tools/kc_apply.py` (H-77): plates OBSIDIAN (graphite, cold violet cast), membranes GARNET (off the red sky
  toward magenta), belly UMBER/SOOT/BONE_ASH/MOLTEN; A mid + ember, B dark + yellow-hot, C ash-pale + gilded membranes +
  white-gold, the Matriarch black plates + molten belly + orange-gold glow.

## Rebuild

```sh
P=level_generation/creatures/hh_hellwyrm_claude; S=level_generation/projects/hesper_hive/tools/slot.sh
# never re-run uv_sets.py / crown_uv.py: the paid paints belong to their layouts
$S 16 $P/scripts/build_runtime.sh          # compose, LOD0, LODs, ramps, emission -> work/body_detailed.glb
$S 16 $P/scripts/far_lods.sh               # far LODs -> export/hh_hellwyrm.glb
python3 $P/scripts/build_crown.py crown_paint_v1 $P/export/hh_hellwyrm_crown.glb
python3 level_generation/projects/hesper_hive/tools/kc_apply.py build hh_hellwyrm.glb
python3 level_generation/projects/hesper_hive/tools/kc_apply.py install hh_hellwyrm.glb
python3 tools/install_model.py $P/export/hh_hellwyrm_crown.glb --world hesper --root output/hesper_hive/root
python3 level_generation/creatures/hh_standins_map2/make_binding.py && python3 level_generation/projects/hesper_hive/build.py
```

## Requests (lane V-W / K10 behaviours; rows 10220-10222 and 10229 already in monsters.yml, unchanged)

- **Clips for behaviours** (`perform{clip=...}` names in `binding.yml` `script_clips`): `take_off` 1.8 s (straight up
  about 6.4 model units = 280 world units on the Matriarch), `land` 5.8 s (MM9 fly-in from 71 model units up: for the
  perch hops play only its end, or move the actor and play `land`), `breath` (= Cast: glow at the mouth, release
  0.833 s from `Socket_Mouth`, breath ends 1.33 s), `scream` 2.2 s (MM9 taunt roar: `Hesper.matriarchScream()` at 2/3
  and 1/3), `wing_buffet` 1.0 s (MM9 wing clap, impact 0.533 s; a knock-back if wanted), `spit_across`, `breath2`.
- **Telegraphed breath**: the Cast clip glows the mouth from its start (events `glow: [mouth]`, glow_scale 3.0); the
  1.5 s belly-light telegraph of D09 is the map light (`evt` light on), as the plan says.
- **Perch hops**: Walking/Running are the airborne fly loop (lifted 2.49 model units = 110 world units on the
  Matriarch); the ground clips stand on the floor. A grounded Matriarch should turn on Standing, not walk.
- **Rows**: `fly: Y` as written; heights 260/380/500/800 match the scales 14.3/20.9/27.5/44. The floor audit treats
  Hesper rows as ground actors (it reads only assets_dev fly flags), so its "walking lifts" note is the fly loop.
- **Sleeping** whelps/Matriarch (D09 warrens, crown ledge): no sleep clip; the AI's asleep state plays Standing.
- **Crown**: `hh_hellwyrm_crown.glb` on node `Xheadpiv` (Matriarch only).

## Checks (2026-11-25)

- Winding 0 inverted closed parts (body, crown). Far LODs r25_12 accepted (LOD2 outline 4.0 % / colour 12.1, LOD3
  4.6 % / 8.9). Floor (`work/floor_audit.json`, judged as a flier as the Dragon King): standing -0.03..+0.01, living
  lowest -0.04, corpse 0.0 units; the fly loop is lifted 2.49 model units by design.
- In game (build-hesper, root `output/hesper_hive/root`, `scripts/capture.py`): Kreegfall line-up
  `output/hesper_hive/V-C1/wyrm/ingame/outside/pair.jpg`, D09 warrens `ingame/warrens/01-tiers.png`, the Matriarch on
  perch C in the Roost `ingame/roost/01-matriarch.png` (fits under the ceiling), clips (Bite, Cast, Walking, TakeOff,
  Death; `model spawn/play/scrub`) `ingame/clips/clips_sheet.jpg`; all `ingame_sheet.jpg`. Tiers read apart: A dark
  graphite + garnet, B black + yellow-hot glints, C ash-pale with gilded membranes, the Matriarch black with a molten
  belly and the crown.
- Not done: the browser review viewer (`run_creature_review.py check`) — the Hesper viewer builders are fixed to 1-2 m
  creatures and one material; the in-game clip strip stands in for it. Death and the corpse were seen through
  `model scrub`, not a live kill.
- Bindings: `make_binding.py` re-run (19 descriptors bound by their own lanes), `build.py` clean for these four.
  Meshy 35 credits; lease released.
