# Map 2 creatures (D08-D14): families, rows and routes

Lane K3b, 2026-11-25. What the seven map-2 dungeon plans (`maps/d08` ... `maps/d14`, PLAN.md "Monsters") place, and
what each family needs before a builder can place it. Rows go into `world/source/monsters.yml` (lane W/K10); the
models come from creature lanes like K7a/K7b. Proposals only: W may renumber blocks before any map uses them.

## Levels

Map 1 runs tiers 30-95 and bosses 90-120 (Threat I-II). Map 2 is Threat III (the Brimstone Shelf: D08-D10) and IV
(the Crown: D11-D14). **H-72 (decider):** the Shelf's first packs near map 1's top (100-110); Crown tiers 90-125;
every boss except the Queen 125-145; only the Hive Queen goes to 160. W extends Hesper's own `ac`, `damage` and
`resist_base` curves to 160 (no other world's rows change). LowerToEqual bolstering (maps.yml) as on map 1. The
per-row levels below are inside those bands. A tier row has one level: where a plan states a slightly different
number for a tier (D08's Lancers 100/108/115 against 100/110/120 here), W picks one and the plans follow.

## Existing Hesper families used on map 2

| Family (block) | Tiers used | Where |
| --- | --- | --- |
| `kreegan` (10010): Drudge, Trooper, Overseer | B, C | everywhere as the garrison; Overseers command each Kreegan room |
| `hounds` (10020): Hellmaw C, Cerberus D | C, D | D08 forge kennels, D11 gate yard |
| `cinderlings` (10030) | B, C | D08 (crucible imps), D09 (lava vents) |
| `pyregogs` (10040) | B, C | D08, D09, D11 |
| `brood` (10080), `crawlers` (10090), `eggs` (10100) | B-D | D13, D14 |
| `bloats` (10110) | B, C | D13 (reactor flesh), D14 (root caverns) |
| `gloamers` (10130) | C | D14 (the core's tar) |
| `pitlords` (10140) | A-C | D11 (anchor guards), D12 (court guards), D13, D14; map 1's rows are 75-95, below the Crown's 90-125 (H-72): W raises them by bolstering or adds Crown tiers in a new block (map 1's rows unchanged) |
| `machines` (10050): Corrupted Sentinel B, Grafted Warden C | B, C | D10's Ancient lower floors; D10 states them at 100 / 105 / 110, above map 1's rows (70, 85): LowerToEqual bolstering lifts them to the party, or W adds map-2 tiers in a new block; map 1's rows do not change |

## New families and rows (one line each)

Route: **H-4** = an old `hes_*` project's accepted mesh, rig and clips copied into an `hh_*` project, new UVs
(uv_atlas defaults) and one new 4K Meshy paint from new hellworld HD masters (DECISIONS H-3, H-4): a stand-in in the
H-47 sense, logged in STATUS.md. **New** = a body that does not exist yet.

| Proposed block / id | Row (descriptor) | One-line spec | Level | Route | Used in |
| --- | --- | --- | --- | --- | --- |
| 10160-10162 | `HH Lancer A/B/C` (Lancer, Heavy Lancer, Crown Lancer) | Kreegan caste with a long energy lance: reach 320 melee plus a lance bolt (Ener missile); a Standard energy shield on B and C | 100 / 110 / 120 | H-4 from `hes_lancer_codex` | D08, D10, D11, D13 |
| 10169 | `HH Forgemaster` (boss) | Lancer body ×1.5 with a forge apron of hull plate and a thunder maul; grounded, slam knocks back (charge modifier with `use_melee`); **no shield (H-74):** each living capacitor column heals him every few seconds (Lua, green arcs) | 130 | H-4 (`hes_lancer_codex` already holds the Forgemaster art and slam) | D08 |
| 10170-10172 | `HH Harrower A/B/C` (Harrower, Blooded Harrower, Crown Harrower) | winged melee caste with a hookblade in each hand; fast, frenzies below 1/3 health (the `frenzy` modifier if E has built it, else haste) | 100 / 112 / 125 | H-4 from `hes_harrower_codex` | D09 (Wyrm hunters), D11, D13, D14 |
| 10180-10182 | `HH Noble A/B/C` (Noble, Noble Duellist, Court Noble) | winged Kreegan aristocrat, blaster sidearm and blade; Standard energy shield, `blink` when it breaks, `true_aim` bolts on C | 95 / 110 / 122 | H-4 from `hes_nobles_claude` | D11, D12, D13 |
| 10184 | `HH Hierarch` (boss) | Court Noble body ×2.2, bone crown, spine cables into the throne; Ward-grade shield `requires_link` to the four throne conduits, all in remote rooms over the ship's decks (H-74: a ship-wide hunt; link radius covers the ship); the fight is a duel with Noble summons (cap 4) and a falter at 1/3 | 145 | H-4 from `hes_noble_bosses_claude` (Hierarch rows, "hierarch_dark" plum) | D13 |
| 10185 | `HH Conductor` (boss) | Noble ×1.3 with a conducting staff, pale lilac; Air (lightning) bolts and a telegraphed strike circle; Ward III shield (Ward grade, `Hesper.wardBroken(3)` drops it, as the High Pyre) | 135 | H-4 from `hes_noble_bosses_claude` | D10 |
| 10186-10188 | `HH Lady Ssekh`, `HH Lord Mraal`, `HH Lord Xith` (bosses) | the three court duellists: Ssekh twin fangs (fast melee), Mraal cleaver (grounded, charge), Xith storm rifle (`true_aim`, ranged); each a Standard-grade energy shield that `blink`s them when it breaks | 130 / 135 / 140 | H-4 from `hes_nobles_claude` (rows 10113-10115 there) | D12 |
| 10189 | `HH Gatekeeper` (boss) | Court Noble ×1.2 with a halberd of horn; steps out of the portal when the four anchors break; Fire + Dark spells, never staggers | 135 | H-4 from `hes_nobles_claude` (`boss_gatekeeper`) | D11 |
| 10190 | `HH Siege Turret A` | stationary Kreegan cannon on a chitin mount: slow heavy Fire missile with blast 256, turns to the party, destructible (machine material) | 100 | H-4 from `hes_turrets_claude` / `hes_sentinel_codex`, Kreegan skin | D08, D11 |
| 10191 | `HH Lightning Turret B` | stationary coil turret: Air bolt every 4 s with a 1 s glow warning; on D10's landings; dies to damage, or all die when Ward III breaks | 105 | stand-in: `hes_sentinel_codex` retinted lilac with green-white coil glow | D10 |
| 10192 | `HH Bulwark C` | a walking siege machine (Heavy Sentinel on legs ×2): slow, never staggers, mine racks (Fire blast), Light-grade shield | 118 | H-4 from `hes_bulwark_codex` | D08 (the arming yard), D13 |
| 10200 | `HH Capacitor Column A` | stationary, no attack: a crackling chitin-and-alloy column; while it lives it heals the Forgemaster every few seconds (Lua timer, a green arc to him; H-74), no shield link; Air-immune, fire 0 | 105 | H-4 from `hes_machines_claude` (row 10142 there) | D08 |
| 10201 | `HH Throne Conduit B` | stationary, no attack: a flesh-sheathed cable pylon round the Hierarch's throne; shield link for the Hierarch | 110 | H-4 from `hes_machines_claude` (row 10143) | D13 |
| 10101 | `HH Egg Cluster B` ("Queen's Egg Sac") | the eggs family's second tier: a pulsing egg sac on a root stalk; stationary, burnable, shield link for the Hive Queen; hatches 2 Brood C when hit below half (once) | 110 | stand-in: `hh_egg_cluster_actor.glb` ×1.8 with `hh_brood_eggsac.glb` on top, own skin | D14 |
| 10220-10222 | `HH Hellwyrm A/B/C` (Hellwyrm Whelp, Hellwyrm Drake, Elder Hellwyrm) | demon dragon, black scales with lava cracks; whelps fly in threes, breath cone of Fire (Kreegan-side hellbeasts: fire-immune) | 105 / 115 / 125 | **new** skin and ramps on the MM9 Dragon King rig (the concept's route) | D09; outdoors the Shelf's circling Hellwyrm |
| 10229 | `HH Cinder Matriarch` (boss) | the Hellwyrm ×1.6 with a broken horn crown and molten belly plates; flies ledge to ledge (move script), breath cone telegraphed by a glow; never staggers | 140 | **new** (same body as the Hellwyrm, own skin, extra clips: land, take off, breath) | D09 |
| 10239 | `HH Hive Queen` (boss) | the planet's queen rooted into the core: a horned many-limbed matriarch fused to a throne of flesh (the MM6 Demon Queen's kin); stationary, arm sweeps (reach 600), acid spit, a scream that summons; three phases | 160 | **new** (Meshy, static-root boss with arm clips, the concept's route) | D14 |

Destructibles, not monsters (decorations with `decoration_cog`, hp and material, as D05's cradles and the Ward
Hearts): D10's Ward Heart III (the `hh_ward_cage` + `hh_ward_heart` pair), D11's four anchor horns, D13's reactor core,
D09's crumbling ledges (BLV face groups the build marks destructible, or movers that drop; the plan says which),
D08's coolant valves if a plan uses them.

## Must be new, may be a stand-in

- **Must be new:** the Hive Queen (the finale's face; nothing in the stock is rooted and many-limbed) and the
  Hellwyrm family with the Cinder Matriarch (no dragon exists in Hesper's stock; the concept names the MM9 Dragon
  King rig, so it is a new skin and clip set on an existing rig, not a new skeleton).
- **H-4 rework of accepted old models (stand-ins, cheapest):** Lancers and the Forgemaster, Harrowers, Nobles, the
  Gatekeeper, Ssekh, Mraal, Xith, the Conductor, the Hierarch, the Bulwark, the capacitor column and throne conduit,
  the siege turret. Each old project's README says its art was accepted by the old integrator.
- **Stand-ins from map-1 bodies:** the Queen's egg sacs (egg cluster + egg sac), the lightning turret (the corrupted
  sentinel retinted).
- **Decided (H-73):** new only for the Hive Queen and the Hellwyrm family; the rest H-4 reworks. Every named boss
  must read at a glance by silhouette on one side-by-side in-game sheet; a new body only for one that fails.

## Boss silhouettes (H-73)

One line each: what must tell the boss apart from its family and from the other bosses at a glance, before colour.

| Boss | Base, scale | Silhouette |
| --- | --- | --- |
| The Forgemaster | Lancer ×1.5 | the broadest and lowest: hunched under a square hull-plate apron to the knees, a two-handed maul with a block head as wide as his shoulders, no wings, a smoke-stack horn pair |
| The Conductor | Noble ×1.3 | tall and thin: a staff taller than he is ending in a coil ring, a high collar of rods fanning behind the head, wings folded tight, arms often raised |
| The Gatekeeper | Court Noble ×1.2 | a horn halberd with a crescent blade held upright, a gorget ring standing out round the neck, two great swept-back horns, wings half spread like a cloak |
| Lady Ssekh | Court Noble ×1.15 | the slimmest and lowest: a forward crouch, a long curved fang in each hand, a trailing tail-cloth, swept wings |
| Lord Mraal | Court Noble ×1.2 | the heaviest of the three: grounded, wingless (stumps), a cleaver as long as his leg dragged at his side, massive layered pauldrons |
| Lord Xith | Court Noble ×1.15 | upright and still: a long storm rifle across the body, a tall horn crest like a crown of spikes, wings high and spread |
| The Hierarch | Court Noble ×2.2 | twice a Noble's height, a bone crown of fused horns, thick cables from the spine into the throne behind him (enthroned: one mass with the throne; standing: the cables trail), a mantle to the floor |

## Added by the plans (no new rows)

- **Named placed monsters** (`name:` on a placed row, as map 1's keepers): Wyrm Keeper Ssarn (Crown Harrower, D09),
  the Seneschal and the Chamberlain (Court Nobles holding D12's two court levers), Mother of the Deep (Brood D, D14).
- **Shield grade `Standard`** for the Lancers' and Nobles' energy shields (D11, D12): opt-in in Hesper's own
  shields.yml only (H-76); only Ward and Light exist today.
- **Behaviours (K10, devdocs/ACTOR_SCRIPTING):** the Matriarch's perch hops, telegraphed breath and
  `Hesper.matriarchScream()` (D09); the Hierarch's shield link radius covering the whole ship (his four conduits are in remote rooms on every deck, H-74), a
  falter at 1/3 health and a cap of 4 summoned Nobles (D13); the Hive Queen's phases (link shield raised at 70 %,
  enrage), `Hesper.queenDead()` (D14).
- **Clips:** Matriarch land, take-off, breath; Hive Queen `scream`.
- **Destructibles and props (K6):** capacitor lantern, bellows, crucible on chains, drop hammer, weapon racks (D08);
  wyrm nests, gold hoard, crumbling bridges and perches (D09); `hh_spawn_cradle`, `hh_anchor_horn`, the
  `hh_demon_gate` ring with an `hh_portal` texture (D11); `hh_horn_throne`, the gilded bone texture `hh_bonegilt` and
  a gilt star inlay (D12); the reactor core, its cage and the Hierarch's throne (D13); two Root Hearts (D14).

