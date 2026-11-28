# Lane K7b: Creepmire creatures (map 1)

Owner: a Claude agent of the map-1 program (MAP1_PLAN.md), lead of three production sub-agents. Scope (H-47, H-52,
H-54; plans `maps/d04/PLAN.md`, `maps/d06/PLAN.md`, `maps/d07/PLAN.md`):

| Creature | Route (H-47) | Project | Descriptors |
| --- | --- | --- | --- |
| Brood A/B/C (+ D keeper) | **new** (Meshy Smart Topology from Codex masters, own rig, procedural clips) | `creatures/hh_brood_claude/` | `HH Brood A/B/C/D` (monsters.yml block 10080, KD rows) |
| Brood Mother (boss) | stand-in: the new Brood scaled with an egg-sac attachment | `creatures/hh_brood_claude/` | `HH Brood Mother` (10089) |
| Egg cluster | new stationary actor (hatch clip, burst death), as the outdoor pods (H-5, H-52) | `creatures/hh_brood_claude/` | `HH Egg Cluster A` (block 10100) |
| Gullet Maw (boss) | **new** (Meshy, tentacles, shield state) | `creatures/hh_gullet_maw_claude/` | proposed `HH Gullet Maw` |
| Ganglion x4 | new stationary actors, the Maw's shield links | `creatures/hh_gullet_maw_claude/` | proposed `HH Ganglion` |
| Bile Bloat A/B/C (+ The Swollen) | new (no old model exists; Meshy, float clips, poison burst on death) | `creatures/hh_bile_bloat_claude/` | proposed `HH Bile Bloat A/B/C` |
| Gloamer A/B/C | stand-in: old `hes_gloamer_codex` re-UVed and repainted (H-4 route) | `creatures/hh_gloamer_claude/` | proposed `HH Gloamer A/B/C` |
| Acid crawlers A/B/C | stand-in: old `hes_crawler_claude` re-UVed and repainted (H-4 route) | `creatures/hh_crawler_claude/` | `HH Crawler A/B/C` (block 10090, KD rows) |

Meshy budget 1,000 credits for the lane (workspace leases per project: brood 350, gullet maw 300, bile bloat 150,
gloamer + crawler 100 each). K7a shares Meshy: one submission at a time per project, no bursts.

## State

2026-11-25: production and the decider fixes (H-61, H-62, H-66) done. Every creature in scope is installed in `output/hesper_hive/root`, bound in its
project's `binding.yml` to the monsters.yml rows (KD stand-ins removed; build.py clean for them) and photographed in
game. Meshy: 125 of 1,000 credits (16 jobs in SPENDING.md); all workspace leases released. Open: K10's behaviours
(egg hatch, Bloat poison cloud, Maw swallow, shield-link scenario) and a live death check in a running game.

## Done

- Common sub-agent brief: [K7b_brief.md](K7b_brief.md). Wave 1 running: K7b-brood (Brood, Brood Mother, egg cluster),
  K7b-maw (Gullet Maw, Ganglion), K7b-rework (Gloamer, acid crawlers).

- **Gloamer A/B/C** (stand-in, 10 credits): installed `hh_gloamer.glb`, `hh_gloamer_sac.glb`; bound to K10's
  `gloamers` rows (block 10130); layout 46.5/56.3 % -> 67.9 % (runtime body 60.2 %: the sac's share is painted then
  resampled; can be enlarged with no credits), clips identical to the old keys, winding 0, floor OK, far LODs r25_12.
  [In-game sheet](../../../creatures/hh_gloamer_claude/review/ingame/sheet.jpg).
- **Acid crawlers A/B/C** (stand-in, 10 credits): installed `hh_crawler.glb`, `hh_crawler_pods.glb`,
  `hh_crawler_sacs_{f,m,r}.glb`; layout 47.3 % -> 73.0 % (runtime 65.0 %, spread 1.21, fragments 0.2 %, stretch 1.22);
  rows 10090-10092 height/radius set to the real bodies; KD stand-ins removed.
  [In-game sheet](../../../creatures/hh_crawler_claude/review/ingame/sheet.jpg) (camera too close; K7b-bloat retakes it).
- Rework decisions taken (cheaper to undo): masters are Codex paint-overs of clay renders of the actual meshes (old
  masters no longer matched them); the Gloamer's 1K body + 1K head sets merged into one 2K set; attachments painted in
  the body layout and copied to their own 512 px maps.

- **Brood A/B/C/D** (new, `hh_brood.glb`, 31 bones, 5 skins: A ember, B yellow-hot, C sickly green, D acid): LODs
  6,958/3,477/1,240/397; atlas 69.8 %, spread 1.21 (head 1.6x), fragments 0.7 %, stretch 1.22; winding 0; feet planted;
  floor audit OK; viewer 45 switches 0 errors. Known: rear lower legs part up to 13.8 mm at full running stride; two
  shoulder spikes 4-6 mm off the body (Meshy geometry); Attack/Spit/Hit lowest point up to 2.5 cm above the floor.
- **Brood Mother** (stand-in: Brood x3 + `hh_brood_eggsac.glb` 2,400 tris, atlas 77.9 %, pulsing; own skin).
- **Egg cluster** (new, `hh_egg_cluster_actor.glb`: clutch 3,197 tris 69.7 %, burst husk 3,200 tris 72.9 %; clips
  Standing, Fidget, `hatch` 2.4 s (shells split at 0.70 s), Hit, Death (husk swap), Dead). The husk was not seen in game:
  the tour's kills left every stationary actor (lane M's pod too) in its living pose, so check how the engine plays
  Death on stationary rows before calling it done.
- Brood family credits 60 (4 Smart Topology, 4 paints). [Gallery](../../../creatures/hh_brood_claude/review/gallery.jpg),
  [in game outside](../../../creatures/hh_brood_claude/review/ingame/outside_sheet.jpg),
  [inside](../../../creatures/hh_brood_claude/review/ingame/inside_sheet.jpg). Rows 10080-10083, 10089, 10100 bound;
  KD stand-ins removed.

- **Gullet Maw** (new boss, `hh_gullet_maw.glb`, 14,888 tris, 38 bones, six 5-bone tentacles, reach ~4.3 m at the
  0.70 s impact; clips Standing, Attack, Spit (release 0.75 s), Hit, Fidget, `swallow` 2.0 s, Death, Dead; skins boss
  and "gorged"; throat glow swaps to a dark copy in Death): atlas 74.1 %, spread 1.40 (mouth denser), stretch 1.12,
  small islands 13.2 % (all on 259 loose teeth/spikes, 0 % on the body), lowest point -0.6 units, winding 0, far LODs
  r25_12, viewer 16 combinations clean. Bound to row 10129 (height 560, radius 280).
- **Ganglion** (new, `hh_ganglion.glb`, 4,095 tris; knot 1.45-2.8 m, cords to 5.3-5.9 m; Standing, Hit, Fidget,
  Death (glow out), Dead): atlas 69.9 %, spread 1.45, stretch 1.20, winding 0, far LODs r35_20. Bound to row 10120
  (height 512). Maw + ganglion credits 30.
  [Viewer sheet](../../../../output/hesper_hive/K7b/gullet_maw/viewer_sheet.png),
  [in game](../../../../output/hesper_hive/K7b/gullet_maw/ingame_run4.png). Death checked by `model scrub` only; the
  detached-parts audit did not finish (visual check only).

- **Bile Bloat A/B/C** (new, `hh_bile_bloat.glb`, 8,548 tris, 63-bone floating rig, tentacle chains; clips Standing,
  Walking/Running drift, Lash (hit 0.55 s), Squirt (release 0.50 s), Hit, Fidget, Death (swells, bursts at 0.30 s,
  shards shrink, flat husk, glow off), Dead; skins A/B/C + The Swollen): atlas 78.6 %, spread 1.15, fragments 0.1 %,
  stretch 1.2; lowest living point -1.8 units, corpse -0.4; winding 0; far LODs accepted; viewer 36 combinations clean.
  Bound to rows 10110-10112 (heights 190/213/238). 15 credits.
  [Tiers in game](../../../creatures/hh_bile_bloat_claude/review/ingame/tiers_sheet.jpg),
  [burst](../../../creatures/hh_bile_bloat_claude/review/ingame/live_burst_sheet.jpg). Crawler retake:
  [sheet_v2](../../../creatures/hh_crawler_claude/review/ingame/sheet_v2.jpg).

## Next

- Decider fixes (H-61, H-62, H-66) done 2026-11-25 (below). Was: K7b-brood-fix (weaker sickly yellow-green only on Brood
  C/D/Mother/eggs, less vein glow on D and the Mother; a bigger egg sac that reads first from the front) and
  K7b-gloamer-fix (body charts enlarged into the sac's freed space, paint resampled, runtime atlas >= 65 %).
  Behaviours and the live kill check are K10's (H-64, H-65, H-66).
- H-61/H-62 done (no credits): weaker sickly yellow-green kept only on Brood C/D/Mother/egg clusters, D and Mother
  vein glow cut to the cracks; the Mother's egg sac enlarged (1.5 m, rising 38 degrees over and beside the thorax, the
  whole membrane glowing ember) and reads first from the front. Body installed only through
  `tools/kc_apply.py` so KC's H-77 tiers hold (A bruise-violet, B violet-black, C pale mauve with bile, D bone, the
  Mother violet with a bone carapace; checked in game, build-hesper 18:16, 0 model load failures); `hh_brood_eggsac.glb`
  and `hh_egg_cluster_actor.glb` re-installed with `install_model.py --root`.
  [Before/after](../../../creatures/hh_brood_claude/review/ingame/h61_h62_before_after.jpg),
  [outside](../../../creatures/hh_brood_claude/review/ingame/outside_sheet_v2.jpg),
  [inside](../../../creatures/hh_brood_claude/review/ingame/inside_sheet_v2.jpg).
  Glow coverage on D/Mother 3.0 % -> 0.7 %; egg glow [165, 190, 85] x1.3. Sac clears legs >= 0.27 m and scythes
  >= 0.63 m in every key; dead sac rests at 0; Mother row height 420 -> 540 to cover the sac.
  Rule for later Brood installs: export, `scripts/sac_death_keys.py` (chain5/chain6 do it), then `kc_apply.py`, then
  install (a plain install puts the tiers back to red).
- H-66 done: Gloamer body charts scaled as one rigid similarity (x1.0733, head 1.8x ratio kept) into the sac's freed
  space, paint and every derived map resampled (no credits): runtime atlas 60.2 -> 69.4 %, spread 1.20, fragments
  0.2 %, stretch 1.20; far LODs r25_12 re-run; winding 0; clips unchanged. Re-installed `hh_gloamer.glb`.
  [Before/after](../../../creatures/hh_gloamer_claude/review/h66_before_after.jpg),
  [in game](../../../creatures/hh_gloamer_claude/review/ingame/sheet_v2.jpg). The 15:42 logout only killed the capture.

- K10 lands the behaviours below; then a live kill check (desktop input tour) of the egg-cluster husk, the Bloat cloud,
  the ganglion deaths and the Maw's shield link.
- Optional, free: enlarge the Gloamer body charts into the sac's freed space (runtime 60.2 % -> 65 %+) and resample
  the existing paint. Optional: a dedicated Brood Mother body if the scaled Brood does not read as a queen.
- STATUS.md stand-in rows once installed; collect DECIDE items into DECISIONS via the orchestrator.

## Stand-ins (H-47; also logged in STATUS.md when installed)

- Brood Mother: the new Brood x3 with an egg-sac attachment and its own skin.
- Gloamer A/B/C and acid crawlers A/B/C: old models re-UVed and repainted (H-4 route), meshes, rigs and clips kept.
- Everything else is new: Brood A-D, egg cluster, Gullet Maw, Ganglion, Bile Bloat (no old Bloat model existed).

## Decisions taken by the sub-agents (cheaper to undo; for the orchestrator's DECISIONS rows)

- Brood design (no concept existed): eyeless insectoid, four legs, two bone scythes, segmented abdomen (shortened to
  0.72 of Meshy's return); tier looks A ember, B yellow-hot, C sickly green, D acid, Mother crimson/black + acid green.
- Gullet Maw boss skin darkened (flesh x0.55; read salmon in daylight); second skin "gorged".
- Bile Bloat melee = tentacle lash, ranged = bile squirt.
- Reworks: masters painted over clay renders of the actual meshes; Gloamer body + head merged into one 2K set.

## Requests

- K10: Bile Bloat behaviour `bile_bloat.lua` (onDeath: the existing toxic-cloud effect at scale 3; Body damage to the
  party within 384 through map events 64131-64134 registered in `hesper_common.lua`; exact Lua and data in
  `creatures/hh_bile_bloat_claude/README.md`). The engine's `death_effect` has no poison option; a greener, wider cloud
  would be a new effect. The Swollen's row proposal (id 10119, L80, x2.5 skin bound) is in that project's
  `proposal_monsters.yml`; its placement is open (suggested: D06 Gall Bladder or D07 Rib Cathedral tar).

- K10: egg-cluster behaviour (play `hatch` and summon two Brood 10080 every 12 s while the party is in the nest; Lua
  proposal in `creatures/hh_brood_claude/README.md`), a burst effect on its death, a sickly-green acid look for the
  Brood D / Mother Water missile.
- K10: a headless scenario for the Maw's shield link (raised beside a living Ganglion, gone when all die); the plan's
  "4 x 25 %" is engine work, the current link is all-or-nothing. Behaviour on 10129 that performs `swallow` on each
  ganglion death (Lua in `creatures/hh_gullet_maw_claude/README.md`); `anchored` on both rows, `fly: N` on the Ganglion.
- KD: the Maw's throat light sits 284 units up and 136 ahead of its origin.
- (Resolved, no request) Killed actors staying in their living pose was the screenshot tour itself: while a tour
  shot is settling or waiting, `GameApplication` skips `updateGameplay` and pauses the world (about line 16904), so
  no actor reaches Dying/Dead and shield links do not update. Live deaths need a desktop input tour
  (`debug.menu_input_tour_path`) or a headless scenario; `model spawn` + `model play/scrub` do animate in tours.
  `evt.KillMapActor` works indoors only.
- K10: monster rows for `HH Gloamer`, `HH Bile Bloat`, `HH Ganglion`, `HH Gullet Maw` (not in monsters.yml yet); the
  projects' `binding.yml` fragments carry the actors.yml rows. KD stand-ins for Brood, crawlers and eggs are dropped
  from `creatures/hh_standins_kd/make_binding.py` as each real binding lands (that file says K7 does it).

## Log

- 2026-11-25: read plans, H-47/H-52/H-54, playbooks, slice-1 C1/C2 routes; old models found: `hes_gloamer_codex`,
  `hes_crawler_claude` (+ pods, sacs), `hes_brood_mother_codex` (not used: H-47 says scaled Brood), `hes_egg_cluster`,
  `hes_ganglion` (one-bone deflate props from a decoration mound; too crude for D04/D06 targets). No Bile Bloat model
  exists anywhere, so the Bloat is new (concept `s01_creatures.png`, the floating sac).
