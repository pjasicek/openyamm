# hh_gullet_maw_claude: the Gullet Maw (D06 boss) and the Ganglion (its four shield links)

Lane K7b sub-agent `K7b-maw` (Hesper map 1, `level_generation/projects/hesper_hive/lanes/K7b_brief.md`).
Plan: `level_generation/projects/hesper_hive/maps/d06/PLAN.md` (room 12 The Stomach; rooms 14/18/20/24 nerve nodes;
"Monsters", "The boss: the Gullet Maw, step by step"). Identity `hesper:hh_gullet_maw`, Meshy workspace budget 300.
Lease (released at the end of 2026-11-25; token was): `6eb046bc7bfa4854b928719e596c5899` (also in
`creature_3d_progress.json` `lease_token`). Scratch: `output/hesper_hive/K7b/gullet_maw/`.

## Models

| Model | Descriptor (proposed) | Route | Budget |
| --- | --- | --- | --- |
| `hh_gullet_maw.glb` | `HH Gullet Maw` | Codex masters -> Meshy Smart Topology -> own rig (body pulse, iris petals, tentacle chains), procedural clips | ~12-15k tris |
| `hh_ganglion.glb` | `HH Ganglion` | Codex masters -> Meshy Smart Topology -> simple rig (knot pulse, cords), procedural clips | ~3-5k tris |

## State

2026-11-25: both models built, painted, LODded, installed into `output/hesper_hive/root` and bound (`binding.yml`);
viewer checks pass; in-game `model spawn` captures in New Sorpigal. No monster rows yet (K10: `proposal_monsters.yml`).
Meshy: 30 credits (2 Smart Topology x 5, 2 retextures x 10; one rejected request, 0 credits).

## Steps done

1. **HD masters** (Codex, `references_hd/<maw|ganglion>/`, briefs `CODEX_BRIEF.md`, sha256 in the progress JSON).
   Inputs: concept crops `source/gullet_iris_crop.png`, `source/ring_crop.png` (d06_c), `source/concept_lineup.png`.
   Maw: squat heart-mass, lamprey iris mouth with three rings of bone teeth and a glowing spiral throat, six clawed
   chitin-banded tentacles splayed round the mouth, rooted flesh base, three aorta tubes. Ganglion: violet-magenta knot
   in chitin clamps with bone spikes, braided stalk, star of roots, five cords with cut tops.
2. **Smart Topology** (`requests/maw_st_v2.json` 15k: 14,676 tris, main body + throat cone + 259 teeth/spikes;
   `maw_st_v1` was rejected by the API, target above 15k, 0 credits. `requests/ganglion_st_v1.json` 6k: 6,020 tris,
   18 pieces). Meshy put the mouth ring and the six tentacles in one plane ahead of the body sphere (a spoked wheel):
   kept, the clips curl them toward the party.
3. **Build scripts**: `scripts/maw_build.py` (size, ownership weights, chains, procedural clips; numbers in its
   docstring), `scripts/ganglion_build.py`, `scripts/uv.py` (uv_atlas defaults + upload + AO), `scripts/compose.py`
   (maps, region mask, emission mask, ramps), `scripts/export.py` (dead copy of the glowing piece, clips),
   `scripts/runtime.sh` (prepare, LOD1, skins, emission, lod_repair far LODs), `scripts/viewer.py`.
4. **Rig and clips (30 fps, procedural).** Maw (`work/maw_rig.blend`): 38 bones: Root, Body (heart pulse, sag),
   Mouth (iris dilate by x/z scale), Throat (heave), GlowOn/GlowOff (throat glow swap), Socket_Mouth (spit), six
   tentacle chains of five bones (joints traced from the front-plane surface, `work/maw_rig.json`). Weights by
   ownership (tentacle k owns vertices near its chain outside the mouth, blend over the outer half of each segment,
   mouth annulus on Mouth, throat cone on GlowOn, body on Body blending into Root at the base, loose pieces copy the
   nearest main vertex); 0 unweighted. Clips Standing 3.0 (two lub-dub beats, mouth breath, travelling tentacle
   sway), Attack 1.6 (rear back, lash at 0.70 s, tips reach 4.3 m ahead of the origin), Spit 1.4 (gape, heave,
   release 0.75 s), Hit 0.7, Fidget 2.4 (tentacles curl in turn, chewing), Swallow 2.0 (iris clenches, throat pulls
   in, body convulses, tentacles snap inward), Death 2.6 (spasm, sag, limp tentacles, mouth gapes, glow swap
   0.5-1.6 s), Dead 1.0. Floor rule per tentacle joint (radius + claw margin): lowest point -0.6 units in every
   clip (root folds; tolerance 2.5). Ganglion (`work/ganglion_rig.blend`): Root, Knot (pulse, wobble, shrivel),
   KnotLive/KnotDead; reduced 6,020 -> 3,731 tris; knot band 1.45-2.80 m (centre ~2.1 m), cords to 5.3-5.9 m; clips
   Standing 3.0, Fidget 2.4, Hit 0.7, Death 2.6 (glow swap at 0.55-0.62 s, shrivels), Dead 1.0; lowest 0.0.
5. **UVs** (`uv_atlas.py` defaults, PartUV + sparrow, mouth 1.4x / throat 1.5x / knot 1.4x denser):
   Maw atlas 74.1 %, spread 1.40 (dense mouth), stretch p90 1.12, fragments 13.2 % of the surface, all on the 259
   loose teeth/spikes/plates (0.0 % on the body; loose pieces are a mesh property, excepted by the pass);
   Ganglion atlas 69.9 %, spread 1.45 (dense knot), stretch p90 1.20, fragments 0.0 %.
6. **Paint** (meshy-7 4K on our UVs, masters 01/03/02/04), `scripts/compose.py`: 4K -> 2K once, gentle grade with
   rest AO (reach 0.15 m Maw, 0.06 m Ganglion), normal and ORM 1K, RGB region mask (R flesh, G purple chitin/veins,
   B bone) and ramps for the Maw's two skins (`hh_gullet_maw` boss fits the paint: mean 7.0 / 2.5 / 4.7 levels for
   flesh/chitin/bone; `hh_gullet_maw_b` "gorged": bruised violet flesh, green-black chitin, yellowed bone), emission
   mask on the glowing piece (Maw throat 3.8 % of the atlas, red-orange [1, .16, .04] x2, pulse .25 / 1.5 s;
   Ganglion knot, violet [.7, .18, 1] x2.5, pulse .3 / 1.2 s), gutter fill last.
7. **Export / runtime** (`scripts/finish.sh` = export.py + runtime.sh): dark non-emissive copy of the glowing piece
   (DeadThroat 212 / DeadKnot 364 triangles, 0.6 % inside the live piece, material base factor darkened) on the
   glow-off bone; LOD triangles Maw 14,888 / 7,412 / 2,506 / 711 -> far LODs replaced by lod_repair (accepted
   r25_12: LOD2 outline 2.2 % colour 9.6, LOD3 2.4 % / 7.6); Ganglion 4,095 / 2,046 -> lod_repair r35_20 (LOD2
   5.7 % / 15.8, LOD3 7.2 % / 10.9). `scripts/fix_winding.py` turned 10 inside-out Meshy spikes the right way
   (0 inverted closed parts after). Installed with `tools/install_model.py --world hesper --root
   output/hesper_hive/root`: `assets_source/worlds/hesper/models/hh_gullet_maw.glb`, `hh_ganglion.glb`.
8. **Look patch after the first in-game capture** (`scripts/patch_look.py` on the exports, then reinstall; pre-patch
   copies `work/*_prelook.glb`): the paint read salmon in daylight, so the boss ramps darken the paint's own hues
   (flesh x0.55, chitin x0.75, bone x0.9 linear; fit mean 5.4 / 2.2 / 4.5 levels) and the gorged skin is darker too;
   throat emission [1, .24, .06]; the Ganglion's knot read white-pink, so its emission is [.62, .12, .95] and its
   flesh baseColorFactor .66/.60/.64 (dead knot .30/.20/.27). `compose.py` holds the same targets, so a rerun of the
   chain reproduces them.
9. **In-game** (`scripts/ingame.py`, `model spawn` through the Hesper root, a Kreegan Drudge 198 units for scale;
   model yaw = actor yaw - pi/2, as `yaw_offset` in the binding): `review/ingame/run3/` New Sorpigal daylight (standing,
   attack, spit, swallow, death, dead), `review/ingame/run4_inside/` Agar's Laboratory (dark room: throat glow, glow
   ring while it goes out, dark corpse mouth). run1 had the facing wrong (fixed), run2 is before the look patch.
10. **Rows** (lanes KD/K10 added them while this ran): `ganglia` family, 10120 `HH Ganglion A` (the four ganglia)
   and 10129 `HH Gullet Maw`. `binding.yml` binds exactly those descriptors; their KD stand-ins were removed from
   `hh_standins_kd/make_binding.py` (re-run) and `build.py` passes with no warning for either. In
   `world/source/monsters.yml` only this family's model notes and sizes changed: Ganglion height 140 -> 512 (radius
   80), Maw 400/200 -> 560/280. `proposal_monsters.yml` is kept only for the notes K10 may still want (anchored,
   spit as attack1 missile vs attack2, the 4 x 25 % remark); the rows themselves exist.
11. **Actors in game** (`scripts/ingame_actors.py`, `actor`/Lua summons of 10120 + 10129): the bound skins render
   (`review/ingame/run5_actors`, `run8_hostile`); a forced Ward shield (`actor shield last 4000`) draws the orange
   shell over the whole skinned Maw, tentacles included, and absorbs hits (`run8_hostile/03-04`). **Screenshot tours
   pause the world**: `GameApplication.cpp` (~16904) skips `updateGameplay` and `updateWorld` while a tour shot is
   Settling or WaitingForCapture, so in a tour no actor ever advances to Dying/Dead after a kill (lethal `actor
   damage` and `evt.KillMapActor` both, `run9_deaths`) and the shield link never updates (the Maw's shield reads 0,
   not yet created before its first hit). Death and Dead were therefore checked with `model spawn` + `model play`
   scrubs (`run3`, `run4_inside`); the link itself needs a headless scenario or an input tour (gameplay runs there).
12. **Viewer**: `review/viewer/` (Maw, two skins, 8 clips) and `review/viewer_ganglion/` (5 clips);
   `check_viewer.mjs` 16 and 5 combinations, no console errors. Shots: `review/shots/`.

## Requests (for K10)

1. **Monster rows** exist (10120 `HH Ganglion A`, 10129 `HH Gullet Maw`, family `ganglia` in the hive faction).
   Sizes set to the models (above). Suggestions only: `modifiers: [anchored]` on both (the Maw stands half in a wall);
   the Ganglion row has `fly: Y` (the model stands on the floor with its cords in the ceiling, so `fly: N` is closer);
   the Maw's melee is `type: Body` (tentacles; Phys would read better) with the spit as `attack2` Water 35 %.
2. **Shield link** (rows as they are: Ganglion `link: {radius 4096, regen_multiplier 2, drop_on_death}`, Maw
   `{shield 4000, grade Ward, requires_link}`): the model draws the Ward shell correctly; the link itself could not be
   seen in a screenshot tour (tours pause the world). Please prove it in a headless scenario (`spawn_actor` both,
   `actor_visible: {shield_raised: true}`, kill a ganglion, `shield_raised: false`, then raised again). The plan's
   "4 x 25 %" is not expressible today (`requires_link` is all-or-nothing); a per-source share would be engine work
   in `GameplayActorShields::updateLinks`.
3. **Swallow** (`binding.yml` `script_clips: {swallow: Swallow}`, clip 2.0 s): the map's `evt:ganglion_<k>_dead`
   sets a QBit per ganglion (proposal 120201-120204; K10 picks the bits), and a behaviour on the Maw plays the clip:
   ```lua
   -- worlds/hesper/behaviors/gullet_maw.lua  (behaviors.yml: hesper/gullet_maw -> monster 10129)
   local BITS = {120201, 120202, 120203, 120204}
   local function cut(self) local n = 0 for _, b in ipairs(BITS) do if self:qbit(b) then n = n + 1 end end return n end
   return Behavior.define{
     think_interval = 0.5,
     onStart = function(self, s) s.cut = cut(self) end,
     onLoad = function(self, s) s.cut = cut(self) end,
     onThink = function(self, s)
       local n = cut(self)
       if n > (s.cut or 0) then s.cut = n; self:perform{clip = 'swallow', seconds = 2.0} end
     end,
   }
   ```
4. **Lights**: the throat light (KD/plan: height 160, [255, 40, 30]) sits at the mouth centre, model (0.05, -1.36,
   2.84) m = 284 units up and 136 units ahead of the actor origin; the Ganglion knot centre is about 213 units up.
5. **Death glow**: both models put out their own glow at death (a dark copy of the throat cone / knot swaps in by
   scale at 0.5-1.6 s of Death); the map's point lights still need the plan's `evt` to switch off.

## Resume

- Rebuild chain: `scripts/bl.sh chain.py maw_build.py <meshy glb> ::: uv.py ...` (never re-run uv.py on a painted
  layout), `scripts/compose.py maw|ganglion <paint job>`, `tools/slot.sh 16 scripts/finish.sh maw|ganglion`
  (export + runtime), copy `lod_repair_claude/work/k7b_<stem>/<stem>/<chosen>.glb`, `scripts/fix_winding.py`,
  `scripts/patch_look.py`, `tools/install_model.py ... --world hesper --root output/hesper_hive/root`,
  `scripts/viewer.py maw|ganglion`, `scripts/ingame.py <run> -1.5708 [x inside]`.
- Open: the shield link and Swallow need K10's behaviour/rows checked in a scenario (tours pause the world).

`scripts/bl.sh <script.py> [args]` runs a project Blender script in a Hesper 16 GB slot under the lease.
