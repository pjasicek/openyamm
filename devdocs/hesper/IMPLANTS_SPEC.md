# Implants: build spec

Lane K4 of the Hesper map-1 program (`level_generation/projects/hesper_hive/MAP1_PLAN.md`), 2026-11-25. A code read
and a build plan. Line numbers are those of the tree on 2026-11-25.

**Status (2026-11-25, lane KI):** implemented with the decider rulings below, save version 204
(`SaveVersionImplantSockets`, which also brings the LavaWalk party buff of H-59). Deviations from this plan: an
Implant item without an `implants` row is an error only in a package that brings rows (Hesper's October stage keeps
its unfittable Implant items); `NoKnockback` on any member anchors the whole party (a charge throws the party, not a
member); Kreegan Heart's Master line is the flag `RegenerationDoubledWhenCalm`; the Lantern's and the Archive's hooks
are `Hesper.lanternImplants()` and `Hesper.archiveTerminal()` (hesper_common.lua); the scenario step `fit_implant`
fits a carried implant. **Hesper gate (v3.4):** Implants exist only while a mounted world provides the `implants` table
(`implantsAvailable()`, set once at data load); without it nothing shows, lists, teaches or applies them, and implant
items never come from random loot or shops even with Hesper. Progress, tests and captures: `level_generation/projects/hesper_hive/lanes/KI.md`.

**Redesign (DECISIONS H-91, 2026-11-26, lane KI2; supersedes H-83's stages and every mastery line below):** two
stages (II at 250 party-credited kills, MAW 750 through `implants.evolve_factor` 3); no masteries (Implants level 1
opens all six sockets, class cap Normal, the Lantern teaches nothing); each implant has one or more parts
(`ImplantEffect`, `game/tables/ItemTable.h`), each base + per level x min(Implants level, 50) per cent of the wearer's
totals, applied last (Converter first); MAW's values per part are the implants table's `maw_` columns. The mastery-line
features (HalfBurnDamage, NoKnockback, the minimap radar, Fearsome, calm regeneration, leech, reflection flags, stage
III) are removed. The implants table layout: one row per part, columns by header name (`item_id socket effect base_i
per_level_i base_ii per_level_ii maw_base_i maw_per_level_i maw_base_ii maw_per_level_ii except evolve_ii
evolve_sound`). Rules and numbers: `level_generation/projects/hesper_hive/concept/implants_ui/REDESIGN_20261126.md`;
work notes: `level_generation/projects/hesper_hive/lanes/KI2.md`. Sections 1-9 below describe the H-41..H-83 system.

Rulings this follows:

- The user (DECISIONS.md H-38): "implants = new skill, per character. parallel to the 'jewelry' view." Implants are
  items worn in six sockets on an overlay the size and place of the jewelry overlay, opened by a second button beside
  the magnifier, shown only for a character who knows the skill. Learned in the Archive of the Eaten.
- The decider (H-41): sockets and masteries as on the design page; each Lantern grant still needs skill 4 / 7 / 10;
  every class can reach Grandmaster; implant numbers are a balance dial.
- The design data: `level_generation/projects/hesper_hive/concept/two_maps/design.py:520-545` (`IMPLANT_SOCKETS`,
  `MASTERY`, `IMPLANTS`) and its text at `:575-622`.
- Engine work must add nothing visible or costly to MM6-MM9 or Xeen until a character learns the skill, and MAW must
  accept it.

## 0. What already exists

The October Hesper stage (commit 8a6d10f9d2, "hespert world engine support WIP") built a first implant system, never
used by any content in `assets_dev`. Implants reshape it rather than start over:

| Piece | Where | State |
| --- | --- | --- |
| Skill `Cybernetics`, id 48, a *technology* skill (raised with tech points, every class Grandmaster) | `game/party/SkillData.h:37-45`, `SkillData.cpp:121-171` (names), `:195` (Technology sheet group), `:461-468` (`isTechnologySkill`, `isRulesetSkill`) | Rename to Implants, make it an ordinary skill |
| `Character::implants`, `std::array<uint32_t, 4>` of item ids | `game/party/Party.h:110-112` | Grow to six, one per socket kind |
| `implantSocketCount()` (one socket per mastery), `showsImplantSockets()` | `Party.h:246-249`, `Party.cpp:2027-2041` | Socket kinds open by mastery |
| `Party::fitImplant` / `takeImplant` (equip stat `Implant`) | `Party.h:957-962`, `Party.cpp:1982-2025` | Check the socket kind |
| `applyImplants`: best of a family, +5 % per Cybernetics rank | `Party.cpp:56-136`, called at `Party.cpp:9665-9668` | Replace: fixed amount per level plus a mastery line |
| The "Augment row": four 30 x 30 sockets inside the jewelry overlay | `assets_dev/engine/ui/gameplay/character.yml:1887-1915`; drawn at `game/ui/GameplayPartyOverlayRenderer.cpp:10286-10331`; input at `game/gameplay/GameplayPartyOverlayInputController.cpp:3038-3058`, `:4064-4106` | Move to its own overlay |
| Pointer target `ImplantSocket` | `game/ui/GameplayOverlayTypes.h:509-510`, `:529` | Keep |
| Save field, `SaveVersionCharacterImplants = 134` | `game/maps/SaveGame.cpp:196-197`, write `:1800`, read `:2023` | Version bump, six sockets |
| EVT variable `CyberneticsSkill = 0x0144` | `game/events/EvtEnums.h:183`, `EventRuntime.cpp:1232`, `:2294`; Lua `assets_dev/engine/scripts/common/event_support.lua:199`, `:453` | Rename |
| Co-op merge of implants with the equipment | `game/coop/CoopCharacter.cpp:60`, `:106`, `:202` | Unchanged |
| Test | `tests/TechnologySkillTests.cpp:588-629` ("implants: Cybernetics opens the sockets...") | Rewrite |

No world in `assets_dev` grants Cybernetics or holds an implant item (`grep` 2026-11-25), so the rename changes
nothing a player has.

## 1. Data model

### 1.1 The skill

- Canonical name `Implants`, keeping id 48 (`CyberneticsSkillId` becomes `ImplantsSkillId`, `SkillData.h:45`); alias
  `cybernetics` -> `Implants` in `SkillAliases` (`SkillData.cpp:213`). Display name `Engine::trNoop("Implants")` in
  `DisplaySkillNames` (`SkillData.cpp:274-302`). Skill ids are positions in `CanonicalSkillNames`
  (`SkillData.cpp:118-171`), so the name changes in place and no id moves.
- Not a technology skill: drop `|| *skillId == CyberneticsSkillId` from `isTechnologySkill` (`SkillData.cpp:461`), and
  out of `TechnologySheetSkillNames` (`:194-196`) into `MiscSheetSkillNames` (`:189-192`). It is then raised with skill
  points at Standard's cost, the new level (`game/rules/SkillRules.cpp:15-19`; `Party.cpp:4987`, `:2225`).
- Every class can reach Grandmaster (H-41): `ClassSkillTable::getClassCap` returns Grandmaster for it, beside the
  technology rule (`game/tables/ClassSkillTable.cpp:352-356`). A code rule, not a `class_skills.txt` row: the engine
  table is engine-only (`game/data/GameDataLoader.cpp:3324`, no world contribution) and MAW overrides it and appends
  twelve class columns (`assets_dev/engine/rulesets/maw/ruleset.yml`, `class_skills.txt` entry with `appendColumns`),
  so a data row would leave MAW's classes without the cap.
- No class starts with it: no `class_starting_skills.txt` row (read only from the engine package,
  `GameDataLoader.cpp:3331`; `ClassSkillTable::getDefaultSkillsForCharacter`, `ClassSkillTable.cpp:759-790`).
- A new predicate `bool isTaughtOnlySkill(const std::string &)` in `SkillData.h`: technology skills and Implants.
  Every place that today skips technology skills so they never show where a class's skills are listed uses it:
  - `game/ui/screens/NewGameScreen.cpp:1612-1616` (the class card's skills by cap: without this every class card
    would list "Implants: Grandmaster"), `:418-421` (debug Lich);
  - `game/gameplay/MercenaryRecruitmentRuntime.cpp:547-551` (mercenary skills);
  - `game/party/Party.cpp:439-447` (`grantAllSkills`), `game/debug/MawTestParties.cpp:162-166`;
  - `game/rules/maw/MawSkillRules.cpp:369` (MAW's respec keeps it, see section 6);
  - `game/gameplay/MasteryTeacherDialog.cpp:142` keeps `isTechnologySkill` (technology prices only).
- Description: one row `Implants` in `assets_dev/engine/data_tables/english/skill_des.txt` (engine-only, read at
  `GameDataLoader.cpp:3484`; shown only on a character who has the skill). MAW's `skill_des` contribution is
  override + append keyed by name (`ruleset.yml:239-243`), so the row passes through.

Answer to "can a world add a skill row": no. Skill identity is code (`CanonicalSkillNames`), and caps, starting skills
and descriptions are engine tables with no world contribution. The engine package carries the skill; Hesper carries
only the items, their implant rows and the Lua that teaches.

### 1.2 Socket ids

Six socket kinds, not `EquipmentSlot` values. `EquipmentSlot` (`game/party/CharacterState.h:41-59`) is walked by
sixteen-entry arrays in the equipment rebuild (`Party.cpp:9608-9642`), the paperdoll, shops, corpses, mercenaries and
the save's `CharacterEquipment`; implants never sit on the paperdoll, so they keep their own array as today.

```cpp
// game/party/CharacterState.h, after EquipmentSlot
enum class ImplantSocket : uint8_t { Cranial, Cardiac, Spinal, Dermal, Optic, Neural };
constexpr size_t ImplantSocketCount = 6;
// The mastery of Implants that opens each socket (design.py IMPLANT_SOCKETS).
constexpr std::array<SkillMastery, ImplantSocketCount> ImplantSocketMastery = {
    SkillMastery::Normal, SkillMastery::Normal, SkillMastery::Expert,
    SkillMastery::Expert, SkillMastery::Master, SkillMastery::Grandmaster};
```

Data names: `cranial`, `cardiac`, `spinal`, `dermal`, `optic`, `neural`. `Character::implants` becomes
`std::array<uint32_t, ImplantSocketCount>` indexed by socket (`Party.h:112`). `implantSocketCount()` is replaced by
`bool implantSocketOpen(ImplantSocket) const` (skill learned and mastery at least the socket's).
`showsImplantSockets()` keeps its rule: the skill, or any implant fitted (so one can still be taken out).

### 1.3 Implant items

An implant is an ordinary world item (Hesper's id range 11000-11999, `output/hesper_hive/root/worlds/hesper/world.yml`
`idRanges.items`), written by `level_generation/projects/hesper_hive/world/tools/build_world.py` from
`world/source/items.yml` like the others (`build_world.py:579` writes `item_effects.txt`):

- `items.txt`: equip stat `Implant`, skill group `Misc`, `Not identified name` the socket's label ("Dermal Implant",
  shown as the type line by `resolveItemInspectTypeText`, `GameplayPartyOverlayRenderer.cpp:2676-2705`),
  `ID/Rep/St` 0 (never needs identifying, `game/items/ItemRuntime.cpp:107-112`), random treasure weights 0 and no
  `loot.yml` class (never random loot), an `effect_profile`.
- `item_effects.txt`: the **per-level** amounts, the existing columns (`game/tables/ItemTable.cpp:231-308`, loaded at
  `:983-1020`). For an implant these numbers are multiplied by the Implants level; nothing else reads them, since an
  implant is never in an `EquipmentSlot`.
- A new world table `implants` (TSV, `idDomain: items`, `mode: append`), one row per implant:

| Column | Meaning |
| --- | --- |
| `item_id` | the implant item |
| `socket` | `cranial` ... `neural` |
| `per_level_text` | the per-level line as the player reads it ("+3 fire resistance"); text column |
| `line_mastery` | `expert`, `master` or `grandmaster` |
| `line_per_level` | 1: the line's amounts are also per level (Rage Gland); 0: fixed |
| `line_text` | the mastery line as the player reads it; text column |
| `might` ... `recovery_pct` | the line's effect, the `item_effects` columns from `might` on, parsed by `parseContentEffect(row, 6, ...)` as `workshop_mods` does at column 3 (`ItemTable.cpp:1047`) |

Loader: `ItemTable::loadImplantRows` beside `loadWorkshopModRows` (`ItemTable.h` near `:205`), stored as
`std::unordered_map<uint32_t, ImplantDefinition>` with `const ImplantDefinition *implant(uint32_t itemId) const`.
The contribution joins the list at `GameDataLoader.cpp:4939-4995` (`item_effects`, `item_sets`, `workshop_mods`,
`item_aliases`). Validation at load: every `Implant` item has a row, every row names an `Implant` item, no implant
effect carries an `Implants` skill bonus (circular). A world without the table loads exactly as today.

```cpp
struct ImplantDefinition
{
    ImplantSocket socket = ImplantSocket::Cranial;
    std::string perLevelText;
    SkillMastery lineMastery = SkillMastery::Grandmaster;
    bool linePerLevel = false;
    std::string lineText;
    ItemContentEffect line;
};
```

### 1.4 Effect fields the examples need

| Implant (design.py:534-545) | Per level (item_effects) | Mastery line (implants row) | New engine piece |
| --- | --- | --- | --- |
| Ember Lattice | `fire_resistance` 3 | Master: flag `HalfBurnDamage` | flag |
| Chitin Graft | `armor_class` 2 | GM: flag `NoKnockback` | flag |
| Ichor Filter | `body_resistance` 2 (see 4.2) | Master: flag `DiseaseImmunity` (exists) | - |
| Kreegan Heart | `health_regen_per_second` 0.1 | Master: see 4.4 | open question |
| Rage Gland | `might` 2 | Expert, per level: `melee_damage` 1 | - |
| Neural Loom | `intellect` 2, `personality` 2 | Master: `spell_regen_per_second` 0.1 | - |
| Reflex Mesh | `recovery_pct` 1 | GM: flag `ParalysisImmunity` (exists) | column |
| Hunter's Eye | `accuracy` 2, `ranged_damage` 1 | Master: flag `MonsterRadar2000` | flag |
| Hive Whisper | the seven stats 1 each | GM: flag `Fearsome:hesper_hive` | flag |

New flags go into `isSupportedContentEffectFlag` (`ItemTable.cpp:149-230`; numbered and `prefix:` forms follow the
`Resonator`/`Coupler` pattern at `:207-228`). New column `recovery_pct` is appended after
`melee_recovery_reduction_ticks` (`ItemContentEffect`, `game/tables/ItemTable.h:37-80`; parse `ItemTable.cpp:295`);
absent cells read 0, so every existing `item_effects` and `workshop_mods` file is unchanged.

## 2. Save change

- `SaveVersionImplantSockets` = the next free version (203 is current, `SaveGame.cpp:29`, `:364`; take the number
  when the change lands, since other sessions bump it too).
- Write `value.implants` as the six-element array at its current place (`SaveGame.cpp:1800`).
- Read (`SaveGame.cpp:2023`): below 134 nothing; from 134 to the new version, read the old
  `std::array<uint32_t, 4>` and **discard it**: old sockets were positional with no kind, and their ids (11200-11330,
  the October stage) now fall inside Hesper's new item range and would name other items. Sockets load empty, as the
  ruling asks. Log once per save if a discarded value was non-zero.
- Co-op: characters travel in the save encoding (`SaveGame.cpp:6710-6729`), and admission compares the save version
  (`game/coop/CoopProtocol.h:8-12`), so no `ProtocolVersion` change. `CoopCharacter.cpp:60/106/202` compare and merge
  the array whole and need nothing.
- Test fixture to adjust: `tests/RulesetTests.cpp:673-676` re-stamps a current save as version 180 and computes
  offsets with `sizeof(Character::implants)`; with six sockets it must also cut the two extra values so the 180
  reader finds four.

## 3. UI

### 3.1 Layout (`assets_dev/engine/ui/gameplay/character.yml`)

- Delete the Augment row (`CharacterDollImplant1Slot` ... `4Slot`, `:1887-1915`).
- New panel `CharacterDollImplantsOverlayPanel` beside `CharacterDollJewelryOverlayPanel` (`:1821-1829`), same anchor
  (`top_right`), size 176 x 345, `z_index: 90`, `asset: obsidian_reading_surface`, children:
  - `CharacterDollImplantsBody`: the body schematic (new art `obsidian_implants_body`, Codex image generation, same
    Obsidian palette), full panel;
  - six 40 x 40 sockets `CharacterDollImplantCranialSlot` (68, 22), `...CardiacSlot` (68, 112), `...SpinalSlot`
    (68, 196), `...DermalSlot` (14, 132), `...OpticSlot` (122, 38), `...NeuralSlot` (122, 132) (design.py:522-526).
    All clear the magnifier's corner (x 137-170, y 277-327 in panel coordinates, note at `:1893-1894`).
- New button `CharacterImplantsButton` beside `CharacterMagnifyButton` (`:2012-2025`): `bottom_right`,
  `offset_x: -40`, `offset_y: -50`, 33 x 51, `z_index: 95`, new art `obsidian_action_implants` (normal, pressed,
  highlighted, selected as the magnifier).

### 3.2 State and drawing

- `GameplayUiController::CharacterScreenState` (`game/ui/GameplayUiController.h:670-673`) gains
  `bool dollImplantsOverlayOpen`. Opening one overlay closes the other. Every place that clears
  `dollJewelryOverlayOpen` clears both: `GameplayPartyOverlayInputController.cpp:2269`, `:3739`, `:3766`, `:3872`,
  `game/outdoor/OutdoorGameView.cpp:3814`; and both close when the selected member changes to one who cannot see the
  button.
- The places that hide paperdoll parts under an overlay test "either overlay open": the native composite
  (`GameplayPartyOverlayRenderer.cpp:9403`), the hand layers (`:10416`, `:10435`, `:10474`). Jewelry-only tests stay
  jewelry-only (`:10249`, `:10337`, `:10562`, `:10635`; `isVisibleInCharacterDollOverlay`, `:2501-2506`). Under the
  implants overlay the body items show through (as under the jewelry one) and no equipment slot is a pointer target.
- Renderer (`GameplayPartyOverlayRenderer.cpp`, the layout loop around `:10249-10338`): skip
  `characterdollimplantsoverlaypanel` unless it is open; when open, draw the panel as the jewelry one
  (`renderPanel(..., 0.45f, 134)`, `:10267`), the body art, and each socket with the jewelry slot border and fill
  (`:10268-10284`). A closed socket uses the existing closed fill (`__obsidian_implant_closed__`, `:10290-10291`) and
  its mastery's name in small text. An implant's icon fits its socket and is added as an inspectable item, as the
  Augment row does now (`:10305-10329`).
- Skip `charactermagnifybutton`'s new sibling `characterimplantsbutton` unless `showsImplantSockets()`; when shown,
  draw it with `renderIconButton(..., selected = dollImplantsOverlayOpen)` (as `:10333-10338`). The layout loop draws
  any element with an asset, so this skip is what keeps MM6-MM9 and Xeen pixel-identical.
- Adventurer's Inn read-only view: the button shows for a hired-out character with the skill; sockets are not
  pointer targets there (as the Augment row, `GameplayPartyOverlayInputController.cpp:3039`).

### 3.3 Input (`GameplayPartyOverlayInputController.cpp`)

- Pointer targets: a new `GameplayCharacterPointerTargetType::ImplantsButton` beside `MagnifyButton`
  (`GameplayOverlayTypes.h:495`), resolved after the magnifier (`:2967-2982`) only when `showsImplantSockets()`;
  click toggles `dollImplantsOverlayOpen` and closes the jewelry overlay (as `:3968-3971`). The sockets replace the
  Augment loop at `:3038-3058`, by layout id per `ImplantSocket`.
- Drag and drop (`:4064-4106`, kept): click a socket with an empty hand takes its implant (`Party::takeImplant`);
  with an implant in hand fits it (`Party::fitImplant`) and hands back the one it replaces. New: dropping an implant
  anywhere on the open panel fits it into its own socket, as a ring finds a free ring slot
  (`GameMechanics::resolveCharacterEquipPlan`, `game/gameplay/GameMechanics.cpp:4228`). Dropping an implant on the
  paperdoll with the panel closed says so (the doll drop at `:4208-4240` would otherwise try to equip it).
- `Party::fitImplant(memberIndex, ImplantSocket, item, heldReplacement)` refuses an item whose implant row names
  another socket, and a closed socket. Status texts (`Engine::tr`): "Only an implant fits there" (exists, `:4092`),
  "This implant belongs in the {socket} socket", "Implants must reach {mastery} to open this socket" (replaces
  "Cybernetics has not opened that socket", `:4094`).
- Hover: a socket's status-bar text is its implant's name, or "{socket} socket", or "{socket} socket: opens at
  {mastery}". The button's hover is "Implants".

### 3.4 Inspect

Right-click on a fitted implant or one in the bags opens the usual item inspect (`renderItemInspectOverlay`,
`GameplayPartyOverlayRenderer.cpp:6423`). For an item with an implant row, after the description: "Per level of
Implants: {per_level_text}", then "{mastery}: {line_text}", the second dimmed while the inspected character's mastery
is below it, and "Your Implants: {level} ({mastery})" when the character has the skill. Both texts come from the
`implants` row (translated as table text, section 7).

## 4. Effects

### 4.1 Application

`applyImplants` (`Party.cpp:88-136`) is rewritten and keeps its call site in the equipment rebuild
(`Party::rebuildMagicalBonusesFromBuffs`, `Party.cpp:9461`; call at `:9665-9668`, after equipment and set bonuses so
item skill bonuses to Implants count):

```text
level = rules().skills.implantEffectLevel(member)        // Standard: base level + skillBonus("Implants")
for each socket s with an item and implantSocketOpen(s):
    applyContentEffect(scaled(item.contentEffect, level))           // ItemEnchantRuntime.cpp:1921
    if mastery >= row.lineMastery:
        applyContentEffect(row.linePerLevel ? scaled(row.line, level) : row.line)
```

`scaled(effect, factor)` multiplies every numeric field (the list at `Party.cpp:110-121` plus the floats and
`recovery_pct`) and the skill bonuses; flags stay. The family rule and the `Coupler`/`Resonator` scaling
(`Party.cpp:56-86`) go: one item per socket kind makes families moot. Implants in closed sockets stay fitted and do
nothing. New runtime fields are reset with the others in `resetMagicalState` (`Party.cpp:1335-1385`).

`SkillRules::implantEffectLevel(const Character &) const` is a new virtual in `game/rules/SkillRules.h` (near `:96`)
so MAW can scale it (section 6).

When the level or mastery changes outside a raise the bonuses must be rebuilt: `luaSetPlayerSkill`
(`EventRuntime.cpp:8671-8690`) and the EVT `Set`/`Add` skill paths (`EventRuntime.cpp:3318-3350`, `:4111-4140`) call
`Party::rebuildMagicalBonusesFromBuffs()` after the change (a raise already does, `Party.cpp:4990-4993`).

### 4.2 Per effect type

| Effect | Field or flag | Applied by | Read by |
| --- | --- | --- | --- |
| Stats (Might ... Luck) | `might` ... `luck` | `applyContentEffect` -> `magicalBonuses` (`ItemEnchantRuntime.cpp:1926-1941`) | existing |
| Armour class | `armor_class` | `:1944` | existing |
| Resistances | `fire_resistance` ... `body_resistance` | `:1949-1955` | existing. There is no poison or disease resistance: poison specials are saved with Body resistance, disease with the Endurance bonus (`GameplayCombatController.cpp:970-990`), so Ichor Filter's "+2 poison and disease resistance" becomes +2 Body resistance per level and its Master line (immune to disease) covers disease |
| Melee / ranged damage | `melee_damage`, `ranged_damage` | `:1947-1948` | existing |
| HP and SP regeneration | `health_regen_per_second`, `spell_regen_per_second` (+1 per 10 s = 0.1) | `:1959-1960` | `Party::updateRegeneration` (`Party.cpp:8384-8440`) |
| Recovery | new `recovery_pct` | sums into a new `Character::recoveryPercentBonus` | multiplies the recovery step at `Party.cpp:8368` (and the hirelings' at `:8377`) by `1 + pct / 100` |
| Immunities | `DiseaseImmunity`, `ParalysisImmunity` | `ItemEnchantRuntime.cpp:1991-2006` | existing |
| Halved lava and meteor burns | `HalfBurnDamage` | `equippedItemEffectFlags` (`:1969`) | the floor burn loop (`Party.cpp:3068-3088`) halves that member's damage; the meteor damage that lanes E/K10 build (H-37) must check the same flag |
| Never knocked back | `NoKnockback` | flag | skip the party knockback of a monster charge when the struck member has it: `game/outdoor/OutdoorWorldRuntime.cpp:8185-8190`, `game/indoor/IndoorWorldRuntime.cpp:14893-14898` |
| Monsters on the minimap | `MonsterRadar<units>` | the party keeps the largest radius of its members, rebuilt with the bonuses | `tryGetGameplayMinimapState` sets it (`OutdoorWorldRuntime.cpp:24999`, `IndoorWorldRuntime.cpp:22859`); `collectGameplayMinimapMarkers` (`OutdoorWorldRuntime.cpp:25148-25155`, `IndoorWorldRuntime.cpp:22985`) no longer returns early when the radar is on and, without Wizard Eye, keeps only actors within the radius (no objects or decorations) |
| Kreegan fear you | `Fearsome:<faction>` | the party keeps, per faction named, the highest level of a member with it | the AI facts builders OR it into `forceFleeFromParty` for a hostile actor of that faction (`relations.yml` factions, `game/tables/MonsterRelationAddOns.cpp`) whose level is at most that level: `OutdoorWorldRuntime.cpp:11081`, `IndoorWorldRuntime.cpp:12621`; the shared AI then flees (`GameplayActorAiSystem.cpp:2700-2737`). An empty cache is one branch, so other worlds pay nothing |

### 4.3 Cost to other worlds

`applyImplants` runs per member on each rebuild (event-driven, not per frame) and returns at once for a member with
no implant. The radar and fear caches are empty unless an implant sets them. The renderer and input skip the button
and panel unless `showsImplantSockets()`. Nothing runs per frame for a character without the skill.

### 4.4 Open design points (for the decider through the orchestrator)

1. Kreegan Heart's Master line "also while resting doubled": regeneration runs in play and turn-based time
   (`GameplayController.cpp:124`, `GameSession.cpp:2146`), and a rest restores everything at its end, so the line
   does almost nothing. Proposed instead: "doubled while no enemy is near" (the green alert Fleet Foot reads,
   `GameSession.cpp:2135-2139`), or a flat HP bonus.
2. Ichor Filter: confirm +2 Body resistance per level (4.2).
3. Under MAW's horizontal progression the ladder is 6 / 12 / 20 (section 6); H-41 names 4 / 7 / 10 for Standard.

## 5. Script hooks (the Lantern and the Archive)

Lua already reads and sets a member's skill by name:

- `evt.GetPlayerSkill(member, "Implants")` -> level, mastery 0-4 (`EventRuntime.cpp:8658-8668`);
- `evt.SetPlayerSkill(member, "Implants", level, mastery)` (`:8671-8690`; level or mastery 0 removes it);
- `evt.CanPlayerLearnSkill(member, "Implants", mastery)` (`:8637-8655`; always true once the cap rule is in);
- registered at `EventRuntime.cpp:10695-10699`; `evt.GiveItem` (`:10658`) hands out the first four implants.

New: `evt.MasteryRequiredLevel(skill, mastery)` -> `party.rules().skills.masteryRequiredLevel(...)`
(`game/rules/SkillRules.cpp:74`, MAW `MawSkillRules.cpp:1637-1645`), so the Lantern asks the ruleset rather than
hard-coding 4 / 7 / 10. Plus the rebuild in `luaSetPlayerSkill` (4.1) and the queued "learned" portrait effect the
EVT `Set` gives (`EventRuntime.cpp:3349`).

Archive of the Eaten (Hesper Lua, lane K10): for each member without the skill, `evt.SetPlayerSkill(i, "Implants", 1,
1)`. The Lantern's topics (Hesper `npc_topic` rows, ids 50000-50999): for the member, read level and mastery; if the
next mastery is the one the story has unlocked (Expert after the Archive, Master after Ward II, Grandmaster on map 2)
and `level >= evt.MasteryRequiredLevel("Implants", next)`, `evt.SetPlayerSkill(i, "Implants", level, next)`;
otherwise a line naming the level needed. The EVT variable keeps 0x0144 under the name `ImplantsSkill`
(`EvtEnums.h:183`, `EventRuntime.cpp:1232`, `:2294`, `event_support.lua:199`, `:453`) for `evt.Cmp`.

## 6. MAW

- Tables: nothing. The cap is code (1.1), the description passes through MAW's `skill_des` override, and MAW's
  `class_skills` patches never see the skill.
- Raise cost: `MawSkillRules::skillRaiseCost` (`MawSkillRules.cpp:140-163`) charges the new level for a skill outside
  the shared-cost sets.
- Mastery levels: `mawIsHorizontalSkill` (`game/rules/maw/MawSkillFormulas.cpp:31-37`) counts Implants as horizontal,
  so MAW asks 4 / 7 / 10 in free progression and 6 / 12 / 20 in horizontal. The Lantern reads it through
  `evt.MasteryRequiredLevel`. Adding Implants to `NonHorizontal` would keep 4 / 7 / 10 everywhere (open point 3).
- Respec: MAW's reset skips taught-only skills (`MawSkillRules.cpp:369`), so a reset keeps Implants and refunds
  nothing for it; the skill cannot be learned again outside the Archive.
- Scale: MAW lifts skill levels to 500 (`MawSkillRules.cpp:230-235`), so per-level bonuses could run away.
  `MawSkillRules::implantEffectLevel` reads an `implants` block (level cap and factor) from MAW's Hesper balance
  data (the file H-43 creates for the meteors; proposed `rulesets/maw/worlds/hesper/balance.yml`), default 1:1 until
  it is set.
- Worlds: `ruleset.yml:21` lists `[mm6, mm7, mm8, mm9, xeen]`; whether a MAW game reaches Hesper through the Web of
  Worlds is lane E's question, not this one.
- MAW's sheet computes armour class and resistances from its own model (`mawCombatRows`, `game/rules/maw/MawCharacterSheet.cpp:155`, resistances at `:425-432`)
  and adds `magicalBonuses` for attack (`:145-153`). A MAW test must show an implant's armour class and resistance in
  MAW's sheet and in MAW's damage (`MawCombatRules.cpp:160-180`); if they are missing, add the implant share there.

## 7. Localisation (devdocs/LOCALIZATION.md)

- C++ text through `Engine::tr` with named placeholders: the status texts and hovers of 3.3, the inspect lines of
  3.4; socket names and "Implants" through `Engine::trNoop` tables (the skill name in `DisplaySkillNames`).
- `per_level_text` and `line_text` are table text: add `"implants.txt": {"per_level_text", "line_text"}` to
  `WORLD_TABLE_TEXT_COLUMNS` (`tools/l10n.py:750`), shown with `Engine::localize`.
- The `skill_des.txt` row is extracted as table text already. Run `tools/l10n.py extract` and `check`; one `qps` run of
  the character screen with the panel open checks widths (`LOCALIZATION.md`, "Runtime help").

## 8. Tests

Unit (`tests/TechnologySkillTests.cpp`, renamed cases, or a new `tests/ImplantTests.cpp` added to
`tests/CMakeLists.txt:173`), with a fixture item table like `itemTableWithHesperItems` (`:96-121`) holding the nine
example implants and their rows:

1. Skill: id 48 is `Implants`, `cybernetics` aliases it, it is not technology, raised with skill points at Standard
   cost; every class (and MAW's classes) caps at Grandmaster; no class starts with it; class cards and mercenaries
   never list it (`isTaughtOnlySkill`). Replaces the Cybernetics checks at `:180-260`.
2. Sockets: none without the skill; Novice opens Cranial and Cardiac, Expert adds Spinal and Dermal, Master Optic,
   Grandmaster Neural; a wrong-socket and a closed-socket fit fail; replacing hands back the old implant; an implant
   left in a socket that closes (skill set lower) does nothing and can be taken out.
3. Effects: per-level scaling for each column of the examples table at levels 1 and 10 (Rage Gland +20 Might at 10);
   each mastery line off below and on at its mastery, per-level line scaled; item skill bonuses to Implants count.
4. Flags: `HalfBurnDamage` halves the floor burn (pattern of the burn test at `:754-788`); `NoKnockback`;
   `ParalysisImmunity` and `DiseaseImmunity`; `recovery_pct` speeds recovery; `MonsterRadar2000` keeps only actors
   within range; `Fearsome:hesper_hive` makes a lower-level faction actor flee and leaves a higher one.
5. Loader: a world with no `implants` table loads unchanged; an `Implant` item without a row, a row without an
   `Implant` item, an unknown socket and an `Implants` skill bonus are load errors.
6. Save: six sockets round-trip; a version-134..current save loads with empty sockets; a pre-134 save too; a
   character without the skill saves and loads byte-identical apart from the two extra zeros. Fix
   `tests/RulesetTests.cpp:673-676`.
7. Lua: `SetPlayerSkill` teaches and rebuilds the bonuses; `MasteryRequiredLevel` gives 4 / 7 / 10 in Standard and
   MAW's ladders under MAW; the `ImplantsSkill` EVT variable compares.
8. MAW: respec keeps Implants; `implantEffectLevel` honours the balance block; implant armour class and resistance
   reach MAW's sheet and damage.

Headless scenario `tests/scenarios/hesper/implants_archive.yml`: a party on a Hesper map runs the Archive's Lua, the
Lantern's Expert topic at level 4, fits two implants and checks a stat. The party fixture gets an `implants:` key
(`game/scenario/ScenarioRunner.cpp:2715-2729`).

Regression: one capture of the character screen (jewelry overlay open and closed) for an MM7 and a Xeen party before
and after, pixel-identical; `tests/scenarios/release/scenarios.txt` green. Hesper captures of the panel (open sockets,
closed sockets, an implant fitted, the inspect popup) go to the lane file.

## 9. Implementation order

Each step builds (`tools/heavy.sh 24 cmake --build build --target openyamm openyamm_unit_tests -j16`) and passes the
unit tests before the next.

| Step | Work | Agent-days |
| --- | --- | --- |
| 1 | Skill: rename Cybernetics to Implants, not technology, Misc group, cap rule, `isTaughtOnlySkill` at the six sites, `skill_des` row, EVT and Lua constant rename; tests 1 | 1.0 |
| 2 | `ImplantSocket`, six-socket array, socket-kind `fitImplant`/`takeImplant`/`implantSocketOpen`; save version with the discard migration; fix the RulesetTests layout; tests 2 and 6 | 1.25 |
| 3 | `implants` world table, `ImplantDefinition`, validation, `recovery_pct` column, `scaled()`, the new `applyImplants`, `SkillRules::implantEffectLevel`; tests 3 and 5 | 1.5 |
| 4 | New flags and their readers: burn, knockback (two runtimes), radar (four functions), fear (party cache and two facts builders), recovery; tests 4 | 2.0 |
| 5 | Lua: `MasteryRequiredLevel`, the rebuild after `SetPlayerSkill` and EVT skill changes; tests 7 | 0.5 |
| 6 | UI: layout (panel, sockets, button; Augment row removed), state, renderer, input, drop-anywhere, hovers, inspect lines; Codex art for the button and body schematic; Hesper captures and the MM7/Xeen pixel-identity captures | 2.5 |
| 7 | MAW: respec skip check, `implantEffectLevel` with the balance block, sheet and damage check (and fix if missing); tests 8 | 1.0 |
| 8 | Localisation: `tr`/`trNoop`, `l10n.py` columns, extract, check, `qps` capture | 0.5 |
| 9 | Hesper hand-off to K10: `build_world.py` writes `implants.txt` and lists it in `world.yml`; the scenario; doc update (`devdocs/hesper/README.md` link, this file's status) | 0.75 |
| | **Total** | **11.0** |

Steps 1-5 are engine-only and invisible; step 6 is the first that draws anything, and only for a character with the
skill. K10 can write implant rows once step 3 lands.

## 10. Risks

1. **Save version races.** Other sessions bump `SaveVersion` in the same tree; take the number at landing, and every
   test that re-stamps a current save as an older version above 134 (`RulesetTests.cpp:673-676` today) must cut the
   two extra sockets. A missed one fails only for that version range.
2. **"Nothing visible" leaks.** A Grandmaster cap for every class puts Implants into every list of a class's skills
   unless `isTaughtOnlySkill` reaches them all (class cards, mercenaries, debug grants; any new list later), and the
   layout loop draws any new element with an asset unless the renderer skips it. The MM7 and Xeen pixel-identity
   captures are the guard.
3. **MAW scale and sheet.** Per-level bonuses meet MAW's 500-level skills and horizontal 6 / 12 / 20 ladder; MAW's
   sheet builds armour class and resistances from its own model and may not show implant bonuses. Both need MAW's
   Hesper balance numbers (H-43), which do not exist yet.
4. Meteor damage (H-37) is not built; `HalfBurnDamage` covers it only if that code checks the flag.
5. Kreegan Heart's resting line and Ichor Filter's disease resistance need a ruling (4.4) before K10 writes rows.
6. The October stage's other technology pieces (tech points, Energy Guns and the rest) stay as they are; this spec
   moves only Cybernetics out of them.

## Decider rulings on the open questions (2026-11-25)

Recorded in `level_generation/projects/hesper_hive/DECISIONS.md` as H-48 to H-51; they override the spec above where
they differ.
- **Kreegan Heart, Master line:** regeneration doubled while no enemy is near (the green-alert state Fleet Foot already
  reads, `GameSession.cpp:2135-2139`).
- **Ichor Filter:** +2 Body resistance (poison) per level; Master: disease immunity through the existing
  `DiseaseImmunity` flag. No disease-resistance stat.
- **MAW:** masteries follow the active mode through `evt.MasteryRequiredLevel` (4/7/10 Standard and MAW free, 6/12/20
  MAW horizontal). Per-level amounts use effect level = min(skill, cap) × 10 / the mode's Grandmaster level, cap twice
  that level, both in `rulesets/maw/worlds/hesper/balance.yml` under `implants`. Mastery lines do not scale.
- **Skill id:** reuse Cybernetics (48), renamed Implants, alias `cybernetics`, event variable 0x0144 renamed, taken
  off the technology list.
