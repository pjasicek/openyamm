#include "engine/AssetFileSystem.h"
#include "game/content/ContentModManifest.h"
#include "game/content/StartParty.h"
#include "game/data/GameDataLoader.h"
#include "game/party/SkillData.h"
#include "game/ui/screens/NewGameScreen.h"

#include <doctest/doctest.h>

#include <algorithm>
#include <filesystem>
#include <fstream>
#include <map>
#include <set>

namespace OpenYAMM::Game
{
struct NewGameScreenTestAccess
{
    static void checkAllContinents(NewGameScreen &screen, const GameDataRepository &data,
                                   std::vector<Character> &createdParty, uint32_t &startingContinentId)
    {
        std::vector<uint32_t> expectedCharacterIds;
        for (const auto &[id, entry] : data.characterDollTable().characters())
        {
            if (entry.availableAtStart)
            {
                expectedCharacterIds.push_back(id);
            }
        }
        std::sort(expectedCharacterIds.begin(), expectedCharacterIds.end());
        const std::vector<uint32_t> dragonClassIds = {10};
        const std::vector<uint32_t> expectedDragonIds = {25, 26, 72, 75};

        for (const MergedCharacterSelectionContinent &continent : data.mergedCharacterSelectionTable().continents())
        {
            CAPTURE(continent.key);
            screen.selectContinent(continent.key);
            const uint32_t clericClassId = continent.key == "jadame" ? 5 : 4;
            const uint32_t mageClassId = continent.key == "jadame" || continent.key == "between_time" ? 44 : 42;
            const std::vector<uint32_t> humanClassIds = {
                0, clericClassId, 12, 16, 22, 26, 30, 34, mageClassId, 65, 68, 71, 74};
            std::vector<uint32_t> characterIds;
            std::vector<size_t> dragonIndices;
            bool foundHuman = false;
            for (size_t index = 0; index < screen.m_candidates.size(); ++index)
            {
                const NewGameScreen::CreationCandidate &candidate = screen.m_candidates[index];
                CHECK(std::find(candidate.availableClassIds.begin(), candidate.availableClassIds.end(),
                                clericClassId == 4 ? 5u : 4u)
                      == candidate.availableClassIds.end());
                CHECK(std::find(candidate.availableClassIds.begin(), candidate.availableClassIds.end(),
                                mageClassId == 42 ? 44u : 42u)
                      == candidate.availableClassIds.end());
                REQUIRE(std::find(candidate.availableClassIds.begin(), candidate.availableClassIds.end(),
                                  candidate.classId) != candidate.availableClassIds.end());
                const CharacterDollEntry *entry = data.characterDollTable().getCharacter(candidate.characterDataId);
                REQUIRE(entry != nullptr);
                if (entry->defaultClassId == 4 || entry->defaultClassId == 5)
                {
                    CHECK_EQ(candidate.classId, clericClassId);
                }
                if (entry->defaultClassId == 42 || entry->defaultClassId == 44)
                {
                    CHECK_EQ(candidate.classId, mageClassId);
                }
                characterIds.push_back(candidate.characterDataId);
                if (candidate.raceName == "Human")
                {
                    CHECK(candidate.availableClassIds == humanClassIds);
                    foundHuman = true;
                }
                if (candidate.raceName == "Dragon")
                {
                    CHECK(candidate.availableClassIds == dragonClassIds);
                    dragonIndices.push_back(index);
                }
            }
            CHECK(std::search(characterIds.begin(), characterIds.end(),
                              expectedDragonIds.begin(), expectedDragonIds.end()) != characterIds.end());
            std::sort(characterIds.begin(), characterIds.end());
            CHECK(characterIds == expectedCharacterIds);
            CHECK(foundHuman);
            REQUIRE_EQ(dragonIndices.size(), expectedDragonIds.size());

            const auto human = std::find_if(screen.m_candidates.begin(), screen.m_candidates.end(),
                [](const NewGameScreen::CreationCandidate &candidate) { return candidate.raceName == "Human"; });
            REQUIRE(human != screen.m_candidates.end());
            const size_t humanIndex = static_cast<size_t>(human - screen.m_candidates.begin());
            for (uint32_t classId : {clericClassId, mageClassId})
            {
                screen.resetStateForCandidate(humanIndex);
                screen.m_state.selectedClassId = classId;
                screen.refreshSkillChoices(false);
                createdParty.clear();
                screen.confirmCreation();
                REQUIRE_EQ(createdParty.size(), 1);
                CHECK_EQ(createdParty.front().className,
                         classId == clericClassId ? (clericClassId == 5 ? "Priest" : "Cleric")
                                                 : (mageClassId == 44 ? "Necromancer" : "Sorcerer"));
                CHECK_EQ(startingContinentId, continent.id);
                CHECK(createdParty.front().hasSkill(classId == clericClassId ? "BodyMagic"
                                                       : mageClassId == 44 ? "DarkMagic" : "FireMagic"));
            }

            // A Dark Elf by race of another class gets the race's ability as a fixed skill, not one of the two choices.
            const auto darkElf = std::find_if(screen.m_candidates.begin(), screen.m_candidates.end(),
                [](const NewGameScreen::CreationCandidate &candidate) { return candidate.raceName == "DarkElf"; });
            REQUIRE(darkElf != screen.m_candidates.end());
            REQUIRE(std::find(darkElf->availableClassIds.begin(), darkElf->availableClassIds.end(), 0u)
                    != darkElf->availableClassIds.end());
            screen.resetStateForCandidate(static_cast<size_t>(darkElf - screen.m_candidates.begin()));
            screen.m_state.selectedClassId = 0;
            screen.refreshSkillChoices(false);
            const std::vector<std::string> &fixedSkills = screen.m_state.defaultSkills;
            const std::vector<std::string> &choices = screen.m_state.optionalSkills;
            CHECK(std::find(fixedSkills.begin(), fixedSkills.end(), "DarkElfAbility") != fixedSkills.end());
            CHECK(std::find(choices.begin(), choices.end(), "DarkElfAbility") == choices.end());
            createdParty.clear();
            screen.confirmCreation();
            REQUIRE_EQ(createdParty.size(), 1);
            CHECK_EQ(createdParty.front().className, "Archer");
            CHECK(createdParty.front().hasSkill("DarkElfAbility"));
            CHECK(createdParty.front().hasSkill("Bow"));
            CHECK(createdParty.front().hasSkill("AirMagic"));

            for (size_t dragonIndex : dragonIndices)
            {
                createdParty.clear();
                startingContinentId = 0;
                screen.resetStateForCandidate(dragonIndex);
                screen.confirmCreation();
                REQUIRE_EQ(createdParty.size(), 1);
                CHECK_EQ(createdParty.front().characterDataId, screen.m_candidates[dragonIndex].characterDataId);
                CHECK_EQ(createdParty.front().raceId, 5);
                CHECK_EQ(createdParty.front().className, "Dragon");
                CHECK_EQ(startingContinentId, continent.id);
            }
        }
    }

    static bool continentOffered(const NewGameScreen &screen, const std::string &key)
    {
        return screen.continentOffered(key);
    }

    static void chooseRiseOfBaaAndDoomfall(NewGameScreen &screen)
    {
        screen.loadRulesets();
        const auto maw = std::find_if(screen.m_rulesets.begin(), screen.m_rulesets.end(),
            [](const RulesetDefinition &ruleset) { return ruleset.id == MawRulesetId; });
        REQUIRE(maw != screen.m_rulesets.end());
        CHECK(screen.m_ruleset.options.scenario == AdventureScenario::Original);
        screen.m_ruleset.options.scenario = AdventureScenario::RiseOfBaa;
        screen.m_ruleset.options.doomfall.difficulty = 4;
        screen.switchRuleset(*maw);
        CHECK(screen.m_ruleset.options.scenario == AdventureScenario::RiseOfBaa);
        CHECK(screen.m_ruleset.options.doomfall.difficulty == 4);
        screen.m_ruleset.options.difficulty = RulesetDifficulty::Hell;
        screen.m_ruleset.options.doomfall.density = 3;
        screen.m_ruleset.options.doomfall.bosses = 2;
        screen.m_ruleset.options.doomfall.densityRewards = false;
        CHECK(maw->offers(screen.m_ruleset.options));
        screen.switchRuleset(standardRulesetDefinition());
        CHECK(standardRulesetDefinition().offers(screen.m_ruleset.options));
        screen.selectContinent("antagarich");
        screen.confirmCreation();
    }

    static size_t candidateCountFor(NewGameScreen &screen, const std::string &key)
    {
        screen.selectContinent(key);
        return screen.m_candidates.size();
    }

    static void checkPartySheet(NewGameScreen &screen)
    {
        screen.selectContinent("antagarich");
        REQUIRE(screen.m_partySize == 1);

        // New adventurers start from portraits nobody in the party has.
        screen.addPartySlot();
        screen.addPartySlot();
        REQUIRE(screen.m_partySize == 3);
        CHECK(screen.candidateForState(screen.m_partyStates[0]).characterDataId
              != screen.candidateForState(screen.m_partyStates[1]).characterDataId);
        CHECK(screen.candidateForState(screen.m_partyStates[1]).characterDataId
              != screen.candidateForState(screen.m_partyStates[2]).characterDataId);

        // Removing an adventurer above the selected one keeps the same adventurer selected.
        screen.switchActivePartySlot(2);
        const std::string selectedName = screen.m_state.name;
        screen.removePartySlotAt(0);
        CHECK(screen.m_partySize == 2);
        CHECK(screen.m_activePartySlot == 1);
        CHECK(screen.m_state.name == selectedName);

        // A typed name survives a new portrait; a generated one does not have to.
        screen.m_state.nameEditing = true;
        screen.m_state.nameEditBuffer = "Zed";
        screen.endNameEditing(true);
        CHECK(screen.m_state.nameTyped);
        const size_t otherCandidate = (screen.m_state.selectedCandidateIndex + 1) % screen.m_candidates.size();
        screen.chooseCandidateForActiveSlot(otherCandidate);
        CHECK(screen.m_state.selectedCandidateIndex == otherCandidate);
        CHECK(screen.m_state.name == "Zed");

        // The party board picks another adventurer's skills under the same two-choice rule.
        const NewGameScreen::CreationState &other = screen.m_partyStates[0];
        REQUIRE(other.optionalSkills.size() >= 3);
        const std::vector<std::string> options = other.optionalSkills;
        CHECK(screen.toggleOptionalSkillForSlot(0, options[0]));
        CHECK(screen.toggleOptionalSkillForSlot(0, options[1]));
        CHECK_FALSE(screen.toggleOptionalSkillForSlot(0, options[2]));
        CHECK(screen.m_partyStates[0].selectedOptionalSkills.size() == 2);
        CHECK(screen.m_state.selectedOptionalSkills.empty());
    }

    static void chooseRuleset(NewGameScreen &screen, const std::string &id)
    {
        if (screen.m_rulesets.empty())
        {
            screen.loadRulesets();
        }

        const auto ruleset = std::find_if(screen.m_rulesets.begin(), screen.m_rulesets.end(),
            [&id](const RulesetDefinition &definition) { return definition.id == id; });
        REQUIRE(ruleset != screen.m_rulesets.end());

        if (screen.m_ruleset.id != id)
        {
            screen.switchRuleset(*ruleset);
        }
    }

    static std::vector<std::string> partyClasses(const NewGameScreen &screen)
    {
        std::vector<std::string> names;

        for (const NewGameScreen::CreationState &state : screen.m_partyStates)
        {
            names.push_back(state.lostClassName.empty() ? screen.classNameForState(state) : "?" + state.lostClassName);
        }

        return names;
    }

    // Every party of the table under the chosen ruleset is offered on every continent, complete and in order.
    static void checkReadyParties(NewGameScreen &screen, const GameDataRepository &data, size_t partyCount,
                                  const std::map<std::string, std::vector<std::string>> &order)
    {
        for (const MergedCharacterSelectionContinent &continent : data.mergedCharacterSelectionTable().continents())
        {
            if (!continent.hasCard)
            {
                continue;
            }

            CAPTURE(continent.key);
            screen.selectContinent(continent.key);
            CHECK_FALSE(screen.partyChanged());
            CHECK(screen.m_partyFresh);
            CHECK_EQ(screen.m_partySize, 1u);
            REQUIRE_EQ(screen.m_readyParties.size(), partyCount);
            std::vector<std::string> ids;
            bool warnedBefore = false;

            for (size_t row = 0; row < partyCount; ++row)
            {
                const ReadyParty &party = screen.m_readyPartyTable->parties[screen.m_readyParties[row]];
                CAPTURE(party.id);
                const std::vector<std::string> unpromoted = screen.unpromotedClasses(screen.m_readyHeroes[row]);
                ids.push_back(party.id + (unpromoted.empty() ? "" : "!"));
                CHECK((!warnedBefore || !unpromoted.empty()));
                warnedBefore = !unpromoted.empty();
                screen.replaceParty(row);
                CHECK_EQ(screen.m_partySize, party.members.size());
                CHECK_FALSE(screen.partyChanged());
                CHECK_FALSE(screen.m_partyFresh);
                std::set<std::string> names;

                for (const NewGameScreen::CreationState &state : screen.m_partyStates)
                {
                    CHECK(screen.stateComplete(state));
                    CHECK_EQ(screen.bonusPoolForState(state), 0);
                    CHECK_EQ(state.selectedOptionalSkills.size(), screen.requiredSkillCount(state));
                    names.insert(state.name);
                }

                CHECK_EQ(names.size(), party.members.size());
            }

            if (const auto expected = order.find(continent.key); expected != order.end())
            {
                CHECK(ids == expected->second);
            }
        }
    }

    static void checkPromotionWarnings(NewGameScreen &screen)
    {
        screen.selectContinent("enroth");
        CHECK(screen.promotionWarning({"Thief"}).find("Thief: promoted only on ") == 0);
        CHECK(screen.promotionWarning({"Thief"}).find("Antagarich") != std::string::npos);
        CHECK(screen.promotionWarning({"Thief"}).find("Jadame") == std::string::npos);
        screen.selectContinent("jadame");
        const std::string both = screen.promotionWarning({"Paladin", "Thief"});
        CHECK(both.find("Paladin, Thief: promoted on ") == 0);
        CHECK(both.find("Enroth") == std::string::npos);
    }

    static void checkReplaceAsks(NewGameScreen &screen)
    {
        screen.selectContinent("enroth");
        screen.useReadyParty(0);
        CHECK_FALSE(screen.modalOpen());
        CHECK_EQ(screen.m_partySize, 5u);
        // Another one right after it is no loss; one after a change is.
        screen.useReadyParty(1);
        CHECK_FALSE(screen.modalOpen());
        screen.m_state.name = "Zed";
        screen.useReadyParty(0);
        CHECK(screen.modalOpen());
        CHECK_EQ(screen.m_state.name, "Zed");
        screen.closeConfirmation();
    }

    static void checkSavedStarts(NewGameScreen &screen, const std::filesystem::path &folder,
                                 std::vector<Character> &created, NewGameOptions &options,
                                 std::vector<ContentModManifest> &mods)
    {
        const auto same = [](const Character &left, const Character &right)
        {
            return left.name == right.name && left.className == right.className
                && left.characterDataId == right.characterDataId && left.voiceId == right.voiceId
                && left.might == right.might && left.intellect == right.intellect
                && left.personality == right.personality && left.endurance == right.endurance
                && left.accuracy == right.accuracy && left.speed == right.speed && left.luck == right.luck
                && left.skills.size() == right.skills.size();
        };
        screen.onEnter();
        CHECK(screen.m_starts.empty());

        // Beginning keeps the last start; beginning from it makes the same game.
        chooseRuleset(screen, MawRulesetId);
        screen.m_ruleset.options.difficulty = RulesetDifficulty::Hell;
        screen.m_ruleset.options.doomfall.density = 2;
        screen.selectContinent("antagarich");
        screen.replaceParty(1);
        screen.confirmCreation();
        const std::vector<Character> first = created;
        const NewGameOptions firstOptions = options;
        REQUIRE_EQ(first.size(), 5u);
        chooseRuleset(screen, StandardRulesetId);
        screen.onEnter();
        REQUIRE_EQ(screen.m_starts.size(), 1u);
        CHECK(screen.m_starts[0].isLast());
        CHECK(screen.m_startProblems[0].text.empty());
        created.clear();
        const SavedStart last = screen.m_starts[0];
        screen.beginSavedStart(last);
        REQUIRE_EQ(created.size(), first.size());

        for (size_t index = 0; index < first.size(); ++index)
        {
            CHECK(same(created[index], first[index]));
        }

        CHECK(options.ruleset == firstOptions.ruleset);
        CHECK_EQ(options.continentId, firstOptions.continentId);

        // A solo run stays one.
        screen.selectContinent("antagarich");
        screen.replaceParty(1);

        while (screen.m_partySize > 1)
        {
            screen.removePartySlotAt(screen.m_partySize - 1);
        }

        screen.setAloneStyle(NewGameScreen::AloneStyle::SoloRun);
        SavedStart solo = screen.currentStart();
        CHECK(solo.ruleset.options.soloRun);
        CHECK_EQ(screen.suggestedStartName(solo), "Barbarian solo");
        screen.openStartDialog(NewGameScreen::StartDialog::Save, "One");
        screen.commitStartDialog("One");
        CHECK(screen.m_startSaved);
        screen.loadSavedStarts();
        REQUIRE_EQ(screen.m_starts.size(), 2u);
        CHECK(screen.m_starts[0].isLast());
        CHECK_EQ(screen.m_starts[1].name, "One");
        created.clear();
        solo = screen.m_starts[1];
        screen.beginSavedStart(solo);
        REQUIRE_EQ(created.size(), 1u);
        CHECK(options.ruleset.options.soloRun);

        // The same name asks before it replaces.
        screen.openStartDialog(NewGameScreen::StartDialog::Save, "One");
        screen.commitStartDialog("One");
        CHECK(screen.modalOpen());
        screen.closeConfirmation();

        // A Standard party taken to Jadame: the Cleric and the Sorcerer wait for a class, the others are ready.
        chooseRuleset(screen, StandardRulesetId);
        screen.selectContinent("enroth");
        screen.replaceParty(0);
        const SavedStart standard = screen.currentStart();
        screen.onEnter();
        const std::string shownRules = screen.m_ruleset.id;
        const RulesetOptions keptMaw = screen.m_rulesetOptions[MawRulesetId];
        SavedStart mawStart = last;
        mawStart.ruleset.options.difficulty = RulesetDifficulty::Easy;
        screen.changeSavedStart(mawStart);
        CHECK(screen.m_ruleset.options.difficulty == RulesetDifficulty::Easy);
        CHECK(screen.m_rulesetBeforeChange.id == shownRules);
        CHECK(screen.m_rulesetOptionsBeforeChange[MawRulesetId] == keptMaw);
        screen.m_ruleset = screen.m_rulesetBeforeChange;
        screen.m_rulesetOptions = screen.m_rulesetOptionsBeforeChange;
        screen.changeSavedStart(standard);
        REQUIRE(screen.m_comingStart);
        CHECK(screen.openSavedStart(standard, "jadame"));
        CHECK_FALSE(screen.m_comingStart);
        CHECK(partyClasses(screen)
              == std::vector<std::string>{"Knight", "Knight", "Paladin", "?Cleric", "?Sorcerer"});
        CHECK_EQ(screen.m_activePartySlot, 3u);
        CHECK(screen.partyChanged());
        CHECK_FALSE(screen.stateComplete(screen.m_state));
        CHECK(screen.stateComplete(screen.m_partyStates[0]));
        const std::vector<CreationPartyMember> board = screen.creationPartyMembers();
        CHECK(board[3].className.empty());
        CHECK(screen.ruledSkillReach(board[3].className, board[3].raceId, "BodyMagic").best == SkillMastery::None);
        CHECK(board[3].optionalSkills.empty());
        created.clear();
        screen.confirmCreation();
        CHECK(created.empty());
        // The points they had stay with the new class.
        CHECK_EQ(screen.bonusPoolForState(screen.m_state), 0);

        // What is missing is said, and nothing takes its place.
        SavedStart modded = standard;
        modded.mods.push_back({"frostmarch", "Frostmarch"});
        CHECK_EQ(screen.savedStartProblem(modded).text, "Needs the mod Frostmarch");
        mods.emplace_back();
        mods.back().id = "frostmarch";
        mods.back().name = "Frostmarch";
        mods.back().idRanges.push_back({"characters", 56, 56});
        CHECK(screen.savedStartProblem(modded).text.empty());
        CHECK((screen.currentStart().mods == std::vector<SavedStartMod>{{"frostmarch", "Frostmarch"}}));
        SavedStart faceless = standard;
        faceless.members[1].characterId = 60000;
        CHECK_FALSE(screen.savedStartProblem(faceless).text.empty());
        CHECK(screen.openSavedStart(faceless, "enroth"));
        CHECK(screen.m_state.lostPortrait);
        CHECK_EQ(screen.m_activePartySlot, 1u);
        CHECK_FALSE(screen.stateComplete(screen.m_state));
        screen.chooseCandidateForActiveSlot(screen.m_state.selectedCandidateIndex);
        CHECK_FALSE(screen.m_state.lostPortrait);
        CHECK_EQ(screen.m_state.name, faceless.members[1].name);
        // The class waits for a race that has it: a dragon cannot be the Knight, a human can.
        CHECK(screen.openSavedStart(faceless, "enroth"));
        const auto candidateOf = [&screen](const char *pRace)
        {
            const auto found = std::find_if(screen.m_candidates.begin(), screen.m_candidates.end(),
                [pRace](const NewGameScreen::CreationCandidate &candidate) { return candidate.raceName == pRace; });
            REQUIRE(found != screen.m_candidates.end());
            return size_t(found - screen.m_candidates.begin());
        };
        screen.chooseCandidateForActiveSlot(candidateOf("Dragon"));
        CHECK_EQ(screen.m_state.lostClassName, "Knight");
        CHECK_FALSE(screen.stateComplete(screen.m_state));
        screen.chooseCandidateForActiveSlot(candidateOf("Human"));
        CHECK(screen.m_state.lostClassName.empty());
        CHECK_EQ(screen.selectedClassName(), "Knight");
        SavedStart classless = standard;
        classless.members[0].className = "GoneClass";
        CHECK_EQ(screen.savedStartProblem(classless).text, "The class Gone Class is missing");
        SavedStart voiceless = standard;
        voiceless.members[0].voiceId = 9999;
        voiceless.members[2].voiceId = 9999;
        CHECK(screen.openSavedStart(voiceless, "enroth"));
        CHECK(screen.m_state.statusMessage.find(voiceless.members[2].name) != std::string::npos);
        SavedStart unknownRules = standard;
        unknownRules.ruleset.id = "gone";
        CHECK_FALSE(screen.savedStartProblem(unknownRules).text.empty());
        SavedStart elsewhere = standard;
        elsewhere.continentKey = "gone";
        CHECK_FALSE(screen.savedStartProblem(elsewhere).text.empty());

        // Points that no longer add up are the player's to spend again, never kept.
        SavedStart greedy = standard;
        greedy.members[0].statChanges[0] = 60;
        CHECK(screen.openSavedStart(greedy, "enroth"));
        CHECK_EQ(screen.m_activePartySlot, 0u);
        CHECK(screen.m_state.currentStats == screen.m_state.baseStats);
        CHECK_FALSE(screen.m_state.statusMessage.empty());
        CHECK(std::filesystem::exists(folder / "last.yml"));
    }
};
}

TEST_CASE("party creation offers all starting characters with continent-specific caster classes")
{
    using namespace OpenYAMM::Game;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    OpenYAMM::Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm6"));
    GameDataLoader loader;
    REQUIRE(loader.loadForHeadlessGameplay(assets));
    GameDataRepository data;
    data.bind(loader);
    std::vector<Character> createdParty;
    uint32_t startingContinentId = 0;
    NewGameScreen screen(assets, nullptr, data, false, false, true,
        [&](const std::vector<Character> &characters, const NewGameOptions &options)
        {
            createdParty = characters;
            startingContinentId = options.continentId;
            CHECK_FALSE(options.preserveDebugLoadout);
            CHECK(options.ruleset.isStandard());
        }, {}, {});
    NewGameScreenTestAccess::checkAllContinents(screen, data, createdParty, startingContinentId);
}

TEST_CASE("Rise of Baa and Doomfall follow new-game ruleset switches while MAW difficulty stays with MAW")
{
    using namespace OpenYAMM::Game;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    OpenYAMM::Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm6"));
    GameDataLoader loader;
    REQUIRE(loader.loadForHeadlessGameplay(assets));
    GameDataRepository data;
    data.bind(loader);
    RulesetSelection activated;
    RulesetSelection created;
    NewGameScreen screen(assets, nullptr, data, false, false, true,
        [&](const std::vector<Character> &, const NewGameOptions &options) { created = options.ruleset; },
        [&](const RulesetSelection &selection, std::string &)
        {
            activated = selection;
            return true;
        }, {});
    NewGameScreenTestAccess::chooseRiseOfBaaAndDoomfall(screen);
    CHECK(created.isStandard());
    CHECK(created.options.scenario == AdventureScenario::RiseOfBaa);
    CHECK(activated == created);
    CHECK(created.options.difficulty == standardRulesetDefinition().defaultOptions().difficulty);
    const DoomfallOptions expected{4, 3, 2, false};
    CHECK(created.options.doomfall == expected);
}

TEST_CASE("party creation sheet adds, removes and edits adventurers")
{
    using namespace OpenYAMM::Game;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    OpenYAMM::Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm6"));
    GameDataLoader loader;
    REQUIRE(loader.loadForHeadlessGameplay(assets));
    GameDataRepository data;
    data.bind(loader);
    NewGameScreen screen(assets, nullptr, data, false, false, false, {}, {}, {});
    NewGameScreenTestAccess::checkPartySheet(screen);
}

// MMerge put MM7's four elf faces and its humans 3 and 6 into MM8's portrait numbering (pc31-pc36); the portrait
// picker's world filter must still show them under Antagarich (GitHub issue 90).
TEST_CASE("MM7's elf portraits and its humans added by MMerge belong to Antagarich")
{
    using namespace OpenYAMM::Game;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    OpenYAMM::Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm6"));
    GameDataLoader loader;
    REQUIRE(loader.loadForHeadlessGameplay(assets));
    GameDataRepository data;
    data.bind(loader);
    constexpr int32_t ElfRaceId = 7;

    // Portraits 32-35 are the elves, 36 and 37 the humans.
    for (uint32_t characterId = 32; characterId <= 37; ++characterId)
    {
        const CharacterDollEntry *pEntry = data.characterDollTable().getCharacter(characterId);
        REQUIRE(pEntry != nullptr);
        CHECK_MESSAGE(pEntry->worldId == "mm7", "portrait ", characterId);
        CHECK_EQ(pEntry->raceId == ElfRaceId, characterId <= 35);
    }
}

// The portraits OpenYAMM added to MMMerge's (the lizardfolk, the minotaur women, MM6's Heather Mitchell, elf and
// half-orc) belong to no world: the picker lists them under Custom. They must survive the drop of unmounted worlds'
// portraits.
TEST_CASE("OpenYAMM's own portraits belong to no world and MMMerge's to theirs")
{
    using namespace OpenYAMM::Game;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
    OpenYAMM::Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm6"));
    GameDataLoader loader;
    REQUIRE(loader.loadForHeadlessGameplay(assets));
    GameDataRepository data;
    data.bind(loader);

    for (uint32_t characterId = 79; characterId <= 91; ++characterId)
    {
        const CharacterDollEntry *pEntry = data.characterDollTable().getCharacter(characterId);
        REQUIRE(pEntry != nullptr);
        CHECK(pEntry->availableAtStart);
        CHECK_MESSAGE(pEntry->worldId.empty(), "portrait ", characterId);
    }

    for (const auto &[characterId, entry] : data.characterDollTable().characters())
    {
        CHECK_MESSAGE(entry.worldId.empty() == (characterId >= 79 && characterId <= 91), "portrait ", characterId);
    }
}

// A mounted world's continent with a card (docs/xeen/lanes/TABLES.md, new-game continents): on the screen and
// chosen. Runs where the git-ignored Xeen world is installed in assets_dev.
TEST_CASE("the new-game screen offers a mounted world's own continent card")
{
    using namespace OpenYAMM::Game;
    const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;

    if (!std::filesystem::exists(sourceRoot / "assets_dev/worlds/xeen/data_tables/new_game_continents.yml"))
    {
        MESSAGE("no Xeen world in assets_dev");
        return;
    }

    OpenYAMM::Engine::AssetFileSystem assets;
    REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "xeen"));
    GameDataLoader loader;
    REQUIRE(loader.loadForHeadlessGameplay(assets));
    GameDataRepository data;
    data.bind(loader);
    const MergedCharacterSelectionContinent *pXeen = nullptr;

    for (const MergedCharacterSelectionContinent &continent : data.mergedCharacterSelectionTable().continents())
    {
        pXeen = continent.key == "xeen" ? &continent : pXeen;
    }

    REQUIRE(pXeen != nullptr);
    CHECK(pXeen->hasCard);
    NewGameScreen screen(assets, nullptr, data, false, false, false, {}, {}, {});
    CHECK(NewGameScreenTestAccess::continentOffered(screen, "xeen"));
    CHECK_GT(NewGameScreenTestAccess::candidateCountFor(screen, "xeen"), 0u);
}

namespace
{
// The tables under the ruleset the screen chooses, as the game loads them (GameApplication::activateRuleset).
struct SwitchingTables
{
    OpenYAMM::Engine::AssetFileSystem assets;
    OpenYAMM::Game::GameDataLoader loader;
    OpenYAMM::Game::GameDataRepository data;
    std::vector<OpenYAMM::Game::RulesetDefinition> rulesets;
    std::string active;

    SwitchingTables()
    {
        const std::filesystem::path sourceRoot = OPENYAMM_SOURCE_DIR;
        std::string error;
        REQUIRE(assets.initialize(sourceRoot, sourceRoot / "assets_dev", OpenYAMM::Engine::AssetScaleTier::X1, "mm6"));
        REQUIRE_MESSAGE(OpenYAMM::Game::loadAvailableRulesets(assets, rulesets, error), error);
        REQUIRE(activate(OpenYAMM::Game::StandardRulesetId));
    }

    ~SwitchingTables()
    {
        // setActiveRuleset sets the skill names process-wide: Standard's go back for the tests that run later.
        OpenYAMM::Game::setSkillDisplayNameOverrides(OpenYAMM::Game::standardRulesetDefinition().skillNames);
    }

    bool activate(const std::string &id)
    {
        if (id == active)
        {
            return true;
        }

        const auto ruleset = std::find_if(rulesets.begin(), rulesets.end(),
            [&id](const OpenYAMM::Game::RulesetDefinition &definition) { return definition.id == id; });

        if (ruleset == rulesets.end())
        {
            return false;
        }

        loader.setActiveRuleset(*ruleset);

        if (!loader.loadForHeadlessGameplay(assets))
        {
            return false;
        }

        data.bind(loader);
        active = id;
        return true;
    }
};
}

TEST_CASE("ready-made parties are complete on every continent, those with a promotion warning last")
{
    using namespace OpenYAMM::Game;
    SwitchingTables tables;
    NewGameScreen screen(tables.assets, nullptr, tables.data, false, false, false, {},
        [&tables](const RulesetSelection &selection, std::string &) { return tables.activate(selection.id); }, {});
    NewGameScreenTestAccess::chooseRuleset(screen, StandardRulesetId);
    NewGameScreenTestAccess::checkReadyParties(screen, tables.data, 4,
        {{"enroth", {"standard_4", "standard_1!", "standard_2!", "standard_3!"}},
         {"antagarich", {"standard_3", "standard_4", "standard_1!", "standard_2!"}},
         {"jadame", {"standard_1", "standard_2", "standard_3!", "standard_4!"}},
         {"chedian", {"standard_1", "standard_2", "standard_3", "standard_4"}}});
    NewGameScreenTestAccess::checkPromotionWarnings(screen);
    NewGameScreenTestAccess::checkReplaceAsks(screen);
    NewGameScreenTestAccess::chooseRuleset(screen, MawRulesetId);
    NewGameScreenTestAccess::checkReadyParties(screen, tables.data, 3,
        {{"enroth", {"maw_1", "maw_2", "maw_3"}}, {"jadame", {"maw_1", "maw_2", "maw_3"}}});
}

TEST_CASE("saved starts begin the same game again and say what is missing")
{
    using namespace OpenYAMM::Game;
    const std::filesystem::path folder = std::filesystem::temp_directory_path() / "openyamm_new_game_starts_test";
    std::filesystem::remove_all(folder);
    SwitchingTables tables;
    std::vector<Character> created;
    NewGameOptions options;
    std::vector<ContentModManifest> mods;
    NewGameScreen screen(tables.assets, nullptr, tables.data, false, false, false,
        [&](const std::vector<Character> &characters, const NewGameOptions &chosen)
        {
            created = characters;
            options = chosen;
        },
        [&tables](const RulesetSelection &selection, std::string &) { return tables.activate(selection.id); }, {});
    screen.configureSavedStarts(folder, &mods);
    NewGameScreenTestAccess::checkSavedStarts(screen, folder, created, options, mods);
    std::filesystem::remove_all(folder);
}

TEST_CASE("saved start files keep every choice, and a damaged one is left out")
{
    using namespace OpenYAMM::Game;
    SavedStart start;
    start.name = "Žluťoučký \"kůň\": 1";
    start.createdAt = 1800000000;
    start.continentKey = "enroth";
    start.continentName = "Enroth";
    start.rulesetName = "MAW";
    start.ruleset.id = MawRulesetId;
    RulesetOptions &options = start.ruleset.options;
    options = initialRulesetOptions(MawRulesetId);
    options.difficulty = RulesetDifficulty::Nightmare;
    options.progression = RulesetProgression::Horizontal;
    options.challengeMode = RulesetChallengeMode::Doom;
    options.scenario = AdventureScenario::RiseOfBaa;
    options.randomizer = true;
    options.soloRun = true;
    options.doomfall = {4, 3, 2, false};
    options.preferences.homingProjectiles = false;
    options.preferences.friendlyFire = true;
    options.preferences.trainerHints = true;
    options.preferences.bowDisabled = true;
    options.preferences.disintegration = false;
    options.preferences.lootFilter.preset = RulesetLootFilterPreset::Custom;
    options.preferences.lootFilter.goldKinds = 5;
    options.preferences.lootFilter.leaveOnGround = true;
    options.preferences.lootFilter.keepSkillBonuses = true;
    options.preferences.lootFilter.otherwise = LootFilterAction::Ground;
    options.preferences.lootFilter.rules = {
        {7, 3, 10, LootFilterAction::Gold}, {1u << 24, 2, 0, LootFilterAction::Keep}};
    StartMember member;
    member.characterId = 56;
    member.className = "Knight";
    member.name = "true";
    member.voiceId = 3;
    member.statChanges = {16, -2, -2, 5, 0, 8, 0};
    member.skills = {"Bow", "RepairItem"};
    start.members = {member};
    start.mods = {{"frostmarch", "Frostmarch"}};
    std::string error;
    const std::optional<SavedStart> read = parseSavedStart(savedStartText(start), error);
    REQUIRE_MESSAGE(read, error);
    CHECK_EQ(read->name, start.name);
    CHECK_EQ(read->createdAt, start.createdAt);
    CHECK_EQ(read->continentKey, start.continentKey);
    CHECK_EQ(read->continentName, start.continentName);
    CHECK(read->ruleset == start.ruleset);
    CHECK(read->members == start.members);
    CHECK(read->mods == start.mods);

    const std::filesystem::path folder = std::filesystem::temp_directory_path() / "openyamm_start_files_test";
    std::filesystem::remove_all(folder);
    CHECK(readSavedStarts(folder).empty());
    SavedStart older = start;
    older.name = "Older";
    older.createdAt -= 100;
    SavedStart sameSecond = start;
    sameSecond.name = "Same second";
    SavedStart last = start;
    last.name.clear();
    REQUIRE(writeSavedStart(folder, older, error));
    REQUIRE(writeSavedStart(folder, start, error));
    REQUIRE(writeSavedStart(folder, sameSecond, error));
    REQUIRE(writeSavedStart(folder, last, error));
    REQUIRE(writeSavedStart(folder, last, error));
    const std::string whole = savedStartText(start);
    const auto put = [&folder](const char *pName, const std::string &text)
    { std::ofstream(folder / pName, std::ios::binary) << text; };
    put("cut.yml", whole.substr(0, whole.size() / 3));
    put("empty.yml", "");
    put("list.yml", "[1, 2]");
    put("later.yml", "format: 2\n");
    put("notes.txt", whole);
    const std::vector<SavedStart> starts = readSavedStarts(folder);
    REQUIRE_EQ(starts.size(), 4u);
    CHECK(starts[0].isLast());
    CHECK_EQ(starts[3].name, "Older");
    CHECK(starts[1].path != starts[2].path);

    // Values outside their range are refused, never clamped into something else.
    for (const auto &[from, to] : std::vector<std::pair<std::string, std::string>>{
             {"difficulty: nightmare", "difficulty: gentle"}, {"density: 3", "density: 300"},
             {"density: 3", "density: 9"}, {"might: 16", "might: 1600"}, {"lone_hero: false", "lone_hero: maybe"},
             {"lone_hero: false", "lone_hero: true"}, {"options:", "opinions:"},
             {"- name: \"true\"", "- name: \"\""}})
    {
        CAPTURE(to);
        std::string text = whole;
        const size_t at = text.find(from);
        REQUIRE(at != std::string::npos);
        text.replace(at, from.size(), to);
        CHECK_FALSE(parseSavedStart(text, error));
    }

    std::filesystem::remove_all(folder);
}
