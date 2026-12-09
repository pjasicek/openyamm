# C-21 the Wardens: clip choice (humanoid playbook gate G1, stint 8, 2026-12-05)

One body and one rig for four bosses (b04, `references_hd/wardens_sheet.png`): the Winter Warden (D03, ice spear,
radiator fins), the Spring Warden (D06, long shears, blossom), the Harvest Warden (D12, scythe with a threshing drum,
wheat), the Lamplighter (D13, lamp staff, mirror plates). All 420 tall (the Harvest Warden 440), radius 80. Choose by
the weapon's geometry (lanes/C.md 6.6: Hesper's two-handed slam took three agents).

One GLB holds every Warden's attack clips; each binding maps its own (`clips.attack_melee`, `animation.cast`,
`script_clips`). Previews: `scripts/weapon_preview.py` (from the Arborist's pole_preview) on the humanoid set's own
mannequin (2.4 m) with a stand-in of each weapon on the set's right-hand grip (`work/grip_source.json`, the
Arborist's: the same skeleton), the target at the party's chest at melee reach (2.5 m ahead, 1.2 m up at a Warden's
size, times 2.4 / 4.2). Sheets `work/g1/<weapon>_{three_quarter,left}.png`, per-frame numbers
`work/g1/<weapon>/probe.json` (the weapon head's forward, height, side; the pole's pitch; the head's distance to the
target, mannequin metres). Run by `output/kore/C/s8/warden_g1.sh`.

## The carries (b04)

Winter, Harvest and the Lamplighter hold the pole upright in the right hand at the chest, the butt near the ground
(Winter, the Lamplighter) or the blade over the head (Harvest); Spring holds the shears low in front in both hands,
blades down. Every set idle is a guard (the spear idle: the head forward at 1.3 m, 20-26 degrees of pitch; the axe
idle: the haft across the hips): as for the Arborist, the standing carries are authored (`mm6_natm_claude/scripts/
author_carry.py`: wrist in the chest frame, the pole fixed in the pelvis frame), the walk from the set's walk with the
weapon (StaffWalkSlowWithStaff for the upright carries).

## Read so far

| Weapon | Clip | Head's nearest to the target | Read |
| --- | --- | --- | --- |
| spear | 2HandSpearAttack1 | 0.59 m at f10.4 (0.35 s), at 1.07 m | a quick lunge thrust straight at the target; little tell |
| spear | **2HandSpearAttack3** | 0.50 m at f22.9 (0.76 s), at 1.13 m | the spear spun over the head, then the thrust down at the target: a boss's readable wind-up. **Winter's attack** |
| spear | 2HandSpearAttack6 | 1.02 m at f20 | a low sweep from a crouch: misses the target band |
| spear | 2HandSpearAttack10 | 0.56 m at f23.4, at 0.98 m | an overhead slam into the floor; the head rises to 3.23 m (5.6 m at a Warden's size): only in tall rooms |
| spear | **2HandSpearRunForwardAttack1** | 0.64 m at f19.4 | a running thrust: **Spring's charge strike** (`script_clips: {charge_strike: ...}`) if the shears preview holds |
| spear | 2HandSpearBoost1 | (no strike) | the spear swept level and held out: a candidate cast for Winter (the ice) |
| spear | 2HandSpearStunned | (no strike) | hunched, the spear low: the stun after an undock (`winter_warden.lua`: 4 s) |
| scythe | 2HandAxeAttack1 | 0.46 m at f29.5 (0.98 s), at 0.97 m | an overhead chop whose blade hooks into the target: a reaping pull |
| scythe | 2HandAxeAttack2 | 0.92 m at f17.5 | a flat sweep at the hips that passes in front of the target: reads as a scythe, but misses the band |
| scythe | **2HandAxeAttack3** | 0.75 m at f14.8 (0.49 s), at 1.01 m | a wide diagonal reap from high left to low right and back up: **Harvest's attack** |
| scythe | 2HandAxeAttack5 | 0.77 m at f34.1 | overhead, the blade down in front |
| lamp | StaffWalkSlowWithStaff | (a walk) | the pole upright in the right hand, the lamp over the head (2.4-2.8 m on the mannequin): b04's carry. **The upright walk** for Winter, Harvest and the Lamplighter |
| lamp | **StaffCastLAttack3** | 1.10 m at f4.8, at 1.16 m | the staff levelled at the target, the lamp toward it (f6-15) while the left hand casts: **the Lamplighter's KRSunbeam release** from a lamp socket, about f8 (0.27 s); also its cast |
| lamp | StaffCastSummon1 | 1.10 m at f4.8 | the staff angled up and forward: an alternative cast |
| lamp | **StaffAttack1** | 1.29 m at f12.3, at 1.62 m | a wide two-handed swing of the staff over the target: **the Lamplighter's melee** |
| lamp | StaffCastLAOE1 | (no strike) | the staff raised high: rejected (no direction) |
| shears | spear clips with the shears on the grip | 1.77-3.11 m | the grip's lower end points back in the spear set: the blades trailed behind. Held the other way (`POLE_SIGN=-1`) the shears are a spear with a 0.72 H head, so the spear's numbers hold |

## G1 result: passed (stint 8)

| Warden | standing | walking | attack_melee | cast / ranged | extra |
| --- | --- | --- | --- | --- | --- |
| Winter (spear) | authored upright carry, butt down | StaffWalkSlowWithStaff | 2HandSpearAttack3 (spin, then the thrust; head nearest at 0.76 s) | 2HandSpearBoost1 (the spear swept level and held: the ice) | `dock` 5 s: the carry, kneeling, the spear planted (authored); stun: 2HandSpearStunned |
| Spring (shears, held the other way) | authored low two-hand hold, blades down | 2HandSpearWalkSlow | 2HandSpearAttack1 (the lunge-snip, 0.35 s) | 2HandSpearBoost1 | `charge_strike`: 2HandSpearRunForwardAttack1 (nearest at 0.65 s) |
| Harvest (scythe) | authored upright carry, blade over the head | StaffWalkSlowWithStaff | 2HandAxeAttack3 (the wide reap, nearest at 0.49 s) | 2HandAxeBoost1 | |
| Lamplighter (lamp staff) | authored upright carry, lamp high | StaffWalkSlowWithStaff | StaffAttack1 | StaffCastLAttack3 (KRSunbeam from the lamp, about 0.27 s) | |

Deaths of their own (bosses): 2HandSpearDeath1 (Winter, Spring), 2HandAxeDeath1 (Harvest), StaffDeath1 (the
Lamplighter), each about 1.3 s with `death_rate`; hits 2HandSpearGetHitF1, 2HandAxeGetHitF1, StaffGetHitF1. Every clip
that starts from a set guard blends from the authored carry into its wind-up and back (the Arborist's chop). The arm
and hand gate runs on every clip once the body is rigged. Next: Smart Topology (5) from `references_hd/
00_three_quarter.png` (`requests/smart_topology_v1.json`), then the rig-first route (CLAUDE_HUMANOID_NPC_PLAYBOOK.md:
source-frame rig, G2-G7), the four weapons and dressings as parts.
