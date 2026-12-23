# MM8 lizardman villager rebuilt by Claude (`mm8_lizardman_peasant_opus`)

Brief: `../opus_wave/BRIEF.md`; prompt `../astra_prompts/mm8/D01_mm8_lizardman_peasant.md`. Ids 1, 2, 3 = tiers `m400_a/b/c`.

## State

INSTALLED 2026-12-23, again the same day with a quieter head in Walk, Run and Sprint (`HANDOFF.md`, "Head movement"); waiting for the user's verdict: read `HANDOFF.md` first, it has the current numbers, open points and commands.

| Step | State |
|---|---|
| 1 Look | done: `review/inputs/`, `review/ingame/before*`; head masters by Codex (`references_head/CODEX_BRIEF.md`) |
| 2 Model | done: `work/high.blend` (detail), `work/low.blend` (game mesh) |
| 3 Rig and clips | done: `work/rig.npz` (56 joints), `work/clips.npz`, `work/mesh_clips.npz`, `work/clay.glb` |
| 4 STOP A | passed; UVs, topology and weights are frozen (`work/frozen/`) |
| 5-7 | done: UVs, bake, paint, tiers, LODs; `export/mm8_lizardman_peasant.glb` is current |
| 8 STOP B | report given; pictures `review/g_*.png`, `review/b_*.png`, `review/p2_tiers.png` |
| Install | done 2026-12-23: `review/installed_old_new.png`, backup `work/before_install/` |

Meshy credits used: 0.

## Who he is

Native sprite: slim, hunched, no tail, long low head pushed forward, two big ear fins swept up and back, four long hanging fangs, brown rolled scarf, white
feather gorget in the V of a sleeveless tunic with contrasting bindings, wavy belt, ragged short skirt, checked apron, white feather ruff and three gold rings on
each upper arm, long white feather fringes below the knees, flat clawed feet, empty hands. The BMP colours (pink, green) are placeholders for the tiers.

## What the user said before (binding)

- 2026-11-12: the rebuild with the MM9 LIZARDORC clips was rejected: "orig animation def better than new one", "definitely the older animations". So no wide
  brawler stance; the installed clips stay unless a new one is clearly better.
- 2026-10-18: standing must do something, "at least like breath"; the 4 s breathing Standing v2 was accepted ("lizardman peasant good").

## Clips and donors

| Clip | Source | Why |
|---|---|---|
| Standing, Walk, Run, Sprint, Fidget | the installed clips, moved to the new body | the user accepted them; the donor's gaits belong to a bird leg and leave the flat feet dangling |
| Attack (new, 1.43 s) | LoMM GOBLIN, claw rake; its wind-up is slowed so that the blow falls at 0.80 s | LIZARDWARRIOR's two blows look light on this body, the other donors lift the feet or need a wide stance |
| Hit 0.70 s | LoMM LIZARDWARRIOR | neck and head movement at 55 % |
| Death 1.20 s, Corpse | LoMM LIZARDWARRIOR, up to the moment he lies on his back | after that the donor rolls up onto his knees, which never lies flat |

Repairs: Sprint's right leg was broken in three source frames (bridged); the flight of Run and Sprint is reduced; arms turn outwards by at most 14 degrees a
pass where they met the skirt; the walk keeps a foot on the floor. Since the second install the pelvis, trunk and head of the three gaits are quieter (`scripts/calm.py`). The wrist is never copied from a donor. Skirt, apron and fins are solved every frame.

## State at STOP A (history; current numbers in `HANDOFF.md`)

- Game mesh 11,243 triangles, 55 joints, at most 4 influences.
- Motion gate: Standing, Attack, Hit, Walk and Fidget have no contacts. Run and Sprint: a raised thigh meets the skirt or
  apron in 9-10 frames (up to 30 mm); Sprint: left fin touches the scarf in 6 frames (5 mm).
- Gait gate: strides and speed windows pass; the floor part FAILS for the death only: skirt hem 65 mm under the floor in
  the fall (frames 13-14), feather tips of the right leg 22 mm under it at rest. Not fixed; the body itself is at -7 mm.
- Openings: `see_through.py` 241 of 1,716,747 rays, `holes.py` 540 of 4,438,143.
- Temporary files go to `work/tmp/` (the scripts set TMPDIR), never to /tmp.

## Openings (the game draws front faces only)

Armholes, neck, scarf, skirt top and fin roots are closed in geometry (`plug` in `garments.py`, `Fin` in `low.py`). `scripts/holes.py` is the ray test of
`mm8_m412_opus/scripts/see_through.py` on the baked clips; `scripts/see_through.py` is the copy that reads a GLB.

## Commands

- DO NOT RUN since the UV freeze (it overwrites `work/rig.npz`; the same for `chain.sh`): `scripts/full.sh`: garments, game mesh, rig, clips, films, mesh gate, hole test, attack path, close-ups, gait gate (about eight minutes).
- `scripts/clips.sh <clips>`: the same from the clips on. `scripts/stop_a.sh`: turnaround beside the masters, heads, hands.
- Before those, only when their part changes: `bl.sh 6 body.py`, `head.py`, `skin.py`, `suit.py`, `tunic.py` (cloth).

## For the lead: binding and regression case

- Strides in the installed binding: walk 1.516, run 2.888, sprint 4.40 (installed 1.427, 2.7555, 4.2454). Scale unchanged.
- Bones: `upper_body_root: B_Spine`, look nodes `[B_Neck, B_Head]`. `attack_melee`/`attack_ranged` become `Attack`; its blow is at 0.80 s.
- Native attack action: all three descriptors use their walk sprite (`m401w`, `m402w`, `m403w`) as the attack; `m401w` is 14 x 8 / 128 = 0.875 s (the length of the other two was not read), with no row in `sprite_attack_timing.yml`
  (`m400a: 4` is not theirs). Blow / native = 0.91. With the former blow at 0.35 s the game would have played the wind-up at 40 % speed.
- `mm8_lizardman_peasant_actor_model_keeps_native_roles` (`game/outdoor/HeadlessOutdoorDiagnostics.cpp`) must expect: body node `Lizardman` (was `Lizardman_Body`), attack clip `Attack`,
  dead clip `Dead` (was `Corpse`), the strides above, blow at 0.80 s, three material variants, three LOD meshes.
- Clip seconds: Standing 4.00, Walk 1.03, Run 0.73, Sprint 0.60, Attack 1.43, Hit 0.70, Fidget 1.60, Death 1.20, Dead 0.03.

## Reduction installed 2026-12-23 (`scripts/reduce/`)

- **The installed file is `work/reduce/final/mm8_lizardman_peasant.glb`** (sha256 2bafeaef...), no longer the export: a rebuild brings the heavier mesh back. Afterwards run `scripts/reduce/final_liz.sh <out.glb>` and install that.
  Backup of the state before: `work/reduce/before/{source,cooked}`. `actors.yml` was not touched.
- **`work/lod/lods.glb` still has the OLD Walk, Run and Sprint.** Never install the output of `build_far.py` or `liz_far.sh` itself; `final_liz.sh` puts only its meshes onto the installed file, which keeps the clips.
- Triangles, old -> new. Colour: LOD0 11,711 kept byte for byte; LOD1 6,427 -> 6,131; LOD2 3,482 -> 3,255; LOD3 1,993 -> 1,870. Shadows (before: the same meshes as colour): 5,897 / 3,079 / 2,421 / 1,481, UV and normal doubles joined.
- LOD0 limit test (2 mm, 15 degrees): only 3 % would go. LOD1 lost only triangles that no picture of any clip shows (`unseen.py`): pixel-identical; a real reduction to 5,913 raised the mean difference by 20 %.
- LOD2-3 are `build_far.py` with the budgets of `l0.json`, fitted back onto LOD0. Belts, rings, claws, feathers and the ear fins are left alone by the fit (`hold.py`), and the fins keep their old LOD2 budget:
  smaller fins opened 3,868 rays (2,568 before). Now LOD2 2,469 (2,568), LOD3 2,925 (2,973). The skirt keeps 170 triangles at LOD2, with fewer a dark slit opens under the belt.
- Against the level above (old values in brackets): LOD2 IoU .967 (.970), mean 16.2 (15.5); LOD3 .952 (.951), 14.7 (13.7). Sheets: `review/reduce/`; game run with both installed models: `../mm8_m620_opus/review/reduce/installed_both.png`.
