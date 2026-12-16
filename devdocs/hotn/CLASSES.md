# Advanced classes (from the Advanced Class pack)

Status (2026-12-08): design. Part of [the HotN project](README.md), phases H4 (engine) and H5 (content).

## What the class pack does (source behaviour)

Read from the Advanced Class pack 6.1 (local copy in `reference/hotn_mods/advanced_class_6.1/`; own Lua in
`Scripts/General/zzzHOTN-Skills.lua`, `zzzHOTN-Summoners.lua`, `zzz_HOTN-Promo.lua`).

### The 25 classes

Class kinds 17-41, three steps each (ids 53-127), appended to the class tables. Promotions reuse an existing line's
promotion quests; on a continent without a trainer the class's skills rank up with level. Hotkeys: B summons, C uses
the class's ability.

| Class | Inspired by | Signature | Promotes as |
|---|---|---|---|
| Barbarian | Stronghold | stronger as health drops; dual-wields two-handed weapons | Knight |
| Battlemage | Stronghold | magic stuns; +50 % Air; B: goblin band | Sorcerer |
| Corsair | Cove | hits several enemies at once | Knight |
| Navigator | Cove | +50 % Water; splash; B: the crew | Sorcerer |
| Elementalist | Conflux | Mana Shield; +25 % elements; B: elemental guardian | Sorcerer |
| Beastmaster | Fortress | B: beasts; Grandmaster Identify Monster and Disarm | Archer → Ranger → Dark Elf |
| Trogmaster | Dungeon | melee; B: troglodyte slaves | Knight |
| Demonologist | Inferno | +50 % Fire; B: demons | Sorcerer |
| Diplomat | Harmondale | +100 % Mind; B: mercenaries | Cleric |
| Shaman | MM10, Heroes 5 | unarmed or elemental; +50 % Earth; Rage skill | Druid → Dragon |
| Voodoo Sorcerer | Heroes 6/7 | B: spirits; curses | Sorcerer |
| Mercenary | MM9/MM10 | fatal blow (x3 under 30 % HP); C: net | Knight |
| Runepriest | Deepflame dwarves | rune magic doubles damage | Cleric |
| Jarl | Northlands | hammer in the off hand; double rune damage; C: push | Knight |
| Freemage | MM10 | fatal blow; +25 % elements; C: time stop | Sorcerer |
| Trickster | Cove assassins | fatal blow; C: teleport behind the target | Archer → Thief → Vampire |
| Vindicator | Holy Empire | dual-wields two-handed swords; war cries | Cleric |
| Bone Guard | Heresh | dual-wields two-handed axes; undead | Knight |
| Demoniac | Inferno | an inner demon intervenes in combat | Knight |
| Witch | Fortress | slows on cast, heals on cast; +100 % Body/Mind/Spirit | Druid → Dragon |
| Alchemist | Tower | enchanted armour; chemical creations; lowest HP | Knight |
| Mystic | Sylvan | may drive foes into rage on hit; +100 % Body/Mind/Spirit | Druid → Dragon |
| Bard | Heroes 4 | may charm on hit; +100 % Mind | Archer → Dark Elf |
| Artificer | Factory | random elemental effect on hit; precision bonus | Archer → Dark Elf |
| Elder | Bulwark | shrinks foes on hit; B: kobold guard (a new monster) | Cleric |

The classes are played with new faces from Maestro's character pack (48 faces with 56-frame portraits and
paperdolls), which we may use (README, "Rights").

### How it is built

- **Abilities (C key)**: one key; the current member acts, else the first living Jarl, Freemage, Trickster, Thief,
  Mercenary or Knight. Movement writes positions each tick with no collision check.
- **Summons (B key)**: B casts spell 82 and a handler swaps it for the class's summon: one pet per owner, 50 % of max
  SP less mastery discounts, 30 s cooldown; the pet is a tier B (10 % tier C) existing monster made friendly
  (`Ally = Group = 9999`), attacks what its owner last hit, teleports back beyond 2,800 units, and is deleted on every
  map change or the owner's death. Pets give their owner kill experience.
- **Dual-wielding two-handed weapons**: while the inventory is open, every sword, axe and mace row is retagged as a
  one-handed dagger.
- **On-hit effects**: one damage handler for school bonuses, rage (up to +200 %), fatal blow, rune (x2 and lightning),
  splash, stun, demon possession, slow, berserk, charm, shrink, random bolts, and two defences (Mana Shield, Arcane
  Armor).
- **New skills** 54-77 through MAW's Skillz extension; one asm patch (`0x419AE2`).

### What it changes for parties without a new class

- Dodging: a 5-25 % chance to avoid a hit completely, at any mastery.
- Free ranks with level: Dodging, Stealing, Unarmed, Identify Monster, racial skills, Regeneration on some continents.
- Thieves lose all SP and elemental magic and gain fatal blow and a stun; Knights gain a charge.
- Minotaurs and Trolls dual-wield.
- Summon Wisp is replaced for every caster (35 % SP, one companion).
- Party damage to any allied monster is 0.
- Automatic promotion for the base classes too, across continents.
- Changed skill caps and starting skills for many base classes; more HP/SP for Paladins.
- Monster drops: bosses lose their bonus item; indoor monsters no longer wake when seen.

## What the engine has

From an audit of the engine (2026-12-08):

| Area | Have | Missing |
|---|---|---|
| Classes | Data tables (`class_extra`, `class_multipliers`, `class_skills` columns, starting skills, `character_data`); MAW appends classes 53-64 with `append` and `appendColumns` (`rulesets/maw/ruleset.yml:129-170`); party creation lists any number | `CanonicalClassNames` is a fixed 65-entry array; promotion chains are if-chains (`game/party/SkillData.cpp:51, 522-769`); named mods have no `appendColumns` |
| Skills | Ids 0-49 (44-47 MAW, 48 Implants, 49 Arcane); saved by name; teacher topics | Fixed 50-entry array, fixed skill-sheet groups, guild skill lists in code (`HouseTable.cpp:~640-733`), skill lists repeated in about 35 files |
| Promotion | MAW's automatic promotion from qbits (`rules/maw/MawPromotions.h`, `data/promotions.yml`) | Not in Standard |
| Summons | Native Summon Wisp through `summonFriendlyMonsterById` (`PartySpellSystem.cpp:240-283`), summoner saved, timed expiry, ally kill rewards (`ExperienceRules.h:29-32`) | Class summon (monster by class and mastery, SP share, one pet), model preload beyond wisps (`MapAssetLoader.cpp:256`), following across maps, co-op check |
| Abilities | MAW's Knight Charge key and cooldown (`MawClassRules.h:71-98`), solo talents with saved cooldowns, quick spells, Battle Orders; Arcane Force Wave and Time Stop spells | A per-character ability slot with saved cooldowns outside solo mode; Blink, Net, Sap effects |
| Damage | Named damage pipelines and about 40 virtual hooks in `CombatRules` (`rules/CombatRules.h:339-509`): `applyPartyHitEffects`, `characterEvades`, `absorbCharacterDamage` | Only one ruleset is active: no way to add stages over both Standard and MAW |
| Wielding | `ItemRules::wield` (`ItemRules.cpp:129-143`); MAW's racial dual-wield (`MawItemRules.cpp:2043-2079`) | Per-class rules as data |
| Lua | `MonsterKilled`, `MonsterDamage` (indoors only), party calls (`EventRuntime.cpp:11047-11322`) | `MonsterDamage` outdoors; party-damage, on-hit, key and tick hooks for content |

## Our design

### Package

A content layer `advanced_classes` (`assets_dev/engine/layers/advanced_classes/`, mechanism in [README](README.md)):
class rows, columns and starting skills as table patches, abilities and summons as data, art in the layer. It works
over Standard and MAW: its rules come in as an add-on stage list the active ruleset runs after its own (item C4).

The changes to base classes (Dodging, Thieves, Summon Wisp, auto-promotion of base classes, skill caps) are a separate
switch in the same layer, off by default (README, D6).

### First wave

Six to eight classes, chosen so that each engine system is proved once:

| Class | Proves |
|---|---|
| Barbarian | rage stage, dual-wield rule (two-handed weapons) |
| Beastmaster | class summon (beasts), pet orders |
| Demonologist | class summon (demons), school bonus |
| Trickster | ability slot (blink behind the target), fatal blow |
| Jarl | ability slot (push), off-hand hammer rule |
| Witch | on-cast effects (slow, heal) |
| Bard | on-hit control (charm) |
| Mercenary | ability slot (net), fatal blow |

Others follow on the same systems. Elder's kobold needs a new small monster model (MODELS_3D.md).

### Abilities

Class abilities are spells with a `cooldown` field and an `ability` flag (rows in the layer's `spells.txt` patch), cast
from a per-character ability slot: one key (default C, rebindable and on the gamepad), a cooldown shown on the HUD
portrait (`devdocs/HUD_RENDERING.md`), the cooldown saved per character. The spell plumbing gives targeting, effects,
sounds, co-op and turn-based handling for free. Movement abilities (blink, charge, push) use the existing collision
code; no position writes.

### Summons

A class summon generalises Summon Wisp: a row per class gives the monster family per mastery, the SP share, the pet
limit (1) and the cooldown. Pets follow the party across map transitions and are re-placed beside it on arrival
(Wisp-style despawn becomes an option). Kill experience goes to the summoner
(`MonsterKillReward::byPartyAlly`). Every summoned family has a 3D model already (goblins, pirates, elementals,
beasts, troglodytes, demons, mercenaries, ghosts), apart from Elder's kobold; the summon-model preload becomes
data-driven.

Indoors, Summoner pets plan routes and move with at most the party's radius (37) and height (160). They keep their
full size for combat and display.

### On-hit effects, school bonuses, evasion

Add-on stages in the damage pipelines (`rules/DamagePipeline.h`) that the layer registers by name and the active
ruleset runs after its own: `school_bonus`, `rage`, `fatal_blow`, `rune`, `splash`, `on_hit_spell` (slow, charm,
berserk, shrink, random bolt), `mana_shield`, `arcane_armor`. Parameters per class in a data table, so balance needs
no code.

### Promotions

MAW's automatic promotion (`rules/maw/MawPromotions.h`) moves to the base as an opt-in rule. The layer's classes name
the line whose promotion qbits they follow. "A skill with no trainer on this continent ranks up with level" is a layer
option for its own classes only.

### Art

Portraits and paperdolls are 2D UI art in OpenYAMM (`assets_dev/engine/icons_x2`), so they stay images. Maestro's
character pack (48 faces, each a 56-frame portrait set and a paperdoll: body, hands, weapon-arm parts; LOD entries
`zhotn01`-`zhotn48` in the pack's `mmmerge.icons.lod`) may be used directly (README, "Rights"):

- Prefer his HD originals (item 3 of [MAESTRO_REQUEST.md](MAESTRO_REQUEST.md)): downscaled once to the x2 tier,
  no restoration. Without them: extract the 48 sets, map each face to the classes and races it suits, and restore
  them to the x2 tier the way the existing portraits were restored (`assets_dev/engine/icons_x2`, lower-case names, rows in `character_data.txt` after
  Kreegan's 83+).
- Paperdolls go into the doll tables (`doll_types.txt`) with the pack's offsets as the starting point; check every
  item slot on every new doll.
- Still ours to make: class and ability icons, and faces for any class the 48 do not cover.

## Work items

| # | Item | Size |
|---|---|---|
| C1 | Class and skill registries from data: no fixed arrays or if-chains, guild skills as data, one skill list | L |
| C2 | Id-range domains for classes, kinds and skills; allocation with MAW and Kreegan | S |
| C3 | Layer table patches with `appendColumns` | S |
| C4 | Add-on stage lists over the active ruleset (damage, on-hit, evasion, wield, absorb) | M-L |
| C5 | Automatic promotion in the base, opt-in | S-M |
| C6 | Ability slot: spells with cooldowns, key and pad binding, HUD, saved cooldowns | M |
| C7 | Ability effects: Blink, Net, Sap, Charge for any class, Push | S each |
| C8 | Class summon: table, pet limit, follow across maps, preload, experience, co-op | M |
| C9 | The on-hit stages of the first wave | M |
| C10 | `MonsterDamage` outdoors; a party-damage hook for content Lua | S-M |
| C11 | Localization of layer text (layer tables in `extract`) | S |
| C12 | Art: Maestro's 48 faces and dolls extracted, restored to x2 and bound; class and ability icons | M (art) |

## Tests

- Unit: class and skill registries load MAW's and the layer's rows; stage maths (rage curve, fatal blow, school
  bonuses).
- Scenarios per first-wave class: create the class, gain levels, promote, use the ability, summon, save/load with an
  active pet and a running cooldown, change maps with a pet.
- Standard and MAW games without the layer: classes, skills and damage identical to today.
- Co-op: a guest with a summoner; pet ownership and kill experience on the host.
