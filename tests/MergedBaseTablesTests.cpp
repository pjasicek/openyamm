#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "engine/TextTable.h"
#include "game/audio/SoundCatalog.h"
#include "game/party/SpeechIds.h"
#include "game/render/SkyPresets.h"
#include "game/tables/CharacterInspectTable.h"
#include "game/tables/FaceAnimationTable.h"
#include "game/tables/HouseTable.h"
#include "game/tables/MapStats.h"
#include "game/tables/PortraitEnums.h"
#include "game/tables/PortraitFrameTable.h"
#include "game/tables/SpeechReactionTable.h"
#include "game/tables/ClassSkillTable.h"
#include "game/tables/MergedBaseTables.h"
#include "game/tables/RaceStartingStatsTable.h"

#include <algorithm>
#include <array>
#include <cctype>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <sstream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

namespace
{
std::string readSourceTextFile(const std::filesystem::path &path)
{
    std::ifstream stream(path);
    REQUIRE(stream.is_open());

    std::ostringstream buffer;
    buffer << stream.rdbuf();
    return buffer.str();
}

std::vector<std::vector<std::string>> loadRows(const char *pFileName)
{
    const std::string text =
        readSourceTextFile(
            std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/data_tables" / pFileName);

    const std::optional<OpenYAMM::Engine::TextTable> table =
        OpenYAMM::Engine::TextTable::parseTabSeparated(text);

    REQUIRE(table.has_value());

    std::vector<std::vector<std::string>> rows;

    for (size_t index = 0; index < table->getRowCount(); ++index)
    {
        rows.push_back(table->getRow(index));
    }

    return rows;
}

std::string loadDataTableText(const char *pFileName)
{
    return readSourceTextFile(
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/data_tables" / pFileName);
}

bool assetTextureExists(const OpenYAMM::Engine::AssetFileSystem &assetFileSystem, const std::string &assetName)
{
    return assetFileSystem.exists("icons/" + assetName + ".bmp")
        || assetFileSystem.exists("icons/" + assetName + ".png");
}

std::string portraitFrameTextureName(const std::string &baseTextureName, uint32_t frameIndex)
{
    if (baseTextureName.size() < 2
        || !std::isdigit(static_cast<unsigned char>(baseTextureName[baseTextureName.size() - 2]))
        || !std::isdigit(static_cast<unsigned char>(baseTextureName[baseTextureName.size() - 1])))
    {
        return baseTextureName;
    }

    char suffix[8] = {};
    std::snprintf(suffix, sizeof(suffix), "%02u", frameIndex);

    std::string textureName = baseTextureName;
    textureName.replace(textureName.size() - 2, 2, suffix);
    return textureName;
}

bool voiceSpeechResolves(
    const OpenYAMM::Game::MergedCharacterVoiceTable &voiceTable,
    const OpenYAMM::Game::SpeechReactionTable &speechReactionTable,
    const OpenYAMM::Game::SoundCatalog &soundCatalog,
    const OpenYAMM::Engine::AssetFileSystem &assetFileSystem,
    uint32_t voiceId,
    OpenYAMM::Game::SpeechId speechId)
{
    const OpenYAMM::Game::SpeechReactionEntry *pReaction = speechReactionTable.find(speechId);

    if (pReaction == nullptr)
    {
        return false;
    }

    const std::vector<uint32_t> soundIds = voiceTable.soundIdsForTypes(voiceId, pReaction->soundTypes);

    for (uint32_t soundId : soundIds)
    {
        const std::optional<std::string> virtualPath = soundCatalog.buildVirtualPathAnyScope(soundId);

        if (virtualPath && assetFileSystem.exists(*virtualPath))
        {
            return true;
        }
    }

    return false;
}

OpenYAMM::Game::ClassSkillTable loadClassSkillTableWithRaceRules()
{
    OpenYAMM::Game::ClassSkillTable classSkillTable;

    REQUIRE(classSkillTable.loadCapsFromRows(loadRows("class_skills.txt")));
    REQUIRE(classSkillTable.loadStartingSkillsFromRows(loadRows("class_starting_skills.txt")));
    REQUIRE(classSkillTable.loadClassMetadataFromRows(loadRows("class_extra.txt")));
    REQUIRE(classSkillTable.loadClassSpellPointMetadataFromRows(loadRows("class_multipliers.txt")));

    OpenYAMM::Game::MergedRaceSkillTable raceSkillTable;
    std::string raceSkillErrorMessage;
    REQUIRE(raceSkillTable.loadFromYaml(loadDataTableText("race_skills.yml"), raceSkillErrorMessage));
    REQUIRE(classSkillTable.applyRaceSkillOverrides(raceSkillTable));

    return classSkillTable;
}
}

TEST_CASE("merged bolster monster lookup preserves sparse IDs duplicates copies and reloads")
{
    using namespace OpenYAMM::Game;
    const auto row = [](uint32_t id, const std::string &note)
    {
        std::vector<std::string> cells(17);
        cells[0] = std::to_string(id);
        cells[1] = note;
        return cells;
    };
    MergedBolsterMonsterTable table;
    REQUIRE(table.loadFromRows({{}, row(900, "first"), row(2, "second"),
        row(UINT32_MAX, "sparse"), row(900, "duplicate")}));
    REQUIRE_EQ(table.entries().size(), 4);
    CHECK(table.findById(900) == &table.entries()[0]);
    CHECK(table.findById(2) == &table.entries()[1]);
    CHECK(table.findById(UINT32_MAX) == &table.entries()[2]);
    CHECK(table.findById(3) == nullptr);

    const MergedBolsterMonsterTable copy = table;
    REQUIRE(table.loadFromRows({{}, row(7, "replacement")}));
    CHECK(table.findById(900) == nullptr);
    CHECK(table.findById(7) == &table.entries()[0]);
    REQUIRE(copy.findById(900) == &copy.entries()[0]);
    CHECK(copy.findById(900)->note == "first");
    CHECK_FALSE(table.loadFromRows({}));
    CHECK(table.findById(7) == nullptr);
}

TEST_CASE("merged base engine tables load without changing active MM8 runtime tables")
{
    OpenYAMM::Game::MergedClassExtraTable classExtraTable;
    OpenYAMM::Game::MergedCharacterSelectionTable characterSelectionTable;
    OpenYAMM::Game::MergedRaceSkillTable raceSkillTable;
    OpenYAMM::Game::MergedTeacherTopicTable teacherTopicTable;
    OpenYAMM::Game::MergedTeacherAutonoteTable teacherAutonoteTable;
    OpenYAMM::Game::MergedNpcProfessionTable npcProfessionTable;
    OpenYAMM::Game::MergedNpcNameTable npcNameTable;
    OpenYAMM::Game::MergedNpcBtbTable npcBtbTable;
    OpenYAMM::Game::MergedNewsTopicTable newsAreaTopicTable;
    OpenYAMM::Game::MergedNewsTopicTable newsContinentTopicTable;
    OpenYAMM::Game::MergedNewsProfessionTopicTable newsProfessionTopicTable;
    OpenYAMM::Game::MergedMonsterPortraitTable monsterPortraitTable;
    OpenYAMM::Game::MergedPotionSettingTable potionSettingTable;
    OpenYAMM::Game::MergedReagentSettingTable reagentSettingTable;
    OpenYAMM::Game::MergedAdditionalUiTable additionalUiTable;
    OpenYAMM::Game::MergedBolsterFormulaTable bolsterFormulaTable;
    OpenYAMM::Game::MergedBolsterMapTable bolsterMapTable;
    OpenYAMM::Game::MergedBolsterMonsterTable bolsterMonsterTable;
    OpenYAMM::Game::MergedCharacterVoiceTable characterVoiceTable;
    OpenYAMM::Game::MergedClassStartingStatTable classStartingStatTable;
    OpenYAMM::Game::RaceStartingStatsTable raceStartingStatsTable;
    OpenYAMM::Game::MergedComplexItemPictureOffsetTable complexItemPictureOffsetTable;
    OpenYAMM::Game::MergedComplexItemPictureTable complexItemPictureTable;
    OpenYAMM::Game::MergedContinentSettingTable continentSettingTable;
    OpenYAMM::Game::MergedHardwareWaterTextureTable hardwareWaterTextureTable;
    OpenYAMM::Game::MergedHouseExitTable houseExitTable;
    OpenYAMM::Game::MergedHouseRuleTable houseRuleTable;
    OpenYAMM::Game::MergedHistoryTable mm7HistoryTable;
    OpenYAMM::Game::MergedOutdoorTravelTable outdoorTravelTable;
    OpenYAMM::Game::MergedOverlayTable overlayTable;
    OpenYAMM::Game::MergedTownPortalSwitchTable townPortalSwitchTable;
    OpenYAMM::Game::MergedTransportIndexTable transportIndexTable;
    OpenYAMM::Game::MergedTransportLocationTable transportLocationTable;

    REQUIRE(classExtraTable.loadFromRows(loadRows("class_extra.txt")));
    std::string characterSelectionErrorMessage;
    REQUIRE(characterSelectionTable.loadFromYaml(
        loadDataTableText("character_selection.yml"),
        characterSelectionErrorMessage));
    constexpr uint32_t PeasantClassId = 48;
    for (uint32_t raceId = 0; raceId <= 11; ++raceId)
    {
        const std::vector<std::string> *pAllowedClasses = characterSelectionTable.allowedClassesForRaceId(raceId);
        if (pAllowedClasses == nullptr)
        {
            continue;
        }

        CHECK(std::find(pAllowedClasses->begin(), pAllowedClasses->end(), "Peasant") == pAllowedClasses->end());
    }

    for (const OpenYAMM::Game::MergedCharacterSelectionContinent &continent : characterSelectionTable.continents())
    {
        CHECK(
            std::find(
                continent.availableClassIds.begin(),
                continent.availableClassIds.end(),
                PeasantClassId) == continent.availableClassIds.end());
    }

    std::string raceSkillErrorMessage;
    REQUIRE(raceSkillTable.loadFromYaml(loadDataTableText("race_skills.yml"), raceSkillErrorMessage));
    REQUIRE(teacherTopicTable.loadFromRows(loadRows("teacher_topics.txt")));
    REQUIRE(teacherAutonoteTable.loadFromRows(loadRows("teacher_autonotes.txt")));
    REQUIRE(npcProfessionTable.loadFromRows(loadRows("npc_professions.txt")));
    REQUIRE(npcNameTable.loadFromRows(loadRows("npc_names.txt")));
    REQUIRE(npcBtbTable.loadFromRows(loadRows("npc_btb.txt")));
    REQUIRE(newsAreaTopicTable.loadFromRows(loadRows("news_topics_area.txt")));
    REQUIRE(newsContinentTopicTable.loadFromRows(loadRows("news_topics_continent.txt")));
    REQUIRE(newsProfessionTopicTable.loadFromRows(loadRows("news_topics_profession.txt")));
    REQUIRE(monsterPortraitTable.loadFromRows(loadRows("monster_portraits.txt")));
    REQUIRE(potionSettingTable.loadFromRows(loadRows("potion_settings.txt")));
    REQUIRE(reagentSettingTable.loadFromRows(loadRows("reagent_settings.txt")));
    REQUIRE(additionalUiTable.loadFromRows(loadRows("additional_ui.txt")));
    REQUIRE(bolsterFormulaTable.loadFromRows(loadRows("bolster_formulas.txt")));
    REQUIRE(bolsterMapTable.loadFromRows(loadRows("bolster_maps.txt")));
    REQUIRE(bolsterMonsterTable.loadFromRows(loadRows("bolster_monsters.txt")));
    REQUIRE(characterVoiceTable.loadFromRows(loadRows("character_voices.txt")));
    REQUIRE(classStartingStatTable.loadFromRows(loadRows("class_starting_stats.txt")));
    REQUIRE(raceStartingStatsTable.loadFromRows(loadRows("class_starting_stats.txt")));
    const OpenYAMM::Game::RaceStartingStatsTable::Entry *pHumanStartingStats =
        raceStartingStatsTable.get("Human");
    const OpenYAMM::Game::RaceStartingStatsTable::Entry *pDragonStartingStats =
        raceStartingStatsTable.get("Dragon");
    REQUIRE(pHumanStartingStats != nullptr);
    REQUIRE(pDragonStartingStats != nullptr);
    CHECK_EQ(pHumanStartingStats->stats[0], 11);
    CHECK_EQ(pHumanStartingStats->maximumStats[0], 25);
    CHECK_EQ(pHumanStartingStats->addSteps[0], 1);
    CHECK_EQ(pDragonStartingStats->maximumStats[0], 30);
    CHECK_EQ(pDragonStartingStats->maximumStats[6], 30);
    // The Lizardfolk (race 11): Endurance and Speed favoured, Intellect and Personality penalised.
    const OpenYAMM::Game::RaceStartingStatsTable::Entry *pLizardfolkStartingStats =
        raceStartingStatsTable.get("Lizardfolk");
    REQUIRE(pLizardfolkStartingStats != nullptr);
    CHECK_EQ(pLizardfolkStartingStats->stats[3], 14);
    CHECK_EQ(pLizardfolkStartingStats->maximumStats[3], 30);
    CHECK_EQ(pLizardfolkStartingStats->addSteps[3], 2);
    CHECK_EQ(pLizardfolkStartingStats->stats[1], 7);
    CHECK_EQ(pLizardfolkStartingStats->maximumStats[1], 20);
    CHECK_EQ(pLizardfolkStartingStats->stats[2], 7);
    CHECK_EQ(pLizardfolkStartingStats->maximumStats[2], 20);
    CHECK_EQ(pLizardfolkStartingStats->stats[5], 14);
    CHECK_EQ(pLizardfolkStartingStats->maximumStats[5], 30);
    CHECK_EQ(pLizardfolkStartingStats->addSteps[5], 2);
    CHECK_EQ(pLizardfolkStartingStats->stats[0], 11);
    REQUIRE(characterSelectionTable.allowedClassesForRaceId(11) != nullptr);
    CHECK_EQ(characterSelectionTable.raceNameForId(11), std::optional<std::string>("Lizardfolk"));
    REQUIRE(complexItemPictureOffsetTable.loadFromRows(loadRows("complex_item_picture_offsets.txt")));
    REQUIRE(complexItemPictureTable.loadFromRows(loadRows("complex_item_pictures.txt")));
    REQUIRE(continentSettingTable.loadFromRows(loadRows("continent_settings.txt")));
    REQUIRE(hardwareWaterTextureTable.loadFromRows(loadRows("hw_water_textures.txt")));
    REQUIRE(houseExitTable.loadFromRows(loadRows("house_exits.txt")));
    REQUIRE(houseRuleTable.loadFromRows(loadRows("house_rules.txt")));
    REQUIRE(mm7HistoryTable.loadFromRows(loadRows("english/mm7_history.txt")));
    REQUIRE(outdoorTravelTable.loadFromRows(loadRows("outdoor_travels.txt")));
    REQUIRE(overlayTable.loadFromRows(loadRows("overlay.txt")));
    REQUIRE(townPortalSwitchTable.loadFromRows(loadRows("town_portal_switch.txt")));
    REQUIRE(transportIndexTable.loadFromRows(loadRows("transport_index.txt")));
    REQUIRE(transportLocationTable.loadFromRows(loadRows("transport_locations.txt")));

    REQUIRE_GT(classExtraTable.entries().size(), 50u);
    CHECK_EQ(classExtraTable.entries()[10].note, "Dragon");
    CHECK_EQ(classExtraTable.entries()[10].kind, 4u);

    CHECK_EQ(characterSelectionTable.raceCount(), 12u);
    REQUIRE_EQ(characterSelectionTable.continents().size(), 5u);
    CHECK_EQ(characterSelectionTable.continents()[0].name, "Jadame");
    // MM9's Chedian: every base class but the Necromancer (44), no undead start.
    const OpenYAMM::Game::MergedCharacterSelectionContinent &chedian = characterSelectionTable.continents()[4];
    CHECK_EQ(chedian.key, "chedian");
    CHECK(std::find(chedian.availableClassIds.begin(), chedian.availableClassIds.end(), 44u)
          == chedian.availableClassIds.end());
    CHECK(std::find(chedian.availableRaceIds.begin(), chedian.availableRaceIds.end(), 6u)
          == chedian.availableRaceIds.end());
    // The new-game cards: Enroth, Antagarich, Jadame, Chedian by order (2-5: a mounted Xeen's card is 1); Between
    // time has none.
    CHECK(chedian.hasCard);
    CHECK_EQ(chedian.cardOrder, 5u);
    CHECK_EQ(chedian.cardTitle, "Chedian");
    CHECK_EQ(chedian.cardShortTitle, "Chedian");
    CHECK_EQ(chedian.cardPicture, "hud_x2/menus/omenu_continent_chedian.png");
    CHECK_EQ(characterSelectionTable.continents()[2].cardCaption, "Begin in New Sorpigal");
    CHECK_FALSE(characterSelectionTable.continents()[3].hasCard);

    // A world's continent with its card; a card needs a title and a picture.
    std::string worldContinentError;
    CHECK(characterSelectionTable.appendNewGameContinentsFromYaml(
        "new_game_continents:\n"
        "  - {id: 6, key: xeen, name: Cloudside, available_class_ids: [0], available_race_ids: [0],\n"
        "     card: {order: 5, title: Xeen (alpha), short_title: Xeen, subtitle: Clouds of Xeen,\n"
        "            caption: Begin in Vertigo, picture: worlds/xeen/ui/hud_x2/menus/omenu_continent_xeen.png}}\n",
        6, 7, worldContinentError));
    REQUIRE_EQ(characterSelectionTable.continents().size(), 6u);
    CHECK_EQ(characterSelectionTable.continents()[5].cardOrder, 5u);
    CHECK_EQ(characterSelectionTable.continents()[5].cardSubtitle, "Clouds of Xeen");
    // The card shows the title; tabs and sentences name the continent by its short title (the title when not given).
    CHECK_EQ(characterSelectionTable.continents()[5].cardTitle, "Xeen (alpha)");
    CHECK_EQ(characterSelectionTable.continents()[5].cardShortTitle, "Xeen");
    CHECK_FALSE(characterSelectionTable.appendNewGameContinentsFromYaml(
        "new_game_continents:\n"
        "  - {id: 7, key: darkside, name: Darkside, available_class_ids: [0], available_race_ids: [0],\n"
        "     card: {order: 6, title: Darkside}}\n",
        6, 7, worldContinentError));

    REQUIRE_EQ(raceSkillTable.overrideCount(), 20u);
    CHECK_EQ(raceSkillTable.overrides()[0].race, "Human");
    CHECK_EQ(raceSkillTable.overrides()[0].skillName, "Learning");
    CHECK_EQ(raceSkillTable.overrides()[0].add, 1);

    REQUIRE_GT(teacherTopicTable.entries().size(), 70u);
    CHECK_EQ(teacherTopicTable.entries()[21].topicId, 971u);
    CHECK_EQ(teacherTopicTable.entries()[21].requiredGold, 2000u);
    REQUIRE(teacherTopicTable.get(971u) != nullptr);
    CHECK_EQ(teacherTopicTable.get(971u)->skillId, 7u);

    CHECK_GT(teacherAutonoteTable.mappingCount(), 100u);
    CHECK_EQ(teacherAutonoteTable.autonoteIdForTopicAndNpc(300u, 440u), 307u);

    REQUIRE_GT(npcProfessionTable.entries().size(), 70u);
    CHECK_EQ(npcProfessionTable.entries()[41].profession, "Gate Master");
    CHECK_EQ(npcProfessionTable.entries()[41].actionTopicId, 1718u);

    CHECK_GT(npcNameTable.maleNameCount(), 100u);
    CHECK_GT(npcNameTable.femaleNameCount(), 100u);
    CHECK_EQ(npcNameTable.maleNames().front(), "Aaron");
    CHECK_EQ(npcNameTable.femaleNames().front(), "Alice");
    CHECK_EQ(npcBtbTable.personalityCount(), 13u);
    const OpenYAMM::Game::MergedNpcBtbEntry *pMerchantBtb = npcBtbTable.get("Merchant");
    REQUIRE(pMerchantBtb != nullptr);
    CHECK_FALSE(pMerchantBtb->acceptBeg);
    CHECK(pMerchantBtb->acceptBribe);
    CHECK(pMerchantBtb->acceptThreat);
    CHECK_EQ(pMerchantBtb->bribeSuccessTextId, 2469u);

    CHECK_GT(newsAreaTopicTable.entries().size(), 200u);
    CHECK_GT(newsContinentTopicTable.entries().size(), 10u);
    CHECK_GT(newsProfessionTopicTable.topicCount(), 400u);

    CHECK_GT(monsterPortraitTable.groupCount(), 50u);
    REQUIRE(monsterPortraitTable.firstPortraitForName("Peasant").has_value());
    REQUIRE(monsterPortraitTable.portraitForName("Peasant", 0).has_value());
    REQUIRE(monsterPortraitTable.portraitForName("Peasant", 1).has_value());
    CHECK_NE(
        *monsterPortraitTable.portraitForName("Peasant", 0),
        *monsterPortraitTable.portraitForName("Peasant", 1));

    REQUIRE_GT(potionSettingTable.entries().size(), 50u);
    CHECK_EQ(potionSettingTable.entries()[1].itemId, 221u);
    CHECK(potionSettingTable.entries()[1].drinkable);
    CHECK_EQ(potionSettingTable.emptyBottleItemId(), 220u);
    CHECK_EQ(potionSettingTable.catalystPotionItemId(), 221u);
    REQUIRE(potionSettingTable.getByItemId(233u) != nullptr);
    CHECK(potionSettingTable.getByItemId(233u)->usable);

    REQUIRE_GT(reagentSettingTable.entries().size(), 40u);
    CHECK_EQ(reagentSettingTable.entries()[0].resultItemId, 222u);
    CHECK_EQ(reagentSettingTable.resultItemIdForReagent(1002u), 222u);

    REQUIRE_EQ(additionalUiTable.entries().size(), 3u);
    CHECK_EQ(additionalUiTable.entries()[0].lodName, "default");

    CHECK_GT(bolsterFormulaTable.entries().size(), 10u);
    CHECK_EQ(bolsterFormulaTable.entries()[0].stat, "HP");

    CHECK_GT(bolsterMapTable.entries().size(), 20u);
    CHECK_EQ(bolsterMapTable.entries()[1].note, "Dagger Wound Island");
    const OpenYAMM::Game::MergedBolsterMapEntry *pHarmondale = bolsterMapTable.findById(63u);
    REQUIRE(pHarmondale != nullptr);
    CHECK(pHarmondale->rain);
    CHECK(pHarmondale->snow);
    const OpenYAMM::Game::MergedBolsterMapEntry *pTulareanForest = bolsterMapTable.findById(65u);
    REQUIRE(pTulareanForest != nullptr);
    CHECK(pTulareanForest->rain);
    CHECK_FALSE(pTulareanForest->snow);
    const OpenYAMM::Game::MergedBolsterMapEntry *pBracadaDesert = bolsterMapTable.findById(67u);
    REQUIRE(pBracadaDesert != nullptr);
    CHECK_FALSE(pBracadaDesert->rain);
    CHECK_FALSE(pBracadaDesert->snow);

    CHECK_GT(bolsterMonsterTable.entries().size(), 100u);
    CHECK_EQ(bolsterMonsterTable.entries()[1].type, "Lizardman");

    CHECK_GT(characterVoiceTable.entries().size(), 40u);
    CHECK_EQ(characterVoiceTable.entries()[0].soundIdsByVoiceSetId[0], 5000u);
    // The Lizardfolk's own voices start at set 97, sounds 9400 + 100 per set (lizardfolk_voices_20261206/install.py),
    // engine voices offered by their portraits like MM6-MM8's (no World).
    CHECK_EQ(characterVoiceTable.soundIdsForTypes(97, {"Hello1"}), std::vector<uint32_t>{9462u});
    CHECK_EQ(characterVoiceTable.voiceSetProperty(97, "Man"), "x");
    CHECK(characterVoiceTable.voiceSetProperty(97, "World").empty());
    // One set per portrait: 97 and 98 the lizardmen, 99 and 100 the lizardwomen.
    CHECK_EQ(characterVoiceTable.soundIdsForTypes(98, {"Hello1"}), std::vector<uint32_t>{9562u});
    CHECK_EQ(characterVoiceTable.soundIdsForTypes(100, {"Hello1"}), std::vector<uint32_t>{9762u});
    CHECK_EQ(characterVoiceTable.voiceSetProperty(98, "Man"), "x");
    CHECK_EQ(characterVoiceTable.voiceSetProperty(99, "Woman"), "x");
    CHECK_EQ(characterVoiceTable.voiceSetProperty(100, "Woman"), "x");

    CHECK_GT(classStartingStatTable.entries().size(), 100u);
    CHECK_EQ(classStartingStatTable.entries()[0].raceName, "Human");
    CHECK_EQ(classStartingStatTable.entries()[0].maxValue, 25u);

    // One cloak, and the 85 helms of all worlds on each MM6 woman whose head sits lower (character_data 39, 41, 43).
    REQUIRE_EQ(complexItemPictureOffsetTable.entries().size(), 256u);
    CHECK_EQ(complexItemPictureOffsetTable.entries()[0].portraitId, 26u);
    CHECK_EQ(complexItemPictureOffsetTable.entries()[1].portraitId, 39u);
    CHECK_EQ(complexItemPictureOffsetTable.entries()[1].itemId, 109u);
    CHECK_EQ(complexItemPictureOffsetTable.entries()[1].x, 5);
    CHECK_EQ(complexItemPictureOffsetTable.entries()[1].y, 6);

    CHECK_GT(complexItemPictureTable.entries().size(), 10u);
    CHECK_EQ(complexItemPictureTable.entries()[0].itemId, 84u);
    const OpenYAMM::Game::MergedComplexItemPictureEntry *pLeatherJerkin = complexItemPictureTable.get(84u);
    REQUIRE(pLeatherJerkin != nullptr);
    REQUIRE_GE(pLeatherJerkin->points.size(), 5u);
    CHECK_EQ(pLeatherJerkin->points[0].x, 47);
    CHECK_EQ(pLeatherJerkin->points[0].y, 78);
    CHECK_EQ(pLeatherJerkin->points[4].x, -2);
    CHECK_EQ(pLeatherJerkin->points[4].y, 0);
    const OpenYAMM::Game::MergedComplexItemPictureEntry *pWetsuit = complexItemPictureTable.get(1406u);
    REQUIRE(pWetsuit != nullptr);
    REQUIRE_GE(pWetsuit->points.size(), 5u);
    CHECK_EQ(pWetsuit->points[0].x, 0);
    CHECK_EQ(pWetsuit->points[0].y, -1);
    CHECK_EQ(pWetsuit->points[2].x, 9);
    CHECK_EQ(pWetsuit->points[2].y, 23);
    const OpenYAMM::Game::MergedComplexItemPictureEntry *pTravelersCloak = complexItemPictureTable.get(122u);
    REQUIRE(pTravelersCloak != nullptr);
    REQUIRE_EQ(pTravelersCloak->points.size(), 6u);
    CHECK_EQ(pTravelersCloak->points[4].x, 43);
    CHECK_EQ(pTravelersCloak->points[4].y, 117);
    CHECK_EQ(pTravelersCloak->points[5].x, 0);
    CHECK_EQ(pTravelersCloak->points[5].y, 0);
    CHECK(complexItemPictureTable.get(999999u) == nullptr);

    REQUIRE_EQ(continentSettingTable.entries().size(), 5u);
    CHECK_EQ(continentSettingTable.entries()[0].note, "Jadam");
    // A new MM9 game starts in Ravensford's training camp, at its StartPoint0.
    const OpenYAMM::Game::MergedContinentSettingEntry *pChedianContinent = continentSettingTable.findById(5u);
    REQUIRE(pChedianContinent != nullptr);
    CHECK_EQ(pChedianContinent->note, "Chedian");
    CHECK_EQ(pChedianContinent->deathMap1, "bootcamp.blv");
    CHECK_EQ(pChedianContinent->deathMap1X, 323);
    CHECK_EQ(pChedianContinent->deathMap1Direction, 1530);
    const OpenYAMM::Game::MergedContinentSettingEntry *pAntagarichContinent =
        continentSettingTable.findById(2u);
    REQUIRE(pAntagarichContinent != nullptr);
    CHECK_EQ(pAntagarichContinent->note, "Antagarich");
    CHECK_EQ(pAntagarichContinent->deathMovie, "7losegame");
    CHECK_EQ(pAntagarichContinent->deathMap1, "7out01.odm");
    CHECK_EQ(pAntagarichContinent->deathMap1X, 12552);
    CHECK_EQ(pAntagarichContinent->deathMap1Y, 800);
    CHECK_EQ(pAntagarichContinent->deathMap1Z, 193);
    CHECK_EQ(pAntagarichContinent->deathMap1Direction, 512);
    CHECK_EQ(pAntagarichContinent->deathMap2, "7out02.odm");
    CHECK_EQ(pAntagarichContinent->deathMap2X, -16832);
    CHECK_EQ(pAntagarichContinent->deathMap2Y, 12512);
    CHECK_EQ(pAntagarichContinent->deathMap2Z, 372);
    CHECK_EQ(pAntagarichContinent->deathMap2Direction, 0);

    REQUIRE_EQ(hardwareWaterTextureTable.entries().size(), 6u);
    CHECK_EQ(hardwareWaterTextureTable.entries()[0].hardwareTexturePrefix, "7hdwtr");

    REQUIRE_GT(houseExitTable.data().npcPictureIds.size(), 6u);
    CHECK_EQ(houseExitTable.data().exits[0].mapName, "sewer.blv");

    CHECK_GT(houseRuleTable.sections().size(), 5u);
    CHECK_EQ(houseRuleTable.sections()[0].name, "Weapon shops Standart");

    CHECK_GT(mm7HistoryTable.entries().size(), 20u);
    CHECK_EQ(mm7HistoryTable.entries()[0].pageTitle, "Author's Forward");

    CHECK_GT(outdoorTravelTable.entries().size(), 20u);
    CHECK_EQ(outdoorTravelTable.entries()[0].keyMap, "7out02.odm");

    CHECK_GT(overlayTable.entries().size(), 10u);
    CHECK_EQ(overlayTable.entries()[0].id, 1020u);

    CHECK_GT(townPortalSwitchTable.groups().size(), 2u);
    // The continents' pages in the order the worlds came out: Enroth, Antagarich, Jadame, then Chedian.
    CHECK_EQ(townPortalSwitchTable.groups()[0].name, "TPEnroth");
    CHECK_EQ(townPortalSwitchTable.groups()[0].continentId, 3u);
    CHECK_EQ(townPortalSwitchTable.groups()[0].label, "Enroth");
    const auto antagarichTownPortalGroup = std::find_if(
        townPortalSwitchTable.groups().begin(),
        townPortalSwitchTable.groups().end(),
        [](const OpenYAMM::Game::MergedTownPortalSwitchGroup &group)
        {
            return group.name == "Antagrich";
        });
    REQUIRE(antagarichTownPortalGroup != townPortalSwitchTable.groups().end());
    CHECK_EQ(antagarichTownPortalGroup->topicId, 307u);
    REQUIRE_EQ(antagarichTownPortalGroup->destinations.size(), 6u);
    CHECK_EQ(antagarichTownPortalGroup->destinations[0].description, "Castle Harmondale");
    CHECK_EQ(antagarichTownPortalGroup->destinations[0].qbitIndex, 718u);
    CHECK_EQ(antagarichTownPortalGroup->destinations[1].description, "Tularean Forest");
    CHECK_EQ(antagarichTownPortalGroup->destinations[1].qbitIndex, 719u);
    CHECK_EQ(antagarichTownPortalGroup->destinations[2].description, "City of Steadwick");
    CHECK_EQ(antagarichTownPortalGroup->destinations[2].qbitIndex, 720u);
    CHECK_EQ(antagarichTownPortalGroup->destinations[3].description, "Nighon");
    CHECK_EQ(antagarichTownPortalGroup->destinations[3].qbitIndex, 721u);
    CHECK_EQ(antagarichTownPortalGroup->destinations[4].description, "Celeste");
    CHECK_EQ(antagarichTownPortalGroup->destinations[4].qbitIndex, 722u);
    CHECK_EQ(antagarichTownPortalGroup->destinations[5].description, "The Pit");
    CHECK_EQ(antagarichTownPortalGroup->destinations[5].qbitIndex, 723u);

    const auto jadameTownPortalGroup = std::find_if(
        townPortalSwitchTable.groups().begin(),
        townPortalSwitchTable.groups().end(),
        [](const OpenYAMM::Game::MergedTownPortalSwitchGroup &group)
        {
            return group.name == "townport";
        });
    REQUIRE(jadameTownPortalGroup != townPortalSwitchTable.groups().end());
    CHECK_EQ(jadameTownPortalGroup->topicId, 300u);
    REQUIRE_EQ(jadameTownPortalGroup->destinations.size(), 6u);
    CHECK_EQ(jadameTownPortalGroup->destinations[0].description, "Alvar");
    CHECK_EQ(jadameTownPortalGroup->destinations[0].qbitIndex, 301u);
    CHECK_EQ(jadameTownPortalGroup->destinations[1].description, "Ravenshore");
    CHECK_EQ(jadameTownPortalGroup->destinations[1].qbitIndex, 302u);
    CHECK_EQ(jadameTownPortalGroup->destinations[5].description, "Daggerwound islands");
    CHECK_EQ(jadameTownPortalGroup->destinations[5].qbitIndex, 306u);

    // Dimension Door's doors: Enroth, Antagarich, Jadame, Chedian on the four-door screen, the new-game screen's order
    // (the user, 2026-11-22); Jadame lands in Ravenshore once Dadeross's letter is delivered (QBit 4), else at Dagger
    // Wound's start.
    CHECK(std::none_of(townPortalSwitchTable.groups().begin(), townPortalSwitchTable.groups().end(),
        [](const OpenYAMM::Game::MergedTownPortalSwitchGroup &group)
        {
            return group.continentId == 0;
        }));
    OpenYAMM::Game::MergedDimensionDoorTable doorTable;
    std::string doorError;
    REQUIRE_MESSAGE(doorTable.loadFromYaml(loadDataTableText("dimension_doors.yml"), doorError), doorError);
    REQUIRE_EQ(doorTable.doors().size(), 4u);
    CHECK_EQ(doorTable.doors()[0].key, "enroth");
    CHECK_EQ(doorTable.doors()[1].key, "antagarich");
    CHECK_EQ(doorTable.doors()[2].key, "jadame");
    CHECK_EQ(doorTable.doors()[3].key, "chedian");
    // Each door's place is its continent's new-game card order, so the doors stand as the cards do.
    for (const OpenYAMM::Game::MergedDimensionDoor &door : doorTable.doors())
    {
        const auto continent = std::find_if(characterSelectionTable.continents().begin(),
            characterSelectionTable.continents().end(),
            [&door](const OpenYAMM::Game::MergedCharacterSelectionContinent &candidate)
            {
                return candidate.key == door.key;
            });
        REQUIRE_MESSAGE(continent != characterSelectionTable.continents().end(), door.key);
        CHECK_MESSAGE(continent->hasCard, door.key);
        CHECK_MESSAGE(continent->cardOrder == door.place, door.key);
    }
    REQUIRE(doorTable.screen() != nullptr);
    CHECK_EQ(doorTable.screen()->places.size(), 4u);
    CHECK_EQ(doorTable.screen()->places[2].picture[0], 337);
    // No names under the portals (the user removed them on 2026-11-22; the hovered door's name is on the status line).
    for (const OpenYAMM::Game::MergedDimensionDoorPlace &place : doorTable.screen()->places)
    {
        CHECK_FALSE(place.label.has_value());
    }
    const OpenYAMM::Game::MergedDimensionDoor &jadameDoor = doorTable.doors()[2];
    CHECK_EQ(jadameDoor.pictures.at(4), "ui/gameplay/dimensional_travel/tpjadame4");
    const auto noQBits = [](uint32_t) { return false; };
    const auto letterDelivered = [](uint32_t qbit) { return qbit == 4; };
    CHECK_EQ(OpenYAMM::Game::chooseDimensionDoorLanding(jadameDoor, noQBits)->mapFileName, "out01.odm");
    CHECK_FALSE(OpenYAMM::Game::chooseDimensionDoorLanding(jadameDoor, noQBits)->position.has_value());
    CHECK_EQ(OpenYAMM::Game::chooseDimensionDoorLanding(jadameDoor, letterDelivered)->mapFileName, "out02.odm");

    // A world's fifth door: without a five-door screen the doors beyond the four places are not shown; with one, that
    // screen is shown. Its place is a rank, not a slot: Xeen's 1 (its card's order) puts it before the engine's doors.
    // A taken place or key, or landings that do not end unconditionally, are refused.
    REQUIRE_MESSAGE(doorTable.appendFromYaml(
        "doors:\n"
        "  - {key: xeen, label: Xeen, place: 1, pictures: {5: tpxeen5},\n"
        "     landings: [{map: xeen_x1.odm, at: [1, 2, 3], direction: 90}]}\n",
        doorError), doorError);
    CHECK_EQ(doorTable.screen()->places.size(), 4u);
    REQUIRE_EQ(doorTable.doors().size(), 5u);
    CHECK_EQ(doorTable.doors()[0].key, "xeen");
    CHECK_EQ(doorTable.doors()[1].key, "enroth");
    CHECK_EQ(doorTable.doors()[4].key, "chedian");
    REQUIRE_MESSAGE(doorTable.appendFromYaml(
        "screens:\n"
        "  - backdrop: tpglobal5\n"
        "    places: [{picture: [0, 0, 1, 1], hover: [0, 0, 128, 480]}, {picture: [0, 0, 1, 1], hover: [0, 0, 1, 1]},\n"
        "             {picture: [0, 0, 1, 1], hover: [0, 0, 1, 1]}, {picture: [0, 0, 1, 1], hover: [0, 0, 1, 1]},\n"
        "             {picture: [0, 0, 1, 1], hover: [512, 0, 128, 480], label: [512, 240, 128, 18]}]\n",
        doorError), doorError);
    CHECK_EQ(doorTable.screen()->backdrop, "tpglobal5");
    CHECK_FALSE(doorTable.screen()->places[0].label.has_value());
    // A place may still name its door at all times (no screen does since 2026-11-22).
    REQUIRE(doorTable.screen()->places[4].label.has_value());
    CHECK_EQ((*doorTable.screen()->places[4].label)[1], 240);
    CHECK_EQ(doorTable.doors().front().key, "xeen");
    CHECK_FALSE(doorTable.appendFromYaml(
        "screens: [{backdrop: tpglobal6, places: [{picture: [0, 0, 1, 1], hover: [0, 0, 1, 1], label: [0, 0]}]}]\n",
        doorError));
    CHECK_FALSE(doorTable.appendFromYaml(
        "doors: [{key: other, place: 5, pictures: {5: x}, landings: [{map: xeen_x1.odm}]}]\n", doorError));
    CHECK_FALSE(doorTable.appendFromYaml(
        "doors: [{key: other, place: 6, pictures: {6: x}, landings: [{qbit: 3, map: xeen_x1.odm}]}]\n", doorError));
    // The world gives the engine's doors their pictures on its five-door screen; a count they have stays theirs.
    REQUIRE_MESSAGE(doorTable.appendFromYaml("doors: [{key: jadame, pictures: {5: tpjadame5}}]\n", doorError),
        doorError);
    CHECK_EQ(doorTable.doors()[3].pictures.at(5), "tpjadame5");
    CHECK_EQ(doorTable.doors()[3].pictures.at(4), "ui/gameplay/dimensional_travel/tpjadame4");
    CHECK_FALSE(doorTable.appendFromYaml("doors: [{key: enroth, pictures: {4: other}}]\n", doorError));

    CHECK_GE(transportIndexTable.entries().size(), 20u);
    CHECK_EQ(transportIndexTable.entries()[0].houseEventId, 54u);

    CHECK_GT(transportLocationTable.entries().size(), 20u);
    CHECK_EQ(transportLocationTable.entries()[0].mapName, "Out03.odm");
    // The engine's rows have no Name: their routes keep the map's name.
    CHECK(transportLocationTable.entries()[0].name.empty());
}

TEST_CASE("race skill rules apply additive effective caps without changing class caps")
{
    const OpenYAMM::Game::ClassSkillTable classSkillTable = loadClassSkillTableWithRaceRules();

    CHECK_EQ(classSkillTable.getClassCap("Archer", "Learning"), OpenYAMM::Game::SkillMastery::Master);
    CHECK_EQ(
        classSkillTable.getEffectiveCap("Archer", 0, "Learning"),
        OpenYAMM::Game::SkillMastery::Grandmaster);
    CHECK_EQ(
        classSkillTable.getEffectiveCap("Archer", 4, "Learning"),
        OpenYAMM::Game::SkillMastery::Master);

    CHECK_EQ(classSkillTable.getClassCap("Troll", "Regeneration"), OpenYAMM::Game::SkillMastery::Master);
    CHECK_EQ(
        classSkillTable.getEffectiveCap("Troll", 4, "Regeneration"),
        OpenYAMM::Game::SkillMastery::Grandmaster);
    CHECK_EQ(
        classSkillTable.getEffectiveCap("Peasant", 4, "Regeneration"),
        OpenYAMM::Game::SkillMastery::None);
}

TEST_CASE("character inspect table loads class descriptions")
{
    OpenYAMM::Game::CharacterInspectTable inspectTable;

    REQUIRE(inspectTable.loadClassRows(loadRows("english/class.txt")));

    const OpenYAMM::Game::ClassInspectEntry *pKnight = inspectTable.getClass("Knight");
    REQUIRE(pKnight != nullptr);
    CHECK_EQ(pKnight->name, "Knight");
    CHECK(pKnight->description.find("martial skills") != std::string::npos);

    const OpenYAMM::Game::ClassInspectEntry *pWarriorMage = inspectTable.getClass("Warrior Mage");
    REQUIRE(pWarriorMage != nullptr);
    CHECK_EQ(pWarriorMage->name, "Warrior Mage");
    CHECK(pWarriorMage->description.find("first Archer promotion") != std::string::npos);
}

TEST_CASE("race skill rules grant minimum caps and honor class-kind exceptions")
{
    const OpenYAMM::Game::ClassSkillTable classSkillTable = loadClassSkillTableWithRaceRules();

    CHECK_EQ(classSkillTable.getClassCap("Knight", "VampireAbility"), OpenYAMM::Game::SkillMastery::None);
    CHECK_EQ(
        classSkillTable.getEffectiveCap("Knight", 1, "VampireAbility"),
        OpenYAMM::Game::SkillMastery::Expert);

    CHECK_EQ(classSkillTable.getClassCap("Knight", "Axe"), OpenYAMM::Game::SkillMastery::Expert);
    CHECK_EQ(
        classSkillTable.getEffectiveCap("Knight", 3, "Axe"),
        OpenYAMM::Game::SkillMastery::Master);

    CHECK_EQ(classSkillTable.getClassCap("Cleric", "Axe"), OpenYAMM::Game::SkillMastery::None);
    CHECK_EQ(
        classSkillTable.getEffectiveCap("Cleric", 3, "Axe"),
        OpenYAMM::Game::SkillMastery::None);
}

TEST_CASE("race skill warrior exception uses class spell point metadata")
{
    const OpenYAMM::Game::ClassSkillTable classSkillTable = loadClassSkillTableWithRaceRules();

    CHECK_EQ(classSkillTable.getClassCap("Knight", "Meditation"), OpenYAMM::Game::SkillMastery::None);
    CHECK_EQ(
        classSkillTable.getEffectiveCap("Knight", 1, "Meditation"),
        OpenYAMM::Game::SkillMastery::Expert);

    CHECK_EQ(classSkillTable.getClassCap("Thief", "Meditation"), OpenYAMM::Game::SkillMastery::None);
    CHECK_EQ(
        classSkillTable.getEffectiveCap("Thief", 1, "Meditation"),
        OpenYAMM::Game::SkillMastery::Expert);

    CHECK_EQ(classSkillTable.getClassCap("Rogue", "Meditation"), OpenYAMM::Game::SkillMastery::None);
    CHECK_EQ(
        classSkillTable.getEffectiveCap("Rogue", 1, "Meditation"),
        OpenYAMM::Game::SkillMastery::None);
}

TEST_CASE("race granted skills become creation choices but not default skills")
{
    const OpenYAMM::Game::ClassSkillTable classSkillTable = loadClassSkillTableWithRaceRules();

    CHECK_EQ(
        classSkillTable.getStartingSkillAvailability("Knight", "VampireAbility"),
        OpenYAMM::Game::StartingSkillAvailability::None);
    CHECK_EQ(
        classSkillTable.getEffectiveStartingSkillAvailability("Knight", 1, "VampireAbility"),
        OpenYAMM::Game::StartingSkillAvailability::CanLearn);

    const std::vector<OpenYAMM::Game::CharacterSkill> defaultSkills =
        classSkillTable.getDefaultSkillsForCharacter("Knight", 1);
    CHECK_EQ(
        std::find_if(
            defaultSkills.begin(),
            defaultSkills.end(),
            [](const OpenYAMM::Game::CharacterSkill &skill)
            {
                return skill.name == "VampireAbility";
            }),
        defaultSkills.end());
}

TEST_CASE("continent weather skies resolve to enhanced sky presets")
{
    OpenYAMM::Game::MergedContinentSettingTable continentSettingTable;
    REQUIRE(continentSettingTable.loadFromRows(loadRows("continent_settings.txt")));

    const std::filesystem::path skyLibraryPath =
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/rendering/sky/sky.yml";
    std::ifstream skyLibraryStream(skyLibraryPath);
    REQUIRE(skyLibraryStream);
    const std::string skyLibraryText(
        (std::istreambuf_iterator<char>(skyLibraryStream)), std::istreambuf_iterator<char>());
    OpenYAMM::Game::SkyPresetLibrary skyLibrary;
    std::string error;
    REQUIRE_MESSAGE(skyLibrary.loadFromYaml(skyLibraryText, error), error);

    for (uint32_t continentId = 1; continentId <= 3; ++continentId)
    {
        CAPTURE(continentId);
        const OpenYAMM::Game::MergedContinentSettingEntry *pContinent = continentSettingTable.findById(continentId);
        REQUIRE(pContinent != nullptr);
        // Repeated native equivalents retain all seven weather states and their weighting.
        REQUIRE_EQ(pContinent->skies.size(), 7u);

        for (const std::string &skyTextureName : pContinent->skies)
        {
            CAPTURE(skyTextureName);
            CHECK_FALSE(skyLibrary.presetForSkyName(skyTextureName).empty());
        }
    }
}

TEST_CASE("merged character portrait prefixes resolve all standard expression frames")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    const std::filesystem::path assetsRoot = sourceRoot / "assets_dev";
    REQUIRE(assetFileSystem.initialize(sourceRoot, assetsRoot, OpenYAMM::Engine::AssetScaleTier::X1));

    std::unordered_set<uint32_t> portraitFrameIndices;

    for (const std::vector<std::string> &row : loadRows("portrait_frame_data.txt"))
    {
        if (row.size() < 2 || row[0].empty() || !std::isdigit(static_cast<unsigned char>(row[0][0])))
        {
            continue;
        }

        portraitFrameIndices.insert(static_cast<uint32_t>(std::stoul(row[1])));
    }

    REQUIRE_GT(portraitFrameIndices.size(), 50u);

    size_t checkedPortraits = 0;

    for (const std::vector<std::string> &row : loadRows("character_data.txt"))
    {
        if (row.size() < 20 || row[0].empty() || !std::isdigit(static_cast<unsigned char>(row[0][0]))
            || row[2] == "-1")
        {
            continue;
        }

        const std::string facePrefix = row[19];

        if (facePrefix.empty() || facePrefix == "none")
        {
            continue;
        }

        ++checkedPortraits;
        const std::string baseTextureName = facePrefix + "01";
        CAPTURE(row[0]);
        CAPTURE(baseTextureName);
        CHECK_MESSAGE(assetTextureExists(assetFileSystem, baseTextureName), baseTextureName.c_str());

        for (uint32_t frameIndex : portraitFrameIndices)
        {
            const std::string frameTextureName = portraitFrameTextureName(baseTextureName, frameIndex);
            CHECK_MESSAGE(assetTextureExists(assetFileSystem, frameTextureName), frameTextureName.c_str());
        }
    }

    CHECK_GT(checkedPortraits, 70u);
}

TEST_CASE("merged character speech face animations have concrete expression mappings")
{
    OpenYAMM::Game::FaceAnimationTable faceAnimationTable;
    REQUIRE(faceAnimationTable.loadFromRows(loadRows("face_animations.txt")));

    size_t checkedAnimations = 0;

    for (const std::vector<std::string> &row : loadRows("character_speech_events.txt"))
    {
        if (row.size() < 4 || row[0] == "Id" || row[3].empty())
        {
            continue;
        }

        const std::optional<OpenYAMM::Game::FaceAnimationId> faceAnimationId =
            OpenYAMM::Game::faceAnimationIdFromName(row[3]);
        CAPTURE(row[0]);
        CAPTURE(row[3]);
        REQUIRE(faceAnimationId.has_value());
        CHECK(faceAnimationTable.find(*faceAnimationId) != nullptr);
        ++checkedAnimations;
    }

    CHECK_GT(checkedAnimations, 40u);
}

TEST_CASE("merged house greetings resolve to their own world's voice lines")
{
    OpenYAMM::Game::SoundCatalog soundCatalog;
    std::string soundCatalogError;
    REQUIRE(soundCatalog.loadFromScopedRows(loadRows("sounds.txt"), {}, soundCatalogError));

    std::unordered_map<uint32_t, uint32_t> soundBaseByHouseId;

    for (const std::vector<std::string> &row : loadRows("house_animations.txt"))
    {
        if (row.size() > 7 && !row[0].empty() && std::isdigit(static_cast<unsigned char>(row[0][0]))
            && !row[7].empty())
        {
            soundBaseByHouseId[static_cast<uint32_t>(std::stoul(row[0]))] =
                static_cast<uint32_t>(std::stoul(row[7]));
        }
    }

    // MMerge places MM6/MM7 house sounds at 30000 + 10 * group, where MM8's own house sounds already live.
    const std::array<std::pair<uint32_t, const char *>, 8> expectedGreetings = {{
        {3, "event14_01a"},
        {470, "11_01"},
        {261, "21_01"},
        {450, "01_01"},
        {224, "61_01"},
        {485, "human boat 01"},
        {158, "mind guild 01"},
        {206, "wizard town hall"},
    }};

    for (const auto &[houseId, expectedName] : expectedGreetings)
    {
        CAPTURE(houseId);
        const auto baseIt = soundBaseByHouseId.find(houseId);
        REQUIRE(baseIt != soundBaseByHouseId.end());
        const OpenYAMM::Game::SoundCatalogEntry *pEntry = soundCatalog.findById(baseIt->second + 1);
        REQUIRE(pEntry != nullptr);
        CHECK_EQ(pEntry->name, expectedName);
    }
}

TEST_CASE("merged startable character voices resolve core speech sounds")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    const std::filesystem::path assetsRoot = sourceRoot / "assets_dev";
    REQUIRE(assetFileSystem.initialize(sourceRoot, assetsRoot, OpenYAMM::Engine::AssetScaleTier::X1));

    // The worlds' sounds too: MM9's portraits speak with MM9's own voices (worlds/mm9 pc_voice_sounds.txt).
    OpenYAMM::Game::SoundCatalog soundCatalog;
    std::string soundCatalogError;
    const std::vector<std::vector<std::string>> engineSoundRows = loadRows("sounds.txt");
    std::vector<std::vector<std::string>> worldSoundRows;
    REQUIRE(OpenYAMM::Game::loadWorldSoundRows(assetFileSystem, engineSoundRows, worldSoundRows, soundCatalogError));
    REQUIRE(soundCatalog.loadFromScopedRows(engineSoundRows, worldSoundRows, soundCatalogError));
    soundCatalog.initializeVirtualPathIndex(assetFileSystem);

    OpenYAMM::Game::MergedCharacterVoiceTable voiceTable;
    REQUIRE(voiceTable.loadFromRows(loadRows("character_voices.txt")));

    OpenYAMM::Game::SpeechReactionTable speechReactionTable;
    REQUIRE(speechReactionTable.loadFromRows(loadRows("character_speech_events.txt")));

    // MM9's 18 voice sets (generate_mm9_pc_voices.py): columns 79-96 in MM9's getPCVoice order, named, of MM9, by sex.
    const std::vector<uint32_t> mm9Voices = voiceTable.voiceSetsOfWorld("mm9");
    REQUIRE_EQ(mm9Voices.size(), 18u);
    CHECK_EQ(mm9Voices.front(), 79u);
    CHECK_EQ(mm9Voices.back(), 96u);
    CHECK_EQ(voiceTable.voiceSetProperty(79, "Name"), "Angry");
    CHECK_EQ(voiceTable.voiceSetProperty(79, "Woman"), "x");
    CHECK_EQ(voiceTable.voiceSetProperty(87, "Undead Woman"), "x");
    CHECK_EQ(voiceTable.voiceSetProperty(94, "Name"), "Sarcastic");
    CHECK_EQ(voiceTable.voiceSetProperty(94, "Man"), "x");
    CHECK(voiceTable.voiceSetProperty(4, "Name").empty());
    CHECK(voiceTable.voiceSetsOfWorld("mm8").empty());
    // An MM6-MM8 voice keeps its sounds; an MM9 voice has its third takes too (the store is closed: three takes).
    CHECK_EQ(voiceTable.soundIdsForTypes(0, {"Closed1", "Closed2"}), std::vector<uint32_t>{5002, 5003});
    CHECK_EQ(voiceTable.soundIdsForTypes(79, {"FailedDisarm1", "FailedDisarm2"}).size(), 3u);
    for (uint32_t voiceId : mm9Voices)
    {
        CAPTURE(voiceId);
        CHECK(voiceSpeechResolves(voiceTable, speechReactionTable, soundCatalog, assetFileSystem, voiceId,
            OpenYAMM::Game::SpeechId::SelectCharacter));
        CHECK(voiceSpeechResolves(voiceTable, speechReactionTable, soundCatalog, assetFileSystem, voiceId,
            OpenYAMM::Game::SpeechId::DamageMinor));
    }

    const std::array<OpenYAMM::Game::SpeechId, 10> checkedSpeechIds = {{
        OpenYAMM::Game::SpeechId::SelectCharacter,
        OpenYAMM::Game::SpeechId::DamageMinor,
        OpenYAMM::Game::SpeechId::DamageMajor,
        OpenYAMM::Game::SpeechId::DoorLocked,
        OpenYAMM::Game::SpeechId::CantLearnSpell,
        OpenYAMM::Game::SpeechId::LearnSpell,
        OpenYAMM::Game::SpeechId::KillWeakEnemy,
        OpenYAMM::Game::SpeechId::CantEquip,
        OpenYAMM::Game::SpeechId::StoreClosed,
        OpenYAMM::Game::SpeechId::NotEnoughGold,
    }};
    std::unordered_set<uint32_t> checkedVoiceIds;

    for (const std::vector<std::string> &row : loadRows("character_data.txt"))
    {
        if (row.size() < 6 || row[0].empty() || !std::isdigit(static_cast<unsigned char>(row[0][0]))
            || row[2] == "-1" || row[5] != "x")
        {
            continue;
        }

        const uint32_t voiceId = static_cast<uint32_t>(std::stoul(row[3]));

        if (!checkedVoiceIds.insert(voiceId).second)
        {
            continue;
        }

        for (OpenYAMM::Game::SpeechId speechId : checkedSpeechIds)
        {
            CAPTURE(voiceId);
            CHECK(voiceSpeechResolves(voiceTable, speechReactionTable, soundCatalog, assetFileSystem, voiceId, speechId));
        }
    }

    CHECK_GT(checkedVoiceIds.size(), 50u);
}

TEST_CASE("merged character reactions use the original voice pools")
{
    OpenYAMM::Game::SpeechReactionTable speechReactionTable;
    REQUIRE(speechReactionTable.loadFromRows(loadRows("character_speech_events.txt")));

    // Voice pools follow the original StandardFaceAnimations table. The "WeakMonster"/"BigMonster" slots are the
    // Identify Monster remarks ("Maybe we should reconsider"); the "Win!" and "Heh" slots follow a kill.
    const std::array<std::pair<OpenYAMM::Game::SpeechId, std::vector<std::string>>, 8> expectedSoundTypes = {{
        {OpenYAMM::Game::SpeechId::KillStrongEnemy, {"Win!1", "Win!2"}},
        {OpenYAMM::Game::SpeechId::KillWeakEnemy, {"Heh1", "Heh2"}},
        {OpenYAMM::Game::SpeechId::IdentifyMonsterBig, {"BigMonster1", "BigMonster2"}},
        {OpenYAMM::Game::SpeechId::IdentifyMonsterWeak, {"WeakMonster1", "WeakMonster2"}},
        {OpenYAMM::Game::SpeechId::HelloDay, {"Hello1", "Hello2", "Hello3", "Hello4"}},
        {OpenYAMM::Game::SpeechId::HelloEvening, {"Hello5", "Hello6"}},
        {OpenYAMM::Game::SpeechId::HelloHouse, {"Hello1", "Hello2", "Hello3", "Hello4"}},
        {OpenYAMM::Game::SpeechId::DeathBlow, {"Dying1", "Dying2"}},
    }};

    for (const auto &[speechId, soundTypes] : expectedSoundTypes)
    {
        const OpenYAMM::Game::SpeechReactionEntry *pReaction = speechReactionTable.find(speechId);
        REQUIRE(pReaction != nullptr);
        CHECK(pReaction->soundTypes == soundTypes);
    }
}

TEST_CASE("merged character presentation-only reactions have no speech sounds")
{
    OpenYAMM::Game::SpeechReactionTable speechReactionTable;
    REQUIRE(speechReactionTable.loadFromRows(loadRows("character_speech_events.txt")));

    // The merged voice table's "Thanks" slot holds "no" for most MM7/MM8 voices, and the original games play
    // no voice for these service and progress reactions. Training-hall level up only changes the portrait; the
    // "Win!" slot it used to borrow is the original strong-kill voice pool.
    const std::array<OpenYAMM::Game::SpeechId, 43> portraitOnlySpeechIds = {{
        OpenYAMM::Game::SpeechId::Shoot,
        OpenYAMM::Game::SpeechId::AttackHit,
        OpenYAMM::Game::SpeechId::AttackMiss,
        OpenYAMM::Game::SpeechId::FoundItem,
        OpenYAMM::Game::SpeechId::StatBonusIncreased,
        OpenYAMM::Game::SpeechId::StatBaseIncreased,
        OpenYAMM::Game::SpeechId::QuestGot,
        OpenYAMM::Game::SpeechId::AwardGot,
        OpenYAMM::Game::SpeechId::ThankYou,
        OpenYAMM::Game::SpeechId::SkillIncreased,
        OpenYAMM::Game::SpeechId::TempleHeal,
        OpenYAMM::Game::SpeechId::TempleDonate,
        OpenYAMM::Game::SpeechId::TravelBoat,
        OpenYAMM::Game::SpeechId::TravelHorse,
        OpenYAMM::Game::SpeechId::ItemSold,
        OpenYAMM::Game::SpeechId::BankDeposit,
        OpenYAMM::Game::SpeechId::Bribe,
        OpenYAMM::Game::SpeechId::HireNpc,
        OpenYAMM::Game::SpeechId::TavernTip,
        OpenYAMM::Game::SpeechId::ShopItemBought,
        OpenYAMM::Game::SpeechId::SkillLearned,
        OpenYAMM::Game::SpeechId::SkillMasteryIncreased,
        OpenYAMM::Game::SpeechId::JoinedGuild,
        OpenYAMM::Game::SpeechId::LevelUp,
        OpenYAMM::Game::SpeechId::Yes,
        OpenYAMM::Game::SpeechId::DamagedParty,
        OpenYAMM::Game::SpeechId::ShopIdentify,
        OpenYAMM::Game::SpeechId::ShopRepair,
        OpenYAMM::Game::SpeechId::AlreadyIdentified,
        OpenYAMM::Game::SpeechId::WrongShop,
        OpenYAMM::Game::SpeechId::BegFail,
        OpenYAMM::Game::SpeechId::Threat,
        OpenYAMM::Game::SpeechId::ThreatFail,
        OpenYAMM::Game::SpeechId::BribeFail,
        OpenYAMM::Game::SpeechId::NpcDontTalk,
        OpenYAMM::Game::SpeechId::TavernPacksFull,
        OpenYAMM::Game::SpeechId::TavernDrink,
        OpenYAMM::Game::SpeechId::TavernGotDrunk,
        OpenYAMM::Game::SpeechId::CheatedDeath,
        OpenYAMM::Game::SpeechId::InPrison,
        OpenYAMM::Game::SpeechId::Awaken,
        OpenYAMM::Game::SpeechId::DrinkPotion,
        OpenYAMM::Game::SpeechId::Tired,
    }};

    for (OpenYAMM::Game::SpeechId speechId : portraitOnlySpeechIds)
    {
        const OpenYAMM::Game::SpeechReactionEntry *pReaction = speechReactionTable.find(speechId);
        REQUIRE(pReaction != nullptr);
        CHECK(pReaction->soundTypes.empty());
        CHECK(pReaction->faceAnimationId.has_value());
    }
}

TEST_CASE("house rules fall back to a house's transport_index row and its house_data training cap")
{
    // house_data columns: id, type index, type, map, picture, name, proprietor, title, picture id, state, rep, per,
    // val, A, B, C, notes, notes 2 (the original's Max Lvl), open, closed, exit picture, exit map, restriction, text.
    const auto houseRow = [](const std::string &id, const std::string &typeIndex, const std::string &type,
                              const std::string &mapId, const std::string &maxLevel)
    {
        return std::vector<std::string>{id, typeIndex, type, mapId, "house", "House " + id, "Owner", "Title", "0",
            "0", "0", "0", "1", "1", "", "", "", maxLevel, "6", "18", "0", "0", "0", "0"};
    };
    OpenYAMM::Game::HouseTable houseTable;
    REQUIRE(houseTable.loadFromRows({
        {"#", "#", "Type"},
        houseRow("4016", "0", "Stables", "9101", ""),
        houseRow("40", "2", "Stables", "2", ""),
        houseRow("4015", "0", "Training", "9130", "10"),
        houseRow("4057", "3", "Training", "9136", "50"),
        houseRow("4058", "0", "Training", "9137", "No Max")}));

    OpenYAMM::Game::MergedHouseRuleTable houseRules;
    REQUIRE(houseRules.loadFromRows({{"header"}, {"Stables"}, {"2", "0", "-1"}, {"Training halls"}, {"3", "25"}}));
    OpenYAMM::Game::MergedTransportIndexTable transportIndex;
    REQUIRE(transportIndex.loadFromRows({{"2D Event", "1", "2", "3"}, {"4016", "401", "-1", "401"},
        {"40", "401", "-1", "-1"}}));
    OpenYAMM::Game::MergedTransportLocationTable transportLocations;
    REQUIRE(transportLocations.loadFromRows({{"#", "Map"},
        {"0", "out03.odm", "x", "-", "-", "-", "-", "x", "-", "2", "1", "2", "3", "0", "0"},
        {"401", "xeen_x2.odm", "x", "x", "x", "x", "x", "x", "x", "1", "100", "200", "300", "512", "119001"}}));
    const OpenYAMM::Game::MapStats mapStats;
    REQUIRE(houseTable.applyHouseRules(houseRules, transportIndex, transportLocations, mapStats));

    // No Stables row for map 9101: the house's own transport_index row, each location once.
    const OpenYAMM::Game::HouseEntry *pWorldStable = houseTable.get(4016);
    REQUIRE(pWorldStable != nullptr);
    REQUIRE(pWorldStable->transportRoutes.size() == 1);
    CHECK(pWorldStable->transportRoutes[0].mapFileName == "xeen_x2.odm");
    CHECK(pWorldStable->transportRoutes[0].travelDays == 1);
    CHECK(pWorldStable->transportRoutes[0].requiredQBit == 119001);
    CHECK(pWorldStable->transportRoutes[0].x == 100);

    // A Stables row applies: it wins over the house's transport_index row.
    const OpenYAMM::Game::HouseEntry *pEngineStable = houseTable.get(40);
    REQUIRE(pEngineStable != nullptr);
    REQUIRE(pEngineStable->transportRoutes.size() == 1);
    CHECK(pEngineStable->transportRoutes[0].mapFileName == "out03.odm");

    // Training: the house_data cap without a rule row, the rule row over it, no cap from text.
    CHECK(houseTable.get(4015)->trainingMaxLevel == 10);
    CHECK(houseTable.get(4057)->trainingMaxLevel == 25);
    CHECK(houseTable.get(4058)->trainingMaxLevel == 0);
}

TEST_CASE("a world's own shop rows in house_rules stock a stall by its name (D3 p12)")
{
    // "Robes and Cloaks" (Xeen house 4642) sold chain and plate: no engine armour row sells cloaks. The world adds its
    // own rows under the engine's sections, keyed by the house id inside its houses range.
    OpenYAMM::Game::MergedHouseRuleTable houseRules;
    REQUIRE(houseRules.loadFromRows({{"header"}, {"Armor shops Standart"}, {"6", "4", "35", "35", "38", "38", "4", "32",
        "32", "33", "33"}, {"Armor shops Special"}, {"6", "5", "35", "35", "38", "38", "5", "32", "32", "33", "33"}}));
    std::string error;
    REQUIRE(houseRules.appendWorldRows({{"header"}, {"Armor shops Special"}, {"4642", "5", "37", "0", "0", "0", "5",
        "0", "0", "0", "0"}, {"Armor shops Standart"}, {"4642", "4", "37", "0", "0", "0", "4", "0", "0", "0", "0"}},
        4001, 4999, error));

    const auto houseRow = [](const std::string &id, const std::string &typeIndex)
    {
        return std::vector<std::string>{id, typeIndex, "Armor Shop", "9110", "house", "Stall " + id, "Owner", "Title",
            "0", "0", "0", "0", "1", "1", "", "", "", "", "6", "18", "0", "0", "0", "0"};
    };
    OpenYAMM::Game::HouseTable houseTable;
    REQUIRE(houseTable.loadFromRows({{"#", "#", "Type"}, houseRow("4642", "4642"), houseRow("4602", "6")}));
    OpenYAMM::Game::MergedTransportIndexTable transportIndex;
    REQUIRE(transportIndex.loadFromRows({{"2D Event", "1", "2", "3"}, {"40", "0", "-1", "-1"}}));
    OpenYAMM::Game::MergedTransportLocationTable transportLocations;
    REQUIRE(transportLocations.loadFromRows({{"#", "Map"},
        {"0", "out03.odm", "x", "-", "-", "-", "-", "x", "-", "2", "1", "2", "3", "0", "0"}}));
    const OpenYAMM::Game::MapStats mapStats;
    REQUIRE(houseTable.applyHouseRules(houseRules, transportIndex, transportLocations, mapStats));

    const OpenYAMM::Game::HouseEntry *pStall = houseTable.get(4642);
    REQUIRE(pStall != nullptr);
    CHECK_EQ(pStall->standardStockRule.quality, 4);
    CHECK_EQ(pStall->standardStockRule.itemTypes, std::vector<uint32_t>{37});
    CHECK(pStall->standardStockRule.secondaryItemTypes.empty());
    CHECK_EQ(pStall->specialStockRule.quality, 5);
    CHECK_EQ(pStall->specialStockRule.itemTypes, std::vector<uint32_t>{37});
    // The engine's row is untouched.
    CHECK_EQ(houseTable.get(4602)->standardStockRule.secondaryItemTypes, std::vector<uint32_t>{32, 32, 33, 33});

    // The generated file starts with build_world's comment line, then the column header: neither is a section.
    REQUIRE(houseRules.appendWorldRows({{"# Generated by tools/xeen/build_world.py from towns/d3.yml; do not edit."},
        {"Index by type", "Quality", "Items1"}, {"Armor shops Standart"}, {"4645", "4", "39", "0", "0", "0", "4", "0",
        "0", "0", "0"}}, 4001, 4999, error));

    // Refused: a section the engine does not have, a row outside the range, a row already taken.
    CHECK_FALSE(houseRules.appendWorldRows({{"header"}, {"Shoe shops"}, {"4643", "1"}}, 4001, 4999, error));
    CHECK_FALSE(houseRules.appendWorldRows({{"header"}, {"Armor shops Standart"}, {"7", "1"}}, 4001, 4999, error));
    CHECK_FALSE(houseRules.appendWorldRows({{"header"}, {"Armor shops Standart"}, {"4642", "1"}}, 4001, 4999, error));
    CHECK_FALSE(houseRules.appendWorldRows({{"header"}, {"4644", "1"}}, 4001, 4999, error));
}

TEST_CASE("a transport location's optional Name column names the route's place")
{
    // Xeen's two routes into D4 (the Isle of Lost Souls and Lakeside); a row without the column keeps the map's name.
    OpenYAMM::Game::MergedTransportLocationTable table;
    const std::vector<std::vector<std::string>> rows = {
        {"#", "Map", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday", "DaysCount", "X",
         "Y", "Z", "Direction", "QBit", "Name"},
        {"420", "xeen_d4.odm", "x", "x", "x", "x", "x", "x", "x", "1", "4096", "-4096", "1120", "512", "0",
         " the Isle of Lost Souls "},
        {"421", "xeen_d4.odm", "x", "x", "x", "x", "x", "x", "x", "1", "4608", "-9216", "1120", "0", "0"},
    };
    REQUIRE(table.loadFromRows(rows));
    REQUIRE_EQ(table.entries().size(), 2u);
    CHECK_EQ(table.entries()[0].name, "the Isle of Lost Souls");
    CHECK(table.entries()[1].name.empty());
}
