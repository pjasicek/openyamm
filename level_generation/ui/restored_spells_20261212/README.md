# Lost spells · MM6 in OpenYAMM

Open `viewer.html` in a browser from this checkout. Select a school, switch between the two layouts,
then click one of the new illustrations and press **Play cast**. On Dark, try the health slider at
400 and 401 HP. The checkbox previews a twelve-spell Dark book if Moon Ray is left out.

This is a design study. The balance values below are starting points. The existing game, spell IDs,
cooked content and saves are unchanged.

## Recommendation

Keep the four spreads. Add Ring of Fire, Fire Blast, Spirit Arrow, Guardian Angel, Create Food,
Golden Touch and Finger of Death. I would also take Moon Ray if we keep the outdoor night restriction
and the fixed party heal. It gives a Dark caster a safe option in a town full of friendly NPCs.

The additions leave the other schools alone. Day of the Gods covers the individual attribute buffs.
Wisp fills the elemental summon slot. Arcane already has Magic Arrow and Silence. Leave petrification,
Mass Curse, Dark Containment and follower sacrifice out of this pass.

### Finger of Death

MM6 rolls a 3%, 4% or 5% chance per rank to strip the soul from a creature. At high skill that rewards
repeatedly opening fights with the same spell. Keep the decisive kill and let players set it up by
weakening a target. Use an instant single-target cast, with no travelling projectile.

1. Aim at a visible hostile. Show **Fatal**, **Wounds** or **Immune** beside the reticle. Gate exact HP
   behind the existing monster identification rules. No target, ally, corpse or blocked line of sight
   cancels before payment. Recheck at release on the host. A dead target never transfers the kill to its neighbour.
2. At Master, the base fatal fraction is `min(0.35, 0.03 × rank)`. At Grandmaster use
   `min(0.45, 0.04 × rank)`. Multiply by `min(1, caster level / max(1, target level))` and by
   `100 / (100 + max(0, Dark resistance))` in Standard. Immunity always wins. Round the final HP limit
   down once. MAW halves the base fraction, uses its effective monster level and divides by its own
   monster resistance divisor with the usual cap and affix adjustment. Keep the cap after Ascension.
3. At or below that HP **before** the hit, kill a living, unshielded ordinary creature. Undead,
   constructs, elementals, named or scripted encounters, guards, bosses, MAW uniques and risen enemies
   only take the normal wound if susceptible. Respect active energy shields. A fallback hit can still kill
   by ordinary damage. Never make a second threshold check after it.
4. A wound deals 10 + one d6 per Dark rank. Both outcomes cost 40 SP with 150/135 recovery at M/GM.
   The fatal result travels once through normal party kill handling for XP, loot, quests and corpses.
   Skip duplicate resistance rolls, damage multipliers, echoes and life steal on the execution. Preserve
   the monster-side block on the old Minotaur King entry. Battle Orders should spend this spell only on a fatal target.

**Example.** Red Dragon 225 has 1,300 HP, level 100 and Dark resistance 30. A level 100 GM with Dark 10
can finish it at 400 HP (1,300 × 0.40 × 100 / 130). A level 50 caster must wait until 200 HP.
A taut violet filament draws a pale thread upwards on success. A wound recoils. Immunity gives a hard
deflection. Snapshot the chest anchor before the death animation. Leave the body in place.

### The other seven

| Spell | Proposed rules | Visual timing |
| --- | --- | --- |
| Ring of Fire | Expert, 10 SP. Hit nearby visible hostiles once for 6 + Fire rank. Use melee reach at Expert, 1.5× at Master, faster recovery at GM. No friendly damage or lingering ticks. | White-hot seam reaches the edge in 0.22 s. A broken rim of flame folds outwards by 0.75 s. Keep the centre clear. |
| Fire Blast | Expert, 15 SP. Launch 3/5/7 shots at E/M/GM in a 36° horizontal fan centred on aim. Roll 4 + one d3 per Fire rank per hit. Each stops at its first obstruction. Multiple bolts can strike one large target. | White tips, orange ribbons lasting 0.14 s, forward sparks on contact. One release per fan. Merge coincident impact audio. |
| Spirit Arrow | Novice, 1 SP, free from Master. One d6 Spirit damage. A straight, dodgeable shot. Increase projectile speed and shorten recovery with mastery. Keep the fixed die so a free attack stays modest. | Silver-blue hollow head with two crossing strands. Wrap inwards for 0.35 s on hit. A miss dissipates. |
| Guardian Angel | Expert, 8 SP. One ward for one hour per Spirit rank. Keep 50/65/80% of carried gold at E/M/GM after a wipe. Recasting refreshes the ward. No stacking or automatic upkeep. | Ivory wings close over the party buff in 0.6 s. Replay the closing motion on defeat and open over the revived portraits on arrival. |
| Create Food | Novice, 20 SP. Target food units equal 1 + floor(Light rank / 10) × 1/2/3/3 at N/E/M/GM. Add only the shortfall. In MAW tiers that charge food to save, allow outdoors only, once per party per game day. Keep entry caps. | Wheat grows by the food count. Grains drop into it once as the total changes. No gain, sound, charge or daily use at the limit. |
| Golden Touch | Expert, 25 SP. Convert one item for 40/60/80% of its ruleset value at E/M/GM, rounded down. Success chance is 10% per Light rank capped at 100%. Failure breaks the item. | Sweep gold over the selection, send coins towards the ledger on success, fracture the sweep in place on failure. |
| Moon Ray | Optional. Master, 45 SP. Outdoors from 21:00 through 04:59. Hit visible hostiles for one d4 per Dark rank. If at least one takes damage, roll a separate one d4 per rank heal once per living party member. No condition cures. GM reduces recovery. | Parallel silver shafts touch down together. A separate crescent passes over healed portraits. No returning soul trails. |

**Guardian Angel.** The MM6 temple return and HP tiers conflict with OpenYAMM's usual full restoration.
Keep each world's respawn, scripted defeat, reload and gold retention rules, including MM9. Resolve only on
whole-session defeat. Apply the ward per protected party before buffs clear in
`GameApplication::applyPartyDefeatConsequences`. Record the usual defeat in MAW. No bank deduction.

**Golden Touch.** Reuse the Enchant Item inventory picker with its own filter. Allow a single identified,
intact, tradable unequipped item. Exclude quest, bound, artifact and otherwise protected items. Show the
exact payout, success probability and break risk, then require confirmation. Cancellation costs nothing.
Revalidate item identity, quantity, ownership, price and purse headroom on the host before charging SP or
rolling once. In MAW, respect sale exclusions, Austerity resale caps and the normal sale bookkeeping.
Only remove the quoted unit on success. Failure consumes the cast and leaves a repairable item.

## Presentation and integration

- `layout.js` lists the current and proposed rectangles in 640 × 480 book coordinates. Existing pictures
  average 84% of their prior linear size, with proportions preserved to pixel rounding. All hit rectangles
  are separate. Reuse these bounds for drawing, touch, controller navigation and cooldown overlays.
  The viewer shows four relevant tabs and sample left controls. Actual tab visibility follows the character.
- `icons/` contains eight 1,254 × 1,254 transparent colour masters made with built-in image generation.
  `prompts.json` records each prompt and its two local reference stems in `assets_dev/engine/icons_x2`.
  Preview ink uses an SVG colour filter. For installation use the Arcane study's original sepia ramp and
  green rune preservation, and export normal and highlighted pairs at twice the layout size.
- `effects.js` sketches the timing with geometry. In game, use tapered solid heads, ribbons and beam anchors.
  Build the ring from terrain-sampled, wall-clipped triangle strips. Batch its segments and Moon Ray shafts.
  Use HUD arcs and lines at the real portrait, item and ledger bounds. Skip native sprites and billboard
  particles. The viewer compresses the travel distance, with projectile contact at 0.48 s. In game, time
  contact to collision and keep gameplay independent of the animation.
- `cues.json` maps the imported MM6 slots to the sound table, WAVs, hashes and timing.
  `audio/` holds local PCM previews of the tracked WAVs. The slot assignments come from the merged catalog
  and were not checked against a standalone MM6 executable. Use the existing sound IDs directly.

| Spell | Sound ID, then impact if present | Audio direction |
| --- | --- | --- |
| Ring of Fire | 42733 | Shares Fire Spike's sample. Open the seam with its first transient. |
| Fire Blast | 42734 → 42735 | The impact shares Ring of Fire's sample. |
| Spirit Arrow | 42791 → 42792 | Bow release, then a short magical hit. |
| Guardian Angel | 42797 | Wings open on the 0.35 s accent. Let the chime decay. |
| Create Food | 42831 | Drop grains around 0.37 s. |
| Golden Touch | 42832 | Land the last coin around 0.83 s. |
| Finger of Death | 42852 | Also used by Souldrinker. One cue only. The next ID is Moon Ray. |
| Moon Ray | 42853 | Use its own cue instead of the generic party heal. Let the portrait accent follow the shafts. |

Keep all existing IDs intact. Append new ones after 162 if still free. Use explicit spell lists for
the four schools. Increasing the contiguous count would spill into the next school. Update school lookup,
book drawing and input, Battle Orders, guild stock, book and scroll mappings, MAW rank calculations,
localisation, save round trips, co-op and any spellbook skins using fixed counts. Check old saves,
quick casts, touch targets and co-op resolution before shipping.

## Evidence

- Original MM6 English descriptions in `/home/pjasicek/github/mm678-i18n/source/en/mm6/data/10LocLANG.icons/Spells.txt`,
  rows keyed 7, 8, 45, 50, 78, 79, 95 and 96.
- [Earlier spell comparison](../../../devdocs/plans/SPELLBOOK_EXPANSION_STUDY.md) and
  [Arcane art pipeline](../arcane_school_20261207/README.md).
- [Book layout](../../../assets_dev/engine/ui/gameplay/spellbook.yml),
  [spell school lookup](../../../game/party/SpellSchool.cpp) and
  [spellbook UI](../../../game/ui/SpellbookUiLayout.cpp).
- [Spell table](../../../assets_dev/engine/data_tables/spells.txt),
  [monsters](../../../assets_dev/engine/data_tables/monster_data.txt) and
  [sounds](../../../assets_dev/engine/data_tables/sounds.txt).

