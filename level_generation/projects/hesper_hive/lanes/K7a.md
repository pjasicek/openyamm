# Lane K7a: Kreegan-body creatures (Pit Lord, Ossuary Tyrant, Sin-Harvester)

Owner: a Claude agent of the map-1 program (MAP1_PLAN.md, lane K7 split). Project:
`level_generation/creatures/hh_kreegan_lords_claude/` (one project for the three; the prop kit of lane K6 copied into
`scripts/` for the Meshy add-ons; Meshy lease `hesper:hh_kreegan_lords`, owner K7a, budget 800, token in `work/LEASE.txt`).

Route (DECISIONS H-3, H-47, H-56; memory: every Kreegan caste is the MM6 Demon body with add-ons, scale and ramps):
the body is the installed Kreegan rig (`assets_source/worlds/hesper/models/hh_drudge.glb`: LOD0-3, shadow LODs,
HSD region mask). New per creature: tier ramps (material variants), clips retargeted onto the same rig (the rig's
bones are the humanoid set's `B_*` skeleton, so the set's 2Hand Axe clips map one to one), sockets, and rigid
attachments made by Meshy from Codex HD masters (horns, plates, scythe, bone armour, mantle, blades, grafts).

## State

2026-11-25: done. Three creatures built, installed in `output/hesper_hive/root`, seen in game on a scratch root.
Lease released. Waiting for K10 to merge `binding.yml` and `monsters_proposal.yml`.

## Done

| Creature | Models | Meshy | Notes |
| --- | --- | ---: | --- |
| Pit Lord A/B/C | `hh_pitlord.glb` (skins pl_a/b/c) + horns, pauldrons, bracers, greaves, bone scythe | 75 | 10 PL_* clips from the 2Hand Axe set; sweep impact 0.729 |
| Ossuary Tyrant | same body (skin ty) + skull helm, ribcage, bone pauldrons/bracers/greaves, vertebra scythe | 90 | `charge_strike` = PL_Strike (blow 1.167), `frenzy` = PL_Roar |
| Sin-Harvester | `hh_harvester.glb` (four arms, skin hv) + crown, mantle, tool belt, two surgical blades; grafts 1/2 as held items | 90 | HV_Cast release 0.87 from Socket_Palm_R; grafts via evt.AttachActorItem on Socket_Graft1/2 |

Project README: [hh_kreegan_lords_claude](../../../creatures/hh_kreegan_lords_claude/README.md). Native captures:
[outside/inside](../../../creatures/hh_kreegan_lords_claude/review/ingame/native-outside-inside.jpg),
[close-ups](../../../creatures/hh_kreegan_lords_claude/review/ingame/closeups_outside.jpg). Clip sheets:
[Pit Lord](../../../creatures/hh_kreegan_lords_claude/review/pitlord_clips_sheet.png),
[Harvester](../../../creatures/hh_kreegan_lords_claude/review/harvester_clips_sheet.png),
[Tyrant strike](../../../creatures/hh_kreegan_lords_claude/review/tyrant_fit_strike.png). Meshy 255 credits (17 parts).

## Next

- K10: merge `binding.yml` (actors.yml) and `monsters_proposal.yml` (rows, block ids, the Tyrant's charge numbers).
- W/K10: the Sin-Harvester behaviour attaches `hh_harvester_graft1.glb` / `graft2.glb` at 2/3 and 1/3 health.
- Optional: per-tier tints on the Pit Lord add-ons; a viewer and a shared-gate pass on the attachments; the
  Harvester's lower-arm crossing in HV_Attack.

## Requests

- K10: rows and bindings above. Monster heights at the proposed scales: Pit Lord 300/319/338, Tyrant 378,
  Sin-Harvester 263 game units.

## Log

- 2026-11-25: project `hh_kreegan_lords_claude`, lease claimed (budget 800). Codex masters for the three creatures and
  17 parts. Smart Topology: 10 parts (50 credits).
- 2026-11-25: 17 parts painted and fitted (255 credits); bodies from two forks; tiers; 26 models installed;
  native captures on a scratch root; lease released.
