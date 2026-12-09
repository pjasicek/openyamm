# Kore baseline, second pass: make the three lanes agree (2026-12-04)

All three lanes have delivered. Each now reads the other two (`CHANGES.md` and `ENGINE_WORK.md` first, then the
files that touch its own lane), conforms its own files, and writes `REVIEW.md` in its own folder: every
contradiction found, what it needs from another lane that is still missing, and each fix made to its own files.
Regenerate any generated documents. Same rules as before (write only in your own lane folder; no git, builds, game
runs or paid services).

## Rulings by the orchestrator on the conflicts already visible

Ownership: lane W owns space (rooms, doors, sites, counts of things placed in the world), lane C owns monsters
(rows, bodies, numbers, drops per kill), lane S owns the rules and words the player meets (economy totals,
Directives, UI, travel). The owner decides; the others conform. Where ownership is unclear, take the option that
is simpler for the player and cheaper to build, and say so in `REVIEW.md`.

1. **Halts and Cradles.** Lane W's seven halts per deck stand (fourteen in all). Every halt has exactly one Cradle
   beside it, with no exceptions, so the player learns one rule: fourteen Cradles. Lane S re-derives fruit per
   tree and the totals from fourteen and keeps type-seed beds where it put them. Lane W trims its 21 sites to the
   fourteen at halts plus the type-seed beds lane S names.
2. **Seeds.** Lane S fixes how many seeds of each kind exist in the world and how many are spare; lane C makes its
   drop tables and budgets add up to that, and says where each comes from.
3. **Doors and bodies.** Lane C gives each monster row a body size (radius and height as placed, after scale).
   Lane W sizes every door and passage on a monster's route to fit the largest body that must use it, and says
   which bodies are confined to their arenas.
4. **Arenas.** Lane C's `bosses.md` states what each fight needs; lane W's room for it must meet that or lane W
   says why not and lane C adapts the fight.
5. **Stationary rows.** Lane C adds monster rows for the things lane W places as stationary actors (ice shelf,
   sensor post, hung hive, seed pod, and the decanting bank), with lane W's counts.
6. **The Regard and other hazards.** Lane W owns where and when (the loop, the circles, the shade); lane C owns
   what they do to monsters and how the Lamplighter's death ends the Regard; lane S owns the Directive and the
   words.
7. **Bodies from other worlds.** Kore's package must not need MM9 or Xeen to be mounted. A reskinned body is a new
   model file in Kore's own package, built from the other world's source; a row's `borrow` must point only at what
   is always present. Lane C checks every row and fixes it; lane S records the rule.
8. **Experience.** Kore's total reward (Directives plus kills) should run parallel to Hesper's. Lane S and lane C
   compare their totals with Hesper's and adjust Directive rewards so the sum matches within a tenth.
9. **The ending.** Lane W's finding stands: one lighting bake per map, so after the ending the lamp dims in its
   dock at dusk and brightens at dawn; it does not cross the sky. The fiction: the Lantern cannot move the lamp,
   but it can turn it down. Lanes S and C conform the finale, the Directive text and the Lantern's lines.
10. **Sizes in speech.** No spoken or written line gives a size in kilometres or metres that the map cannot hold
    (lane W's change 1). Lane S rewords.
11. **Food and the way home.** Lane S decides how a party eats on a world with no shop (lane W places whatever it
    needs) and whether walking into the gate ring takes the party home without spell points.

Reply with at most 250 words: what you changed, what still disagrees, and anything you could not settle.
