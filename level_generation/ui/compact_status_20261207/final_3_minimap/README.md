# Final 3: Around the minimap

Asked for on 7 December 2026, after the user looked at Final 2: proposal A's party buffs around the minimap, the five
commands as studs on the minimap's **right** rim, and Final 2's gold · time · food plate above the minimap, with nothing
overlapping (Final 2's Wizard Eye jewel hung over the plate's lower edge).

**The user's pick (7 December 2026), now the page's default:** `party=composite` (today's skull and armour-doll
panels as two medallions, raised to just under the plate's left end) with `personal=star` (per-character buffs stay
today's star by each portrait, with today's popup). The crescent and the beads remain as options.

The page has no art of its own: it loads proposal A's (`../proposal_a/art/`: buff icons, rim gems, Wizard Eye map,
Fly and Water Walk frames), Final 2's (`../final_2_tray/art/`: backdrops, commands, bead icons, plate parts)
and Final 1's (`../final_1_medallions/art/`: today's layered panel atlases, for `party=composite`), which keeps the
published viewer under its 512-file limit. `previews/` holds the eight captures the viewer shows (four of each party
view); `work/capture.sh` writes them all, and the rest are in `work/previews_more/`.

Open `index.html` (or the study's `viewer.html`). Parameters: `party` (composite or crescent), `personal` (star or
beads), `state` (none, typical, all, expiring, hoverparty,
hovermember, shared), `w` (2560 or 1600), `members` (1 or 2 at 1600), `ghost=1` (today's footprint), `capture=1`.

## What sits where (HUD units, minimap centre 76.72 from the right edge and 80 down, map radius 56)

| Element | Place | From |
| --- | --- | --- |
| Gold · time · food plate | 150 × 14 at y 5, x from centre −80 to +70; today's clock plate widened | Final 2 / E |
| Wizard Eye | 14-unit jewel, top centre of the map, 2 units under the plate; monster dots on the map | A, moved down |
| Fly, Levitate, Water Walk | animated 20-unit icons, right-aligned 3 units left of the plate | A (was right of the narrow clock) |
| Other party buffs | 15.5-unit medallions on a radius of 79, from 220° down in 12.3° steps, 11 slots, the 11th becomes "+N" | A (started at 236°, which now meets the plate) |
| Resistances | six fixed gem sockets in the rim's lower arc between the zoom buttons | A |
| Five commands | 16-unit studs on a radius of 66, from −50° in 15.2° steps (−50° to +11°), above the "+" button | E's studs, moved to the right rim |
| Personal buffs | beads along each portrait's mana arc, 3 then 2 + "+N" | C, as in Finals 1 and 2 |
| Buffs the whole party has (shared) | one crescent medallion with a party-count pip | Final 2's fold |

### `party=composite`: today's two panels instead of the crescent

Asked for the same day: the party buffs as composites, today's layered skull and armour-doll panels inside two 30-unit
brass medallions (Final 1 / proposal D, same layer table and gem colour sense), seated on the left rim at 214° (skull,
its top 4 units under the plate) and 182° (doll), radius 75 (first seats 198° / 168°; the user asked for them higher).
The resistance gems are the doll's gem layers and the Wizard Eye is the skull's eye layer, so the rim gems and the eye
jewel are not drawn. A buff every member has becomes a 17-unit chip with a party pip under the doll (158°, radius 80).

### `personal=star`: today's star

Per-character buffs as today: `ObsidianPcNPersonalBuffs` (15.4 units at 60.3 / 63.62 in the portrait overlay) shows
the star while a member has any personal buff, and hovering it opens the member popup. No count and no expiry mark,
exactly as the game draws it now. `personal=beads` keeps proposal C's beads. Expiry turns the medallion's ring amber with a tag naming the soonest buff and its time;
the eye layer blinks. The hover popup shows both panels at today's full size above the grouped list.
Freed against today: typical 94 k px² (69 %), all buffs 106 k px² (70 %); the overlap check is empty in every state.

Expiry (last ten game minutes): amber ring that drains, a short time tag on the outside, blink in game.
Hover: one popup left of the crescent lists every party buff by group (Travel, Wards, Battle, Senses) with its time.

## Checks

`work/audit.sh` (study folder served on port 8943) prints the page's own report for every state and size:
`collisions` lists any two elements that overlap each other, a fixed neighbour (zoom buttons, the tabs under the map,
the party frame) or the screen edge. It is empty in every state at 2560 × 1440 and at 1600 × 900 with one and two
members. `closestToPlatePx` is the smallest gap under the plate (the eye: 6 px at 2560, 3.8 px at 1600). Popups stay
on screen and cover no HUD element.

Freed space against today's top-left HUD at 2560 × 1440: typical 100 k px² (73 %), all buffs 89 k px² (58 %), none
47 k px² (67 %).

## Native work it would need

- `gameplay.yml`: drop `OutdoorTopBar`'s gold/food/command row; widen the clock plate into the ledger (gold, time,
  food); five command studs as children of `OutdoorMinimapFrame` (`scale_group: minimap` comes with them).
- `GameplayBuffHud`: replace the armour-doll and skull panels with the crescent (ordered list, 11 slots, overflow
  medallion), the rim gem sockets and the eye jewel; movement icons move next to the ledger.
- Personal beads and their popup as in Finals 1 and 2 (`ObsidianPcNPersonalBuffs` becomes the bead anchor).
- With HUD size groups: the crescent, gems, eye and studs belong to `minimap`, the ledger and movement icons too.
