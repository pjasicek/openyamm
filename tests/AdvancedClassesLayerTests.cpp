#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/RulesetOptions.h"
#include "game/data/GameDataLoader.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "tests/RegressionGameData.h"

#include <algorithm>
#include <array>
#include <filesystem>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <vector>

// The advanced classes' foundation (devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md, phase 1): the class registry
// read from class_extra.txt keeps every class id and name, and the advanced_classes layer adds the Barbarian, Jarl
// and Marksman lines, skills 51 (Fury) and 52 (Runes), their caps under Standard and MAW, creation and promotions.
namespace
{
using namespace OpenYAMM::Game;

// Every class id before the layer, as the fixed list in SkillData.cpp had them until phase 1 (49 and 52 are unused
// rows; 53-64 are MAW's, 65-67 the Summoner layer's).
const std::array<const char *, 68> ClassNamesById = {
    "Archer", "WarriorMage", "MasterArcher", "Sniper", "Cleric", "Priest", "PriestLight", "PriestDark", "DarkElf",
    "Patriarch", "Dragon", "GreatWyrm", "Druid", "GreatDruid", "Warlock", "ArchDruid", "Knight", "Cavalier",
    "BlackKnight", "Champion", "Minotaur", "MinotaurLord", "Monk", "Initiate", "Master", "Ninja", "Paladin", "Crusader",
    "Hero", "Villain", "Ranger", "Hunter", "BountyHunter", "RangerLord", "Thief", "Rogue", "Assassin", "Spy", "Troll",
    "WarTroll", "Vampire", "Nosferatu", "Sorcerer", "Wizard", "Necromancer", "Lich", "ArchMage", "DarkArchMage",
    "Peasant", "", "HighPriest", "MasterWizard", "", "Seraphim", "Angel", "Archangel", "DeathKnight", "DeathLord",
    "LichKing", "Shaman", "Sekhem", "Marabou", "Elementalist", "ElementalAdept", "MasterOfElements", "Summoner",
    "Conjurer", "Archsummoner"};

// The display names the fixed list gave; every other class shows its canonical name.
const std::map<std::string, std::string> DisplayNames = {
    {"WarriorMage", "Warrior Mage"}, {"MasterArcher", "Master Archer"}, {"PriestLight", "Priest of the Light"},
    {"PriestDark", "Priest of the Dark"}, {"DeathKnight", "Death Knight"}, {"DeathLord", "Death Lord"},
    {"LichKing", "Lich King"}, {"ElementalAdept", "Elemental Adept"}, {"MasterOfElements", "Master of Elements"},
    {"DarkElf", "Dark Elf"}, {"GreatWyrm", "Great Wyrm"}, {"GreatDruid", "Great Druid"}, {"ArchDruid", "Arch Druid"},
    {"BlackKnight", "Black Knight"}, {"MinotaurLord", "Minotaur Lord"}, {"BountyHunter", "Bounty Hunter"},
    {"RangerLord", "Ranger Lord"}, {"WarTroll", "War Troll"}, {"ArchMage", "Arch Mage"},
    {"DarkArchMage", "Dark ArchMage"}, {"HighPriest", "High Priest"}, {"MasterWizard", "Master Wizard"}};

struct LayerClass
{
    const char *pName;
    uint32_t id;
    uint32_t kind;
    uint32_t step;
    const char *pLineClass;
};

const std::array<LayerClass, 9> LayerClasses = {{
    {"Barbarian", 68, 22, 0, "Knight"},
    {"Warmonger", 69, 22, 1, "Cavalier"},
    {"Chieftain", 70, 22, 2, "BlackKnight"},
    {"Jarl", 71, 23, 0, "Knight"},
    {"Thane", 72, 23, 1, "Cavalier"},
    {"Warlord", 73, 23, 2, "BlackKnight"},
    {"Marksman", 74, 24, 0, "Archer"},
    {"Sharpshooter", 75, 24, 1, "WarriorMage"},
    {"Deadeye", 76, 24, 2, "MasterArcher"},
}};

// The engine tables under a ruleset (StandardRulesetId or "maw"), the layers' with them. One at a time: the asset
// file system cannot be initialized twice.
struct LoadedTables
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    GameDataLoader loader;
};

std::unique_ptr<LoadedTables> loadTables(const std::string &rulesetId)
{
    std::unique_ptr<LoadedTables> tables = std::make_unique<LoadedTables>();
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(tables->assetFileSystem.initialize(
        sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm8"));
    std::vector<RulesetDefinition> rulesets;
    std::string error;
    REQUIRE_MESSAGE(loadAvailableRulesets(tables->assetFileSystem, rulesets, error), error);
    const auto ruleset = std::find_if(rulesets.begin(), rulesets.end(),
        [&rulesetId](const RulesetDefinition &definition) { return definition.id == rulesetId; });
    REQUIRE(ruleset != rulesets.end());
    tables->loader.setActiveRuleset(*ruleset);
    const bool loaded = tables->loader.loadCommonForGameplay(tables->assetFileSystem);
    // setActiveRuleset sets the skill names process-wide: Standard's go back for the tests that run later.
    setSkillDisplayNameOverrides(standardRulesetDefinition().skillNames);
    REQUIRE(loaded);
    return tables;
}

bool offersClass(const MergedCharacterSelectionTable &selection, uint32_t raceId, const std::string &className)
{
    const std::vector<std::string> *pClasses = selection.allowedClassesForRaceId(raceId);
    return pClasses != nullptr && std::find(pClasses->begin(), pClasses->end(), className) != pClasses->end();
}

// Every class keeps its id and name, the registry knows each by its name and display name, and the layer's classes
// are registered with their kinds and steps. MAW's classes (53-64) have rows under MAW only.
void checkRegistry(const ClassSkillTable &classes, bool maw)
{
    for (uint32_t classId = 0; classId < ClassNamesById.size(); ++classId)
    {
        const std::string name = ClassNamesById[classId];

        if (name.empty())
        {
            continue;
        }

        if (!maw && classId >= 53 && classId <= 64)
        {
            CHECK_FALSE(classes.classNameForId(classId).has_value());
            continue;
        }

        CAPTURE(name);
        CHECK_EQ(classes.classNameForId(classId), std::optional<std::string>(name));
        const ClassRecord *pRecord = registeredClass(name);
        REQUIRE(pRecord != nullptr);
        CHECK_EQ(pRecord->id, classId);
        const auto display = DisplayNames.find(name);
        const std::string displayName = display != DisplayNames.end() ? display->second : name;
        CHECK_EQ(displayClassName(name), displayName);
        CHECK_EQ(canonicalClassName(displayName), name);
    }

    // Script and save spellings.
    CHECK_EQ(canonicalClassName("priest of the light"), "PriestLight");
    CHECK_EQ(canonicalClassName("warrior mage"), "WarriorMage");
    CHECK_EQ(canonicalClassName("CHAMPION"), "Champion");

    for (const LayerClass &layerClass : LayerClasses)
    {
        CAPTURE(layerClass.pName);
        const ClassRecord *pRecord = registeredClass(layerClass.pName);
        REQUIRE(pRecord != nullptr);
        CHECK_EQ(pRecord->id, layerClass.id);
        CHECK_EQ(pRecord->kind, layerClass.kind);
        CHECK_EQ(pRecord->promotionStep, layerClass.step);
        CHECK_EQ(displayClassName(layerClass.pName), layerClass.pName);
        CHECK_EQ(classes.classNameForId(layerClass.id), std::optional<std::string>(layerClass.pName));
        CHECK_EQ(classTrainingTier(layerClass.pName), int(layerClass.step) + 1);
    }
}

// What the layer adds under either ruleset: the class lines, the promotion mapping, the skill rows, HP, the starting
// skills and the creation offer.
void checkLayerTables(const GameDataLoader &loader, bool maw)
{
    const ClassSkillTable &classes = loader.getClassSkillTable();
    checkRegistry(classes, maw);

    for (const LayerClass &layerClass : LayerClasses)
    {
        CAPTURE(layerClass.pName);
        const ClassMetadataEntry *pClass = classes.classMetadata(layerClass.pName);
        REQUIRE(pClass != nullptr);
        CHECK_EQ(pClass->classId, layerClass.id);
        CHECK_EQ(pClass->classKind, layerClass.kind);
        CHECK_EQ(pClass->promotionStep, layerClass.step);
        CHECK_EQ(classes.promotionLineClassName(layerClass.pName), layerClass.pLineClass);
    }

    CHECK_EQ(classes.promotionLineKind(22), std::optional<uint32_t>(6));
    CHECK_EQ(classes.promotionLineKind(23), std::optional<uint32_t>(6));
    CHECK_EQ(classes.promotionLineKind(24), std::optional<uint32_t>(1));
    CHECK_EQ(promotionClassNames("Barbarian"), std::vector<std::string>{"Warmonger"});
    CHECK_EQ(promotionClassNames("Thane"), std::vector<std::string>{"Warlord"});
    CHECK_EQ(promotionClassNames("Marksman"), std::vector<std::string>{"Sharpshooter"});

    // The Knight line's quests promote the Barbarian and Jarl lines, the Archer line's the Marksman line; another
    // line's promotion is refused.
    CHECK_EQ(classes.promotionTargetClassName("Barbarian", "Cavalier"), std::optional<std::string>("Warmonger"));
    CHECK_EQ(classes.promotionTargetClassName("Warmonger", "Champion"), std::optional<std::string>("Chieftain"));
    CHECK_EQ(classes.promotionTargetClassName("Barbarian", "Champion"), std::optional<std::string>("Chieftain"));
    CHECK_EQ(classes.promotionTargetClassName("Jarl", "Cavalier"), std::optional<std::string>("Thane"));
    CHECK_EQ(classes.promotionTargetClassName("Thane", "BlackKnight"), std::optional<std::string>("Warlord"));
    CHECK_EQ(classes.promotionTargetClassName("Marksman", "WarriorMage"), std::optional<std::string>("Sharpshooter"));
    CHECK_EQ(classes.promotionTargetClassName("Sharpshooter", "MasterArcher"), std::optional<std::string>("Deadeye"));
    CHECK_EQ(classes.promotionTargetClassName("Sharpshooter", "Sniper"), std::optional<std::string>("Deadeye"));
    CHECK_FALSE(classes.promotionTargetClassName("Barbarian", "Wizard").has_value());
    CHECK_FALSE(classes.promotionTargetClassName("Marksman", "Cavalier").has_value());
    CHECK_FALSE(classes.promotionTargetClassName("Jarl", "Lich").has_value());

    // Fury and Runes: each its own line's, Novice, Expert, Grandmaster by step (Grandmaster strengthens the three
    // abilities); nobody else learns them.
    const std::array<SkillMastery, 3> abilityCaps = {SkillMastery::Normal, SkillMastery::Expert, SkillMastery::Grandmaster};

    for (uint32_t step = 0; step < 3; ++step)
    {
        CHECK_EQ(classes.getClassCap(LayerClasses[step].pName, "Fury"), abilityCaps[step]);
        CHECK_EQ(classes.getClassCap(LayerClasses[3 + step].pName, "Runes"), abilityCaps[step]);
        CHECK_EQ(classes.getClassCap(LayerClasses[step].pName, "Runes"), SkillMastery::None);
        CHECK_EQ(classes.getClassCap(LayerClasses[3 + step].pName, "Fury"), SkillMastery::None);
        CHECK_EQ(classes.getClassCap(LayerClasses[6 + step].pName, "Fury"), SkillMastery::None);
        CHECK_EQ(classes.getClassCap(LayerClasses[6 + step].pName, "Runes"), SkillMastery::None);
    }

    for (const char *pOther : {"Knight", "Champion", "Archer", "Sorcerer", "Summoner", "Peasant"})
    {
        CAPTURE(pOther);
        CHECK_EQ(classes.getHighestPromotionCap(pOther, "Fury"), SkillMastery::None);
        CHECK_EQ(classes.getHighestPromotionCap(pOther, "Runes"), SkillMastery::None);
    }

    // None of the three lines learns a magic school or uses a shield.
    for (const char *pLine : {"Barbarian", "Jarl", "Marksman"})
    {
        CAPTURE(pLine);

        for (const char *pSkill : {"FireMagic", "AirMagic", "WaterMagic", "EarthMagic", "SpiritMagic", "MindMagic",
                 "BodyMagic", "LightMagic", "DarkMagic", "ArcaneMagic", "Summoning", "Shield"})
        {
            CAPTURE(pSkill);
            CHECK_EQ(classes.getHighestPromotionCap(pLine, pSkill), SkillMastery::None);
        }
    }

    CHECK_EQ(classes.getHighestPromotionCap("Barbarian", "Meditation"), SkillMastery::None);
    CHECK_EQ(classes.getHighestPromotionCap("Jarl", "Meditation"), SkillMastery::None);

    // The design's weapons and armour: Grandmaster Sword with the Chieftain, never Grandmaster Axe (the user,
    // 2026-12-12).
    CHECK_EQ(classes.getHighestPromotionCap("Barbarian", "Axe"), SkillMastery::Master);
    CHECK_EQ(classes.getClassCap("Chieftain", "Sword"), SkillMastery::Grandmaster);
    CHECK_EQ(classes.getClassCap("Chieftain", "Mace"), SkillMastery::Grandmaster);
    CHECK_EQ(classes.getHighestPromotionCap("Barbarian", "PlateArmor"), SkillMastery::None);
    CHECK_EQ(classes.getClassCap("Warlord", "Mace"), SkillMastery::Grandmaster);
    CHECK_EQ(classes.getClassCap("Warlord", "PlateArmor"), SkillMastery::Grandmaster);
    CHECK_EQ(classes.getClassCap("Sharpshooter", "Bow"), SkillMastery::Grandmaster);
    CHECK_EQ(classes.getHighestPromotionCap("Marksman", "Sword"), SkillMastery::None);
    CHECK_EQ(classes.getHighestPromotionCap("Marksman", "PlateArmor"), SkillMastery::None);

    // HP: the Barbarian line above the Knight line, the Jarl line as the Knight line, the Marksman line as the Archer
    // line; no spell points for the Barbarian and Jarl lines.
    const ClassMultiplierTable &multipliers = loader.getClassMultiplierTable();
    const std::array<std::pair<const char *, const char *>, 6> sameHealth = {
        std::pair("Jarl", "Knight"), std::pair("Thane", "Cavalier"), std::pair("Warlord", "Champion"),
        std::pair("Marksman", "Archer"), std::pair("Sharpshooter", "WarriorMage"), std::pair("Deadeye", "Sniper")};

    for (const auto &[layerClass, lineClass] : sameHealth)
    {
        const ClassMultiplierEntry *pLayer = multipliers.get(layerClass);
        const ClassMultiplierEntry *pLine = multipliers.get(lineClass);
        REQUIRE(pLayer != nullptr);
        REQUIRE(pLine != nullptr);
        CAPTURE(layerClass);
        CHECK_EQ(pLayer->baseHealth, pLine->baseHealth);
        CHECK_EQ(pLayer->healthPerLevel, pLine->healthPerLevel);
    }

    for (const char *pName : {"Barbarian", "Warmonger", "Chieftain"})
    {
        const ClassMultiplierEntry *pBarbarian = multipliers.get(pName);
        const ClassMultiplierEntry *pKnight = multipliers.get("Champion");
        REQUIRE(pBarbarian != nullptr);
        REQUIRE(pKnight != nullptr);
        CHECK_GT(pBarbarian->baseHealth, pKnight->baseHealth);
    }

    for (size_t index = 0; index < 6; ++index)
    {
        const ClassMultiplierEntry *pClass = multipliers.get(LayerClasses[index].pName);
        REQUIRE(pClass != nullptr);
        CAPTURE(LayerClasses[index].pName);
        CHECK_EQ(pClass->baseMana, 0);
        CHECK_EQ(pClass->manaPerLevel, 0);
        CHECK(pClass->manaMode == ClassManaMode::None);
    }

    // A new Barbarian starts with Fury and a sword (the user, 2026-12-12), a Jarl with Runes and a mace, a Marksman with
    // a bow.
    const auto startsWith = [&classes](const char *pClass, const char *pSkill)
    {
        const std::vector<CharacterSkill> skills = classes.getDefaultSkillsForClass(pClass);
        return std::any_of(skills.begin(), skills.end(),
            [pSkill](const CharacterSkill &skill) { return skill.name == pSkill; });
    };
    CHECK(startsWith("Barbarian", "Fury"));
    CHECK(startsWith("Barbarian", "Sword"));
    CHECK_FALSE(startsWith("Barbarian", "Axe"));
    CHECK(startsWith("Jarl", "Runes"));
    CHECK(startsWith("Jarl", "Mace"));
    CHECK(startsWith("Marksman", "Bow"));
    CHECK_FALSE(startsWith("Knight", "Fury"));

    // Character creation: every race that may be a Knight may be a Barbarian and a Jarl, every race that may be an
    // Archer a Marksman, on every continent.
    const MergedCharacterSelectionTable &selection = loader.getMergedCharacterSelectionTable();

    for (uint32_t raceId = 0; raceId < 64; ++raceId)
    {
        CAPTURE(raceId);
        CHECK_EQ(offersClass(selection, raceId, "Barbarian"), offersClass(selection, raceId, "Knight"));
        CHECK_EQ(offersClass(selection, raceId, "Jarl"), offersClass(selection, raceId, "Knight"));
        CHECK_EQ(offersClass(selection, raceId, "Marksman"), offersClass(selection, raceId, "Archer"));
    }

    for (const MergedCharacterSelectionContinent &continent : selection.continents())
    {
        for (const uint32_t classId : {68u, 71u, 74u})
        {
            CAPTURE(classId);
            CHECK(std::find(continent.availableClassIds.begin(), continent.availableClassIds.end(), classId)
                != continent.availableClassIds.end());
        }
    }

    // The Lich refuses them as it refuses the Summoner.
    Party party = {};
    party.setClassSkillTable(&classes);
    PartySeed seed = {};

    for (const char *pName : {"Warmonger", "Thane", "Sharpshooter"})
    {
        Character member = {};
        member.name = pName;
        member.className = pName;
        member.role = pName;
        member.level = 10;
        member.maxHealth = 50;
        member.health = 50;
        seed.members.push_back(member);
    }

    party.seed(seed);

    for (size_t memberIndex = 0; memberIndex < 3; ++memberIndex)
    {
        CHECK_FALSE(party.applyLichTransformation(memberIndex));
        CHECK_EQ(party.members()[memberIndex].className, seed.members[memberIndex].className);
    }
}
}

TEST_CASE("Fury and Runes are skills 51 and 52, on the magic sheet")
{
    CHECK_EQ(FurySkillId, 51u);
    CHECK_EQ(RunesSkillId, 52u);
    CHECK_EQ(skillNameForSkillId(FurySkillId), std::optional<std::string>("Fury"));
    CHECK_EQ(skillNameForSkillId(RunesSkillId), std::optional<std::string>("Runes"));
    CHECK_EQ(canonicalSkillName("fury"), "Fury");
    CHECK_EQ(canonicalSkillName("RUNES"), "Runes");
    const std::vector<std::string> &abilitySheet = skillSheetGroupSkillNames(SkillSheetGroup::Magic);
    CHECK(std::find(abilitySheet.begin(), abilitySheet.end(), "Fury") != abilitySheet.end());
    CHECK(std::find(abilitySheet.begin(), abilitySheet.end(), "Runes") != abilitySheet.end());
}

TEST_CASE("the class registry keeps the base classes' ids, names and training tiers")
{
    REQUIRE_MESSAGE(
        OpenYAMM::Tests::regressionGameDataLoaded(),
        OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const ClassSkillTable &classes = OpenYAMM::Tests::regressionGameData().classSkillTable;

    for (uint32_t classId = 0; classId <= 51; ++classId)
    {
        const std::string name = ClassNamesById[classId];

        if (name.empty())
        {
            continue;
        }

        CAPTURE(name);
        CHECK_EQ(classes.classNameForId(classId), std::optional<std::string>(name));
        const ClassRecord *pRecord = registeredClass(name);
        REQUIRE(pRecord != nullptr);
        CHECK_EQ(pRecord->id, classId);
    }

    // The training price tier: the promotion step within the class's line (the fixed if-chain's values).
    CHECK_EQ(classTrainingTier("Knight"), 1);
    CHECK_EQ(classTrainingTier("Cavalier"), 2);
    CHECK_EQ(classTrainingTier("BlackKnight"), 3);
    CHECK_EQ(classTrainingTier("Champion"), 3);
    CHECK_EQ(classTrainingTier("Wizard"), 2);
    CHECK_EQ(classTrainingTier("Necromancer"), 1);
    CHECK_EQ(classTrainingTier("Lich"), 2);
    CHECK_EQ(classTrainingTier("HighPriest"), 3);
    CHECK_EQ(classTrainingTier("Peasant"), 1);
    CHECK_EQ(classTrainingTier("Nobody"), 1);

    CHECK_EQ(promotionClassNames("Knight"), std::vector<std::string>{"Cavalier"});
    CHECK_EQ(promotionClassNames("Cavalier"), (std::vector<std::string>{"BlackKnight", "Champion"}));
    CHECK(promotionClassNames("Champion").empty());
    CHECK_EQ(promotionClassNames("Cleric"), std::vector<std::string>{"Priest"});
}

TEST_CASE("the layer package declares the three class lines and the lines they follow")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1));
    std::string error;
    const std::optional<LayerDefinition> layer = loadLayerDefinition(assetFileSystem, AdvancedClassesLayerId, error);
    REQUIRE_MESSAGE(layer.has_value(), error);
    CHECK_EQ(layer->id, "advanced_classes");
    CHECK_EQ(layer->promotionLines, (std::map<uint32_t, uint32_t>{{22, 6}, {23, 6}, {24, 1}}));
    REQUIRE_EQ(layer->classes.size(), 3u);
    CHECK_EQ(layer->classes[0].className, "Barbarian");
    CHECK_EQ(layer->classes[0].racesLike, "Knight");
    CHECK_EQ(layer->classes[1].className, "Jarl");
    CHECK_EQ(layer->classes[1].racesLike, "Knight");
    CHECK_EQ(layer->classes[2].className, "Marksman");
    CHECK_EQ(layer->classes[2].racesLike, "Archer");
}

TEST_CASE("the advanced classes under Standard")
{
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    checkLayerTables(tables->loader, false);
    const ClassSkillTable &classes = tables->loader.getClassSkillTable();

    // The Marksman: Blaster to Grandmaster, no Mana Shield, no spell points.
    CHECK_EQ(classes.getClassCap("Marksman", "Blaster"), SkillMastery::Grandmaster);
    CHECK_EQ(classes.getHighestPromotionCap("Marksman", "ManaShield"), SkillMastery::None);
    CHECK_EQ(classes.getHighestPromotionCap("Marksman", "Meditation"), SkillMastery::None);
    CHECK_EQ(classes.getClassCap("Marksman", "Learning"), SkillMastery::Master);
    const ClassMultiplierEntry *pDeadeye = tables->loader.getClassMultiplierTable().get("Deadeye");
    REQUIRE(pDeadeye != nullptr);
    CHECK(pDeadeye->manaMode == ClassManaMode::None);
    CHECK_EQ(classes.getClassCap("Warmonger", "Learning"), SkillMastery::Normal);
}

TEST_CASE("the advanced classes under MAW")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    checkLayerTables(tables->loader, true);
    const ClassSkillTable &classes = tables->loader.getClassSkillTable();

    // The Marksman: no Blaster, Mana Shield to Master with the Archer line's spell points.
    CHECK_EQ(classes.getHighestPromotionCap("Marksman", "Blaster"), SkillMastery::None);
    CHECK_EQ(classes.getClassCap("Marksman", "ManaShield"), SkillMastery::Expert);
    CHECK_EQ(classes.getClassCap("Deadeye", "ManaShield"), SkillMastery::Master);
    CHECK(classes.getStartingSkillAvailability("Marksman", "Meditation") == StartingSkillAvailability::CanLearn);
    CHECK_EQ(classes.getClassCap("Marksman", "Meditation"), SkillMastery::Normal);
    CHECK_EQ(classes.getClassCap("Sharpshooter", "Meditation"), SkillMastery::Expert);
    CHECK_EQ(classes.getClassCap("Deadeye", "Meditation"), SkillMastery::Master);
    CHECK_EQ(classes.getHighestPromotionCap("Marksman", "Enlightenment"), SkillMastery::None);
    CHECK_EQ(classes.getHighestPromotionCap("Marksman", "Learning"), SkillMastery::None); // MAW's Ascension
    const ClassMultiplierTable &multipliers = tables->loader.getClassMultiplierTable();

    for (const auto &[marksman, archer] :
        {std::pair("Marksman", "Archer"), std::pair("Sharpshooter", "WarriorMage"), std::pair("Deadeye", "Sniper")})
    {
        const ClassMultiplierEntry *pMarksman = multipliers.get(marksman);
        const ClassMultiplierEntry *pArcher = multipliers.get(archer);
        REQUIRE(pMarksman != nullptr);
        REQUIRE(pArcher != nullptr);
        CAPTURE(marksman);
        CHECK_EQ(pMarksman->baseMana, pArcher->baseMana);
        CHECK_EQ(pMarksman->manaPerLevel, pArcher->manaPerLevel);
        CHECK(pMarksman->manaMode == pArcher->manaMode);
    }

    // MAW's Knight-line skills for the Barbarian and Jarl lines; no Learning, as MAW's Knights.
    CHECK_EQ(classes.getClassCap("Chieftain", "Cover"), SkillMastery::Grandmaster);
    CHECK_EQ(classes.getClassCap("Thane", "Retaliation"), SkillMastery::Master);
    CHECK_EQ(classes.getHighestPromotionCap("Jarl", "Learning"), SkillMastery::None);
    CHECK(classes.getStartingSkillAvailability("Marksman", "Learning") == StartingSkillAvailability::None);
}
