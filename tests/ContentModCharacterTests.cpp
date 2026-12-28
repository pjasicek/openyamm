#include "engine/AssetFileSystem.h"
#include "engine/AssetScaleTier.h"
#include "game/content/ContentModCharacters.h"
#include "game/content/ContentModHandIns.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModSelection.h"
#include "game/content/ContentModTableCatalog.h"
#include "game/data/GameDataLoader.h"
#include "game/events/EventRuntime.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/party/Party.h"
#include "game/party/SpellIds.h"
#include "game/maps/SaveGame.h"
#include "game/content/RulesetDefinition.h"
#include "tests/ContentModsTestSupport.h"

#include <doctest/doctest.h>

#include <chrono>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <optional>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

// A content mod's player characters (docs/plans/modding_finish/REVIEW_CONTENT.md, P13): a character_data portrait
// on a body of the game with its face frames among the mod's icons, a roster adventurer who wears it, and a hand-in
// that recruits the adventurer through the game's recruit.
namespace
{
using namespace OpenYAMM::Game;
using namespace OpenYAMM::Tests;

const std::string ModId = "hunt";
constexpr uint32_t Adventurer = 7001;
constexpr uint32_t QuestDone = 140002;
constexpr uint16_t RecruitTopic = 61005;

const std::string Manifest =
    "worlds: [mm7]\n"
    "idRanges:\n"
    "  qbits: {begin: 140001, end: 140099}\n"
    "  npc_topics: {begin: 61001, end: 61099}\n"
    "  roster: {begin: 7001, end: 7009}\n"
    "  characters: {begin: 7001, end: 7009}\n"
    "tables:\n"
    "  - {table: character_data, append: tables/character_data.yml}\n"
    "  - {table: roster, append: tables/roster.yml}\n"
    "  - {table: npc_topics, append: tables/topics.yml}\n"
    "  - {table: hand_ins, append: tables/hand_ins.yml}\n";

// The portrait of the example (examples/mods/bloodmoon_isle/mods/bloodmoon_isle/tables/character_data.yml).
const std::string Portrait =
    "- {number: 7001, doll_type: 1, class: 4, voice: 52, sex: 1, body_x: 60, body_y: -47, background: 7backdoll,\n"
    "   body: 7pc07bod, left_hand_closed: 7pc07LHd, left_hand_hold: 7pc07LHu, left_hand_open: 7pc07LHo,\n"
    "   right_hand_fingers: 7pc07RHb, right_hand_open: 7pc07RHd, right_hand_hold: 7pc07RHu, face_prefix: hunt_face}\n";
const std::string Roster =
    "- {number: 7001, name: Ysolde, class: Ranger, picture: 7000, voice: 52, level: 6, might: 16, accuracy: 22,\n"
    "   bow_mastery: E, bow_level: 5, item1: 845, blurb: A hunter.}\n";
const std::string Topics = "- {number: 61005, title: Join us, text: 0}\n";
const std::string HandIns = "- {topic: 61005, requires_qbits: [140002], recruit: 7001, text: My bow is yours.}\n";

// A mods folder of its own in a temporary folder: the mod with `frames` face frames (copies of the game's 7pc07 ones).
class CharacterModFixture
{
public:
    explicit CharacterModFixture(int frames = ContentModPortraitFrameCount)
    {
        const uint64_t tickCount =
            static_cast<uint64_t>(std::chrono::steady_clock::now().time_since_epoch().count());
        m_modsRoot = std::filesystem::temp_directory_path() / ("openyamm_content_pcs_" + std::to_string(tickCount));
        const std::filesystem::path icons = m_modsRoot / ModId / "assets" / "icons_x2";
        std::filesystem::create_directories(icons);

        for (int frame = 1; frame <= frames; ++frame)
        {
            const std::string number = (frame < 10 ? "0" : "") + std::to_string(frame);
            const std::filesystem::path shipped = m_sourceRoot / "assets_dev" / "engine" / "icons_x2";
            std::filesystem::copy_file(shipped / ("7pc07-" + number + ".png"), icons / ("hunt_face" + number + ".png"));
        }
    }

    ~CharacterModFixture()
    {
        std::filesystem::remove_all(m_modsRoot);
    }

    // The mod with these table texts, written and mounted on `assetFileSystem`.
    ContentModManifest mount(OpenYAMM::Engine::AssetFileSystem &assetFileSystem,
        const std::vector<std::pair<std::string, std::string>> &texts)
    {
        std::vector<std::string> files;

        for (const auto &[path, text] : texts)
        {
            writeContentModTestFile(m_modsRoot / ModId / path, text);
            files.push_back(path);
        }

        OpenYAMM::Engine::InstalledContentOptions options;
        options.modsRoot = m_modsRoot;
        REQUIRE(assetFileSystem.initialize(m_sourceRoot, m_sourceRoot / "assets_dev",
            OpenYAMM::Engine::AssetScaleTier::X1,
            OpenYAMM::Engine::createUniformAssetScaleProfile(OpenYAMM::Engine::AssetScaleTier::X1), "mm7", options));
        REQUIRE(assetFileSystem.setPrivateMods({{ModId, files, {"assets"}}}));
        std::string error;
        std::optional<ContentModManifest> parsed = parseContentModManifest("format: 2\nid: " + ModId
            + "\nname: Hunt\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n" + Manifest, ModId, error);
        REQUIRE_MESSAGE(parsed, error);

        for (ContentModTableEntry &table : parsed->tables)
        {
            for (const auto &[path, text] : texts)
            {
                table.text = path == table.path ? text : table.text;
            }
        }

        return *parsed;
    }

private:
    std::filesystem::path m_sourceRoot = OPENYAMM_SOURCE_DIR;
    std::filesystem::path m_modsRoot;
};

std::vector<std::pair<std::string, std::string>> modTexts(const std::string &portrait = Portrait,
    const std::string &roster = Roster, const std::string &handIns = HandIns)
{
    return {{"tables/character_data.yml", portrait}, {"tables/roster.yml", roster}, {"tables/topics.yml", Topics},
        {"tables/hand_ins.yml", handIns}};
}

std::string joined(const std::vector<std::string> &problems)
{
    std::string all;

    for (const std::string &problem : problems)
    {
        all += problem + "\n";
    }

    return all;
}

// The party of `members` members with the tables a recruit reads.
Party partyOf(const GameDataLoader &loader, size_t members)
{
    Party party;
    party.setCharacterDollTable(&loader.getCharacterDollTable());
    party.setClassSkillTable(&loader.getClassSkillTable());
    PartySeed seed;

    for (size_t index = 0; index < members; ++index)
    {
        Character member;
        member.name = "Member " + std::to_string(index);
        member.className = "Knight";
        seed.members.push_back(member);
    }

    party.seed(seed);
    return party;
}

std::string eventSupportLua()
{
    std::ifstream stream(
        std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/scripts/common/event_support.lua");
    REQUIRE(stream.good());
    return std::string(std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>());
}
}

TEST_CASE("content mod characters: a portrait on a game body and its adventurer compose into the game's tables")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    CharacterModFixture fixture;
    const ContentModManifest mod = fixture.mount(assetFileSystem, modTexts());
    GameDataLoader loader;
    loader.setContentMods({mod});
    std::vector<std::string> problems;
    REQUIRE_MESSAGE(loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(),
        AdventureScenario::Original, problems), joined(problems));
    REQUIRE_MESSAGE(loader.loadCommonForGameplay(assetFileSystem), joined(loader.contentModProblems()));

    // The portrait: the game's 7pc07 doll with the mod's face.
    const CharacterDollEntry *pPortrait = loader.getCharacterDollTable().getCharacter(7001);
    REQUIRE(pPortrait != nullptr);
    CHECK(pPortrait->dollTypeId == 1);
    CHECK(pPortrait->facePicturesPrefix == "hunt_face");
    CHECK(pPortrait->bodyAsset == loader.getCharacterDollTable().getCharacter(53)->bodyAsset);
    CHECK(pPortrait->bodyOffsetY == 47);
    CHECK(pPortrait->defaultSex == 1);
    CHECK_FALSE(pPortrait->availableAtStart);

    // The adventurer, read as the game's roster rows are.
    const RosterEntry *pAdventurer = loader.getRosterTable().get(Adventurer);
    REQUIRE(pAdventurer != nullptr);
    CHECK(pAdventurer->name == "Ysolde");
    CHECK(pAdventurer->pictureId == 7000);
    CHECK(pAdventurer->level == 6);
    CHECK(pAdventurer->accuracy == 22);
    REQUIRE(pAdventurer->skills.contains("Bow"));
    CHECK(pAdventurer->skills.at("Bow").level == 5);
    CHECK(pAdventurer->skills.at("Bow").mastery == SkillMastery::Expert);
    // The game's adventurers are still there.
    CHECK(loader.getRosterTable().get(1) != nullptr);
}

TEST_CASE("content mod characters: an adventurer has the skills newer than MM8's, with API 1.3")
{
    const std::string roster =
        "- {number: 7001, name: Ysolde, class: Ranger, picture: 7000, voice: 52, level: 30, bow_mastery: E,\n"
        "   bow_level: 5, fire_mastery: B, fire_level: 2, fire_spells: 3, runes_mastery: E, runes_level: 8,\n"
        "   fury_mastery: B, fury_level: 3, summoning_mastery: M, summoning_level: 12, arcane_mastery: E,\n"
        "   arcane_level: 6, arcane_spells: 4, dominion_mastery: G, dominion_level: 20, dominion_spells: 1}\n";
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    CharacterModFixture fixture;
    ContentModManifest mod = fixture.mount(assetFileSystem, modTexts(Portrait, roster));
    CHECK(textContains(contentModTableProblem(mod), "needs content API 1.3 or later"));
    mod.apiMinor = 3;
    CHECK(contentModTableProblem(mod).empty());

    GameDataLoader loader;
    loader.setContentMods({mod});
    REQUIRE_MESSAGE(loader.loadCommonForGameplay(assetFileSystem), joined(loader.contentModProblems()));
    const RosterEntry *pAdventurer = loader.getRosterTable().get(Adventurer);
    REQUIRE(pAdventurer != nullptr);
    CHECK(pAdventurer->skills.size() == 7);

    Party party = partyOf(loader, 1);
    REQUIRE(party.recruitRosterMember(*pAdventurer));
    const Character &member = *party.member(1);
    const std::vector<std::tuple<std::string, uint32_t, SkillMastery>> skills = {
        {"Bow", 5, SkillMastery::Expert}, {"FireMagic", 2, SkillMastery::Normal}, {"Runes", 8, SkillMastery::Expert},
        {"Fury", 3, SkillMastery::Normal}, {"Summoning", 12, SkillMastery::Master},
        {"ArcaneMagic", 6, SkillMastery::Expert}, {"Dominion", 20, SkillMastery::Grandmaster}};

    for (const auto &[name, level, mastery] : skills)
    {
        CAPTURE(name);
        const CharacterSkill *pSkill = member.findSkill(name);
        REQUIRE(pSkill != nullptr);
        CHECK(pSkill->level == level);
        CHECK(pSkill->mastery == mastery);
    }

    CHECK(member.knowsSpell(spellIdValue(SpellId::ArcaneMissiles) - 2));
    CHECK_FALSE(member.knowsSpell(spellIdValue(SpellId::ArcaneMissiles)));

    // The game's own adventurers read as before.
    const RosterEntry *pShipped = loader.getRosterTable().get(1);
    REQUIRE(pShipped != nullptr);
    CHECK(pShipped->skills.contains("Staff"));
    CHECK_FALSE(pShipped->skills.contains("Runes"));
}

TEST_CASE("content mod characters: wrong layers, faces, pictures, classes and recruits are refused before a game")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    CharacterModFixture fixture;
    const auto portraitWith = [](const std::string &part, const std::string &replacement)
    {
        std::string portrait = Portrait;
        portrait.replace(portrait.find(part), part.size(), replacement);
        return portrait;
    };
    const std::vector<std::pair<std::vector<std::pair<std::string, std::string>>, std::string>> refused = {
        {modTexts(portraitWith("body: 7pc07bod", "body: hunt_body")), "'hunt_body' is not among the mod's icons"},
        {modTexts(portraitWith("face_prefix: hunt_face", "face_prefix: hunt_face, head: nosuch")),
            "'nosuch' is no layer of the game's"},
        {modTexts(portraitWith("face_prefix: hunt_face", "face_prefix: hunt_gone")),
            "its face hunt_gone has no frame 01"},
        {modTexts(portraitWith("face_prefix: hunt_face", "face_prefix: 7pc99-")), "neither the mod's own"},
        {modTexts(portraitWith("doll_type: 1", "doll_type: 9")), "doll_type"},
        {modTexts(Portrait, "- {number: 7001, name: Ysolde, class: Ranger, picture: 6999}\n"), "names no portrait"},
        {modTexts(Portrait, "- {number: 7001, name: Ysolde, class: Wizardly, picture: 7000}\n"),
            "no class of the game"},
        {modTexts(Portrait, Roster, "- {topic: 61005, recruit: 7002, text: Hi}\n"), "recruit 7002 is no roster"},
    };

    for (const auto &[texts, expected] : refused)
    {
        const ContentModManifest mod = fixture.mount(assetFileSystem, texts);
        GameDataLoader loader;
        loader.setContentMods({mod});
        std::vector<std::string> problems;
        const bool accepted =
            loader.preflightContentMods(assetFileSystem, standardRulesetDefinition(), AdventureScenario::Original,
                problems);
        const std::string all = joined(problems) + joined(loader.contentModProblems());
        CAPTURE(expected);
        CHECK_FALSE(accepted);
        CHECK_MESSAGE(textContains(all, expected), all);
    }
}

TEST_CASE("content mod characters: numbers, masteries and recruits outside the mod are refused by the selection")
{
    ContentModSelectionContext context;
    context.worlds = {"mm7"};
    context.packageIds = {"engine", "mm7"};
    const auto selectionReason = [&context](const std::string &roster, const std::string &handIns)
    {
        std::string error;
        std::optional<ContentModManifest> mod = parseContentModManifest("format: 2\nid: " + ModId
            + "\nname: Hunt\nversion: \"1.0.0\"\napi: \"1.0\"\nsave_schema: 1\n" + Manifest, ModId, error);
        REQUIRE_MESSAGE(mod, error);

        for (ContentModTableEntry &table : mod->tables)
        {
            for (const auto &[path, text] : modTexts(Portrait, roster, handIns))
            {
                table.text = path == table.path ? text : table.text;
            }
        }

        const ContentModSelection selection = resolveContentModSelection({*mod}, context);
        const ContentModRefusal *pRefusal = selection.findRefusal(ModId);
        return pRefusal != nullptr ? pRefusal->reason : std::string();
    };

    CHECK(selectionReason(Roster, HandIns).empty());
    const std::vector<std::pair<std::pair<std::string, std::string>, std::string>> refused = {
        {{"- {number: 7001, name: Ysolde, class: Ranger, picture: 7000, bow_mastery: X}\n", HandIns},
            "bow_mastery 'X' is none of B, E, M, G"},
        {{"- {number: 7101, name: Ysolde, class: Ranger, picture: 7000}\n", HandIns}, "7101"},
        {{Roster, "- {topic: 61005, recruit: 12, text: Hi}\n"}, "recruit 12 is neither the mod's own adventurer"},
        {{"- {number: 7001, name: Ysolde, class: Ranger, picture: 7000, unlock_qbit: 500}\n", HandIns},
            "QBit 500 is not the mod's own"},
    };

    for (const auto &[texts, expected] : refused)
    {
        const std::string reason = selectionReason(texts.first, texts.second);
        const std::string message = expected + " in: " + reason;
        CHECK_MESSAGE(textContains(reason, expected), message);
    }
}

TEST_CASE("content mod characters: a face with some of its 56 frames is a warning, the missing ones show frame 01")
{
    ContentModTableProvenance characters;
    characters.records.push_back({"engine:character/7001", {ModId, "tables/character_data.yml", 1}});
    ContentModRow row(ContentModCharacterColumnCount);
    row[0] = "7001";
    row[ContentModCharacterFacePrefixColumn] = "hunt_face";
    const std::vector<ContentModRow> characterRows = {row};
    std::vector<std::string> warnings;
    const auto twoFrames = [](const std::string &, const std::string &icon)
    {
        return icon == "hunt_face01" || icon == "hunt_face02";
    };
    std::vector<std::string> problems =
        contentModCharacterProblems(characterRows, characters, {}, {}, {}, twoFrames, warnings);
    CHECK_MESSAGE(problems.empty(), joined(problems));
    REQUIRE(warnings.size() == 1);
    CHECK(textContains(warnings.front(), "has 2 of 56 frames; the missing ones show frame 01"));

    warnings.clear();
    problems = contentModCharacterProblems(characterRows, characters, {}, {}, {},
        [](const std::string &, const std::string &) { return false; }, warnings);
    REQUIRE(problems.size() == 1);
    CHECK(textContains(problems.front(), "has no frame 01"));
}

TEST_CASE("content mod characters: a recruiting hand-in asks for the adventurer once, and the recruit is the game's")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    CharacterModFixture fixture;
    const ContentModManifest mod = fixture.mount(assetFileSystem, modTexts());
    GameDataLoader loader;
    loader.setContentMods({mod});
    REQUIRE_MESSAGE(loader.loadCommonForGameplay(assetFileSystem), joined(loader.contentModProblems()));
    const RosterEntry *pAdventurer = loader.getRosterTable().get(Adventurer);
    REQUIRE(pAdventurer != nullptr);

    // The generated topic: evt._ContentHandIn with recruit asks the dialogue for the adventurer once it succeeds.
    ContentModHandIn handIn;
    handIn.mod = ModId;
    handIn.topic = RecruitTopic;
    handIn.requiresQBits = {QuestDone};
    handIn.recruit = Adventurer;
    handIn.text = "My bow is yours.";
    handIn.notReadyText = "Not while the moon is red.";
    const std::string lua = contentModTopicsLua({{ModId, RecruitTopic, "Join us", ""}}, {handIn});
    CHECK(textContains(lua, "recruit = 7001"));
    std::string error;
    std::optional<ScriptedEventProgram> program = ScriptedEventProgram::loadFromLuaText(
        eventSupportLua() + lua, "@content_recruit_test.lua", ScriptedEventScope::Global, error);
    REQUIRE_MESSAGE(program.has_value(), error);
    EventRuntime eventRuntime;
    EventRuntimeState runtimeState;
    Party party = partyOf(loader, 1);

    // Before the quest: no recruit.
    eventRuntime.executeNpcTopicEventById(std::nullopt, *program, RecruitTopic, runtimeState, &party);
    CHECK_FALSE(runtimeState.pendingRosterRecruit.has_value());
    party.campaign().setQuestBit(QuestDone, true);
    eventRuntime.executeNpcTopicEventById(std::nullopt, *program, RecruitTopic, runtimeState, &party);
    REQUIRE(runtimeState.pendingRosterRecruit == Adventurer);

    // The game's recruit (GameplayDialogController: the party, else the Adventurer's Inn) wears the mod's face.
    REQUIRE(party.recruitRosterMember(*pAdventurer));
    const Character &recruited = *party.member(1);
    CHECK(recruited.rosterId == Adventurer);
    CHECK(recruited.characterDataId == 7001);
    CHECK(recruited.portraitTextureName == "hunt_face01");
    CHECK(recruited.portraitPictureId == 7000);
    CHECK(recruited.sexId == 1);
    CHECK(recruited.className == "Ranger");

    // Once: the game's recruit refuses a second copy, and the hand-in waits while she is with the party.
    CHECK_FALSE(party.recruitRosterMember(*pAdventurer));
    runtimeState.messages.clear();
    eventRuntime.executeNpcTopicEventById(std::nullopt, *program, RecruitTopic, runtimeState, &party);
    CHECK_FALSE(runtimeState.pendingRosterRecruit.has_value());
    CHECK(party.members().size() == 2);

    // A full party: the game's recruit sends her to the Adventurer's Inn instead, once.
    Party full = partyOf(loader, Party::MaxMembers);
    REQUIRE(full.isFull());
    CHECK_FALSE(full.recruitRosterMember(*pAdventurer));
    REQUIRE(full.addAdventurersInnMember(*pAdventurer, 0));
    REQUIRE(full.adventurersInnMembers().size() == 1);
    CHECK(full.adventurersInnMembers().front().character.portraitTextureName == "hunt_face01");
    CHECK(full.hasRosterMember(Adventurer));
    CHECK_FALSE(full.addAdventurersInnMember(*pAdventurer, 0));
    full.campaign().setQuestBit(QuestDone, true);
    eventRuntime.executeNpcTopicEventById(std::nullopt, *program, RecruitTopic, runtimeState, &full);
    CHECK_FALSE(runtimeState.pendingRosterRecruit.has_value());
}

TEST_CASE("content mod characters: a save keeps the recruited adventurer and needs the mod to continue")
{
    OpenYAMM::Engine::AssetFileSystem assetFileSystem;
    CharacterModFixture fixture;
    const ContentModManifest mod = fixture.mount(assetFileSystem, modTexts());
    GameDataLoader loader;
    loader.setContentMods({mod});
    REQUIRE_MESSAGE(loader.loadCommonForGameplay(assetFileSystem), joined(loader.contentModProblems()));
    Party party = partyOf(loader, 1);
    REQUIRE(party.recruitRosterMember(*loader.getRosterTable().get(Adventurer)));

    GameSaveData save;
    save.mapFileName = "out09.odm";
    save.party = party.snapshot();
    save.contentMods.mods = {{ModId, "1.0.0", 1, 0, 1, std::string(64, 'a')}};
    const uint64_t ticks = uint64_t(std::chrono::steady_clock::now().time_since_epoch().count());
    const std::filesystem::path path =
        std::filesystem::temp_directory_path() / ("openyamm_content_pc_save_" + std::to_string(ticks) + ".oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const std::optional<GameSaveData> loaded = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(loaded.has_value(), error);

    Party restored = partyOf(loader, 0);
    restored.restoreSnapshot(loaded->party);
    REQUIRE(restored.members().size() == 2);
    const Character &member = *restored.member(1);
    CHECK(member.name == "Ysolde");
    CHECK(member.rosterId == Adventurer);
    CHECK(member.characterDataId == 7001);
    CHECK(member.portraitTextureName == "hunt_face01");

    // With the mod on, the save continues; without it, it is refused before its portrait is looked up.
    CHECK(contentModSaveMismatch(loaded->contentMods, save.contentMods).empty());
    CHECK(textContains(contentModSaveMismatch(loaded->contentMods, ContentModSaveRecord()),
        "it needs mod hunt 1.0.0, which is not on"));
}
