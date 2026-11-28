# Lane V-C1: map-2 new creatures (the Hive Queen and her egg sacs; the Hellwyrm family)

Owner: a Claude agent of the map-2 program (MAP2_PLAN.md), lead of two production sub-agents (as K7b). Rules:
MAP1_PLAN.md and MAP2_PLAN.md, the K7b sub-agent brief [K7b_brief.md](K7b_brief.md) (it applies to these agents
unchanged except where this file says otherwise), H-47, H-72..H-77, `maps/MAP2_CREATURES.md`, `maps/d09/PLAN.md` and
`maps/d14/PLAN.md` (the fights).

| Creature | Route | Project | Rows (proposals for V-W) |
| --- | --- | --- | --- |
| The Hive Queen (D14 boss, L160) | **new**: Codex HD masters, Meshy Smart Topology, own rig (static throne root, animated upper body and limbs), procedural clips | `creatures/hh_hive_queen_claude/` | `HH Hive Queen` 10239 |
| Queen's Egg Sac (shield link) | new stationary actor (pulse, burst death husk swap), or the egg-cluster stand-in if the new one fails | `creatures/hh_hive_queen_claude/` | `HH Egg Cluster B` 10101 |
| Hellwyrm Whelp / Drake / Elder (A-C) | **new** Meshy body from Codex masters weighted to the MM9 Dragon King skeleton (113 joints, `mm9_dragonking_claude`'s rig-reuse route), MM9 clips resampled plus our own | `creatures/hh_hellwyrm_claude/` | `HH Hellwyrm A/B/C` 10220-10222 |
| The Cinder Matriarch (D09 boss, L140) | same body, own skin, broken horn crown, molten belly; extra clips land, take-off, breath | `creatures/hh_hellwyrm_claude/` | `HH Cinder Matriarch` 10229 |

Meshy budget 900 for the lane (leases: `hesper:hh_hive_queen` 450, `hesper:hh_hellwyrm` 450). Colours by H-77 through
`tools/kc_apply.py` (export, then kc_apply, then install). Death rates by KS (median about 1.3 s).

## State

2026-11-25: started. Read the plans, decisions, MAP2_CREATURES, D09/D14 fights, K7a/K7b/KC/KS and the paintings.
Two production sub-agents launched (queen, hellwyrm). V-W's lane file does not exist yet: rows go as
`proposal_monsters.yml` + `binding.yml` in each project.

## Lead decisions (cheaper to undo; for the orchestrator)

- Hellwyrm body: a new Meshy mesh on the MM9 Dragon King skeleton (not the Dragon King's own mesh repainted): the
  concept's horned, scale-plated demon wyrm (s01_creatures.png, d09_a_roost.webp) reads differently from the MM9
  green dragon, and the rig-reuse route keeps the MM9 skeleton and clips as MAP2_CREATURES asks.
- Matriarch = the Hellwyrm body at a larger scale with a broken horn crown attachment and her own skin (molten belly
  plates through the region mask / emission), as MAP2_CREATURES says.
- Egg sacs: a dedicated sac on a root stalk (cheap, about 15-20 credits) because the finale is the planet's face;
  the egg-cluster stand-in stays the fallback.

## Done

- **Hellwyrm A/B/C + Cinder Matriarch** (V-C1-wyrm, `creatures/hh_hellwyrm_claude/`, 35 credits, lease released):
  the Dragon King's accepted mesh, 113-joint MM9 skeleton, weights, jaw and clips kept (its working Blender files are
  gone, so a new fitted body meant redoing the whole fit); new Codex masters (paint-overs of its renders), new UVs
  and one 4K paint each for body and head, lava cracks added, new clips `Bite` (impact 0.45) and `TakeOff` (Land
  reversed), a Meshy broken horn crown for the Matriarch. Body atlas 70.6 %, head 67.0 %, crown 69.2 %; LODs
  12,675/6,336/2,257/735; winding 0; floor ±0.03, corpse 0; death_rate 2.5 tiers / 2.0 Matriarch; scales
  14.3/20.9/27.5/44 = V-W heights 260/380/500/800 (fits the Roost). Installed via kc_apply: `hh_hellwyrm.glb`,
  `hh_hellwyrm_crown.glb`; stand-ins replaced (make_binding.py + build.py, no double binding). Sheet:
  `output/hesper_hive/V-C1/wyrm/ingame_sheet.jpg`. Not done: sleep clip, browser viewer, crown LODs, live kill check.
  DECIDE: reused Dragon King body (not a new mesh, against the lead's first call); family hue obsidian + garnet
  wings; the Matriarch's glow orange-gold rather than violet.

## Next

## Requests

- Implants owner (KI / V-W): since 22:32 the root's `worlds/hesper/data_tables/implants.txt` row 11405 stops every
  game run on build-hesper (18:16): "unsupported content effect flag '0.1'". Fix the row or rebuild build-hesper.
  Resolved: KI restored the layout the binary reads; the root loads again.

## Log

- 2026-11-25: lane file; sub-agents V-C1-queen and V-C1-wyrm launched.
- 2026-11-25: orchestrator: `creatures/hh_standins_map2/make_binding.py` binds map-2 stand-ins (Queen = Brood Mother
  x500, Hellwyrms = Ashkites) and skips descriptors whose own binding has an installed model. After each install:
  re-run it, then build.py. Passed to both sub-agents.
