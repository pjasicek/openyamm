# Lane BL: boss kill items as corpse loot (DECISIONS H-106, 2026-11-28)

The user: "after killing her I still get the loot from killing her under cursor? very likely the guaranteed loot like
e.g. the implants or whatever should be from the scene yml or something, like e.g. check how mm8 garrote gorge jerick
whistlebone has guaranteed loot. we dont need to hack it."

## MM8's mechanism

- `assets_dev/worlds/mm8/maps/out05.scene.yml` actor 3 (npc 38 Jeric Whistlebone, unique name 2, group 24):
  `carried_item_id: 540` (Sword of Whistlebone). No Lua gives it; out05.lua only sets QBit 200 when unique actor 2 dies.
- Engine: the scene's `carried_item_id` (Indoor/OutdoorSceneYml) is the actor's item. At the corpse it is a guaranteed
  item (`IndoorWorldRuntime::mapActorGuaranteedItemIds`, `addGuaranteedCorpseItems`): it replaces the rolled items
  (gold stays); an actor without a corpse drops it where it dies. Map Studio writes it from `carries: <item>` on an
  objects.yml monster (sketch.yml actor outdoors, number only).
- Other examples: about 40 placed actors in MM6-MM8 and Xeen scenes (grep `carried_item_id: [1-9]`), e.g. MM6 6d02,
  6d12, pyramid; MM7 7d06 (the captain's Longbow 845), 7d33 (six of 806), 7out01; MM8 d06 (619), d12, out07 (661).
- Refill: Garrote Gorge refills every 336 days (map_stats "Refil Days"). MM8 reloads the map's original state, so
  Jerick stands again with a new sword; OpenYAMM's refill (GameApplication, `timedMapRespawnDue`) builds the map delta
  fresh from the scene the same way (only `respawns_on_refill: false` actors, MM9's ShouldRepopulate 0, are kept).

## What moved

- Scene items (`carries:` in each map's gen.py, regenerated objects.yml/sketch.yml: only those lines change):
  D03 Custodian 867, D04 Brood Mother 11401 (D05's carries none), D06 Gullet Maw 11406, D07 Ossuary Tyrant 11407,
  D08 Forgemaster 11400, D10 Conductor 11408, D12 Mraal 11413 and Xith 11412 (`LORD_CARRIES`), D13 Hierarch 11410,
  Vharakesh Vreth 11407 (`CARRIES`). Backups: output/hesper_hive/BL/orig/.
- directives.yml: those entries' `items` became `carried` (documents the scene item; Lua pays none; the Lantern's
  line still names an implant among it). build_world.py: `carried` resolved and written to hesper_data.lua; refused on
  an entry no kill completes, and an item may not be both carried and paid.
- The Crucible Mother's four Embers: a scene actor holds one item, so Douse the Crucible keeps `items` and
  hesper_common.lua `pay()` puts a kill-completed entry's items into the killed boss's corpse (evt.AddMonsterLoot,
  lane IL's call; `bossKilled` passes the actor index through `Hesper.complete(key, actorIndex)`); with no actor
  (a replay, an emptied corpse) they are given. No D01 source change (lane CM's map).
- Unchanged: QBits, gold, experience; the Derelict armoury's Blaster (no kill), the Archive lectern and vault.
- Guide (tools/hesper_site): `paid_items()` reads `items` + `carried`; the story text says the items lie in the corpse.

## Refill and once-only

Hesper's H-79 already keeps a boss whose Directive or kill bit is set hidden after a refill (Hesper.keepDead), so a
refilled boss never dies again and its scene item is had once; no new guard. Difference from MM8: there Jerick comes
back with a second sword. A boss corpse not looted before its map refills (672 days) loses its item, as any corpse.
If that should change: scene `respawns_on_refill: false` on the bosses (engine reads it; Map Studio does not write it
yet, and a kept corpse's looted state would need checking).

## Tests

- New `tests/bl_boss_corpse_loot.yml`: D04's Brood Mother killed, nothing on the cursor or in the packs, the line names
  the Graft, her corpse looted gives one; D01's Mother's corpse gives the four Embers; after 673 days D04's Brood
  Mother is back hidden.
- `tests/ki3_implant_sources.yml` rewritten: every placed boss killed in its own map and its corpse looted; spawned
  copies pay nothing; High Pyre once; vault once; the GiveItem/AddMonsterLoot paths.
- `tests/slice_route.yml` (D01 Embers, D03 Custodian's rifle) and `maps/d01/playtest.yml` loot the corpse;
  `tools/gen_campaign.py` rerun (only D01's lines change in campaign_route.yml).

## Log

- 08:35 sources edited under the map locks; 08:39-08:40 stage builds (output/hesper_hive/BL/stage): BLVs identical
  but D06's (today's oymap; seams FAIL 0 both, audit same doors and sectors, 77 findings both).
- 08:5x lane FN's line (D04, D06, D07, D08, D10, D12, D13 liquid depths) came after BL's edits; FN builds those seven
  with BL's `carries` in its sources. BL bakes and installs D03 and Vharakesh only and installs the world Lua after FN.
- 09:13 D03 baked, 09:38:28 D03 installed (BL/install.sh, world_install.lock + map lock); stale_bakes --check: only
  hh_cinder and hh_kreegfall, stale from another lane's hh_gate_ring.glb (not BL's).
- Stage tests (output/hesper_hive/ES/BL_try1, BL_try3, BL_pieces): bl_boss_corpse_loot, ki3_implant_sources,
  slice_route, d01 and d03 playtests, actor_prop_overlap: all pass.
- 09:58 `finish.sh` started (detached): Vharakesh install after its bake (heavy queue blocked on memory: 29 GB
  available, a 16 GB bake needs 40), then the two Lua files after FN's seven maps, then stale_bakes and the two BL
  scenarios on the shared root (ES/BL_final). Still to run after that: the full Hesper suite and both campaign routes.
- Old saves: a kept indoor map state (same layout identity: D03 now) keeps its boss's old carried_item_id 0, so a save
  that visited D03 before 09:38 with the Custodian alive gets no rifle from him once the Lua lands. FN's rebuilt maps
  and CM's D01 reset their saved states (new identity). A fix would be refreshing living placed actors' carried items
  from the map when a kept state is entered (an engine migration; not done).
- 09:59 (orchestrator): Vharakesh build/bake dropped (EN owns it, with PF's new sizes; BL's `carries` stays in
  gen.py); finish.sh stopped; world Lua installed 09:59:32 (two files, copy and rename, world_install.lock). Gap until
  FN's seven maps and EN's Vharakesh land: those bosses' implants are in no corpse.
- Old saves (orchestrator: acceptable, no migration): a save that visited D03 before 09:38 with the Custodian alive
  keeps his old state without the rifle, and the Lua no longer pays it.
- Still to do: the Hesper suite on assets_dev once FN and EN have installed.
