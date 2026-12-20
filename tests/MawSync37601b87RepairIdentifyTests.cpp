#include "doctest/doctest.h"
#include "game/items/ItemGenerator.h"
#include "game/items/ItemRuntime.h"
#include "game/maps/SaveGame.h"
#include "game/party/Party.h"
#include "game/rules/CombatRules.h"
#include "game/rules/CraftingRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/ItemRules.h"
#include "game/rules/maw/MawCraftingData.h"
#include "game/rules/maw/MawItemData.h"
#include "game/rules/maw/MawItemRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/tables/ItemTable.h"
#include "tests/RegressionGameData.h"
#include "tests/SaveIndoorResetCarryCuts.h"
#include "tests/TestTempPath.h"

#include <algorithm>
#include <bit>
#include <cmath>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <memory>
#include <sstream>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

// Austerity's repair and identify by skill rolls (devdocs/maw/UPSTREAM_SYNC_37601b87.md: E4, E5; MAW
// zzzzzzMaw_RepairIdentify.lua), save version 208 and its Endless Potion migration (I7). The tick that passes the
// elapsed regeneration ticks needs a world: MawSync37601b87RepairIdentifyRuntimeTests.cpp.
namespace
{
std::string readSource(const std::string &relativePath)
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / relativePath);
    std::ostringstream text;
    text << input.rdbuf();
    return text.str();
}

RulesetOptions austerity()
{
    RulesetOptions options;
    options.challengeMode = RulesetChallengeMode::Austerity;
    return options;
}

std::unique_ptr<MawRules> mawRules(const RulesetOptions &options)
{
    std::unique_ptr<MawRules> pRules = std::make_unique<MawRules>(options, MawMapLevels{});
    pRules->setItemTable(&OpenYAMM::Tests::regressionGameData().itemTable);
    pRules->setRandomRootSeed(0x5eed0208u);
    return pRules;
}

void setTotalLevel(MawRules &rules, double level)
{
    MawGameState state;
    state.continentLevels[0] = level;
    rules.setState(state);
}

// A weapon that needs identifying, and an artifact.
const ItemDefinition &gear(bool artifact)
{
    for (const ItemDefinition &definition : OpenYAMM::Tests::regressionGameData().itemTable.entries())
    {
        if (ItemRuntime::requiresIdentification(definition) && ItemRuntime::isArtifact(definition) == artifact
            && (artifact || definition.equipStat == "Weapon"))
        {
            return definition;
        }
    }

    FAIL("no item to identify");
    static const ItemDefinition None;
    return None;
}

// A MAW drop (it has a drop level, so it counts failures), broken and unidentified as asked.
InventoryItem drop(const ItemDefinition &definition, uint16_t dropLevel, bool broken, bool unidentified)
{
    InventoryItem item;
    item.objectDescriptionId = definition.itemId;
    item.width = definition.inventoryWidth;
    item.height = definition.inventoryHeight;
    item.broken = broken;
    item.identified = !unidentified;
    item.rulesetFields.dropLevel = dropLevel;
    return item;
}

Character member(const std::string &name, int repair, int identify)
{
    Character character;
    character.name = name;
    character.className = "Knight";
    character.level = 20;
    character.maxHealth = 100;
    character.health = 100;

    if (repair > 0)
    {
        character.skills["RepairItem"] = {"RepairItem", uint32_t(repair), SkillMastery::Normal};
    }

    if (identify > 0)
    {
        character.skills["IdentifyItem"] = {"IdentifyItem", uint32_t(identify), SkillMastery::Normal};
    }

    return character;
}

Character grandmaster(const std::string &name)
{
    Character character = member(name, 0, 0);
    character.skills["RepairItem"] = {"RepairItem", 60, SkillMastery::Grandmaster};
    character.skills["IdentifyItem"] = {"IdentifyItem", 60, SkillMastery::Grandmaster};
    return character;
}

Party partyOf(MawRules &rules, std::vector<Character> members)
{
    PartySeed seed;
    seed.members = std::move(members);
    Party party;
    party.setItemTable(&OpenYAMM::Tests::regressionGameData().itemTable);
    party.seed(seed);
    party.setRules(&rules.gameRules());
    return party;
}

bool anyStartsWith(const std::vector<std::string> &messages, const std::string &prefix)
{
    return std::any_of(messages.begin(), messages.end(),
        [&prefix](const std::string &message) { return message.rfind(prefix, 0) == 0; });
}

bool anyContains(const std::vector<std::string> &messages, const std::string &part)
{
    return std::any_of(messages.begin(), messages.end(),
        [&part](const std::string &message) { return message.find(part) != std::string::npos; });
}

std::vector<uint8_t> readBytes(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    return {std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>()};
}

std::vector<uint8_t> savedBytes(const GameSaveData &save, const std::string &name)
{
    const std::filesystem::path path =
        OpenYAMM::Tests::processTempPath("openyamm_repair_identify_" + name + ".oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    std::vector<uint8_t> bytes = readBytes(path);
    std::filesystem::remove(path);
    return bytes;
}

// Where the save holds what versions 211 and 212 added (each world's Time Stop, every member's daily spell casts and
// day, and its spell cooldowns): the bytes that differ from the same save with the first ones set, and each
// member's empty cooldown list (its count, eight zero bytes) right after its day.
std::vector<size_t> timeStopOffsets(const GameSaveData &save, const std::vector<uint8_t> &bytes)
{
    GameSaveData marked = save;
    const float timeMarker = std::bit_cast<float>(0x3f3f3f3fu);

    for (TimeStopState *pTimeStop : {&marked.outdoorWorld.timeStop, &marked.indoorScene.worldRuntime.timeStop})
    {
        pTimeStop->remainingSeconds = timeMarker;
        pTimeStop->totalSeconds = timeMarker;
        pTimeStop->casterMemberIndex = 0x01010101u;
    }

    for (Character &member : marked.party.members)
    {
        member.armageddonCastsToday = 1;
        member.timeStopCastsToday = 1;
        member.dailySpellDay = 0x01010101;
    }

    const std::vector<uint8_t> markedBytes = savedBytes(marked, "211_marked");
    REQUIRE_EQ(markedBytes.size(), bytes.size());
    std::vector<size_t> offsets;

    for (size_t index = 0; index < bytes.size(); ++index)
    {
        if (bytes[index] != markedBytes[index])
        {
            offsets.push_back(index);
        }
    }

    REQUIRE_EQ(offsets.size(), 2 * (2 * sizeof(float) + sizeof(uint32_t))
        + save.party.members.size() * (2 * sizeof(uint8_t) + sizeof(int32_t)));
    // A member's daily casts and day are a run of six bytes (a world's Time Stop one of twelve).
    std::vector<size_t> cooldownCounts;

    for (size_t first = 0; first < offsets.size();)
    {
        size_t last = first;

        while (last + 1 < offsets.size() && offsets[last + 1] == offsets[last] + 1)
        {
            ++last;
        }

        if (last - first + 1 == 2 * sizeof(uint8_t) + sizeof(int32_t))
        {
            for (size_t byte = 1; byte <= sizeof(uint64_t); ++byte)
            {
                REQUIRE_EQ(bytes[offsets[last] + byte], 0);
                cooldownCounts.push_back(offsets[last] + byte);
            }
        }

        first = last + 1;
    }

    REQUIRE_EQ(cooldownCounts.size(), save.party.members.size() * sizeof(uint64_t));
    offsets.insert(offsets.end(), cooldownCounts.begin(), cooldownCounts.end());
    return offsets;
}

std::optional<GameSaveData> loadBytes(const std::vector<uint8_t> &bytes, const std::string &name)
{
    const std::filesystem::path path =
        OpenYAMM::Tests::processTempPath("openyamm_repair_identify_" + name + ".oysav");
    {
        std::ofstream file(path, std::ios::binary);
        file.write(reinterpret_cast<const char *>(bytes.data()), std::streamsize(bytes.size()));
    }
    std::string error;
    std::optional<GameSaveData> loaded = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    CHECK_MESSAGE(loaded.has_value(), error);
    return loaded;
}

// A save holding a MAW drop in the hand and in a member's main hand, with these failure counts.
GameSaveData saveWithFailures(uint8_t repairs, uint8_t identifies)
{
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.saveName = "repair identify check";
    save.heldInventoryItem.objectDescriptionId = 1;
    save.heldInventoryItem.rulesetFields.craftSeed = 0x7e57c0deu;
    save.heldInventoryItem.rulesetFields.dropLevel = 77;
    save.heldInventoryItem.rulesetFields.failedRepairs = repairs;
    save.heldInventoryItem.rulesetFields.failedIdentifies = identifies;
    save.party.members.resize(1);
    Character &wearer = save.party.members[0];
    wearer.equipment.mainHand = 1;
    wearer.equipmentRuntime.mainHand.rulesetFields.dropLevel = 88;
    wearer.equipmentRuntime.mainHand.rulesetFields.failedRepairs = repairs;
    wearer.equipmentRuntime.mainHand.rulesetFields.failedIdentifies = identifies;
    return save;
}
}

TEST_CASE("Austerity's repair and identify chance and item level follow MAW (E4)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const ItemDefinition &weapon = gear(false);
    const ItemDefinition &artifact = gear(true);

    // 2 ES / (2 ES + L): ES 10 against an item of level 20 is an even chance.
    CHECK_EQ(mawRepairIdentifyChance(10, 20), doctest::Approx(0.5));
    CHECK_EQ(mawRepairIdentifyChance(60 * 4, 10), doctest::Approx(480.0 / 490.0));

    // The drop level, else the power x 5, else the total level; an artifact's is the total level.
    InventoryItem item = drop(weapon, 40, false, true);
    CHECK_EQ(mawRepairIdentifyItemLevel(item, weapon, 150), doctest::Approx(40));
    item.rulesetFields.dropLevel = 0;
    item.rulesetFields.itemPower = 9;
    CHECK_EQ(mawRepairIdentifyItemLevel(item, weapon, 150), doctest::Approx(45));
    item.rulesetFields.itemPower = 0;
    CHECK_EQ(mawRepairIdentifyItemLevel(item, weapon, 150), doctest::Approx(150));
    CHECK_EQ(mawRepairIdentifyItemLevel(item, weapon, 0), doctest::Approx(1));
    InventoryItem relic = drop(artifact, 40, false, true);
    CHECK_EQ(mawRepairIdentifyItemLevel(relic, artifact, 150), doctest::Approx(150));

    // Identifying doubles the level per failure, and an artifact counts 100 times its level.
    item.rulesetFields.dropLevel = 40;
    CHECK_EQ(mawIdentifyRollLevel(item, weapon, 150, 0), doctest::Approx(40));
    CHECK_EQ(mawIdentifyRollLevel(item, weapon, 150, 2), doctest::Approx(160));
    CHECK_EQ(mawIdentifyRollLevel(relic, artifact, 150, 0), doctest::Approx(15000));

    // Failures are counted on what carries MAW's rarity data, never on an artifact.
    CHECK(mawCountsRepairIdentifyFailures(item, weapon));
    CHECK_FALSE(mawCountsRepairIdentifyFailures(relic, artifact));
    InventoryItem plain = drop(weapon, 0, false, true);
    CHECK_FALSE(mawCountsRepairIdentifyFailures(plain, weapon));
    plain.rulesetFields.qualityPercent = 10;
    CHECK(mawCountsRepairIdentifyFailures(plain, weapon));
}

TEST_CASE("Austerity's regeneration ticks repair and identify what the party carries, worn and pouch items too (E4)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = mawRules(austerity());
    setTotalLevel(*pRules, 50);
    const ItemDefinition &weapon = gear(false);

    Character fallen = member("Fallen", 0, 0);
    fallen.conditions.set(size_t(CharacterCondition::Dead));
    fallen.health = 0;
    Party party = partyOf(*pRules, {grandmaster("Smith"), fallen});
    Character &smith = *party.member(0);
    smith.inventory.push_back(drop(weapon, 10, true, true));
    smith.equipment.mainHand = weapon.itemId;
    smith.equipmentRuntime.mainHand.broken = true;
    smith.equipmentRuntime.mainHand.identified = false;
    smith.equipmentRuntime.mainHand.rulesetFields.dropLevel = 10;
    smith.rulesetState.storedBags[1].push_back(drop(weapon, 10, false, true));
    REQUIRE(party.addToPouch(ItemPouch::Loot, drop(weapon, 10, true, false)));
    // A dead member's bags are not in the tick (the event fires for the living).
    party.member(1)->inventory.push_back(drop(weapon, 10, true, true));

    const std::vector<std::string> messages = pRules->itemRules().rollRepairIdentify(party, 1000, 100);
    const Character &after = party.members()[0];
    CHECK_FALSE(after.inventory[0].broken);
    CHECK(after.inventory[0].identified);
    CHECK_EQ(after.inventory[0].rulesetFields.failedRepairs, 0);
    CHECK_FALSE(after.equipmentRuntime.mainHand.broken);
    CHECK(after.equipmentRuntime.mainHand.identified);
    CHECK(after.rulesetState.storedBags.at(1)[0].identified);
    CHECK_FALSE(party.pouchItems(ItemPouch::Loot)[0].broken);
    CHECK(party.members()[1].inventory[0].broken);
    CHECK_FALSE(party.members()[1].inventory[0].identified);
    CHECK(anyStartsWith(messages, "Repaired "));
    CHECK(anyStartsWith(messages, "Identified "));

    // Nothing left to roll: the next ticks change nothing and say nothing.
    CHECK(pRules->itemRules().rollRepairIdentify(party, 1100, 10).empty());

    // Members who are down do not roll: an asleep smith repairs nothing.
    Party sleeping = partyOf(*pRules, {grandmaster("Sleeper")});
    sleeping.member(0)->conditions.set(size_t(CharacterCondition::Asleep));
    sleeping.member(0)->inventory.push_back(drop(weapon, 10, true, false));
    CHECK(pRules->itemRules().rollRepairIdentify(sleeping, 0, 50).empty());
    CHECK(sleeping.members()[0].inventory[0].broken);
}

TEST_CASE("Austerity's failed rolls raise the level until only a shop can do it, one per elapsed tick (E4)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = mawRules(austerity());
    setTotalLevel(*pRules, 50);
    const ItemDefinition &weapon = gear(false);

    // Repair and Identify 1 (ES 1) against a level 2000 drop: 2 / 2002 at best.
    Party party = partyOf(*pRules, {member("Novice", 1, 1)});
    party.member(0)->inventory.push_back(drop(weapon, 2000, true, true));
    const InventoryItem &item = party.members()[0].inventory[0];

    // Two elapsed ticks are two rolls.
    CHECK(pRules->itemRules().rollRepairIdentify(party, 500, 2).empty());
    CHECK_EQ(item.rulesetFields.failedRepairs, 2);
    CHECK_EQ(item.rulesetFields.failedIdentifies, 2);

    // A third failed identify and a seventh failed repair stop the rolls, with a word each.
    const std::vector<std::string> messages = pRules->itemRules().rollRepairIdentify(party, 502, 100);
    CHECK_EQ(item.rulesetFields.failedRepairs, MawMaxFailedRepairs);
    CHECK_EQ(item.rulesetFields.failedIdentifies, MawMaxFailedIdentifies);
    CHECK(item.broken);
    CHECK_FALSE(item.identified);
    CHECK(anyContains(messages, "can't be repaired by your party: take it to a shop"));
    CHECK(anyContains(messages, "can't be identified by your party: take it to a shop"));
    CHECK(pRules->itemRules().rollRepairIdentify(party, 600, 100).empty());

    // A shop's repair lets the next tick clear the repair count; the identify count stays.
    party.member(0)->inventory[0].broken = false;
    pRules->itemRules().rollRepairIdentify(party, 700, 1);
    CHECK_EQ(item.rulesetFields.failedRepairs, 0);
    CHECK_EQ(item.rulesetFields.failedIdentifies, MawMaxFailedIdentifies);

    // An item without MAW's rarity data counts nothing and keeps rolling at its plain level.
    InventoryItem plain = drop(weapon, 0, true, true);
    plain.rulesetFields.itemPower = 400;
    party.member(0)->inventory.push_back(plain);
    pRules->itemRules().rollRepairIdentify(party, 800, 20);
    CHECK(party.members()[0].inventory[1].broken);
    CHECK_EQ(party.members()[0].inventory[1].rulesetFields.failedRepairs, 0);
    CHECK_EQ(party.members()[0].inventory[1].rulesetFields.failedIdentifies, 0);
}

TEST_CASE("Austerity turns off click repair and identify and the auto-repair; other modes roll nothing (E4, E5)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const ItemDefinition &weapon = gear(false);

    for (const bool austere : {false, true})
    {
        CAPTURE(austere);
        const std::unique_ptr<MawRules> pRules = mawRules(austere ? austerity() : RulesetOptions{});
        Party party = partyOf(*pRules, {grandmaster("Smith")});
        party.member(0)->inventory.push_back(drop(weapon, 10, true, true));

        CHECK_EQ(pRules->gameRules().items.skillClicksRepairAndIdentify(), !austere);
        CHECK_EQ(party.canRepairItem(weapon), !austere);
        CHECK_EQ(party.canIdentifyItem(weapon), !austere);
        CHECK_EQ(pRules->gameRules().combat.autoRepairs(party, weapon), !austere);

        if (!austere)
        {
            // The other modes keep the auto-repair and the click: no roll, no change.
            CHECK(pRules->itemRules().rollRepairIdentify(party, 0, 50).empty());
            CHECK(party.members()[0].inventory[0].broken);
            std::string status;
            InventoryItem loose = drop(weapon, 10, false, true);
            CHECK_FALSE(pRules->gameRules().items.identifyOutsideBags(party, loose, weapon, status).has_value());
        }
    }

    // Standard clicks as before and has no outside try.
    std::string status;
    InventoryItem loose = drop(weapon, 10, false, true);
    Party standard;
    CHECK(standardItemRules().skillClicksRepairAndIdentify());
    CHECK_FALSE(standardItemRules().identifyOutsideBags(standard, loose, weapon, status).has_value());
}

TEST_CASE("Austerity gives an unidentified item in a chest or on the ground one identify try (E5)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = mawRules(austerity());
    setTotalLevel(*pRules, 50);
    const ItemRules &items = pRules->gameRules().items;
    const ItemDefinition &weapon = gear(false);
    const ItemDefinition &artifact = gear(true);
    std::string status;

    // Nobody with the skill: no try is used up.
    Party unskilled = partyOf(*pRules, {member("Plain", 0, 0)});
    InventoryItem hard = drop(weapon, 2000, false, true);
    CHECK_EQ(items.identifyOutsideBags(unskilled, hard, weapon, status), std::optional<bool>(false));
    CHECK_EQ(status, "Identify Failed");
    CHECK_EQ(hard.rulesetFields.failedIdentifies, 0);

    // A failed try counts a failed identify, and the item gets no more tries outside the bags.
    Party novice = partyOf(*pRules, {member("Novice", 0, 1)});
    CHECK_EQ(items.identifyOutsideBags(novice, hard, weapon, status), std::optional<bool>(false));
    CHECK_EQ(status.rfind("Couldn't identify ", 0), 0u);
    CHECK_NE(status.find(": take it or leave it"), std::string::npos);
    CHECK_EQ(hard.rulesetFields.failedIdentifies, 1);
    CHECK_EQ(items.identifyOutsideBags(novice, hard, weapon, status), std::optional<bool>(false));
    CHECK_EQ(status, "Identify Failed");
    CHECK_EQ(hard.rulesetFields.failedIdentifies, 1);

    // An artifact has no count: its one try is remembered for the session.
    InventoryItem relic = drop(artifact, 0, false, true);
    CHECK_EQ(items.identifyOutsideBags(novice, relic, artifact, status), std::optional<bool>(false));
    CHECK_EQ(status.rfind("Couldn't identify ", 0), 0u);
    CHECK_EQ(relic.rulesetFields.failedIdentifies, 0);
    CHECK_EQ(items.identifyOutsideBags(novice, relic, artifact, status), std::optional<bool>(false));
    CHECK_EQ(status, "Identify Failed");

    // A good chance identifies.
    Party expert = partyOf(*pRules, {grandmaster("Sage")});
    InventoryItem easy = drop(weapon, 1, false, true);
    CHECK_EQ(items.identifyOutsideBags(expert, easy, weapon, status), std::optional<bool>(true));
    CHECK(easy.identified);
    CHECK_EQ(status.rfind("Identified ", 0), 0u);
}

TEST_CASE("Pandora's Cube clears an item's repair and identify failures (E4)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    MawItemData itemData;
    MawCraftingData crafting;
    std::string error;
    REQUIRE_MESSAGE(itemData.loadFromYaml(readSource("assets_dev/engine/rulesets/maw/data/items.yml"), error), error);
    REQUIRE_MESSAGE(
        crafting.loadFromYaml(readSource("assets_dev/engine/rulesets/maw/data/crafting.yml"), error), error);
    MawRules rules(austerity(), MawMapLevels{}, itemData, MawPromotionData{}, crafting);
    const ItemDefinition *pArmour = nullptr;

    for (const ItemDefinition &definition : gameData.itemTable.entries())
    {
        if (rules.itemData().baseItem(definition.itemId) != nullptr && definition.equipStat == "Armor")
        {
            pArmour = &definition;
            break;
        }
    }

    REQUIRE(pArmour != nullptr);
    InventoryItem plate = drop(*pArmour, 1, false, false);
    plate.rulesetFields.lootRarity = uint8_t(MawRarity::Rare);
    plate.rulesetFields.failedRepairs = 4;
    plate.rulesetFields.failedIdentifies = 2;
    InventoryItem cube;
    cube.objectDescriptionId = 1063;
    CraftingContext context;
    context.pItemTable = &gameData.itemTable;
    context.pStandardEnchantTable = &gameData.standardItemEnchantTable;
    context.pSpecialEnchantTable = &gameData.specialItemEnchantTable;
    context.pPotionEffects = &gameData.mergedPotionSettingTable.effects();
    context.ownerLevel = 200;
    const CraftResult refined = rules.gameRules().crafting.craft(plate, cube, context);
    REQUIRE(refined.possible);
    CHECK_GT(refined.target.rulesetFields.qualityPercent, 0);
    CHECK_EQ(refined.target.rulesetFields.failedRepairs, 0);
    CHECK_EQ(refined.target.rulesetFields.failedIdentifies, 0);
}

TEST_CASE("Save version 208 keeps an item's repair and identify failures; a 207 save reads them as none (E4)")
{
    const GameSaveData save = saveWithFailures(5, 2);
    std::vector<uint8_t> bytes = savedBytes(save, "208");
    uint32_t version = 0;
    REQUIRE_GT(bytes.size(), 12u);
    std::memcpy(&version, bytes.data() + 8, sizeof(version));
    CHECK_GE(version, 208u);  // the current version; later versions add fields after these

    const std::optional<GameSaveData> restored = loadBytes(bytes, "208_load");
    REQUIRE(restored.has_value());
    CHECK_EQ(restored->heldInventoryItem.rulesetFields.failedRepairs, 5);
    CHECK_EQ(restored->heldInventoryItem.rulesetFields.failedIdentifies, 2);
    REQUIRE_EQ(restored->party.members.size(), 1u);
    CHECK_EQ(restored->party.members[0].equipmentRuntime.mainHand.rulesetFields.failedRepairs, 5);
    CHECK_EQ(restored->party.members[0].equipmentRuntime.mainHand.rulesetFields.failedIdentifies, 2);

    // A version 207 save is the same save without the two counts: the bytes that differ from a save with none.
    const std::vector<uint8_t> without = savedBytes(saveWithFailures(0, 0), "208_none");
    REQUIRE_EQ(without.size(), bytes.size());
    std::vector<size_t> counts;

    for (size_t index = 0; index < bytes.size(); ++index)
    {
        if (bytes[index] != without[index])
        {
            counts.push_back(index);
        }
    }

    REQUIRE_EQ(counts.size(), 4u);
    CHECK_EQ(counts[1], counts[0] + 1);
    CHECK_EQ(counts[3], counts[2] + 1);
    // Nor what versions 211 and 214 added.
    std::vector<size_t> cuts = timeStopOffsets(save, bytes);
    cuts.insert(cuts.end(), counts.begin(), counts.end());
    const std::vector<size_t> resetCarryBytes = SaveIndoorResetCarryCuts::offsets(save);
    cuts.insert(cuts.end(), resetCarryBytes.begin(), resetCarryBytes.end());
    std::sort(cuts.rbegin(), cuts.rend());

    for (const size_t offset : cuts)
    {
        bytes.erase(bytes.begin() + std::ptrdiff_t(offset));
    }

    SaveIndoorResetCarryCuts::eraseDoomfall(save, bytes);
    const uint32_t previousVersion = 207;
    std::memcpy(bytes.data() + 8, &previousVersion, sizeof(previousVersion));
    const std::optional<GameSaveData> old = loadBytes(bytes, "207_load");
    REQUIRE(old.has_value());
    CHECK_EQ(old->heldInventoryItem.rulesetFields.failedRepairs, 0);
    CHECK_EQ(old->heldInventoryItem.rulesetFields.failedIdentifies, 0);
    CHECK_EQ(old->heldInventoryItem.rulesetFields.craftSeed, 0x7e57c0deu);
    CHECK_EQ(old->heldInventoryItem.rulesetFields.dropLevel, 77);
    REQUIRE_EQ(old->party.members.size(), 1u);
    CHECK_EQ(old->party.members[0].equipmentRuntime.mainHand.rulesetFields.dropLevel, 88);
    CHECK_EQ(old->party.members[0].equipmentRuntime.mainHand.rulesetFields.failedRepairs, 0);
    CHECK_EQ(old->saveName, "repair identify check");
}

TEST_CASE("A save before 208 moves its Endless Potion from the crafting pouch to the alchemy pouch (I7)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const OpenYAMM::Tests::RegressionGameData &gameData = OpenYAMM::Tests::regressionGameData();
    constexpr uint32_t EndlessPotion = 1069;
    REQUIRE(gameData.itemTable.get(EndlessPotion) != nullptr);
    const std::unique_ptr<MawRules> pRules = mawRules(RulesetOptions{});
    Party party = partyOf(*pRules, {member("Alchemist", 0, 0)});
    const auto holds = [&party](ItemPouch pouch)
    {
        const std::vector<InventoryItem> &items = party.pouchItems(pouch);
        return std::count_if(items.begin(), items.end(),
            [](const InventoryItem &item) { return item.objectDescriptionId == EndlessPotion; });
    };

    // As a version 207 save holds it.
    REQUIRE(party.addToPouch(ItemPouch::Crafting,
        ItemGenerator::makeInventoryItem(EndlessPotion, gameData.itemTable, ItemGenerationMode::Generic)));
    CHECK_EQ(party.movePouchItemsToTheirPouches(), 1);
    CHECK_EQ(holds(ItemPouch::Crafting), 0);
    CHECK_EQ(holds(ItemPouch::Alchemy), 1);
    CHECK_EQ(party.movePouchItemsToTheirPouches(), 0);

    // The session runs that move for every save before 208 (and the dimension maps' before 196).
    CHECK_EQ(SaveVersionMawEndlessPotionInAlchemyPouch, 208u);
    CHECK_GT(SaveVersionMawEndlessPotionInAlchemyPouch, SaveVersionMawMapsInCraftingPouch);
    CHECK_NE(readSource("game/app/GameSession.cpp")
                 .find("saveData.sourceSaveVersion < SaveVersionMawEndlessPotionInAlchemyPouch)\n    {\n"
                       "        m_partyState->movePouchItemsToTheirPouches();"),
        std::string::npos);
}
