// The MAW 37601b87 sync's Austerity repair and identify rolls on a live world (devdocs/maw/UPSTREAM_SYNC_37601b87.md:
// E4): the regeneration tick rolls once per elapsed 5-minute tick. The rules-only cases are in
// MawSync37601b87RepairIdentifyTests.cpp.
#include "doctest/doctest.h"
#include "engine/AssetFileSystem.h"
#include "game/data/GameDataLoader.h"
#include "game/items/ItemRuntime.h"
#include "game/outdoor/OutdoorWorldRuntime.h"
#include "game/party/Party.h"
#include "game/rules/CombatRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/maw/MawRules.h"
#include "tests/RegressionGameData.h"

#include <cmath>
#include <filesystem>

using namespace OpenYAMM::Game;

TEST_CASE("Austerity's regeneration tick rolls repair and identify once per elapsed 5-minute tick (E4)")
{
    OpenYAMM::Engine::AssetFileSystem assets;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm7"));
    GameDataLoader data;
    REQUIRE(data.loadForHeadlessGameplay(assets));
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(assets, "7out01.odm"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    REQUIRE(loaded.outdoorMapData);

    const ItemDefinition *pWeapon = nullptr;

    for (const ItemDefinition &definition : data.getItemTable().entries())
    {
        if (ItemRuntime::requiresIdentification(definition) && !ItemRuntime::isArtifact(definition)
            && definition.equipStat == "Weapon")
        {
            pWeapon = &definition;
            break;
        }
    }

    REQUIRE(pWeapon != nullptr);

    for (const bool austerity : {false, true})
    {
        CAPTURE(austerity);
        RulesetOptions options;
        options.challengeMode = austerity ? RulesetChallengeMode::Austerity : RulesetChallengeMode::None;
        MawRules maw(options, MawMapLevels{});
        maw.setItemTable(&data.getItemTable());
        maw.setRandomRootSeed(0x5eed0208u);

        // Repair and Identify 1 against a level 2000 drop: each tick's rolls fail.
        Character novice;
        novice.name = "Novice";
        novice.className = "Knight";
        novice.level = 20;
        novice.maxHealth = 100;
        novice.health = 100;
        novice.skills["RepairItem"] = {"RepairItem", 1, SkillMastery::Normal};
        novice.skills["IdentifyItem"] = {"IdentifyItem", 1, SkillMastery::Normal};
        InventoryItem item;
        item.objectDescriptionId = pWeapon->itemId;
        item.broken = true;
        item.identified = false;
        item.rulesetFields.dropLevel = 2000;
        novice.inventory.push_back(item);
        PartySeed seed;
        seed.members = {novice};
        Party party;
        party.setItemTable(&data.getItemTable());
        party.seed(seed);
        party.setRules(&maw.gameRules());

        OutdoorWorldRuntime world;
        world.initialize(loaded.map, data.getMonsterTable(), data.getMonsterProjectileTable(), data.getObjectTable(),
            data.getSpellTable(), data.getItemTable(), &party, nullptr, data.getStandardItemEnchantTable(),
            data.getSpecialItemEnchantTable(), &data.getChestTable(), loaded.outdoorMapData, std::nullopt,
            std::nullopt, std::nullopt);
        const CombatRules &combat = party.rules().combat;
        const InventoryItem &carried = party.members()[0].inventory[0];
        // The first update only notes the tick; then three ticks pass at once (rest, travel), then one.
        world.advanceGameMinutes(5.0f - std::fmod(world.gameMinutes(), 5.0f) + 1.0f);
        combat.updateCombat(party, world, 0.0f);
        world.advanceGameMinutes(15.0f);
        combat.updateCombat(party, world, 0.0f);
        CHECK_EQ(carried.rulesetFields.failedRepairs, austerity ? 3 : 0);
        CHECK_EQ(carried.rulesetFields.failedIdentifies, austerity ? 3 : 0);
        world.advanceGameMinutes(5.0f);
        combat.updateCombat(party, world, 0.0f);
        CHECK_EQ(carried.rulesetFields.failedRepairs, austerity ? 4 : 0);
        // The other modes keep MAW's auto-repair, which mends what the best Repair reaches.
        CHECK_EQ(carried.broken, austerity || pWeapon->identifyRepairDifficulty > 1);
        CHECK_FALSE(carried.identified);
    }
}
