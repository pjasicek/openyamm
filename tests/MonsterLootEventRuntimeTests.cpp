#include <doctest/doctest.h>

#include "engine/AssetFileSystem.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/GameplayActorService.h"
#include "game/scene/IndoorSceneRuntime.h"

#include <algorithm>
#include <filesystem>
#include <vector>

using namespace OpenYAMM::Game;

// evt.AddMonsterLoot's world side (Hesper's implant drops, lane IL): an item added to a dying actor's loot lies in its
// corpse with what it carries, to be looted with the rest; nothing goes to the party; a living actor takes none.
TEST_CASE("an item added to a dying actor's loot joins its corpse beside its carried item")
{
    OpenYAMM::Engine::AssetFileSystem assets;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm6"));
    GameDataLoader data;
    REQUIRE(data.loadForHeadlessGameplay(assets));
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(assets, "hive.blv"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    REQUIRE(loaded.indoorMapData);
    IndoorMapData map = *loaded.indoorMapData;
    map.spawns.clear();
    std::optional<MapDeltaData> delta = loaded.indoorMapDeltaData;
    REQUIRE(delta);
    delta->actors.clear();

    constexpr uint32_t CarriedItemId = 1;
    constexpr uint32_t AddedItemId = 2;
    REQUIRE(data.getItemTable().get(CarriedItemId) != nullptr);
    REQUIRE(data.getItemTable().get(AddedItemId) != nullptr);

    // Several kinds of monster, each carrying an item (not every kind leaves a corpse), and the last one stays alive.
    std::vector<int16_t> monsterIds;
    for (int16_t id = 1; id < 400 && monsterIds.size() < 12; id += 7)
    {
        const MonsterTable::MonsterStatsEntry *pStats = data.getMonsterTable().findStatsById(id);
        if (pStats != nullptr && pStats->hitPoints > 0)
        {
            monsterIds.push_back(id);
        }
    }
    REQUIRE_GT(monsterIds.size(), 2u);

    for (size_t actor = 0; actor < monsterIds.size(); ++actor)
    {
        MapDeltaActor monster = {};
        monster.monsterId = monster.monsterInfoId = monsterIds[actor];
        monster.hp = data.getMonsterTable().findStatsById(monsterIds[actor])->hitPoints;
        monster.x = 754 + int(actor % 4) * 160;
        monster.y = 7241 + int(actor / 4) * 160;
        monster.z = -400;
        monster.sectorId = 4;
        monster.radius = 32;
        monster.height = 128;
        monster.carriedItemId = CarriedItemId;
        delta->actors.push_back(monster);
    }

    Party party;
    party.setItemTable(&data.getItemTable());
    GameplayActorService actorService;
    actorService.bindTables(&data.getMonsterTable(), &data.getSpellTable());
    IndoorSceneRuntime scene(loaded.map.fileName, loaded.map, map,
        data.getMonsterTable(), data.getMonsterProjectileTable(), data.getObjectTable(), data.getSpellTable(),
        data.getItemTable(), data.getChestTable(), party, delta, loaded.eventRuntimeState,
        loaded.localEventProgram, std::nullopt, &actorService, nullptr);
    IndoorWorldRuntime &world = scene.worldRuntime();
    const size_t living = monsterIds.size() - 1;
    REQUIRE_EQ(world.mapActorCount(), monsterIds.size());

    InventoryItem added = {};
    added.objectDescriptionId = AddedItemId;
    added.quantity = 1;
    added.width = 1;
    added.height = 1;
    added.identified = true;

    // A living actor takes none, nor an actor that is not there.
    CHECK_FALSE(world.addMapActorLootItem(0, added));
    CHECK_FALSE(world.addMapActorLootItem(monsterIds.size() + 3, added));

    // In their dying clip (where a kill hook runs indoors): the loot of one that leaves a corpse is rolled now, the
    // item beside it; one without a corpse lets it fall to the floor.
    for (size_t actor = 0; actor < living; ++actor)
    {
        REQUIRE(world.killMapActor(actor));
    }

    const std::vector<size_t> lootable = world.lootableCorpseActorIndices();
    REQUIRE_FALSE(lootable.empty());
    const size_t corpse = lootable.front();
    REQUIRE(world.addMapActorLootItem(corpse, added));
    CHECK_FALSE(world.addMapActorLootItem(living, added));

    for (int step = 0; step < 4 * 64; ++step)
    {
        scene.advanceSimulation(1000.0f / 64);
        world.updateActorAi(1.0f / 64);
    }

    REQUIRE(world.openMapActorCorpseView(corpse));
    const GameplayCorpseViewState *pCorpse = world.activeCorpseView();
    REQUIRE(pCorpse != nullptr);
    size_t carried = 0;
    size_t addedFound = 0;

    for (const GameplayChestItemState &item : pCorpse->items)
    {
        carried += item.item.objectDescriptionId == CarriedItemId ? 1 : 0;

        if (item.item.objectDescriptionId == AddedItemId)
        {
            ++addedFound;
            CHECK(item.item.identified);
            CHECK_EQ(item.itemId, AddedItemId);
        }
    }

    CHECK_EQ(carried, 1u);
    CHECK_EQ(addedFound, 1u);
    world.closeActiveCorpseView();
    CHECK_EQ(party.inventoryItemCount(AddedItemId), 0);
    const EventRuntimeState *pEventState = world.eventRuntimeState();
    CHECK((pEventState == nullptr || pEventState->grantedItems.empty()));
}
