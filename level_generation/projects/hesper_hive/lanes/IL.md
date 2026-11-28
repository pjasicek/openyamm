# IL

Lane IL of the Hesper program: implant loot (2026-11-27). The user: "I think I got the implant put under my cursor? it
should instead be in the loot bag?" Backups: `lanes/IL/orig/` (hesper_common.lua as installed before, the old
mg_implant_drops.yml). Lane files outside the project: `output/hesper_hive/IL/` (build/, bin/, logs/, proot/, scripts).

## How it worked

- Every Hesper implant went through `evt.GiveItem(id, {identified = true})`. A given item goes to
  `EventRuntimeState::grantedItems`, and `GameplayHeldItemController::applyGrantedEventItemsToHeldInventory` puts it
  on the cursor (the held item goes to the packs), as MM6-MM8 do on desktop; Android and iOS put it in the packs.
- So the random Kreegan drop (MG's `Hesper.rollImplantDrop` in `onMonsterKilled`) landed on the cursor at the kill,
  not in the corpse. MG had kept away from `evt.SetMonsterItem`: its items are the actor's guaranteed items, which
  `addGuaranteedCorpseItems` puts in place of the rolled random item (MM6-MM8's carried item), and on a kill they come
  too late anyway (the corpse is rolled at death).
- MM6-MM8 scripts give loot only through `SetMonsterItem` (MMerge's map refills, MM7 mdt15) and quest rewards
  through `evt.GiveItem` / `evt.Add("Inventory", ...)` (`grantedItemIds`), the same cursor path.

## What changed

### Engine (shared code)

- `evt.AddMonsterLoot(actorIndex, itemId[, {identified = bool}])` (`game/events/EventRuntime.cpp`): the item joins a
  dead or dying actor's loot beside what it already holds; returns whether it went in. Through the new
  `ISceneEventContext::addMapActorLootItem` (default false), implemented by `IndoorWorldRuntime` and
  `OutdoorWorldRuntime`:
  - dying or dead actor that leaves a corpse: `ensureMapActorCorpseView` (rolls its loot now if not yet, as opening a
    dying corpse indoors already did), then `appendCorpseLootItem` (new, `CorpseLootRuntime`) adds the item; the open
    corpse view of that actor too. Nothing is erased: gold, the rolled item, MAW's extras, SetMonsterItem's items stay;
  - an actor without a corpse: the item falls where it died (`spawnMonsterDeathDropWorldItem` /
    `spawnMonsterDeathDropItem`, as its carried item does);
  - a living, invisible (emptied corpse) or unknown actor: false.
- Looting is the normal corpse path (`autoLootActiveCorpseView`, `lootAllCorpses`, `storePickedUpItem`): into the loot
  pouch when the party has one (MAW, or the New loot pouch setting), else the bags; nothing on the cursor.
- Save/load: the item is in the corpse view, which the map state saves with its full `InventoryItem` (identified kept).
  No save-format change.
- Co-op: kill hooks run on the host only; the corpse is the host's, which guests open through it (`CoopSession` sends
  the corpse view), so any player loots the implant. Before, it went to the host's cursor.
- `openyamm-studio/schema/rpc/contract/expected/tool_methods.json`: `AddMonsterLoot` in the script reference's list
  (the studio reads the registration).
- Tests: `tests/EventScriptingTests.cpp` "evt.AddMonsterLoot hands the scene an item for an actor's loot and gives the
  party nothing" (unit); `tests/MonsterLootEventRuntimeTests.cpp` (new, runtime tests: MM6 hive.blv, a dying devil
  with a carried item keeps it and gains the item, identified; a living actor takes none; the party gets nothing).

### Hesper

- `world/events/common/hesper_common.lua` `Hesper.rollImplantDrop`: `evt.AddMonsterLoot(context.actorIndex, item,
  {identified = true})`; `evt.GiveItem` only when no dead actor holds it (an emptied corpse, a scenario's index).
  The line "Cut from the {monster}: {implant}." stays (no text change).
- Rewards stay on the engine's quest-reward path (`evt.GiveItem`: Directives and boss kill entries through `pay()`,
  the Archive lectern, the Archive vault in hesper_crown.lua): it is the path every MM6-MM8 reward takes (cursor on
  desktop, packs on Android), so they are unchanged.
- `tests/mg_implant_drops.yml`: the roll's stub is `evt.AddMonsterLoot` (the killed actor's index, identified, no
  GiveItem); kills one caste at a time: nothing on the cursor or in the packs after the kill, one line a kill;
  `combat_loot` of the corpse gives exactly its implant, nothing held; the same after a save and a load between kill
  and loot; outdoors on Kreegfall too. `ki3_implant_sources.yml` unchanged (rewards unchanged; its bosses die by
  `evt.KillMapActor`, not a party kill, so no random roll). The campaign routes read no implant and only stow a held
  item.

## Log

- 19:3x private build `output/hesper_hive/IL/build` (build-hesper's configuration and fetched sources;
  `IL/build.sh`); binary `IL/bin/openyamm.new` (19:41). build-hesper untouched until the install.
- Private root `output/hesper_hive/IL/proot`: links to assets_dev's engine, campaigns, languages and the other worlds,
  `worlds/hesper` hard-linked (`cp -al`) with the new hesper_common.lua written by copy and rename. (Symbolic links to
  single files inside a world are refused by the asset loader: "could not read worlds/hesper/world.yml".)
- Unit tests 3285/3286: the one failure, "mm6 remaining mmmerge delta overlays port map event fixes", fails the same
  with build-hesper's 17:17 unit binary (another session's uncommitted MM6 map Lua: 6d07, 6d13, cd1 _mmmerge.lua).
  Runtime tests 130/130 (the new one included).
- Focused on the private root: mg_implant_drops, ki3_implant_sources, ki_implants, kl_loot_hesper pass. Status lines
  read e.g. "You found 246 gold and an item (Cranial Implant)!" (Kreegfall: gold and the implant in one corpse). The new
  mg_implant_drops fails with the old binary and Lua (the roll's stub sees evt.GiveItem), as it should.
- Release scenarios 16/16 (`IL/release.sh il1`, assets_dev). Parity (`IL/parity.sh`): 24 of 27 identical; the 3
  differing are the known Xeen inn drift; party_mm7's p6 hit the 25 s limit once under load, rerun at 40 s identical.
- Hesper suite on the private root (`ES/IL_suite/summary.txt`): 70 of 71; `st_stairs` (lane ST's new test, 19:42)
  fails the same with the old binary on the shared root (`ES/IL_stairs_old`): not this lane.
- Install: `IL/install_shared.sh` (world_install.lock, then locks/build.lock; checks the binary and hesper_common.lua
  equal the lane's snapshots, binary by copy and rename, then build.py; `build.py --check` before: only
  events/common/hesper_common.lua).
- **21:05:46 shared install** (binary 21:05:46.09, hesper_common.lua through build.py 21:05:47.64; `build.py --check`
  after: 0 differ). The first try at 21:05:19 stopped at its own check (`build.py --check` exits 1 under pipefail)
  before writing anything.
- After, on the shared root with build-hesper's binary: mg_implant_drops, ki3_implant_sources pass (`ES/IL_after`).
- **For HR:** the final checks ran before this install must be rerun (new build-hesper binary, new hesper_common.lua).
  `tools/l10n.py`: no text changed. The studio contract list gained `AddMonsterLoot`
  (`openyamm-studio/schema/rpc/contract/expected/tool_methods.json`).
