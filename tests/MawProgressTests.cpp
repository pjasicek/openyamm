#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "engine/TextTable.h"
#include "game/content/RulesetDefinition.h"
#include "game/data/GameDataLoader.h"
#include "game/events/EventRuntime.h"
#include "game/party/SkillData.h"
#include "game/rules/GameRules.h"
#include "game/rules/MonsterRules.h"
#include "game/rules/RulesetProgress.h"
#include "game/rules/maw/MawRules.h"
#include "game/tables/MapStats.h"
#include "game/tables/MergedBaseTables.h"
#include "game/tables/MonsterTable.h"
#include "tests/PartySpellTestHarness.h"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <set>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

// The Journal's Progress tab (MAW, level_generation/ui/maw_loot_progress_20261025 B).
using namespace OpenYAMM::Game;

namespace
{
std::string readSource(const std::string &path)
{
    std::ifstream file(std::filesystem::path(OPENYAMM_SOURCE_DIR) / path);
    REQUIRE(file.good());
    std::ostringstream stream;
    stream << file.rdbuf();
    return stream.str();
}

std::vector<std::vector<std::string>> tableRows(const std::string &name)
{
    const auto table = OpenYAMM::Engine::TextTable::parseTabSeparated(
        readSource("assets_dev/engine/data_tables/" + name));
    REQUIRE(table.has_value());
    std::vector<std::vector<std::string>> rows;

    for (size_t index = 0; index < table->getRowCount(); ++index)
    {
        rows.push_back(table->getRow(index));
    }

    return rows;
}

// The installed tables and MAW's map levels.
struct ProgressData
{
    MapStats maps;
    MonsterTable monsters;
    MawMapLevels mapLevels;

    ProgressData()
    {
        REQUIRE(maps.loadFromRows(tableRows("map_stats.txt")));
        // The continents come with the merged bolster maps.
        MergedBolsterMapTable bolsterMaps;
        REQUIRE(bolsterMaps.loadFromRows(tableRows("bolster_maps.txt")));
        REQUIRE(maps.applyMergedBolsterMaps(bolsterMaps));
        REQUIRE(monsters.loadStatsFromRows(tableRows("monster_data.txt")));
        std::string error;
        REQUIRE_MESSAGE(mapLevels.loadFromYaml(readSource("assets_dev/engine/rulesets/maw/data/map_levels.yml"), error),
            error);
    }
};

const RulesetProgressMap *findMap(const RulesetProgressContinent &continent, const std::string &file)
{
    const auto found = std::find_if(continent.maps.begin(), continent.maps.end(),
        [&file](const RulesetProgressMap &map) { return map.fileName == file; });
    return found != continent.maps.end() ? &*found : nullptr;
}

// A map the party stands on, so far cleared.
class ProgressWorld : public OpenYAMM::Tests::PartySpellTestWorldRuntime
{
public:
    bool mapKillProgress(MapKillProgress &progress) const override
    {
        progress = {};
        progress.mapFileName = "6D04.blv";
        progress.slainMonsters = 2;
        progress.countedMonsters = 5;
        progress.indoor = true;
        return true;
    }
};
}

TEST_CASE("MAW's Progress tab lists each continent's maps with their state, level and records")
{
    const ProgressData data;
    MawRules rules(RulesetOptions{}, data.mapLevels);
    rules.setMapTable(&data.maps);
    MawGameState &state = rules.state();
    state.continentLevels[*MawGameState::continentIndex(3)] = 12;
    state.completedMaps.insert("oute3.odm");
    state.clearedSinceRefill.insert("oute3.odm");
    state.mapResetCounts["6d01.blv"] = 2;
    state.mapVisits["6d02.blv"] = {3, 12, 1};
    state.dimensionRunsCleared = 4;
    state.highestDimensionLevel = 345;
    state.bountiesClaimed = 2;
    const MonsterRules &monsters = rules.gameRules().monsters;
    CHECK(monsters.hasProgressTab());

    RulesetProgressQuery query;
    query.pMonsterTable = &data.monsters;
    query.gameMinutes = 5 * 24 * 60;
    MapKillProgress current;
    current.mapFileName = "6D03.blv";
    current.slainMonsters = 1;
    current.countedMonsters = 4;
    query.currentMap = current;
    // This month's bounty of the Abandoned Temple's map, and a dimension run open on 6d06.
    EventRuntimeState events;
    const std::string bountyPrefix = "MMerge.BountyHunt." + data.maps.findByFileName("6d02.blv")->name;
    events.namedGlobalVars[bountyPrefix + ".Month"] = 0;
    events.namedGlobalVars[bountyPrefix + ".MonsterId"] = 195;
    query.pEventState = &events;
    state.dimensionRuns["6d06.blv"].power = 3;
    const std::optional<RulesetProgressSummary> summary = monsters.progressSummary(query);
    REQUIRE(summary);
    CHECK_EQ(summary->difficulty, "MAW");
    CHECK_EQ(summary->dimensionQuest, "not started");
    CHECK_EQ(summary->dimensionRunsCleared, 4);
    CHECK_EQ(summary->highestDimensionLevel, 345);
    CHECK_EQ(summary->bountiesClaimed, 2);
    CHECK_NE(summary->currentRun.find("power 3"), std::string::npos);
    CHECK_FALSE(summary->deaths);
    REQUIRE_EQ(summary->continents.size(), 3u);
    const RulesetProgressContinent &enroth = summary->continents[0];
    CHECK_EQ(enroth.name, "Enroth");
    CHECK_EQ(enroth.levelsBanked, 12.0);
    CHECK_EQ(enroth.mapsCleared, 1);
    CHECK(enroth.levelLow > 0);
    CHECK(enroth.levelHigh >= enroth.levelLow);

    // By level, and only maps with monsters of their own.
    for (size_t index = 0; index < enroth.maps.size(); ++index)
    {
        CHECK(enroth.maps[index].level > 0);

        if (index > 0)
        {
            CHECK(enroth.maps[index - 1].level <= enroth.maps[index].level);
        }
    }

    const RulesetProgressMap *pCleared = findMap(enroth, "oute3.odm");
    REQUIRE(pCleared != nullptr);
    CHECK_EQ(pCleared->state, RulesetMapProgressState::Cleared);
    CHECK(pCleared->completedOnce);
    CHECK_EQ(pCleared->slainShare, 1.0);

    // Left after slaying 3 of 12 on day 1: the refill counts from that day.
    const RulesetProgressMap *pVisited = findMap(enroth, "6d02.blv");
    REQUIRE(pVisited != nullptr);
    CHECK_EQ(pVisited->state, RulesetMapProgressState::InProgress);
    CHECK_EQ(pVisited->slainShare, 0.25);
    const int respawnDays = monsters.mapRespawnDays(*data.maps.findByFileName("6d02.blv"));

    if (respawnDays > 0)
    {
        REQUIRE(pVisited->refillInDays);
        CHECK_EQ(*pVisited->refillInDays, std::max(0, respawnDays - 5));
    }

    // The map the party is on reads live.
    const RulesetProgressMap *pCurrent = findMap(enroth, "6d03.blv");
    REQUIRE(pCurrent != nullptr);
    CHECK_EQ(pCurrent->state, RulesetMapProgressState::InProgress);
    CHECK_EQ(pCurrent->slainShare, 0.25);
    CHECK(pCurrent->current);
    CHECK_FALSE(pVisited->current);
    CHECK(pVisited->bountyTarget);
    CHECK_FALSE(pCurrent->bountyTarget);

    // Two resets: 40 levels' bolster more, shown as their share.
    const RulesetProgressMap *pReset = findMap(enroth, "6d01.blv");
    REQUIRE(pReset != nullptr);
    CHECK_EQ(pReset->resets, 2);
    CHECK_FALSE(pReset->dimensionRun);
    // A rift is beside its map, never the map's own state: the row of the map it lies on shows none.
    const RulesetProgressMap *pRun = findMap(enroth, "6d06.blv");
    REQUIRE(pRun != nullptr);
    CHECK_FALSE(pRun->dimensionRun);
    CHECK(pReset->levelFromResets > 0);

    const RulesetProgressMap *pUnvisited = findMap(enroth, "6d05.blv");
    REQUIRE(pUnvisited != nullptr);
    CHECK_EQ(pUnvisited->state, RulesetMapProgressState::NotVisited);
    CHECK_FALSE(pUnvisited->refillInDays);

    // Standard has no Progress tab.
    const MonsterRules standard;
    CHECK_FALSE(standard.hasProgressTab());
    CHECK_FALSE(standard.progressSummary(query));
}

TEST_CASE("MAW records the map the party leaves and counts dimension runs and bounties")
{
    const ProgressData data;
    MawRules rules(RulesetOptions{}, data.mapLevels);
    rules.setMapTable(&data.maps);
    rules.setCurrentMap("6d04.blv");
    const MonsterRules &monsters = rules.gameRules().monsters;
    ProgressWorld world;
    world.advanceGameMinutes(3 * 24 * 60 + 30);
    monsters.updateMonsters(world, 0.016f);
    monsters.leaveMap(world);
    REQUIRE(rules.state().mapVisits.contains("6d04.blv"));
    CHECK_EQ(rules.state().mapVisits.at("6d04.blv"), MawMapVisit{2, 5, 4});

    monsters.bountyClaimed();
    CHECK_EQ(rules.state().bountiesClaimed, 1);
    const MonsterRules standard;
    standard.bountyClaimed();
}

namespace
{
// GameDataLoader::setActiveRuleset sets the skill display names process-wide; Standard's go back after the test.
struct StandardSkillNamesRestorer
{
    ~StandardSkillNamesRestorer()
    {
        setSkillDisplayNameOverrides(standardRulesetDefinition().skillNames);
    }
};

// The installed worlds' maps that have a card and a monster level but no row on the Progress tab.
std::set<std::string> mapsWithoutRow(const OpenYAMM::Engine::AssetFileSystem &assets, AdventureScenario scenario)
{
    std::vector<RulesetDefinition> rulesets;
    std::string error;
    REQUIRE_MESSAGE(loadAvailableRulesets(assets, rulesets, error), error);
    const auto maw = std::find_if(rulesets.begin(), rulesets.end(),
        [](const RulesetDefinition &ruleset) { return ruleset.id == "maw"; });
    REQUIRE(maw != rulesets.end());

    GameDataLoader loader;
    const StandardSkillNamesRestorer restoreStandardSkillNames;
    loader.setActiveRuleset(*maw, scenario);
    REQUIRE(loader.loadCommonForGameplay(assets));
    REQUIRE(loader.mawMapLevels() != nullptr);
    MawRules rules(maw->defaultOptions(), *loader.mawMapLevels());
    rules.setMapTable(&loader.getMapStats());

    RulesetProgressQuery query;
    query.pMonsterTable = &loader.getMonsterTable();
    const std::optional<RulesetProgressSummary> summary = rules.gameRules().monsters.progressSummary(query);
    REQUIRE(summary);
    std::set<std::string> rows;

    for (const RulesetProgressContinent &continent : summary->continents)
    {
        CHECK_MESSAGE(!continent.maps.empty(), continent.name);

        for (const RulesetProgressMap &map : continent.maps)
        {
            rows.insert(map.fileName);
        }
    }

    CHECK(rows.size() > 170);
    // Jadame, Antagarich, Enroth, Chedian and Xeen's two faces.
    const std::set<uint32_t> cards = {1, 2, 3, 5, 6, 7};
    std::set<std::string> missing;

    for (const MapStatsEntry &map : loader.getMapStats().getEntries())
    {
        std::string file = map.fileName;
        std::transform(file.begin(), file.end(), file.begin(), [](unsigned char c) { return char(std::tolower(c)); });

        if (cards.contains(map.mergedContinentId) && map.name != "pending" && rules.mapLevels().lists(file)
            && rules.mapLevelSummary(loader.getMonsterTable(), map).first > 0 && !rows.contains(file))
        {
            missing.insert(file);
        }
    }

    return missing;
}
}

TEST_CASE("MAW's Progress tab leaves out exactly the Oracle and the Merchant House, which hold no monster (OY-672)")
{
    // Every map of every installed world was entered in the game: of the 294 with a row these two alone never have a
    // monster to count. Another map's missing row means that its MAW band became the placeholder {1, 1, 1}.
    const std::filesystem::path root = OPENYAMM_SOURCE_DIR;
    OpenYAMM::Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(root, root / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm8"));
    CHECK(mapsWithoutRow(assets, AdventureScenario::Original) == std::set<std::string>{"d09.blv", "oracle.blv"});
    // Rise of Baa's assault fills the Oracle: its row is back.
    CHECK(mapsWithoutRow(assets, AdventureScenario::RiseOfBaa) == std::set<std::string>{"d09.blv"});
}

TEST_CASE("MAW's Progress tab: saves that were in a map without monsters")
{
    const ProgressData data;
    MawRules rules(RulesetOptions{}, data.mapLevels);
    rules.setMapTable(&data.maps);
    REQUIRE(rules.mapLevelSummary(data.monsters, *data.maps.findByFileName("oracle.blv")).first > 0);
    MawGameState &state = rules.state();
    const MonsterRules &monsters = rules.gameRules().monsters;
    RulesetProgressQuery query;
    query.pMonsterTable = &data.monsters;
    query.gameMinutes = 5 * 24 * 60;
    const auto enroth = [&]() { return monsters.progressSummary(query)->continents.front(); };
    const auto oracleListed = [&]()
    {
        const RulesetProgressContinent continent = enroth();
        return findMap(continent, "oracle.blv") != nullptr;
    };
    const size_t mapCount = enroth().maps.size();
    CHECK_FALSE(oracleListed());

    // Visited, or standing in it: nothing was counted there, so no row waits for a reward that cannot come.
    state.mapVisits["oracle.blv"] = {0, 0, 1};
    CHECK_FALSE(oracleListed());
    MapKillProgress current;
    current.mapFileName = "Oracle.blv";
    query.currentMap = current;
    CHECK_FALSE(oracleListed());

    // Monsters after all (a mod's, an adventure's): the row is there and, once cleared, counts on both sides.
    current.countedMonsters = 4;
    query.currentMap = current;
    CHECK(oracleListed());
    query.currentMap.reset();
    state.mapVisits["oracle.blv"] = {3, 12, 1};
    CHECK(oracleListed());
    state.mapVisits.erase("oracle.blv");
    state.completedMaps.insert("oracle.blv");
    CHECK_EQ(enroth().maps.size(), mapCount + 1);
    CHECK_EQ(enroth().mapsCleared, 1);
}

TEST_CASE("MAW's map table gives every listed map's level under each progression (ruleset maplevels)")
{
    const ProgressData data;
    MawRules rules(RulesetOptions{}, data.mapLevels);
    rules.setMapTable(&data.maps);
    // The table ignores this game's banks and options.
    rules.state().continentLevels[0] = 30;

    const std::vector<MawRules::MapLevelRow> rows = rules.mapLevelTable(data.monsters, 50);
    const auto find = [&rows](const std::string &file)
    {
        const auto found = std::find_if(rows.begin(), rows.end(),
            [&file](const MawRules::MapLevelRow &row) { return row.fileName == file; });
        REQUIRE(found != rows.end());
        return *found;
    };

    // Ravenshore: Jadame, band [14, 14, 17]; its natives climb with the banks and sit far higher in horizontal.
    const MawRules::MapLevelRow ravenshore = find("out02.odm");
    CHECK_EQ(ravenshore.continentId, 1u);
    CHECK(ravenshore.band == std::array<double, 3>{14, 14, 17});
    CHECK(ravenshore.freeLevel > 0);
    CHECK(ravenshore.freeBankedLevel > ravenshore.freeLevel + 40);
    CHECK(ravenshore.horizontalLevel > ravenshore.freeLevel + 10);
    CHECK(ravenshore.madnessMapLevel > 0);

    // Dagger Wound Island starts horizontal progression: no x2.5 there.
    const MawRules::MapLevelRow daggerWound = find("out01.odm");
    CHECK(daggerWound.horizontalStarter);
    CHECK(daggerWound.horizontalLevel < 2 * std::max(daggerWound.freeLevel, 4));

    // Every listed map, each of the three MM6-MM8 continents.
    CHECK(rows.size() > 150);
    for (uint32_t continent : {1u, 2u, 3u})
    {
        CHECK(std::any_of(rows.begin(), rows.end(),
            [continent](const MawRules::MapLevelRow &row) { return row.continentId == continent; }));
    }
}

TEST_CASE("the Progress tab promises no reset of a dungeon no entrance of which asks (OY-1254)")
{
    ProgressData data;
    std::string error;
    REQUIRE_MESSAGE(data.mapLevels.loadWorldBalance(
                        "maps:\n  xeen_asked.blv: {band: [1, 2, 3]}\n"
                        "  xeen_unasked.blv: {band: [1, 2, 3], reset_unasked: true}\n", error), error);
    CHECK_FALSE(data.mapLevels.entersUnasked("xeen_asked.blv"));
    CHECK(data.mapLevels.entersUnasked("XEEN_UNASKED.blv"));
    MawRules rules(RulesetOptions{}, data.mapLevels);
    rules.setMapTable(&data.maps);
    rules.setMonsterTable(&data.monsters);
    const MonsterRules &monsters = rules.gameRules().monsters;
    RulesetProgressQuery query;
    query.pMonsterTable = &data.monsters;

    // Barrow VII is entered from the Barrow Downs, Barrow IV only from other Barrows.
    for (const char *pFile : {"mdk01.blv", "mdk02.blv"})
    {
        CAPTURE(pFile);
        rules.state().clearedSinceRefill.insert(pFile);
        CHECK(monsters.mapResetOffer(pFile).has_value());
        const std::optional<RulesetProgressSummary> summary = monsters.progressSummary(query);
        REQUIRE(summary);
        const RulesetProgressMap *pMap = nullptr;

        for (const auto &continent : summary->continents)
        {
            pMap = pMap != nullptr ? pMap : findMap(continent, pFile);
        }

        REQUIRE(pMap != nullptr);
        CHECK(pMap->clearedSinceRefill);
        CHECK_EQ(pMap->resetOffer.has_value(), std::string(pFile) == "mdk01.blv");
    }
}

TEST_CASE("MAW's reset offer names only the levels the monsters gain (OY-1187)")
{
    const ProgressData data;
    const auto offerAfter = [&data](RulesetProgression progression, const std::string &file, int resets, double banked)
    {
        RulesetOptions options;
        options.progression = progression;
        MawRules rules(options, data.mapLevels);
        rules.setMapTable(&data.maps);
        rules.setMonsterTable(&data.monsters);
        // Levels banked on another continent (Jadame) raise Enroth's maps.
        rules.state().continentLevels[*MawGameState::continentIndex(1)] = banked;
        rules.state().clearedSinceRefill.insert(file);
        rules.state().mapResetCounts[file] = resets;
        const MonsterRules &monsters = rules.gameRules().monsters;
        const std::optional<std::string> offer = monsters.mapResetOffer(file);
        REQUIRE(offer.has_value());

        // The Progress tab says the same.
        RulesetProgressQuery query;
        query.pMonsterTable = &data.monsters;
        const std::optional<RulesetProgressSummary> summary = monsters.progressSummary(query);
        REQUIRE(summary);
        const RulesetProgressMap *pMap = nullptr;

        for (const RulesetProgressContinent &continent : summary->continents)
        {
            pMap = pMap != nullptr ? pMap : findMap(continent, file);
        }

        REQUIRE(pMap != nullptr);
        CHECK_EQ(pMap->resetOffer, offer);
        return *offer;
    };
    const auto promises = [](const std::string &offer, int levels)
    {
        return offer.find("back " + std::to_string(levels) + " levels stronger than at first") != std::string::npos;
    };
    constexpr RulesetProgression Free = RulesetProgression::Free;
    constexpr RulesetProgression Horizontal = RulesetProgression::Horizontal;

    for (int resets = 0; resets < 4; ++resets)
    {
        CAPTURE(resets);
        // Uncapped: 20 a reset, in Free on every map and in Horizontal past its starter maps.
        CHECK(promises(offerAfter(Free, "6d02.blv", resets, 0), 20 * (resets + 1)));
        CHECK(promises(offerAfter(Horizontal, "6d03.blv", resets, 0), 20 * (resets + 1)));
    }

    // Horizontal's starter maps stop at 2.5 times their first level: the first reset gains part of the 20, and the
    // next ones nothing.
    const std::string first = offerAfter(Horizontal, "6d02.blv", 0, 0);
    CHECK_NE(first.find("levels stronger than at first"), std::string::npos);
    CHECK_FALSE(promises(first, 20));
    CHECK_FALSE(promises(first, 0));
    const std::string second = offerAfter(Horizontal, "6d02.blv", 1, 0);
    CHECK_NE(second.find("back no stronger than now"), std::string::npos);
    CHECK_EQ(second.find("levels stronger"), std::string::npos);
    // With enough levels banked elsewhere the cap already holds at the first visit.
    CHECK_NE(offerAfter(Horizontal, "6d02.blv", 0, 100).find("back no stronger than now"), std::string::npos);

    // In between only the higher monsters still have room under the cap: at 18 banked levels the Queen Cobra goes from
    // 28 to 35 while the bats stay, in the Dragon's Lair at 60 the Great Wyrm alone from 106 to 125.
    const auto average = [](const std::string &offer, const std::string &levels)
    {
        return offer.find("common monsters back on average " + levels + " stronger than at first")
            != std::string::npos;
    };
    CHECK(average(offerAfter(Horizontal, "6d02.blv", 0, 16), "2 levels"));
    CHECK(average(offerAfter(Horizontal, "6d02.blv", 0, 18), "1 level"));
    CHECK(average(offerAfter(Horizontal, "7d28.blv", 0, 0), "22 levels"));
    CHECK(average(offerAfter(Horizontal, "7d28.blv", 0, 60), "3 levels"));
}

TEST_CASE("MAW's reset offer matches the levels of every native monster on Horizontal's starter maps (OY-1187)")
{
    const ProgressData data;
    RulesetOptions options;
    options.progression = RulesetProgression::Horizontal;
    MawRules rules(options, data.mapLevels);
    rules.setMapTable(&data.maps);
    rules.setMonsterTable(&data.monsters);
    int maps = 0;

    for (const MapStatsEntry &map : data.maps.getEntries())
    {
        const std::string &file = map.fileName;

        if (!file.ends_with(".blv") || !data.mapLevels.isHorizontalStarterMap(file))
        {
            continue;
        }

        ++maps;
        rules.state().continentLevels = {};
        rules.state().clearedSinceRefill.insert(file);

        for (int banked = 0; banked <= 120; banked += 4)
        {
            // Banked on another continent, so the map counts them.
            rules.state().continentLevels[*MawGameState::continentIndex(map.mergedContinentId == 1 ? 2 : 1)] = banked;

            for (int resets = 0; resets < 3; ++resets)
            {
                CAPTURE(file);
                CAPTURE(banked);
                CAPTURE(resets);
                rules.state().mapResetCounts[file] = resets;
                const std::string offer = rules.gameRules().monsters.mapResetOffer(file).value_or("");
                CAPTURE(offer);
                const auto levelsAt = [&](int resetCount)
                {
                    MawMonsterLevelInputs inputs;
                    inputs.mapFileName = file;
                    inputs.encounterPictures =
                        {map.encounter1.pictureName, map.encounter2.pictureName, map.encounter3.pictureName};
                    inputs.horizontalProgression = true;
                    inputs.partyLevel = banked;
                    inputs.resetCount = resetCount;
                    const std::unordered_map<int, int> resolved =
                        resolveMawMonsterLevels(data.monsters, data.mapLevels, inputs);
                    std::vector<int> levels;

                    for (const std::string &picture : inputs.encounterPictures)
                    {
                        for (const char *pTier : {" A", " B", " C"})
                        {
                            const MonsterTable::MonsterStatsEntry *pStats = picture.empty()
                                ? nullptr : data.monsters.findStatsByPictureName(picture + pTier);

                            if (pStats != nullptr)
                            {
                                levels.push_back(resolved.at(pStats->id));
                            }
                        }
                    }

                    return levels;
                };
                const std::vector<int> first = levelsAt(0);
                const std::vector<int> now = levelsAt(resets);
                const std::vector<int> after = levelsAt(resets + 1);
                REQUIRE_FALSE(first.empty());
                const bool grows = after != now;
                double sum = 0;

                for (size_t index = 0; index < first.size(); ++index)
                {
                    sum += after[index] - first[index];
                }

                const int mean = int(std::lround(sum / double(first.size())));
                const std::string count = std::to_string(mean) + (mean == 1 ? " level " : " levels ");
                CHECK_EQ(offer.find("back no stronger than now") != std::string::npos, !grows);

                if (grows && mean == 0)
                {
                    CHECK_NE(offer.find("back hardly stronger than at first"), std::string::npos);
                }
                else if (grows && offer.find("every monster") != std::string::npos)
                {
                    CHECK_NE(offer.find("back " + count + "stronger than at first"), std::string::npos);

                    for (size_t index = 0; index < first.size(); ++index)
                    {
                        CHECK_LE(std::abs(after[index] - first[index] - mean), mean / 10);
                    }
                }
                else if (grows)
                {
                    CHECK_NE(offer.find("back on average " + count + "stronger than at first"), std::string::npos);
                }
            }
        }
    }

    CHECK_GE(maps, 6);
}
