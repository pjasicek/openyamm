# Model work queue after the 2026-12-02 re-audit (MM6–MM8 and Xeen)

> **Superseded as the work plan by [rework_20261202/ORCHESTRATOR.md](../../rework_20261202/ORCHESTRATOR.md).**
> After this queue, the user asked for the MM9-rig rework of peasants, humanoids and monsters. This file stays as the
> evidence: the numbers, sheets, reduction list, clip faults and Xeen leftovers.

The user (2026-12-02): go through all MM6–MM8 models, find the ones whose model, animation or texture quality
warrants a remake, add any Xeen models worth making, "so we have some work for the codex". Run it through
[MODEL_BATCH_ORCHESTRATION.md](../../MODEL_BATCH_ORCHESTRATION.md).

## What was checked

- **Numbers:** the 2026-11-11 audit's measurements, re-run on all 185 installed MM6–MM8 bodies (`measure.sh`).
  `scores.csv` beside this file; method in [the audit README](../README.md#method). Medians are unchanged since the
  11-11 fix pass (atlas 52.9 %, fragments 5.0 %), and no model got worse except where noted below.
- **Looks:** each body's native front sprite beside its in-game bestiary portrait for every tier (`sheet.py`,
  `sheets/page_*.jpg`). The bestiary portraits were captured on 2026-11-27, after the last model change. The 14
  peasants and pets the bestiary skips were rendered in this folder's viewer (`viewer/`,
  `sheets/page_peasants_*.jpg`). Every page was read.
- **Coverage:** every MM6–MM8 monster row (655) has a 3D body. No family borrows another family's body.
- **Tiers:** where a family's tiers share one skin, the native tiers share one palette too. No skin work is needed.

**Verdict.** The MM6–MM8 set is in good shape after October's builds and November's fix pass. There is no large
remake list. The work is:
1. a second triangle-reduction pass;
2. a set of clip fixes;
3. two rebuilds and one rework.

The Xeen remake (2026-12-01) left a few optional items.

## 1. Triangle reduction, second pass (no Meshy)

October's first pass stopped at 10–14k triangles. The Xeen pass reached 6–9k with the chart guard and the UV audit
([batch page §4](../../MODEL_BATCH_ORCHESTRATION.md#4-triangle-reduction-the-default-route-for-existing-models)).
Counts below are LOD0 as measured now.

| Model | Monster | LOD0 | Note |
|---|---|---:|---|
| `mm7_m266` | Hydra | 13,946 | |
| `mm8_m440` | Ogre Warrior | 12,678 | |
| `mm8_m520` | Cyclops | 11,645 | also Xeen Cyclops A/D |
| `mm8_m624` | Naga | 11,563 | |
| `mm8_m584` | Raven Man | 11,430 | |
| `mm7_m162` | Behemoth | 11,063 | |
| `mm8_m472` | Necromancer | 11,013 | |
| `mm6_ttn` | Titan | 10,736 | 7,666 before the 11-11 five-finger hands |
| `mm7_m278` | Manticore | 10,588 | |
| `mm8_m436` | Ogre peasant | 10,527 | |
| `mm7_m479` | Treant | 10,325 | |
| `mm8_m628` | Skeleton Archer | 10,243 | |
| `mm8_m456` | Dragon Hunter | 10,151 | do it together with its clip fix in §2 |
| `mm8_m540` | Ogre Mage | 10,060 | |
| `mm8_m492` | Dragon | 10,051 | also 5 Xeen dragons, including the Megadragon |

Leave alone:
- the unique bosses `mm6_qfi` (Demon Queen, 16.2k) and `mm6_rea` (Reactor, 11.4k);
- `mm6_mer1`, which waits on the user (§4).

`mm6_gar` measures 13.8k only because its death rubble pieces are counted. Its body is 2.9k: not a target.

## 2. Clip and weight fixes (no Meshy)

Worst bad-surface share in a bound clip beyond the same region in Standing (`motion_audit.py`); read the frames
(`claude_shared/motion_frames.py`) before fixing.

| Model | Monster | Fault |
|---|---|---|
| `mm8_m456` | Dragon Hunter | Walking: 62 % of the left hand's vertices inside the thigh (open since 11-11) |
| `mm8_m544` | Unicorn | Running: legs 34 % bad |
| `mm7_m509` | Dog | Trot: front legs 35 % bad |
| `mm7_m372` | Peasant Human2 Female | Walking: legs 33 % bad |
| `mm7_m342` | Peasant Human1 Female | Fidget: head 28 % bad |
| `mm7_m418` | Troglodyte | Attack: spine 27 % bad |
| `mm7_m294` | Necromancer | Cast: spine 26 % bad |
| `mm6_gua` | Guard | Hit: skirt 20 % bad; Walk2 skirt 17 % (open since 11-11) |
| `mm7_m270`, `mm6_mnk1`, `mm8_m472`, `mm6_dru1` | Lich, Monk, Necromancer, Druidess | robes 17–19 % bad in Jog/Walk2/Run2 (the 11-11 "re-author in their own projects") |

## 3. Rebuild or rework (Meshy only where marked)

| Model | Monster | Why | Route |
|---|---|---|---|
| `mm6_cle` | Cleric. Its Xeen copy `xeen_cle` carries 10 Xeen rows: Cultists, Heretics, Cult Leader, Humble. | The oldest route still installed (Meshy auto-rig, October 9); its README says "placeholder quality". The user rejected the hands once; they are now MPFB hands. Measured: arm 16 % bad in Attack. The cloak reads flat. Tier A is green and brown, where the native is a blue robe with a white mantle. | Complete production (`creature-to-3d`), about 30 credits. Then update the Xeen copy's skins under the Xeen rules (bindings lock, deciders for colours). |
| `mm8_m544` | Unicorn A–C | "User artistic acceptance is pending." It is a plain grey horse with no visible horn from the front, and Running is 34 % bad. | First the §2 clip fix and a horn check against the native frames. Rebuild (about 20 credits) only if it still reads as a plain horse. |
| `mm8_m496` | MM8 Fire Elemental; MM7 Elemental Fire | "Finished appearance remains pending." It reads as a man painted with flames, and close views show the flame cards. | Rework as an effect body with no Meshy: the MM6 Fire Elemental (`mm6_fie1_claude`) and the Efreeti show the route. |

## 4. The user's calls (not for Codex until decided)

- `mm6_pfem` PeasantF1 and `mm6_mer1` Merchant: rebuilt on MM9 donors on 2026-11-11, and the faces still await the
  user's review. The Merchant is slim where the native is a fat man in green.
- `mm8_lizardman_peasant`: the rebuild was reverted at the user's request. The original image-to-3D body is
  installed, with Walk as its attack.
- `mm6_drag` Cave Dragon: thinner and more upright than the bulky seated native. The user accepted it on
  2026-10-13.
- The Guard's coif (open since 11-11).

## 5. Xeen (optional; design calls go to deciders first)

The 2026-12-01 remake ([MODEL_REMAKE_PLAN.md](../../../../devdocs/xeen/MODEL_REMAKE_PLAN.md) §8) covered every
family whose body was wrong. What remains:
- **Gremlins** (on the MM6 goblin `xeen_gob2` with Gettlewaithe): §5 keeps them ("remake only if a player points
  it out"). Xeen's gremlins are spindlier imps. A new model needs a decider's yes first.
- **Darkside ogres D–G and Graalg:** the spear and shield failed the grip gate on the MM6 ogre's sword clips. They
  need authored spear clips (`xeen_tiers_claude/remake_d/README.md` §1).
- **A mounted knight** for X4's Renegade Jousters, outdoors only. The DD-03 corridor ruled it out there (D-243).
- **Polish left open in §8:**
  - the archer's cape is a stiff panel when running and falling;
  - the giant's fist grip (knuckle stretch 4.5×);
  - the Clouds ogre's grin has no jaw;
  - the jester's check pattern is starker than X10.
- **Not model work:** the held collision edits (`remake_d/bindings/held/`) go in at each map's scheduled rebuild.
  The sprite villagers need a binding and placement by a map lane.

## Order and cost

1. §1 and §2 in parallel: zero credits, one worker per model, each with the gate runner and before/after viewer
   shots.
2. §3: the Cleric first (it also lifts 10 Xeen rows), then the Fire Elemental rework, then the Unicorn decision.
   About 30–50 Meshy credits in all.
3. §5 after a decider round, starting with the gremlins.
