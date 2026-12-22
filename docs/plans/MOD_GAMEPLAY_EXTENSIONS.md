# Format 2 gameplay extensions

For the implemented scope, review fixes, test evidence and remaining checks, start with the
[engineering handoff](MOD_GAMEPLAY_EXTENSIONS_HANDOFF.md).

Implementation plan, 2026-12-21. The author-facing contract and examples live in
[Equipment and combat](../modding/COMBAT.md), [Player options and endings](../modding/OPTIONS_AND_ENDINGS.md)
and [the Lua reference](MOD_LUA_API.md). The verification matrix below is a release checklist.

The [playable example](../../tests/scenarios/mods/combat_hooks.yml) equips a two-piece set for a
level-based Might bonus. Ember sets each Fireball hit on a giant rat to 17 and Dampen subtracts 5.
The observer counts only hits that reached 12 and took HP. One cast hits two rats outdoors, then the
game saves and reloads. A second cast hits one indoors. The final counters are two casts and three hits.
Reload indoors, equip a third ring and immediately save again to verify the equipment observer survives.

## What goes where

| Author intent | Proposed mechanism |
|---|---|
| Increase party Fireball damage by 20% | Patch its damage multiplier. Include it in the damage preview. |
| Grant 20% spell damage while wearing three pieces | A threshold in `item_sets` using `spell_damage_pct`. |
| Grant 1 Might per 5 learned Sword ranks | Compute the `item_effects` bonus when equipment stats are rebuilt. |
| Increase a particular hit based on the attacker and victim | A synchronous Lua damage modifier. |
| Count damaging hits, show a message, advance a quest | An observer after the hit resolves. |
| Turn Fireball into a summon, retarget it or add a spell ID | Outside this proposal. Behavior stays in the engine. |

## Damage contract, revision 1

Offer one place to **change** damage and one place to **observe** the outcome. A mod that just changes a
number needs only the first. Register at script load, globally or for a map, as for existing `mod.on`.
Advertise support through `mod.supports("combat", 1)`.

```lua
-- Example monster ID. Each target of the blast is evaluated separately.
local filter = {sourceKind = "member", targetKind = "monster", spellId = 6, targetMonster = 42}

mod.modify("damage", filter, function(hit)
    if mod.equippedSetCount(hit.sourceMember, "ember") >= 2 then
        return hit.amount + hit.amount // 4
    end
end)

mod.on("damage_applied", filter, function(hit)
    if hit.hpLost > 0 then
        mod.set("fireball_hits", mod.get("fireball_hits") + 1)
    end
end)
```

### When it runs

1. The engine selects a real target, checks whether the attack can hit and resolves its normal ruleset
   calculation. Misses, evasion, prohibited friendly fire, deflection, invulnerable targets and zero
   results never enter the modifier chain. No callbacks for previews, AI estimates or a projectile launch.
2. Offer the positive, combined, post-resistance amount once per target hit. Keep the existing defense order.
   The amount is **still pending**. The following table specifies the boundary for each direction.
3. Finish the normal engine path with the modified amount. Keep scripted immunity and forced story outcomes
   authoritative. Run native kill handling once. Record the outcome before the target can be removed or reused.
4. Dispatch `damage_applied` after the hit and its native consequences finish, outside the damage stack.
   Emit once for each hit admitted in step 2, even if a modifier or a later shield reduced HP loss to zero.
   Preserve existing `monster_killed` ordering. Use that event for kill credit.

| Target | Already resolved when Lua runs | Still owned by the engine afterwards |
|---|---|---|
| Monster | Critical, elements, resists and vetoes | Story overrides, shield, exposure, HP and death |
| Member | Evasion, personal shield, cover and resists | Class scaling, MAW saves, Spirit Link and HP |

For members, run just after `damageToCharacter`, before `Party::applyDamageToMember` takes the class share
and calls `absorbCharacterDamage` for protections such as MAW Mana Shield. The separate personal energy
shield can spend charge before the modifier. A fully absorbed hit there never reaches
step 2. A monster shield can absorb the whole modified amount afterwards. Do not refund or reorder defenses.
Returning zero prevents ordinary damage downstream, including damage-based reflection. It does not undo
a cast, its costs or unrelated effects such as a stun. A protected story outcome remains authoritative.

Start with direct party member ↔ monster attacks, including melee, arrows, normal damaging spells, projectile
impacts and area hits. Each missile that lands is a hit. A single blow with several elements is one hit.
An area spell hitting three monsters offers three separate amounts. Keep secondary reflection, shared damage,
HP costs, scripted kills, instant death, environmental damage, damage over time, pets, hirelings, friendly fire
and monster versus monster out of revision 1. Never silently label these as a normal attack. Publish the
tested coverage and add source kinds in later revisions if needed.

### Payload

Give each callback a fresh snapshot of scalar values. Only the return value can change damage. No pointers,
live actor tables or shared writable payloads. An absent optional field is `nil`. Index zero is valid.

| Field | Meaning |
|---|---|
| `map`, `sourceKind`, `targetKind` | Map filename and the two roles, `member` or `monster`. |
| `sourceMember`, `targetMember` | Zero-based party slot on the member side only. |
| `sourceActor`, `targetActor` | Map-local actor index on the monster side only. Never persist as a global identity. |
| `sourceMonster`, `targetMonster` | Monster type ID on the monster side, distinct from the placed actor index. |
| `attack`, `damageType`, `critical` | `melee`, `ranged` or `spell`, primary `const.Damage`, critical flag if known. |
| `spellId`, `weaponItemId` | Original cast ID or striking weapon's item ID when applicable and known. |
| `originalAmount`, `amount` | First input and current input. Observers see the final modifier result in `amount`. |
| `hpBefore`, `hpAfter`, `hpLost` | Observer only. HP before and after the hit and `max(0, hpBefore - hpAfter)`. |
| `killed` | Observer only. A live-to-dead transition. Unconsciousness alone isn't death. |

Filters match all supplied identity or attack fields by exact equality. Reject unknown keys, invalid types
and filters on changing quantities. Capture source identity at attack time and carry it through delayed
impacts. Switching active characters or weapons while a missile flies cannot change its attribution.
Queries about equipment read current state at impact. An observer uses recorded facts even if its target died.

### Multiple mods, failures and cost

- Follow the existing observer order. Run global scripts first, then map scripts. Within each scope use
  enabled mod order, then registration order. Match against the same immutable identities every time.
  No priorities. A registered callback runs at most once per admitted hit.
- Return nothing or `nil` to leave the amount alone. Return one nonnegative Lua integer to replace it.
  Zero ends the chain. For an input of 80, adding a quarter then subtracting 10 yields 90. Reversing
  those registrations yields 87. Both callbacks see `originalAmount = 80`. This is intentionally ordered.
- Validate before narrowing to C++. Reject wrong types, multiple results, negative values and overflow.
  Use checked wide intermediates through downstream scaling and HP arithmetic. Publish the maximum
  accepted replacement after auditing those consumers. Never cap an untouched native hit.
  On failure keep the last valid amount, log the mod, file and line once, disable that registration until
  map reload and continue with the next. Apply the sandbox's time and memory limits.
- Use the sandbox's predicate restrictions for modifiers. Allow queries and pure helpers only. Forbid
  actions, random draws, yielding, further registration and recursive dispatch. Lua locals can retain state,
  so give no promise of purity across calls. Persistent progress belongs in the observer.
- Queue observer snapshots in hit order and drain at the next safe point in the same world update before
  save or map teardown. Permit queries, owned saved counters, quest flags and presentation. Exclude direct
  damage, spell casts, equipment writes and transitions from this observer. Do not drain recursively.
- Cache which hooks exist when the active programs change. With neither hook, a cheap presence check skips
  context construction, Lua session creation, table allocation and queues. With only modifiers, allocate
  no observer records. Filter by native fields before constructing Lua tables. When a damage callback
  exists, initialize the scene's Lua session at map load. A filter miss skips the handler. With no
  subscribers the engine still checks flags and passes native source fields. No additional Lua runs for
  these hooks.

## Implementation order

### 1. Item data and queries

- Expose a mod-local `set_id` on its new items and append-only `item_sets` rows keyed by set and positive
  `required_piece_count`. Generate owner-qualified IDs and effect profiles. Reject duplicates, dangling
  references and impossible thresholds. Reuse `ItemTable::loadItemSetRows`, the party's equipment pass and
  tooltip. Count intact equipped slots per wearer, including duplicate rings. All reached thresholds stack.
- Share the validated bonus fields between items and sets. Expose existing melee, ranged and spell percentage
  bonuses and HP/SP regeneration. Check actual MAW artifact behavior alongside Standard. Avoid counting a
  stat both as a fixed effect and in MAW's derived artifact budget.
- Start computed effects with bounded data fields for a base amount, one learned skill, base stat or level,
  signed scaling, positive divisor, optional cap and minimum requirement. For example, Sword rank 14 gives
  +2 Might at one per five ranks. Evaluate from the same pre-equipment snapshot for every item. Changing
  slot order must leave totals unchanged. Reject dependencies on computed totals, arbitrary code and invalid
  ranges. Confirm representative formulas with the authors before freezing field names.
- Expose `evt.GetGold()`, `evt.GetPlayerStat(slot, stat, mode)` with explicit `base` or `actual`,
  `evt.PartyMemberHasEquippedItem(slot, item)` and `mod.equippedSetCount(slot, set)`. Reuse the event
  variable reader, equipment lookup and party set count. Validate slots, selectors and ownership.
  Preserve existing `IsAtLeast`, `SetValue`, `AddValue`, `SubtractValue` and `evt.GetPlayerSkill`.

### 2. Existing spell damage

Offer a patch-only `spells` table with one new effective field, `party_damage_percent`, default 100.
Example for Fireball in a proposed `tables/spells.yml` file follows the ordinary
[patch conflict rules](../modding/TABLES.md).

```yaml
- target: engine:spell/6
  expect: {party_damage_percent: 100}
  set: {party_damage_percent: 120}
```

Scale the party's rolled spell damage once, after the ruleset roll and before target mitigation.
Use the original cast ID. Apply the same checked integer scaling and rounding to preview and execution,
including individual missiles, scrolls and wands using that cast path. Leave 100 exactly unchanged.
Use the common caster scaling path in `PartySpellSystem.cpp`. MAW can replace table dice with its own
coefficients, so merely exposing the raw dice would give inconsistent results. Only accept IDs verified
to use this path. Reject unsupported special cases such as HP-share damage and instant kills. No monster
or event spell changes, new IDs, rewiring via `Casts As`, targeting, costs, recovery or new effects here.

### 3. Observers and combat integration

- Offer `equipment_changed` with member, slot, previous and current item IDs after a successful transaction
  and stat refresh. A swap reports each changed slot once in slot order. No events for failed attempts,
  previews, load, or repeated stat refreshes. Offer `spell_cast` once per committed cast with caster and
  original spell ID, even when it subsequently misses. A volley is one cast.
- Extend `mod.on` with filtered `event_completed` for existing map and global event IDs. Identify scope,
  map and event number. Run once after successful completion, including resumed questions. Exclude predicates,
  internal hook IDs and observer calls. Keep original handlers and their results intact.
- Implement damage dispatch once in shared gameplay and the existing mod sandbox. Thread source facts through
  melee, projectiles and spells. `CombatRules::damageToMonster` and `damageToCharacter` also serve calculations
  outside combat. Dispatch only on committed hits. Use both target branches of `GameplayCombatController`.
  Keep the world-specific work to supplying facts and applying results.
- The private `applyMonsterDamageEventHooks` currently runs indoors only. Preserve its MM9 semantics and
  keep `evt.SetHookDamage` private. Do not reuse a single mutable override for multiple mods. Audit outdoor
  reflection before shield absorption and `GameplayActionController`'s reuse of the original melee amount.
  Feed the resolved amount to damage-dependent effects, feedback and statistics at their respective stages.
  Keep separate the value sent to a shield and the HP actually lost.

### 4. Player options, loot and endings

- Let mods declare localized toggles, bounded integers and choices with defaults. Render through the existing
  Settings UI. Store gameplay choices per save under the mod ID, expose a read-only `mod.setting(key)` and
  validate loaded values. Keep player choices outside the mod files and their fingerprint.
- Reuse `LootFilter` and `GameplayLootFilter` for Standard and MAW. Start with opt-in mod presets for item
  types and actions the active ruleset supports. Let players override them. Protect quest items, unique
  rewards and existing always-kept items. Never auto-sell a drop when the ruleset lacks facts or valuation.
- Support named endings with a localized still and optional OGV. Resolve declared assets inside the mod.
  Use the existing movie queue, skip setting and completion screen. Show the still if playback is skipped
  or fails. Keep completion per mod and ending across reloads. Ship stills independently of video support.
  Before accepting OGV, follow the [file reader requirements](../modding/SECURITY.md) for limits, decoder
  validation and fuzzing. Update Studio, installer, archive and registry checks together.

## Verification before publishing

1. Keep schema, shared table catalogue, loader, Studio checks, `ModLuaApi.yml`, generated Lua reference and
   author examples in sync. Reject unsupported features before play. Preserve existing mods and save checks.
2. Add focused tests for invalid rows, stale spell patches, broken pieces, equip order, stat rebuilds, handler
   order, zero, invalid returns, error isolation, forbidden writes and the no-subscriber path.
3. Run the two-mod example under Standard and MAW in both map types, real time and turn based. Check party
   and solo, a caster switch in flight, multiple targets, immunity, shields, overkill, reflection, one kill
   credit, preview parity before target modifiers, save/load and map changes. Recheck MM9 scripted damage.
4. Exercise settings persistence, protected loot, skipped video, rejected media and one ending across reload.
   Check that no mod and an unrelated mod both skip Lua dispatch.

Before calling this sufficient for the conversion, ask the authors for one complete set, two difficult formulas,
one reactive combat effect, one spell change and one event they need to extend. In particular, find out whether
they require pre-resistance elemental changes, a secondary proc or replacement of a shipped event. None of those
follows from a request for damage access alone.

## Dispatch measurements on 2026-12-22

A local Linux release build on a Ryzen 9 5950X used one pinned thread. The test world called the game's
`modifyPartyHit`, `finishDamage` and `EventRuntime::executeHooks`, draining observers once per 32 hits.
The table reports median thread CPU time per hit and median elapsed time per group of 32 across 41
timed batches after three warmups. Each batch repeated the group to amortize clock reads. Other work
was running on the machine. These figures exclude simulation, rendering and map assets.

| Work at each hit | CPU per hit | Elapsed per 32 |
|---|---:|---:|
| Arithmetic control with dispatch compiled out | 1.52 ns | 0.049 µs |
| No mod | 1.91 ns | 0.061 µs |
| A mod with only a map entry observer | 1.91 ns | 0.061 µs |
| One spell ID filter misses | 0.19 µs | 6.0 µs |
| Eight spell ID filters miss | 1.12 µs | 35.9 µs |
| One matching modifier adds 1 | 1.11 µs | 35.7 µs |
| Two matching modifiers add 1 each | 2.13 µs | 68.3 µs |
| Eight matching modifiers add 1 each | 8.12 µs | 260 µs |
| Two modifiers and an observer updating a saved counter | 4.45 µs | 142 µs |
| One modifier with a 1000-iteration Lua sum | 9.87 µs | 316 µs |

The no-mod and unrelated-mod cases created no Lua session in this path. The sub-nanosecond difference
from the control is sensitive to compiler layout. The control measures only the cost of checking for
subscribers in this loop. In the small subscribed fixtures, scene setup took 1.2–2.0 ms including Lua
initialization. A first filter miss took about 3 µs after setup. Real scripts and map sizes vary.

Handlers run on the game thread. At 60 FPS the entire frame has 16.7 ms. For example, 1000 hits with
eight matching arithmetic modifiers would use roughly 8 ms at the measured rate. This is a linear
estimate. Individual frames can also include garbage collection and expensive native queries.
