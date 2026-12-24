# Equipment, spells and combat in a format 2 mod

Start at the [modding root](README.md). Check `oymap mod tables item_sets`, `oymap mod tables spells` and
`oymap event-functions --mod --reference` against the build you will ship. The
[Lua reference](../plans/MOD_LUA_API.md#the-functions-and-their-forms) lists callable names.
For player options, loot presets and endings see [Player options and endings](OPTIONS_AND_ENDINGS.md).

The example mod's [hunters.lua](../../examples/mods/bloodmoon_isle/mods/bloodmoon_isle/scripts/hunters.lua) and its
`item_sets.yml` show a set, a damage rule and three observers in a real mod.
For a smaller runnable example see the [two-mod scenario](../../tests/scenarios/mods/combat_hooks.yml) and its
[fixture mods](../../tests/scenarios/mods/fixtures/combat_hooks).

Use a table for a fixed rule. It works during a stat rebuild or spell preview and costs no combat callbacks.
Use a modifier only for decisions that need facts about a hit. Use an observer to count outcomes.

## A two-piece set and a spell patch

This example uses sample IDs. Reserve a free item range first. Merge these keys into your format 2 `mod.yml`.
Keep only the tables, scripts and feature revisions you actually use.

```yaml
idRanges:
  items: {begin: 14001, end: 14002}
tables:
  - {table: items, append: tables/items.yml}
  - {table: item_effects, append: tables/effects.yml}
  - {table: item_sets, append: tables/sets.yml}
  - {table: spells, patch: tables/spells.yml}
scripts: [events/combat.lua]
api: "1.1"
lua_api:
  version: "1.1"
  features: {equipment: 1, combat: 1, observers: 3}
```

In `tables/items.yml`, add wearable items with a local `set_id`. Use lowercase identifiers as for mod IDs.
The game qualifies the name with the owner. A mod may assign only its own new items.

```yaml
- {number: 14001, picture: item001, name: Ash, value: 10, equip_stat: Ring, set_id: ember}
- {number: 14002, picture: item001, name: Coal, value: 10, equip_stat: Ring, set_id: ember}
```

In `tables/effects.yml` give Ash one Might per five learned Sword ranks, starting at rank 10.

```yaml
- item_id: 14001
  formula_stat: might
  formula_source: Sword
  formula_minimum: 10
  formula_scale: 1
  formula_divisor: 5
  formula_cap: 10
```

In `tables/sets.yml` each threshold is a separate row. At two intact pieces both rows apply.
Counts use occupied slots on the same member, so two intact copies in different ring slots count twice.
Broken items stop contributing. Use each threshold once per set. Studio rejects counts above the available
slots, such as seven rings or two pairs of boots. Test the combination on a class that can wear it.
The inspection panel shows all thresholds in ascending order.

```yaml
- {set_id: ember, required_piece_count: 1, fire_resistance: 5}
- {set_id: ember, required_piece_count: 2, spell_damage_pct: 20}
```

Both tables take the same bonus fields. Use `oymap mod tables item_effects` for the full list, including
`health_regen_per_second`, `spell_regen_per_second`, `melee_damage_pct` and `ranged_damage_pct`.
Under Standard both regeneration fields add their per-second amounts. Under MAW a positive item value
counts as one regeneration artifact for that resource, regardless of magnitude. Set thresholds still add
the literal per-second amounts. Each row can have one computed primary bonus alongside its fixed effects.

| Field | Rule |
|---|---|
| `formula_stat` | `might`, `intellect`, `personality`, `endurance`, `accuracy`, `speed` or `luck` |
| `formula_source` | `level`, a lowercase primary stat including permanent bonuses, or a learned skill such as `Sword`. An unlearned skill gives zero. |
| `formula_minimum` | Skip the computed part below this source value. Default 0, maximum 100000. |
| `formula_base`, `formula_scale` | Signed integers from −1000 to 1000, default 0. Supply at least one nonzero value. |
| `formula_divisor` | 1 through 10000, default 1 |
| `formula_cap` | Absolute limit from 1 through 1000, default 1000 |

The game adds `base + (source * scale) / divisor`, dividing toward zero, then limiting the bonus to
`[-cap, cap]`. At rank 14 Ash grants 2 Might. Other equipment and active buffs cannot feed the formula.

In `tables/spells.yml`, give all party casters a 20% increase to Fireball's roll.

```yaml
- target: engine:spell/6
  expect: {party_damage_percent: 100}
  set: {party_damage_percent: 120}
```

The field accepts 1 through 1000 and defaults to 100. It applies to the original cast ID before equipment,
map adjustments and target mitigation, using integer division. The preview includes it. Each rolled missile
uses it once. The normal [patch conflict rules](TABLES.md) apply. Only existing spells with supported
damage rolls accept patches. New IDs, costs, targeting, spell behavior, monster spells, percentage HP,
executions and persistent effects have no patch interface here.

## Changing a hit

Register at file scope in `events/combat.lua`. This example gives a further 25% against monster type 42
when the caster wears two pieces. Change that sample type to a real target in your encounter.

```lua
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

A modifier may query state and calculate. Return nothing or `nil` for no change, or one integer from
0 through 10000000. Returning 0 stops subsequent modifiers. Mutating the argument has no effect.
A bad return, forbidden action or Lua error disables that callback for the map session. The last valid
number continues to the next mod. Keep persistent writes in observers.

Global handlers run before map handlers. Within either scope the order is enabled mod order, then
registration order. At 80 damage a quarter increase followed by a second mod subtracting 10 yields 90.
In reverse order it yields 87. Both see `originalAmount == 80`.

Direct member versus monster attacks enter once per positive resolved target hit, including melee,
ranged impacts and damaging spell hits on these paths. A blast can generate several calls. Resistance and
hit tests have already happened. Monster story rules, shield absorption and exposure can still change HP
loss. On incoming attacks a personal shield can spend charge before the modifier. Class scaling, other
protections and shared damage can follow it. A zero return preserves cast costs and melee on-hit effects
such as stun. A projectile keeps the weapon and spell from launch across save and reload.
Use `monster_killed` for kill credit. No modifier for previews, misses, environmental damage, damage
sharing, reflection, instant death, friendly fire, pets or hirelings. Do not rely on periodic damage or
scripted HP changes entering this path.

### Damage fields

Filter on any combination of the first five rows. All supplied fields must match exactly. `{}` matches
everything. An absent optional field reads as `nil`. Member slots and actor indices start at zero.

| Filterable fields | Meaning |
|---|---|
| `map`, `sourceKind`, `targetKind` | Map file name with extension (`out09.odm`, not the name the game shows) and roles `member` or `monster` |
| `sourceMember`, `targetMember` | Only the member side has a party slot |
| `sourceActor`, `targetActor`, `sourceMonster`, `targetMonster` | Only the monster side has a map-local actor index and a monster type ID |
| `attack`, `damageType`, `critical` | `melee`, `ranged` or `spell`, primary `const.Damage` number (including Arcane 13), critical boolean when known |
| `spellId`, `weaponItemId` | Original cast or striking weapon ID, when applicable and known |

`originalAmount` and `amount` are read-only input and running result. `hpBefore` and `maxHp` are the target's hit points
before the hit and its maximum (feature `combat: 2` and `api: "1.2"`; a member's maximum counts the health an aura
reserves). A `damage_applied` snapshot adds
`hpAfter`, `hpLost` (nonnegative decrease) and `killed`. HP loss can be zero. The observer
uses recorded facts after resolution. Equipment queries see current gear. Never save an actor index as
a permanent identity.

With `api: "1.2"` and `combat: 2`, this boss yields at a tenth of its health instead of dying. Shields and exposure come after the modifier, so leave
some room when the monster has them.

```lua
mod.modify("damage", {targetMonster = 20102}, function(hit)
    local least = hit.maxHp // 10
    if hit.hpBefore - hit.amount < least then
        return math.max(0, hit.hpBefore - least)
    end
end)
```

### Cost and failure handling

Damage modifiers are synchronous. Even deferred observers run on the game thread. With no subscribers
the world checks cached C++ flags and skips Lua dispatch, hit tables and the observer queue. With
damage subscribers the scene prepares the Lua session during loading. The engine checks exact filters in
C++ before invoking Lua. A broad callback runs once per
target and missile. Ten targets and three matching modifiers mean thirty calls, plus any observers.
A handler has a 20000 VM instruction budget on an outermost gameplay call, checked in steps of 1000.
Nested calls share the outer budget. This is a runaway-loop guard. Native function time, allocation,
garbage collection and many cheap callbacks can still delay a frame.

Prefer one narrow filter per rule. Keep each callback to a few scalar queries and arithmetic. Avoid
inventory scans, building strings, per-hit messages and unbounded loops. Use an equipment observer
when you only need to react to a change. Never poll for hits using timers.

## Other observers and queries

One program (the global scripts, or one map's) holds at most 100 observers and damage modifiers, shared by every mod
that is on. Register one handler and test the payload in it, rather than one handler for each monster or item.

```lua
mod.on("equipment_changed", {member = 0}, function(e)
    mod.set("pieces", mod.equippedSetCount(e.member, "ember"))
end)

mod.on("spell_cast", {spellId = 6}, function(e)
    mod.set("casts", mod.get("casts") + 1)
end)

mod.on("event_completed", {map = "out09.odm", scope = "map", event = 41}, function(e)
    mod.set("visited", 1)
end)
```

Replace the example map and event with the actual pair. These observers accept `map` plus the fields below.

| Name | Payload and timing |
|---|---|
| `equipment_changed` | `member`, `slot`, `previousItem`, `item`. Empty is 0. Successful ID changes are queued in slot order. No notification for repairs or a stat rebuild. |
| `spell_cast` | `member`, `spellId`. One committed party cast, including a volley. A later miss still counts. |
| `event_completed` | `event`, `scope` (`map` or `global`). Ordinary event or NPC topic after completion, including a resumed answer. A locked chest that ends the handler early skips this observer. |

To run something before an event of the game or in its place, see
[Replacing an event](LUA.md#replacing-an-event-of-a-shipped-map).

Slots 0 through 9 are off hand, main hand, bow, armor, helm, belt, cloak, gauntlets, boots and amulet.
Rings use 10 through 15. Gameplay observers may query, write owned counters with `mod.set` or
`mod.mapSet`, change owned quest bits, show status text or play a sound. They cannot equip, cast,
start a transition or deal more damage. Damage modifiers and gameplay observers cannot draw or reseed
random numbers, including through cached references to `math.random` and `math.randomseed`.
`oymap mod check` names such a call (`evt.SetMonGroupBit is unavailable in a gameplay observer`) in a handler written in
the `mod.on`, `mod.modify` or `RegisterCanShowTopic` call, or given there by the plain name of a function the same file
defines once. It does not look inside a function the handler calls or stores: play every handler once. To change
the world on a hit, set a counter or quest bit in the observer and act on it in a map timer or another event.

With `equipment: 1`, read carried gold via `evt.GetGold()`, a displayed primary stat via
`evt.GetPlayerStat(0, "might", "base")` or `"actual"`, and equipment via
`evt.PartyMemberHasEquippedItem(0, 14001)` (includes broken gear). `mod.equippedSetCount(0, "ember")`
counts intact pieces belonging to your mod.

## Agent acceptance checks

Run the [ordinary mod checks](README.md). Equip the rings both ways, break one, repair it and reload.
Check the formula just below and at the threshold. Compare the spell preview with each mod alone and
both enabled. Test a miss, a shield, a zero return, overkill, a volley, a caster switch in flight and
a multi-target blast. Compare hits and cast counts in both map types and rulesets you support. Exercise
a question and its resumed answer. Check the game log for disabled handlers before packaging.
