#include "doctest/doctest.h"

#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "engine/TextTable.h"
#include "game/audio/SoundCatalog.h"
#include "game/coop/CoopCharacter.h"
#include "game/content/RulesetDefinition.h"
#include "game/content/RulesetOptions.h"
#include "game/data/GameDataLoader.h"
#include "game/gameplay/MasteryTeacherDialog.h"
#include "game/maps/ActorModelManifest.h"
#include "game/maps/SaveGame.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/party/SummonerPets.h"
#include "game/tables/MonsterTable.h"
#include "game/ui/SpellbookUiLayout.h"
#include "tests/RegressionGameData.h"
#include "tests/SaveIndoorResetCarryCuts.h"

#include <algorithm>
#include <array>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <tuple>
#include <vector>

// The Summoner layer's foundation (devdocs/plans/summoner_implementation/PHASE1_FOUNDATION.md): the layer package's
// tables under Standard and MAW (every game has every layer since 2026-12-11), the other classes left as they were,
// skill 50, spells 144-154 known by mastery, training at the Fire teachers and the promotion mapping onto the Sorcerer
// line.
namespace
{
using namespace OpenYAMM::Game;

constexpr uint32_t FirstSummoningSpellId = 144;
constexpr uint32_t LastSummoningSpellId = 154;

const OpenYAMM::Tests::RegressionGameData &gameData()
{
    REQUIRE_MESSAGE(
        OpenYAMM::Tests::regressionGameDataLoaded(),
        OpenYAMM::Tests::regressionGameDataFailure().c_str());
    return OpenYAMM::Tests::regressionGameData();
}

std::vector<uint32_t> spellRange(uint32_t first, uint32_t last)
{
    std::vector<uint32_t> ids;

    for (uint32_t spellId = first; spellId <= last; ++spellId)
    {
        ids.push_back(spellId);
    }

    return ids;
}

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

// What the layer adds, the same under Standard and MAW: the class line, its caps, the school's spells and the
// creation offer.
void checkLayerTables(const GameDataLoader &loader)
{
    const ClassSkillTable &classes = loader.getClassSkillTable();
    const std::array<std::pair<const char *, uint32_t>, 3> line = {
        std::pair("Summoner", 65u), std::pair("Conjurer", 66u), std::pair("Archsummoner", 67u)};

    for (uint32_t step = 0; step < line.size(); ++step)
    {
        const ClassMetadataEntry *pClass = classes.classMetadata(line[step].first);
        REQUIRE(pClass != nullptr);
        CHECK_EQ(pClass->classId, line[step].second);
        CHECK_EQ(pClass->classKind, 21u);
        CHECK_EQ(pClass->promotionStep, step);
        CHECK_EQ(classes.classIdForName(line[step].first), std::optional<uint32_t>(line[step].second));
    }

    CHECK_EQ(classes.classNamesOfKind(21, 2), std::vector<std::string>{"Archsummoner"});
    CHECK_EQ(promotionClassNames("Summoner"), std::vector<std::string>{"Conjurer"});
    CHECK_EQ(promotionClassNames("Conjurer"), std::vector<std::string>{"Archsummoner"});

    // HP and SP as the Sorcerer line's, step by step.
    const ClassMultiplierTable &multipliers = loader.getClassMultiplierTable();
    const std::array<std::pair<const char *, const char *>, 3> sorcererLine = {
        std::pair("Summoner", "Sorcerer"), std::pair("Conjurer", "Wizard"), std::pair("Archsummoner", "ArchMage")};

    for (const auto &[summonerClass, sorcererClass] : sorcererLine)
    {
        const ClassMultiplierEntry *pSummoner = multipliers.get(summonerClass);
        const ClassMultiplierEntry *pSorcerer = multipliers.get(sorcererClass);
        REQUIRE(pSummoner != nullptr);
        REQUIRE(pSorcerer != nullptr);
        CAPTURE(summonerClass);
        CHECK_EQ(pSummoner->baseHealth, pSorcerer->baseHealth);
        CHECK_EQ(pSummoner->healthPerLevel, pSorcerer->healthPerLevel);
        CHECK_EQ(pSummoner->baseMana, pSorcerer->baseMana);
        CHECK_EQ(pSummoner->manaPerLevel, pSorcerer->manaPerLevel);
        CHECK(pSummoner->manaMode == pSorcerer->manaMode);
    }

    // Summoning Expert, Master, Grandmaster by step; the four elements Master at step 2; no other school.
    CHECK_EQ(classes.getClassCap("Summoner", "Summoning"), SkillMastery::Expert);
    CHECK_EQ(classes.getClassCap("Conjurer", "Summoning"), SkillMastery::Master);
    CHECK_EQ(classes.getClassCap("Archsummoner", "Summoning"), SkillMastery::Grandmaster);
    CHECK_EQ(classes.getClassCap("Conjurer", "FireMagic"), SkillMastery::Expert);
    CHECK_EQ(classes.getClassCap("Archsummoner", "EarthMagic"), SkillMastery::Master);
    CHECK_EQ(classes.getClassCap("Archsummoner", "Meditation"), SkillMastery::Master);
    CHECK_EQ(classes.getClassCap("Archsummoner", "Staff"), SkillMastery::Expert);

    for (const char *pSchool : {"LightMagic", "DarkMagic", "SpiritMagic", "MindMagic", "BodyMagic"})
    {
        CAPTURE(pSchool);
        CHECK_EQ(classes.getHighestPromotionCap("Summoner", pSchool), SkillMastery::None);
    }

    // Arcane as the elements: Expert, Expert, Master (the user, 2026-12-12).
    CHECK_EQ(classes.getClassCap("Summoner", "ArcaneMagic"), SkillMastery::Expert);
    CHECK_EQ(classes.getClassCap("Conjurer", "ArcaneMagic"), SkillMastery::Expert);
    CHECK_EQ(classes.getClassCap("Archsummoner", "ArcaneMagic"), SkillMastery::Master);

    // A new character may pick Arcane exactly when its class reaches Expert in it (the user, 2026-12-12).
    for (uint32_t classId = 0; classId < 128; ++classId)
    {
        const std::optional<std::string> className = classes.classNameForId(classId);
        const ClassMetadataEntry *pClass = className ? classes.classMetadata(*className) : nullptr;

        if (pClass == nullptr || pClass->promotionStep != 0)
        {
            continue;
        }

        CAPTURE(*className);
        const bool expert = classes.getClassCap(*className, "ArcaneMagic") >= SkillMastery::Expert;
        CHECK_EQ(classes.getStartingSkillAvailability(*className, "ArcaneMagic"),
            expert ? StartingSkillAvailability::CanLearn : StartingSkillAvailability::None);
    }

    CHECK_EQ(classes.getStartingSkillAvailability("Sorcerer", "ArcaneMagic"), StartingSkillAvailability::CanLearn);

    // Nobody else may learn Summoning.
    CHECK_EQ(classes.getHighestPromotionCap("Sorcerer", "Summoning"), SkillMastery::None);
    CHECK_EQ(classes.getHighestPromotionCap("Knight", "Summoning"), SkillMastery::None);

    // A new Summoner starts with Summoning.
    const std::vector<CharacterSkill> starting = classes.getDefaultSkillsForClass("Summoner");
    CHECK(std::any_of(starting.begin(), starting.end(),
        [](const CharacterSkill &skill) { return skill.name == "Summoning"; }));

    // The school's eleven spells, one mastery band each.
    const SpellTable &spells = loader.getSpellTable();

    for (uint32_t spellId = FirstSummoningSpellId; spellId <= LastSummoningSpellId; ++spellId)
    {
        const SpellEntry *pSpell = spells.findById(int(spellId));
        REQUIRE(pSpell != nullptr);
        CAPTURE(spellId);
        CHECK_EQ(pSpell->requiredMastery, summoningSpellMastery(spellId).value_or(SkillMastery::None));
    }

    CHECK_EQ(spells.findById(int(FirstSummoningSpellId))->name, "Summon Beast");
    CHECK_EQ(spells.findById(int(LastSummoningSpellId))->name, "Greater Summoning");

    // Character creation: every race that may be a Sorcerer may be a Summoner, on every continent.
    const MergedCharacterSelectionTable &selection = loader.getMergedCharacterSelectionTable();
    bool anySorcererRace = false;

    for (uint32_t raceId = 0; raceId < 64; ++raceId)
    {
        const bool sorcerer = offersClass(selection, raceId, "Sorcerer");
        anySorcererRace = anySorcererRace || sorcerer;
        CAPTURE(raceId);
        CHECK_EQ(offersClass(selection, raceId, "Summoner"), sorcerer);
    }

    CHECK(anySorcererRace);

    for (const MergedCharacterSelectionContinent &continent : selection.continents())
    {
        CHECK(std::find(continent.availableClassIds.begin(), continent.availableClassIds.end(), 65u)
            != continent.availableClassIds.end());
    }

    // The promotion quests see the Sorcerer line.
    CHECK_EQ(classes.promotionLineKind(21), std::optional<uint32_t>(14));
    CHECK_FALSE(classes.promotionLineKind(14).has_value());
}

// The layer adds the Summoner line and its Summoning row, and leaves every other class as the base tables have it
// (RegressionGameData reads them without the layers): the same ids, kinds and steps, caps and starting skills.
void checkOtherClassesAsBase(const ClassSkillTable &layered, const ClassSkillTable &base)
{
    size_t baseClasses = 0;

    for (uint32_t classId = 0; classId < 65; ++classId)
    {
        const std::optional<std::string> className = base.classNameForId(classId);

        if (!className)
        {
            continue;
        }

        ++baseClasses;
        CAPTURE(*className);
        CHECK_EQ(layered.classNameForId(classId), className);
        const ClassMetadataEntry *pBase = base.classMetadata(*className);
        const ClassMetadataEntry *pLayered = layered.classMetadata(*className);
        REQUIRE(pBase != nullptr);
        REQUIRE(pLayered != nullptr);
        CHECK_EQ(pLayered->classKind, pBase->classKind);
        CHECK_EQ(pLayered->promotionStep, pBase->promotionStep);
        CHECK_EQ(pLayered->manaMode, pBase->manaMode);

        for (uint32_t skillId = 0; skillId <= SummoningSkillId; ++skillId)
        {
            const std::optional<std::string> skillName = skillNameForSkillId(skillId);

            if (!skillName)
            {
                continue;
            }

            CAPTURE(*skillName);
            CHECK_EQ(layered.getClassCap(*className, *skillName), base.getClassCap(*className, *skillName));
        }

        const std::vector<CharacterSkill> layeredSkills = layered.getDefaultSkillsForClass(*className);
        const std::vector<CharacterSkill> baseSkills = base.getDefaultSkillsForClass(*className);
        REQUIRE_EQ(layeredSkills.size(), baseSkills.size());

        for (size_t index = 0; index < baseSkills.size(); ++index)
        {
            CHECK_EQ(layeredSkills[index].name, baseSkills[index].name);
            CHECK_EQ(layeredSkills[index].level, baseSkills[index].level);
            CHECK(layeredSkills[index].mastery == baseSkills[index].mastery);
        }
    }

    CHECK_GT(baseClasses, 30u);
    CHECK_FALSE(base.hasClass("Summoner"));
    CHECK_FALSE(base.classNameForId(65).has_value());
}

Character makeMember(const std::string &name, const std::string &className)
{
    Character member = {};
    member.name = name;
    member.className = className;
    member.role = className;
    member.level = 10;
    member.intellect = 30;
    member.personality = 15;
    member.maxHealth = 50;
    member.health = 50;
    return member;
}

std::vector<uint8_t> readBytes(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    return std::vector<uint8_t>((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
}

void writeBytes(const std::filesystem::path &path, const std::vector<uint8_t> &bytes)
{
    std::ofstream file(path, std::ios::binary | std::ios::trunc);
    file.write(reinterpret_cast<const char *>(bytes.data()), std::streamsize(bytes.size()));
}

std::filesystem::path temporarySavePath(const std::string &name)
{
    return std::filesystem::temp_directory_path() / ("openyamm_summoner_" + name + ".oysav");
}
}

TEST_CASE("summoning is skill 50 and owns spells 144-154")
{
    CHECK_EQ(SummoningSkillId, 50u);
    CHECK_EQ(skillNameForSkillId(SummoningSkillId), std::optional<std::string>("Summoning"));
    CHECK_EQ(skillIdForSkillName("Summoning"), std::optional<uint32_t>(SummoningSkillId));
    CHECK_EQ(canonicalSkillName("Summoning Magic"), "Summoning");
    CHECK_EQ(displaySkillName("Summoning"), "Summoning");
    CHECK_EQ(spellIdValue(SpellId::SummonBeast), FirstSummoningSpellId);
    CHECK_EQ(spellIdValue(SpellId::SummonGreaterSummoning), LastSummoningSpellId);

    for (uint32_t spellId = FirstSummoningSpellId; spellId <= LastSummoningSpellId; ++spellId)
    {
        CHECK(isSummoningSpell(spellId));
        CHECK_EQ(resolveMagicSkillName(spellId), std::optional<std::string>("Summoning"));
    }

    CHECK_FALSE(isSummoningSpell(143));
    CHECK_FALSE(isSummoningSpell(155));
    // 155 onwards belongs to the advanced classes' abilities (Cleave), never to Summoning.
    CHECK_NE(resolveMagicSkillName(155), std::optional<std::string>("Summoning"));
    const std::optional<std::pair<uint32_t, uint32_t>> range = spellIdRangeForMagicSkill("Summoning");
    REQUIRE(range.has_value());
    CHECK_EQ(range->first, FirstSummoningSpellId);
    CHECK_EQ(range->second, LastSummoningSpellId);

    // The spellbook page after Arcane, in the left tab column (the right column's nine fixed places stay the
    // schools').
    const SpellbookSchoolUiDefinition *pPage = findSpellbookSchoolUiDefinition(SpellbookSchool::Summoning);
    REQUIRE(pPage != nullptr);
    CHECK_EQ(pPage->firstSpellId, FirstSummoningSpellId);
    CHECK_EQ(pPage->spellIds.size(), 11u);
    CHECK_EQ(spellbookSpellLayoutId(SpellbookSchool::Summoning, 1), "SpellbookPageSummoningSpellSummonbeast");
    CHECK_EQ(spellbookSpellLayoutId(SpellbookSchool::Summoning, 11), "SpellbookPageSummoningSpellGreatersummoning");
    CHECK_EQ(SpellbookFixedTabCount, 9u);
    CHECK(pPage->column == SpellbookTabColumn::Left);
}

TEST_CASE("a Summoner knows the Summoning spells of its mastery, and no book teaches them")
{
    CHECK_EQ(summoningSpellsKnownAt(SkillMastery::None), std::vector<uint32_t>{});
    CHECK_EQ(summoningSpellsKnownAt(SkillMastery::Normal), spellRange(144, 146));
    CHECK_EQ(summoningSpellsKnownAt(SkillMastery::Expert), spellRange(144, 149));
    CHECK_EQ(summoningSpellsKnownAt(SkillMastery::Master), spellRange(144, 153));
    CHECK_EQ(summoningSpellsKnownAt(SkillMastery::Grandmaster), spellRange(144, 154));

    Character summoner = makeMember("Vela", "Summoner");
    CHECK_FALSE(summoner.knowsSpell(144));
    summoner.skills["Summoning"] = {"Summoning", 1, SkillMastery::Normal};
    summoner.knownSpellIds.insert(2);
    CHECK(summoner.knowsSpell(144));
    CHECK(summoner.knowsSpell(146));
    CHECK_FALSE(summoner.knowsSpell(147));
    CHECK(summoner.knowsSpell(2));
    CHECK_EQ(summoner.sortedKnownSpellIds(), std::vector<uint32_t>{2, 144, 145, 146});

    // A known id in the list (a debug grant) does not teach a spell above the mastery.
    summoner.knownSpellIds.insert(154);
    CHECK_FALSE(summoner.knowsSpell(154));
    CHECK_EQ(summoner.sortedKnownSpellIds(), std::vector<uint32_t>{2, 144, 145, 146});

    summoner.skills["Summoning"].mastery = SkillMastery::Master;
    CHECK(summoner.knowsSpell(153));
    CHECK_FALSE(summoner.knowsSpell(154));
    summoner.skills["Summoning"].mastery = SkillMastery::Grandmaster;
    CHECK(summoner.knowsSpell(154));
}

TEST_CASE("every game has every layer: no option, no badge, no co-op word")
{
    REQUIRE_EQ(rulesetLayers().size(), 2u);
    CHECK_EQ(rulesetLayers()[0], AdvancedClassesLayerId);
    CHECK_EQ(rulesetLayers()[1], SummonerLayerId);
    CHECK(isRulesetLayer(SummonerLayerId));
    CHECK(isRulesetLayer(AdvancedClassesLayerId));
    CHECK_FALSE(isRulesetLayer("necromancer"));

    // A layer is no option: its id among the option ids is refused like any unknown id.
    RulesetOptions options;
    CHECK_FALSE(applyRulesetOptionIds("summoner", options));
    RulesetOptions hell;
    CHECK_FALSE(applyRulesetOptionIds("hell:summoner", hell));
    RulesetOptions unknown;
    CHECK_FALSE(applyRulesetOptionIds("necromancer", unknown));

    RulesetSelection standard;
    CHECK(standard.isStandard());
    CHECK(describeRulesetSelection(standard, "Standard").empty());

    // Co-op: the rules text names no layer, and two games of the same rules play together.
    CHECK_EQ(coopRulesText(standard), StandardRulesetId);
    CHECK_FALSE(coopRulesRefusal(coopRulesText(standard), coopRulesText(standard)).has_value());
    RulesetSelection maw;
    maw.id = "maw";
    CHECK_EQ(coopRulesText(maw).find("summoner"), std::string::npos);
    CHECK_FALSE(coopRulesRefusal(coopRulesText(maw), coopRulesText(maw)).has_value());
}

TEST_CASE("a save of versions 215 to 217 drops its layer list; older and newer saves have none")
{
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.saveName = "summoner layer";
    const std::filesystem::path path = temporarySavePath("layers");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const std::vector<uint8_t> current = readBytes(path);
    std::optional<GameSaveData> restored = loadGameDataFromPath(path, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_EQ(restored->saveName, "summoner layer");

    // Version 217: the ruleset selection ends with the layers the game chose, before the save name in the summary
    // (after the magic, the version and the summary's size).
    std::vector<uint8_t> bytes = current;
    SaveIndoorResetCarryCuts::eraseRestoredSpells(save, bytes);
    SaveIndoorResetCarryCuts::eraseDoomfall(save, bytes);
    const std::string name = save.saveName;
    const auto nameAt = std::search(bytes.begin(), bytes.end(), name.begin(), name.end());
    REQUIRE(nameAt != bytes.end());
    const size_t listOffset = size_t(nameAt - bytes.begin()) - sizeof(uint64_t);
    std::vector<uint8_t> list;
    const auto append = [&list](uint64_t value)
    {
        const uint8_t *pBytes = reinterpret_cast<const uint8_t *>(&value);
        list.insert(list.end(), pBytes, pBytes + sizeof(value));
    };
    append(1);
    append(std::string_view(SummonerLayerId).size());
    list.insert(list.end(), SummonerLayerId, SummonerLayerId + std::string_view(SummonerLayerId).size());
    bytes.insert(bytes.begin() + std::ptrdiff_t(listOffset), list.begin(), list.end());
    constexpr size_t SummarySizeOffset = 12;
    uint32_t summarySize = 0;
    std::memcpy(&summarySize, bytes.data() + SummarySizeOffset, sizeof(summarySize));
    summarySize += uint32_t(list.size());
    std::memcpy(bytes.data() + SummarySizeOffset, &summarySize, sizeof(summarySize));
    const uint32_t layersVersion = 217;
    std::memcpy(bytes.data() + 8, &layersVersion, sizeof(layersVersion));
    writeBytes(path, bytes);
    restored = loadGameDataFromPath(path, error);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_EQ(restored->sourceSaveVersion, 217u);
    CHECK(restored->ruleset == save.ruleset);
    CHECK_EQ(restored->saveName, "summoner layer");
    const std::optional<GameSaveSummary> summary = loadGameSaveSummaryFromPath(path, error);
    REQUIRE_MESSAGE(summary.has_value(), error);
    CHECK_EQ(summary->saveName, "summoner layer");

    // Version 214, before the layers: the save without versions 216's and 217's bytes.
    bytes = current;
    SaveIndoorResetCarryCuts::eraseSummonerPets(save, bytes);
    const uint32_t previousVersion = 214;
    std::memcpy(bytes.data() + 8, &previousVersion, sizeof(previousVersion));
    writeBytes(path, bytes);
    restored = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_EQ(restored->sourceSaveVersion, 214u);
    CHECK(restored->ruleset == save.ruleset);
    CHECK_EQ(restored->saveName, "summoner layer");
}

TEST_CASE("the layer package declares its class line and the Sorcerer line it follows")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    REQUIRE(assetFileSystem.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1));
    std::string error;
    const std::optional<LayerDefinition> layer = loadLayerDefinition(assetFileSystem, SummonerLayerId, error);
    REQUIRE_MESSAGE(layer.has_value(), error);
    CHECK_EQ(layer->id, "summoner");
    CHECK_EQ(layer->promotionLines, std::map<uint32_t, uint32_t>{{21, 14}});
    REQUIRE_EQ(layer->classes.size(), 1u);
    CHECK_EQ(layer->classes[0].className, "Summoner");
    CHECK_EQ(layer->classes[0].racesLike, "Sorcerer");
    CHECK_FALSE(layer->tables.empty());
    CHECK_FALSE(loadLayerDefinition(assetFileSystem, "necromancer", error).has_value());
}

// The pets' own rows (monster_data.append.txt, monster_descriptors.append.txt) and their bodies, the bear and Rise of
// Baa's imp, devil and Archdevil, bound by the layer's actors.yml beside every world's: the rows keep their stand-ins'
// numbers (87, 499, 220, 222), so the Imp flies and the others walk.
void checkPetBodies(LoadedTables &tables)
{
    GameDataLoader &loader = tables.loader;
    const MonsterTable &monsters = loader.getMonsterTable();
    const SummonerPetTable *pPets = loader.getSummonerPetTable();
    REQUIRE(pPets != nullptr);
    CHECK_EQ(pPets->poolMonster(SummonedPetKind::Beast, SkillMastery::Expert), 949);
    CHECK_EQ(pPets->poolMonster(SummonedPetKind::Fiend, SkillMastery::Expert), 952);
    CHECK_EQ(pPets->poolMonster(SummonedPetKind::Fiend, SkillMastery::Master), 955);
    CHECK_EQ(pPets->poolMonster(SummonedPetKind::Fiend, SkillMastery::Grandmaster), 957);
    CHECK_EQ(pPets->championMonster(SummonedPetKind::Fiend), 957);

    loader.setActorModels(true, std::string());
    REQUIRE(loader.ensureActorModelManifest(tables.assetFileSystem));
    REQUIRE(loader.actorModelManifest() != nullptr);
    const std::array<std::tuple<int16_t, int16_t, const char *, const char *, bool>, 4> rows = {{
        {949, 87, "Summoner Bear", "engine/models/rob_bear.glb", false},
        {952, 499, "Summoner Imp", "engine/models/rob_imp.glb", true},
        {955, 220, "Summoner Pit Fiend", "engine/models/rob_devil.glb", false},
        {957, 222, "Summoner Archdevil", "engine/models/rob_archdevil.glb", false},
    }};

    for (const auto &[id, standIn, descriptor, model, flies] : rows)
    {
        CAPTURE(id);
        const MonsterTable::MonsterStatsEntry *pStats = monsters.findStatsById(id);
        const MonsterTable::MonsterStatsEntry *pStandIn = monsters.findStatsById(standIn);
        REQUIRE(pStats != nullptr);
        REQUIRE(pStandIn != nullptr);
        CHECK_EQ(pStats->canFly, flies);
        CHECK_EQ(pStats->recovery, pStandIn->recovery);
        const MonsterEntry *pEntry = monsters.findById(id);
        REQUIRE(pEntry != nullptr);
        CHECK_EQ(pEntry->internalName, descriptor);
        const ActorModelManifest::Entry *pBinding = loader.actorModelManifest()->find(descriptor);
        REQUIRE(pBinding != nullptr);
        CHECK_EQ(pBinding->manifestPath, "engine/layers/summoner/actors.yml");
        CHECK_EQ(pBinding->node["model"].as<std::string>(), model);
        CHECK(tables.assetFileSystem.exists(model));
    }

    loader.setActorModels(false, std::string());

    // The Bear's own sounds (level_generation/sounds/summoner_20261211, bear_*): attack, death, wince, aware, each a
    // file the engine finds.
    const MonsterEntry *pBear = monsters.findById(949);
    REQUIRE(pBear != nullptr);
    CHECK_EQ(pBear->soundSampleIds, std::array<uint16_t, 4>{47118, 47119, 47120, 47121});
    const std::optional<std::string> soundText = tables.assetFileSystem.readTextFile("engine/data_tables/sounds.txt");
    REQUIRE(soundText.has_value());
    const std::optional<OpenYAMM::Engine::TextTable> soundTable =
        OpenYAMM::Engine::TextTable::parseTabSeparated(*soundText);
    REQUIRE(soundTable.has_value());
    std::vector<std::vector<std::string>> soundRows;

    for (size_t index = 0; index < soundTable->getRowCount(); ++index)
    {
        soundRows.push_back(soundTable->getRow(index));
    }

    SoundCatalog sounds;
    std::string soundError;
    REQUIRE_MESSAGE(sounds.loadFromScopedRows(soundRows, {}, soundError), soundError);
    sounds.initializeVirtualPathIndex(tables.assetFileSystem);
    const std::array<const char *, 4> soundFiles = {"bear_attack", "bear_death", "bear_hit", "bear_aware"};

    for (size_t index = 0; index < soundFiles.size(); ++index)
    {
        const std::optional<std::string> path = sounds.buildVirtualPath(pBear->soundSampleIds[index]);
        REQUIRE(path.has_value());
        CHECK(path->ends_with(std::string(soundFiles[index]) + ".wav"));
        CHECK(tables.assetFileSystem.exists(*path));
    }
}

TEST_CASE("the Summoner layer under Standard: class line, caps, spells, creation, training and promotions")
{
    // The base tables first: they load through an asset file system of their own, which cannot be initialized while
    // the loader's is.
    const OpenYAMM::Tests::RegressionGameData &base = gameData();
    CHECK(base.spellTable.findById(int(FirstSummoningSpellId)) == nullptr);
    const std::unique_ptr<LoadedTables> tables = loadTables(StandardRulesetId);
    const GameDataLoader &loader = tables->loader;
    checkLayerTables(loader);
    checkPetBodies(*tables);
    const ClassSkillTable &classes = loader.getClassSkillTable();
    checkOtherClassesAsBase(classes, base.classSkillTable);

    // The promotion scripts see a Summoner as its Sorcerer step, and a Sorcerer-line promotion promotes it along its
    // own line; a promotion of another kind (the Lich, a Cleric's) is refused, a step-0 class is not.
    CHECK_EQ(classes.promotionLineClassName("Summoner"), "Sorcerer");
    CHECK_EQ(classes.promotionLineClassName("Conjurer"), "Wizard");
    CHECK_EQ(classes.promotionLineClassName("Archsummoner"), "ArchMage");
    CHECK_EQ(classes.promotionLineClassName("Wizard"), "Wizard");
    CHECK_EQ(classes.promotionTargetClassName("Summoner", "Wizard"), std::optional<std::string>("Conjurer"));
    CHECK_EQ(classes.promotionTargetClassName("Conjurer", "ArchMage"), std::optional<std::string>("Archsummoner"));
    CHECK_EQ(classes.promotionTargetClassName("Conjurer", "DarkArchMage"),
        std::optional<std::string>("Archsummoner"));
    CHECK_EQ(classes.promotionTargetClassName("Conjurer", "MasterWizard"),
        std::optional<std::string>("Archsummoner"));
    CHECK_FALSE(classes.promotionTargetClassName("Conjurer", "Lich").has_value());
    CHECK_FALSE(classes.promotionTargetClassName("Summoner", "Priest").has_value());
    CHECK_EQ(classes.promotionTargetClassName("Conjurer", "Conjurer"), std::optional<std::string>("Conjurer"));
    CHECK_EQ(classes.promotionTargetClassName("Wizard", "Lich"), std::optional<std::string>("Lich"));

    // Training: a Summoner learns Summoning's masteries from the Fire teachers, at Fire's price; nobody else does.
    const MergedTeacherTopicTable &topics = loader.getMergedTeacherTopicTable();
    std::optional<uint32_t> fireExpertTopic;

    for (const MergedTeacherTopicEntry &entry : topics.entries())
    {
        const std::optional<MasteryTeacherTopicDefinition> topic = resolveMasteryTeacherTopic(entry.topicId, &topics);

        if (!fireExpertTopic && topic && topic->skillName == "FireMagic"
            && topic->targetMastery == SkillMastery::Expert)
        {
            fireExpertTopic = entry.topicId;
        }
    }

    REQUIRE(fireExpertTopic.has_value());
    Character summoner = makeMember("Vela", "Summoner");
    summoner.skills["Summoning"] = {"Summoning", 4, SkillMastery::Normal};
    summoner.skills["FireMagic"] = {"FireMagic", 4, SkillMastery::Normal};
    Party party = {};
    party.setClassSkillTable(&classes);
    PartySeed seed = {};
    seed.gold = 50000;
    seed.members = {summoner, makeMember("Ilsa", "Sorcerer")};
    party.seed(seed);
    party.member(1)->skills["FireMagic"] = {"FireMagic", 4, SkillMastery::Normal};

    CHECK_EQ(masteryTeacherTopicExtraSkills(*fireExpertTopic, party, classes, &topics),
        std::vector<std::string>{"Summoning"});
    const std::optional<MasteryTeacherEvaluation> fire =
        evaluateMasteryTeacherTopic(*fireExpertTopic, party, classes, loader.getNpcDialogTable(), &topics);
    const std::optional<MasteryTeacherEvaluation> summoning = evaluateMasteryTeacherTopic(
        *fireExpertTopic, party, classes, loader.getNpcDialogTable(), &topics, "Summoning");
    REQUIRE(fire.has_value());
    REQUIRE(summoning.has_value());
    CHECK(summoning->approved);
    CHECK_EQ(summoning->skillName, "Summoning");
    CHECK_EQ(summoning->cost, fire->cost);

    std::string message;
    REQUIRE(applyMasteryTeacherTopic(
        *fireExpertTopic, party, classes, loader.getNpcDialogTable(), &topics, message, "Summoning"));
    CHECK_EQ(party.member(0)->findSkill("Summoning")->mastery, SkillMastery::Expert);
    CHECK_EQ(party.member(0)->findSkill("FireMagic")->mastery, SkillMastery::Normal);

    // The Sorcerer is offered no Summoning lesson, and asking for one is refused.
    REQUIRE(party.setActiveMemberIndex(1));
    CHECK(masteryTeacherTopicExtraSkills(*fireExpertTopic, party, classes, &topics).empty());
    CHECK_FALSE(evaluateMasteryTeacherTopic(
        *fireExpertTopic, party, classes, loader.getNpcDialogTable(), &topics, "Summoning").has_value());
    CHECK_FALSE(applyMasteryTeacherTopic(
        *fireExpertTopic, party, classes, loader.getNpcDialogTable(), &topics, message, "Summoning"));
}

TEST_CASE("the Summoner layer under MAW")
{
    const std::unique_ptr<LoadedTables> tables = loadTables("maw");
    checkLayerTables(tables->loader);
    checkPetBodies(*tables);
    // MAW's Learning row for Summoners: no Learning at start, as its Sorcerers.
    const ClassSkillTable &classes = tables->loader.getClassSkillTable();
    CHECK(classes.getStartingSkillAvailability("Summoner", "Learning")
        == classes.getStartingSkillAvailability("Sorcerer", "Learning"));
}
