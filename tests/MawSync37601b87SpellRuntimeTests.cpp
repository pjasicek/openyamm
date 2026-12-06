// The MAW 37601b87 sync's spell rows that need a live world (devdocs/maw/UPSTREAM_SYNC_37601b87.md): Fire Spike's
// oldest spike (C1) on an outdoor map. The rules-only cases are in MawSync37601b87SpellTests.cpp.
#include "doctest/doctest.h"
#include "engine/AssetFileSystem.h"
#include "game/data/GameDataLoader.h"
#include "game/outdoor/OutdoorWorldRuntime.h"
#include "game/party/Party.h"
#include "game/party/SpellIds.h"
#include "game/rules/GameRules.h"
#include "game/rules/maw/MawRules.h"
#include "tests/PartySpellTestHarness.h"
#include "tests/RegressionGameData.h"

#include <algorithm>
#include <filesystem>
#include <vector>

using namespace OpenYAMM::Game;

TEST_CASE("An outdoor map drops a MAW caster's oldest Fire Spike for the new one; Standard refuses the fourth (C1)")
{
    OpenYAMM::Engine::AssetFileSystem assets;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm7"));
    GameDataLoader data;
    REQUIRE(data.loadForHeadlessGameplay(assets));
    REQUIRE(data.loadMapByFileNameForHeadlessGameplay(assets, "7out01.odm"));
    const MapAssetInfo &loaded = *data.getSelectedMap();
    REQUIRE(loaded.outdoorMapData);
    MawRules maw(RulesetOptions{}, MawMapLevels{});

    for (const bool mawRules : {false, true})
    {
        CAPTURE(mawRules);
        Party party = OpenYAMM::Tests::makeSpellRegressionParty(OpenYAMM::Tests::regressionGameData());

        if (mawRules)
        {
            party.setRules(&maw.gameRules());
        }

        OutdoorWorldRuntime world;
        world.initialize(loaded.map, data.getMonsterTable(), data.getMonsterProjectileTable(), data.getObjectTable(),
            data.getSpellTable(), data.getItemTable(), &party, nullptr, data.getStandardItemEnchantTable(),
            data.getSpecialItemEnchantTable(), &data.getChestTable(), loaded.outdoorMapData, std::nullopt,
            std::nullopt, std::nullopt);
        const uint32_t fireSpike = spellIdValue(SpellId::FireSpike);
        const uint32_t normal = uint32_t(SkillMastery::Normal);

        for (int spike = 0; spike < 3; ++spike)
        {
            REQUIRE(world.spawnPartyFireSpikeTrap(0, fireSpike, 5, normal, 10000.0f + 200.0f * spike, 10000.0f, 0));
        }

        const auto activeIds = [&world]()
        {
            std::vector<uint32_t> ids;

            for (const OutdoorWorldRuntime::FireSpikeTrapState &trap : world.snapshot().fireSpikeTraps)
            {
                if (!trap.isExpired)
                {
                    ids.push_back(trap.trapId);
                }
            }

            std::sort(ids.begin(), ids.end());
            return ids;
        };
        const std::vector<uint32_t> firstThree = activeIds();
        REQUIRE_EQ(firstThree.size(), 3u);
        // Another member's spike does not count against this caster's limit.
        CHECK(world.spawnPartyFireSpikeTrap(1, fireSpike, 5, normal, 11000.0f, 10000.0f, 0));

        const bool fourth = world.spawnPartyFireSpikeTrap(0, fireSpike, 5, normal, 12000.0f, 10000.0f, 0);
        CHECK_EQ(fourth, mawRules);
        const std::vector<uint32_t> after = activeIds();
        CHECK_EQ(after.size(), 4u);
        CHECK_EQ(std::find(after.begin(), after.end(), firstThree[0]) == after.end(), mawRules);
    }
}
