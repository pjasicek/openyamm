#include "doctest/doctest.h"

#include "engine/TextTable.h"
#include "game/coop/CoopCharacter.h"
#include "game/gameplay/GameplayActorAiTypes.h"
#include "game/gameplay/GameplayActorService.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/gameplay/SummonerPetRules.h"
#include "game/gameplay/SummonerPetRuntime.h"
#include "game/maps/SaveGame.h"
#include "game/party/Party.h"
#include "game/party/SummonerPets.h"
#include "game/rules/ExperienceRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/MonsterInspect.h"
#include "game/rules/MonsterRules.h"
#include "game/rules/maw/MawRules.h"
#include "tests/PartySpellTestHarness.h"
#include "tests/RegressionGameData.h"
#include "tests/SummonerTestTables.h"
#include "tests/TestTempPath.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <functional>
#include <limits>
#include <optional>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

// The Summoner's pets (devdocs/plans/summoner_implementation/PHASE2_PETS.md): their numbers under Standard and MAW,
// the caps and dismissal, the party's commands, whom they fight (modes and the threat rule), the saved record and the
// experience of their kills.
namespace
{
using namespace OpenYAMM::Game;

const OpenYAMM::Tests::RegressionGameData &gameData()
{
    REQUIRE_MESSAGE(
        OpenYAMM::Tests::regressionGameDataLoaded(),
        OpenYAMM::Tests::regressionGameDataFailure().c_str());
    return OpenYAMM::Tests::regressionGameData();
}

// The monster rows with their stats (the regression data loads only the relations): the pools, the layer's Fiend
// rows among them, and Standard's anchor.
const MonsterTable &petMonsters()
{
    static const MonsterTable monsters = []()
    {
        MonsterTable table;
        REQUIRE(table.loadEntriesFromRows(OpenYAMM::Tests::summonerMonsterTableRows("monster_descriptors.txt")));
        REQUIRE(table.loadStatsFromRows(OpenYAMM::Tests::summonerMonsterTableRows("monster_data.txt")));
        return table;
    }();
    return monsters;
}

const SummonerPetTable &petTable()
{
    static const std::optional<SummonerPetTable> table = []()
    {
        const std::filesystem::path path =
            std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/layers/summoner/pets.yml";
        std::ifstream file(path);
        std::stringstream text;
        text << file.rdbuf();
        std::string error;
        std::optional<SummonerPetTable> parsed = SummonerPetTable::parse(text.str(), error);
        REQUIRE_MESSAGE(parsed.has_value(), error);
        return parsed;
    }();
    return *table;
}

constexpr std::array<int, 5> Levels = {1, 20, 50, 100, 200};
constexpr std::array<SkillMastery, 4> Masteries = {
    SkillMastery::Normal, SkillMastery::Expert, SkillMastery::Master, SkillMastery::Grandmaster};

PetScalingInput scalingInput(bool maw, int level, SkillMastery mastery, int stat, SummonedPetKind kind,
    const SummonedPetAnchor &anchor)
{
    PetScalingInput input;
    input.maw = maw;
    input.summonerLevel = level;
    input.skillLevel = std::max(1, level / 4);
    input.mastery = mastery;
    input.intellect = stat;
    input.personality = stat;
    input.kind = kind;
    input.anchor = anchor;
    return input;
}

// Numbers grow with the summoner's level, mastery and stats; a Beast has more HP and armour than a Fiend, a Fiend hits
// harder.
void checkScaling(bool maw, const std::function<SummonedPetAnchor(int)> &anchorAt)
{
    const SummonerPetTable &table = petTable();

    for (const SummonedPetKind kind : {SummonedPetKind::Beast, SummonedPetKind::Fiend})
    {
        for (const SkillMastery mastery : Masteries)
        {
            PetNumbers previous = {};

            for (const int level : Levels)
            {
                CAPTURE(maw);
                CAPTURE(int(kind));
                CAPTURE(int(mastery));
                CAPTURE(level);
                const PetNumbers numbers =
                    computePetNumbers(table, scalingInput(maw, level, mastery, 30, kind, anchorAt(level)));
                CHECK_GE(numbers.maxHp, 1);
                CHECK_GE(numbers.damage, 1);
                CHECK_GE(numbers.armorClass, 0);
                CHECK_GE(numbers.maxHp, previous.maxHp);
                CHECK_GE(numbers.damage, previous.damage);
                previous = numbers;
            }
        }

        // By mastery and by stats at level 50.
        const SummonedPetAnchor anchor = anchorAt(50);
        PetNumbers previous = {};

        for (const SkillMastery mastery : Masteries)
        {
            const PetNumbers numbers = computePetNumbers(table, scalingInput(maw, 50, mastery, 30, kind, anchor));
            CHECK_GT(numbers.maxHp, previous.maxHp);
            CHECK_GE(numbers.damage, previous.damage);
            previous = numbers;
        }

        const PetNumbers weak = computePetNumbers(table, scalingInput(maw, 50, SkillMastery::Master, 10, kind, anchor));
        const PetNumbers strong =
            computePetNumbers(table, scalingInput(maw, 50, SkillMastery::Master, 300, kind, anchor));
        CHECK_GT(strong.maxHp, weak.maxHp);
        CHECK_GT(strong.damage, weak.damage);

        // A Grandmaster's pair: each at the pair share.
        PetScalingInput pairInput = scalingInput(maw, 50, SkillMastery::Grandmaster, 30, kind, anchor);
        const PetNumbers single = computePetNumbers(table, pairInput);
        pairInput.pair = true;
        const PetNumbers pair = computePetNumbers(table, pairInput);
        CHECK_LT(pair.maxHp, single.maxHp);
        CHECK_EQ(pair.maxHp, doctest::Approx(single.maxHp * table.grandmasterPairShare).epsilon(0.02));
    }

    const SummonedPetAnchor anchor = anchorAt(50);
    const PetNumbers beast =
        computePetNumbers(table, scalingInput(maw, 50, SkillMastery::Master, 30, SummonedPetKind::Beast, anchor));
    const PetNumbers fiend =
        computePetNumbers(table, scalingInput(maw, 50, SkillMastery::Master, 30, SummonedPetKind::Fiend, anchor));
    CHECK_GT(beast.maxHp, fiend.maxHp);
    CHECK_GT(beast.armorClass, fiend.armorClass);
    CHECK_GT(fiend.damage, beast.damage);
}

// A party of one Summoner with Summoning at `mastery`, under `pRules` (Standard without).
Party summonerParty(SkillMastery mastery, const GameRules *pRules = nullptr)
{
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData());
    party.setRules(pRules);
    party.setSummonerPetTable(&petTable());
    Character &member = *party.member(0);
    member.className = "Summoner";
    member.level = 30;
    member.intellect = 40;
    member.personality = 30;
    member.maxSpellPoints = 200;
    member.spellPoints = 200;
    member.skills["Summoning"] = CharacterSkill{.name = "Summoning", .level = 10, .mastery = mastery};
    return party;
}

std::vector<SummonedPetKind> petKinds(const Party &party)
{
    std::vector<SummonedPetKind> kinds;

    for (const SummonedPet &pet : party.summonedPets())
    {
        kinds.push_back(pet.kind);
    }

    return kinds;
}
}

TEST_CASE("pet damage feedback skips unrelated fights and fully warded hits")
{
    std::vector<GameplayCombatFeedbackEvent> events;
    recordPetDamage(events, false, SummonedPetKind::None, {.bodyDamage = 10}, 20, {});
    recordPetDamage(events, false, SummonedPetKind::Beast, {.absorbed = true}, 20, {});
    CHECK(events.empty());
    recordPetDamage(events, true, SummonedPetKind::None, {.shieldDamage = 8.0f}, 20, {.actorIndex = 5});
    recordPetDamage(events, false, SummonedPetKind::Fiend, {.bodyDamage = 20}, 20, {.actorIndex = 6});
    REQUIRE(events.size() == 2);
    CHECK(events[0].actorIndex == 5);
    CHECK(events[0].petDamage == GameplayCombatFeedbackEvent::PetDamage::Dealt);
    CHECK(events[0].shieldDamage == 8);
    CHECK(events[1].actorIndex == 6);
    CHECK(events[1].petDamage == GameplayCombatFeedbackEvent::PetDamage::Taken);
    CHECK(events[1].damage == 20);
    CHECK(events[1].killed);
    CHECK_FALSE(events[1].critical);
}

TEST_CASE("inspecting a pet reveals every section without Identify Monster")
{
    Party party = summonerParty(SkillMastery::Normal);
    CHECK_FALSE(actorInspectReveal(&party, 200, SummonedPetKind::None).identified());
    for (SummonedPetKind kind : {SummonedPetKind::Beast, SummonedPetKind::Fiend,
        SummonedPetKind::Swarm, SummonedPetKind::Champion})
    {
        const IdentifyMonsterReveal reveal = actorInspectReveal(&party, 200, kind);
        CHECK(reveal.identified());
        CHECK(reveal.attackAndDamage);
        CHECK(reveal.spellsAndEffects);
        CHECK(reveal.resistances);
    }
}

TEST_CASE("pets.yml: the pools, the shares and the rulesets' rows")
{
    const SummonerPetTable &table = petTable();
    CHECK_EQ(table.poolMonster(SummonedPetKind::Beast, SkillMastery::Normal), 85);
    CHECK_EQ(table.poolMonster(SummonedPetKind::Beast, SkillMastery::Grandmaster), 80);
    CHECK_EQ(table.poolMonster(SummonedPetKind::Fiend, SkillMastery::Normal), 0);
    CHECK_EQ(table.poolMonster(SummonedPetKind::Fiend, SkillMastery::Expert), 952);
    CHECK_EQ(table.poolMonster(SummonedPetKind::Fiend, SkillMastery::Master), 955);
    CHECK_EQ(table.poolMonster(SummonedPetKind::Fiend, SkillMastery::Grandmaster), 957);
    CHECK_EQ(table.rulesetRow("standard").reservePercent, 0.0);
    CHECK_GT(table.rulesetRow("maw").reservePercent, 0.0);
    CHECK_GT(table.rulesetRow("standard").cooldownSeconds, 0.0f);
    // MAW scales its pets further (phase 7): a skill percent of its own and a share falling with the level. Standard
    // keeps its skill percent and scales past level 30 (calibration v2: the median monster outgrows a Grandmaster's
    // own defence there) and below level 10, where its anchor stays level 10's.
    const SummonerPetRulesetRow &standardRow = table.rulesetRow("standard");
    const SummonerPetRulesetRow &mawRow = table.rulesetRow("maw");
    CHECK_FALSE(standardRow.skillPercent.has_value());
    CHECK_EQ(standardRow.hpScale, 1.0);
    CHECK_EQ(standardRow.levelFactor(10), 1.0);
    CHECK_EQ(standardRow.levelFactor(30), 1.0);
    CHECK_LT(standardRow.levelFactor(60), 1.0);
    CHECK_EQ(standardRow.levelFactor(300), doctest::Approx(standardRow.levelFactor(60)));
    REQUIRE(mawRow.skillPercent.has_value());
    CHECK_LT(*mawRow.skillPercent, table.skillPercent);
    CHECK_GT(mawRow.levelFactor(10), mawRow.levelFactor(50));
    CHECK_GT(mawRow.levelFactor(50), mawRow.levelFactor(200));
    CHECK_GT(mawRow.levelFactor(200), mawRow.levelFactor(500));
    CHECK_EQ(mawRow.levelFactor(500), doctest::Approx(mawRow.levelFactor(900)));
    // Below level 10 both rows taper up (2026-12-12: a level-1 pet was too weak; the pets still never weaken).
    CHECK_GT(mawRow.levelFactor(1), mawRow.levelFactor(10));
    CHECK_LT(standardRow.levelFactor(1), standardRow.levelFactor(10));
    CHECK_EQ(standardRow.anchorMinLevel, 10);
    // Defend fights what is near the party, indoors as outdoors (the user, 2026-12-12); Aggressive goes out to the
    // party's yellow alert, on its own leash.
    CHECK_EQ(table.engageRadiusIndoor, doctest::Approx(1536.0f));
    CHECK_EQ(table.engageRadiusOutdoor, doctest::Approx(1536.0f));
    CHECK_EQ(table.guardRadiusIndoor, doctest::Approx(1536.0f));
    CHECK_EQ(table.guardRadiusOutdoor, doctest::Approx(1536.0f));
    CHECK_EQ(table.leashIndoor, doctest::Approx(2048.0f));
    CHECK_EQ(table.leashOutdoor, doctest::Approx(2048.0f));
    CHECK_EQ(table.aggressiveEngageRadiusIndoor, doctest::Approx(5120.0f));
    CHECK_EQ(table.aggressiveEngageRadiusOutdoor, doctest::Approx(5120.0f));
    CHECK_EQ(table.aggressiveLeashIndoor, doctest::Approx(5632.0f));
    CHECK_EQ(table.aggressiveLeashOutdoor, doctest::Approx(5632.0f));
    CHECK_EQ(std::string(petModeName(PetMode::Aggressive)), "aggressive");
    CHECK_EQ(summonerPetCap(SkillMastery::Normal), 1u);
    CHECK_EQ(summonerPetCap(SkillMastery::Expert), 2u);
    CHECK_EQ(summonerPetCap(SkillMastery::Master), 2u);
    CHECK_EQ(summonerPetCap(SkillMastery::Grandmaster), 2u);
    CHECK_EQ(summonedPetKindForSpell(144), SummonedPetKind::Beast);
    CHECK_EQ(summonedPetKindForSpell(147), SummonedPetKind::Fiend);
    CHECK_EQ(summonedPetKindForSpell(145), SummonedPetKind::None);
}

TEST_CASE("pet numbers under Standard grow with level, mastery and stats")
{
    const MonsterTable &monsters = petMonsters();
    const SummonerPetTable &table = petTable();
    REQUIRE_FALSE(monsters.statsEntries().empty());

    for (const int level : Levels)
    {
        const SummonedPetAnchor anchor = table.standardAnchor(monsters, level);
        CAPTURE(level);
        CHECK_GT(anchor.hp, 0.0);
        CHECK_GT(anchor.damage, 0.0);
    }

    checkScaling(false, [&](int level) { return table.standardAnchor(monsters, level); });

    // The formula itself, on an anchor of round numbers: share x anchor x mastery step x skill x stats.
    PetScalingInput input;
    input.summonerLevel = 20;
    input.skillLevel = 10;
    input.mastery = SkillMastery::Master;
    input.kind = SummonedPetKind::Beast;
    input.anchor = SummonedPetAnchor{.hp = 100.0, .damage = 10.0, .armorClass = 20.0};
    input.intellect = 13;
    input.personality = 13;
    const PetNumbers numbers = computePetNumbers(table, input);
    const double skill = 1.0 + table.skillPercent / 100.0 * 10;
    CHECK_EQ(numbers.maxHp, int(std::lround(3.2 * 100.0 * table.masteryStep[2] * skill * 1.26)));
    CHECK_EQ(numbers.armorClass, int(std::lround(20.0 * table.masteryStep[2] * skill * 1.26)));
}

TEST_CASE("both mental stats strengthen the whole pet, with diminishing returns and capped protection")
{
    const SummonerPetTable &table = petTable();
    const MonsterTable &monsters = petMonsters();
    for (const bool maw : {false, true})
    {
        CHECK_EQ(petStatFactor(table, maw, 0, 50), doctest::Approx(1.5));
        CHECK_EQ(petStatFactor(table, maw, 25, 25), doctest::Approx(1.5));
        CHECK_EQ(petStatFactor(table, maw, 150, 0), doctest::Approx(1.8));
        CHECK_LT(petStatFactor(table, maw, 200, 0), 1.95);
        PetScalingInput input = scalingInput(maw, 60, SkillMastery::Grandmaster, 10,
            SummonedPetKind::Beast, {1000, 100, 1000});
        const PetNumbers base = computePetNumbers(table, input);
        input.personality = 140;
        const PetNumbers strong = computePetNumbers(table, input);
        CHECK_GT(strong.maxHp, base.maxHp);
        CHECK_GT(strong.damage, base.damage);
        CHECK_GT(strong.armorClass, base.armorClass);
        CHECK_GT(strong.regenPerSecond, base.regenPerSecond);
        CHECK_EQ(strong.protectionPercent, 90);
        std::swap(input.intellect, input.personality);
        CHECK_EQ(computePetNumbers(table, input).damage, strong.damage);
        CHECK_EQ(computePetNumbers(table, input).maxHp, strong.maxHp);
    }

    PetScalingInput late = scalingInput(false, 60, SkillMastery::Grandmaster, 30, SummonedPetKind::Beast,
        table.standardAnchor(monsters, 60));
    const PetNumbers elemental = computePetNumbers(table, late);
    late.timed = true;
    CHECK_EQ(computePetNumbers(table, late).damage, elemental.damage);
    CHECK_EQ(computePetNumbers(table, late).maxHp, elemental.maxHp);
}

TEST_CASE("a ruleset's level scale: log-log between its points, flat past the ends")
{
    SummonerPetRulesetRow row;
    CHECK_EQ(row.levelFactor(50), 1.0);
    row.levelScale = {{10, 1.0}, {100, 0.1}};
    CHECK_EQ(row.levelFactor(1), doctest::Approx(1.0));
    CHECK_EQ(row.levelFactor(10), doctest::Approx(1.0));
    CHECK_EQ(row.levelFactor(100), doctest::Approx(0.1));
    CHECK_EQ(row.levelFactor(1000), doctest::Approx(0.1));
    CHECK_EQ(row.levelFactor(31), doctest::Approx(std::pow(0.1, std::log10(3.1))));
}

TEST_CASE("pet numbers under MAW grow with level, mastery and stats")
{
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const MonsterRules &monsters = maw.gameRules().monsters;
    CHECK_EQ(monsters.petRulesetRow(), "maw");
    checkScaling(true, [&](int level) { return monsters.petAnchor(level, 4).value(); });

    // The formula with MAW's row: share x the row's scale x anchor x mastery step x level scale x skill (the row's
    // percent) x (1 + stat / stat_divisor).
    const SummonerPetTable &table = petTable();
    const SummonerPetRulesetRow &row = table.rulesetRow("maw");
    PetScalingInput input = scalingInput(true, 120, SkillMastery::Master, 400, SummonedPetKind::Beast,
        SummonedPetAnchor{.hp = 10000.0, .damage = 1000.0, .armorClass = 300.0});
    input.skillLevel = 30;
    const PetNumbers numbers = computePetNumbers(table, input);
    const double step = table.masteryStep[2] * row.levelFactor(120);
    const double skill = 1.0 + row.skillPercent.value_or(table.skillPercent) / 100.0 * 30;
    const double stat = 1.8 + 650 / table.statDivisor;
    CHECK_EQ(numbers.maxHp, int(std::lround(3.2 * row.hpScale * 10000.0 * step * skill * stat)));
    CHECK_EQ(numbers.damage, int(std::lround(0.28 * row.damageScale * 1000.0 * step * skill * stat)));
    CHECK_EQ(numbers.armorClass, int(std::lround(1.0 * row.armorScale * 300.0 * step * skill * stat)));
    // Standard has no anchor of its own: the monster table's.
    const GameRules &standard = standardGameRules();
    CHECK_FALSE(standard.monsters.petAnchor(50, 4).has_value());
    CHECK_EQ(standard.monsters.petRulesetRow(), "standard");
}

TEST_CASE("Expert keeps a Beast and Fiend, and a living pet cannot be refreshed by resummoning")
{
    const MonsterTable &monsters = petMonsters();

    // Novice: a Beast; no Fiend (Expert and above).
    Party novice = summonerParty(SkillMastery::Normal);
    CHECK(summonPet(novice, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Normal, monsters).summoned);
    const PetSummonResult noFiend =
        summonPet(novice, 0, LocalPlayer, SummonedPetKind::Fiend, SkillMastery::Normal, monsters);
    CHECK_FALSE(noFiend.summoned);
    CHECK_FALSE(noFiend.refusal.empty());
    REQUIRE_EQ(novice.summonedPets().size(), 1u);
    CHECK_EQ(novice.summonedPets()[0].monsterId, 85);
    CHECK_EQ(novice.summonedPets()[0].currentHp, novice.summonedPets()[0].maxHp);

    novice.summonedPets()[0].currentHp = 1;
    CHECK_FALSE(summonPet(novice, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Normal, monsters).summoned);
    CHECK_EQ(novice.summonedPets()[0].currentHp, 1);

    // Expert keeps both kinds.
    Party expert = summonerParty(SkillMastery::Expert);
    REQUIRE(summonPet(expert, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Expert, monsters).summoned);
    REQUIRE(summonPet(expert, 0, LocalPlayer, SummonedPetKind::Fiend, SkillMastery::Expert, monsters).summoned);
    REQUIRE_EQ(expert.summonedPets().size(), 2u);
    CHECK_EQ(expert.summonedPets()[0].monsterId, 949);
    CHECK_EQ(expert.summonedPets()[1].monsterId, 952);

    // Grandmaster also keeps both when a third cast is refused.
    Party grandmaster = summonerParty(SkillMastery::Grandmaster);
    REQUIRE(summonPet(grandmaster, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Grandmaster, monsters)
                .summoned);
    const int singleHp = grandmaster.summonedPets()[0].maxHp;
    REQUIRE(summonPet(grandmaster, 0, LocalPlayer, SummonedPetKind::Fiend, SkillMastery::Grandmaster, monsters)
                .summoned);
    CHECK_EQ(petKinds(grandmaster), (std::vector<SummonedPetKind>{SummonedPetKind::Beast, SummonedPetKind::Fiend}));
    // The pair shares its strength.
    CHECK_LT(grandmaster.summonedPets()[0].maxHp, singleHp);
    CHECK_FALSE(canSummonPet(grandmaster, 0, SkillMastery::Grandmaster, SummonedPetKind::Beast, false));
    CHECK_FALSE(canSummonPet(grandmaster, 0, SkillMastery::Grandmaster, SummonedPetKind::Fiend, false));
    CHECK_EQ(memberPetCount(grandmaster, 0), 2u);

    // The commands act on every pet of the party: modes, Attack within the leash, Recall with its cooldown.
    CHECK_EQ(grandmaster.petMode(), PetMode::Defend);
    CHECK_EQ(applyPetCommand(grandmaster, PetCommand::Stay, std::nullopt, false), "Pets: Stay");
    CHECK_EQ(grandmaster.petMode(), PetMode::Stay);
    CHECK_EQ(applyPetCommand(grandmaster, PetCommand::Attack, std::nullopt, false), "No target for your pets");
    CHECK_EQ(applyPetCommand(grandmaster, PetCommand::Attack, PetAttackTarget{77, 3000.0f}, false),
        "Too far for your pets");
    CHECK_EQ(applyPetCommand(grandmaster, PetCommand::Attack, PetAttackTarget{77, 2100.0f}, true),
        "Too far for your pets");
    // Never at a monster at peace with the party (a peasant, a guard): the pets start no fight.
    CHECK_EQ(applyPetCommand(grandmaster, PetCommand::Attack, PetAttackTarget{78, 100.0f, true, false}, false),
        "Your pets fight only enemies");
    CHECK_EQ(grandmaster.petAttackActorId(), 0u);
    CHECK_EQ(applyPetCommand(grandmaster, PetCommand::Attack, PetAttackTarget{77, 1800.0f}, false), "Pets: Attack");
    CHECK_EQ(grandmaster.petAttackActorId(), 77u);
    CHECK_EQ(grandmaster.petMode(), PetMode::Stay);
    CHECK_EQ(applyPetCommand(grandmaster, PetCommand::Recall, std::nullopt, false), "Pets: Recall");
    CHECK_EQ(grandmaster.petAttackActorId(), 0u);
    CHECK(grandmaster.summonedPets()[0].recallRequested);
    CHECK(grandmaster.summonedPets()[1].recallRequested);
    CHECK_EQ(grandmaster.petRecallCooldownSeconds(), doctest::Approx(petTable().recallCooldownSeconds));
    CHECK_EQ(applyPetCommand(grandmaster, PetCommand::Recall, std::nullopt, false), "Recall ready in 15 s");
    CHECK_EQ(applyPetCommand(grandmaster, PetCommand::Follow, std::nullopt, false), "Pets: Follow");
    CHECK_EQ(grandmaster.petMode(), PetMode::Follow);
    CHECK_EQ(applyPetCommand(grandmaster, PetCommand::Defend, std::nullopt, false), "Pets: Defend");
    Party none = summonerParty(SkillMastery::Normal);
    CHECK_EQ(applyPetCommand(none, PetCommand::Recall, std::nullopt, false), "No pets");
    CHECK_EQ(applyPetCommand(none, PetCommand::Defend, std::nullopt, false), "No pets");

    // A rest heals them.
    grandmaster.summonedPets()[0].currentHp = 1;
    grandmaster.healSummonedPets();
    CHECK_EQ(grandmaster.summonedPets()[0].currentHp, grandmaster.summonedPets()[0].maxHp);
    CHECK(grandmaster.summonedPets()[0].hpToBody);
}

TEST_CASE("MAW: a pet holds a share of its summoner's spell points; a summoner who cannot hold it is refused")
{
    const MonsterTable &monsters = petMonsters();
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    Party party = summonerParty(SkillMastery::Grandmaster, &maw.gameRules());
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Grandmaster, monsters).summoned);
    const double share = petTable().rulesetRow("maw").reservePercent;
    CHECK_EQ(party.summonedPets()[0].reservedPercent, doctest::Approx(share));
    CHECK_GT(party.rules().spells.reservedSpellPoints(party, 0), 0);
    CHECK_EQ(party.member(0)->spellPoints, party.reachableMaximumSpellPoints(0));
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Fiend, SkillMastery::Grandmaster, monsters).summoned);
    const int twoPets = party.rules().spells.reservedSpellPoints(party, 0);
    CHECK_GT(twoPets, 0);
    CHECK_EQ(party.member(0)->spellPoints, party.reachableMaximumSpellPoints(0));
    // MAW gives the pet the summoner's level.
    CHECK_EQ(party.summonedPets()[0].level, 30);
}

TEST_CASE("MAW: several Summoners share one Summoner's pets and a part; the Fiend hits by MAW's own share")
{
    const SummonerPetTable &table = petTable();
    const SummonerPetRulesetRow &standardRow = table.rulesetRow("standard");
    const SummonerPetRulesetRow &mawRow = table.rulesetRow("maw");
    // Standard has no stacking rule; MAW's extra Summoners add a share each, the same for every one of them.
    CHECK_EQ(standardRow.summonerShare(3), 1.0);
    REQUIRE_LT(mawRow.extraSummonerShare, 1.0);
    CHECK_EQ(mawRow.summonerShare(1), 1.0);
    CHECK_EQ(mawRow.summonerShare(2), doctest::Approx((1.0 + mawRow.extraSummonerShare) / 2.0));
    CHECK_EQ(mawRow.summonerShare(3), doctest::Approx((1.0 + 2.0 * mawRow.extraSummonerShare) / 3.0));
    CHECK_LT(mawRow.summonerShare(3), mawRow.summonerShare(2));
    PetScalingInput input = scalingInput(true, 120, SkillMastery::Master, 400, SummonedPetKind::Beast,
        SummonedPetAnchor{.hp = 10000.0, .damage = 1000.0, .armorClass = 300.0});
    const PetNumbers alone = computePetNumbers(table, input);
    input.summoners = 2;
    const PetNumbers two = computePetNumbers(table, input);
    CHECK_EQ(two.maxHp, doctest::Approx(alone.maxHp * mawRow.summonerShare(2)).epsilon(0.01));
    CHECK_EQ(two.damage, doctest::Approx(alone.damage * mawRow.summonerShare(2)).epsilon(0.01));
    CHECK_EQ(two.armorClass, alone.armorClass);

    // MAW's Fiend: kind_damage_share in place of the kind's (shared with Standard); the Beast keeps its own.
    const SummonerPetKindRow *pBeast = table.kindRow(SummonedPetKind::Beast);
    const SummonerPetKindRow *pFiend = table.kindRow(SummonedPetKind::Fiend);
    REQUIRE(pBeast != nullptr);
    REQUIRE(pFiend != nullptr);
    REQUIRE(mawRow.fiendDamageShare.has_value());
    CHECK_LT(*mawRow.fiendDamageShare, pFiend->damageShare);
    CHECK_EQ(mawRow.damageShare(*pFiend), *mawRow.fiendDamageShare);
    CHECK_EQ(mawRow.damageShare(*pBeast), pBeast->damageShare);
    CHECK_EQ(standardRow.damageShare(*pFiend), pFiend->damageShare);

    // In a game: a second member who knows Summoning shrinks the first one's Beast; under Standard nothing changes.
    const MonsterTable &monsters = petMonsters();
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const auto beastHp = [&](const GameRules *pRules, bool secondSummoner)
    {
        Party party = summonerParty(SkillMastery::Master, pRules);
        if (secondSummoner)
        {
            party.member(1)->skills["Summoning"] =
                CharacterSkill{.name = "Summoning", .level = 4, .mastery = SkillMastery::Normal};
        }
        REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Master, monsters).summoned);
        return party.summonedPets()[0].maxHp;
    };
    CHECK_EQ(beastHp(&maw.gameRules(), true),
        doctest::Approx(beastHp(&maw.gameRules(), false) * mawRow.summonerShare(2)).epsilon(0.02));
    CHECK_EQ(beastHp(nullptr, true), beastHp(nullptr, false));
}

TEST_CASE("a pet's body: its summoner's level for the armour roll and its mastery's resistances, in both rulesets")
{
    // pets.yml: the bonus by Summoning mastery; MAW's row its own (a MAW point is worth about half a Standard one).
    const SummonerPetTable &table = petTable();
    CHECK_EQ(table.resistanceBonus("standard", SkillMastery::None), 0);
    CHECK_EQ(table.resistanceBonus("standard", SkillMastery::Normal), table.masteryResistance[0]);
    CHECK_EQ(table.resistanceBonus("standard", SkillMastery::Grandmaster), table.masteryResistance[3]);
    REQUIRE(table.rulesetRow("maw").masteryResistance.has_value());
    CHECK_EQ(table.resistanceBonus("maw", SkillMastery::Grandmaster), (*table.rulesetRow("maw").masteryResistance)[3]);
    int previous = -1;

    for (const SkillMastery mastery : Masteries)
    {
        CAPTURE(int(mastery));
        const int standardBonus = table.resistanceBonus("standard", mastery);
        const int mawBonus = table.resistanceBonus("maw", mastery);
        CHECK_GT(standardBonus, previous);
        CHECK_GE(mawBonus, standardBonus);
        // Never near immunity on a row without the resistance.
        CHECK_LT(mawBonus, 100);
        previous = standardBonus;
    }

    // Added to the row's resistance, never up to immunity; an immune row stays immune.
    CHECK_EQ(petBodyResistance(0, 30), 30);
    CHECK_EQ(petBodyResistance(25, 0), 25);
    CHECK_EQ(petBodyResistance(180, 30), 199);
    CHECK_EQ(petBodyResistance(200, 30), 200);
    // By damage type: Energy and Irresistible take no bonus.
    const PetBodyNumbers body{.maxHp = 100, .level = 40, .resistanceBonus = 30};
    CHECK_EQ(petBodyResistance(10, body, CombatDamageType::Fire), 40);
    CHECK_EQ(petBodyResistance(10, body, CombatDamageType::Physical), 40);
    CHECK_EQ(petBodyResistance(0, body, CombatDamageType::Energy), 0);
    CHECK_EQ(petBodyResistance(0, body, CombatDamageType::Irresistible), 0);

    // A monster's armour roll on a pet's body uses its summoner's level; on any other actor the monster's own.
    CHECK_EQ(petArmorRollLevel(PetBodyNumbers{.maxHp = 100, .level = 40}, 5), 40);
    CHECK_EQ(petArmorRollLevel(PetBodyNumbers{}, 5), 5);

    // The body's numbers: the summoner's level in both rulesets; MAW also fights it by its level (its actor facts).
    const MonsterTable &monsters = petMonsters();
    Party standard = summonerParty(SkillMastery::Grandmaster);
    REQUIRE(summonPet(standard, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Grandmaster, monsters).summoned);
    const PetBodyNumbers standardBody = petBodyNumbers(standard, standard.summonedPets()[0]);
    CHECK_EQ(standardBody.level, 30);
    CHECK_EQ(standardBody.resistanceBonus, table.resistanceBonus("standard", SkillMastery::Grandmaster));
    CHECK_FALSE(standardBody.setsRulesetFacts);
    CHECK(standardBody.meleeAlwaysHits);
    CHECK_EQ(standardBody.maxHp, standard.summonedPets()[0].maxHp);
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    Party mawParty = summonerParty(SkillMastery::Expert, &maw.gameRules());
    REQUIRE(summonPet(mawParty, 0, LocalPlayer, SummonedPetKind::Fiend, SkillMastery::Expert, monsters).summoned);
    const PetBodyNumbers mawBody = petBodyNumbers(mawParty, mawParty.summonedPets()[0]);
    CHECK_EQ(mawBody.level, 30);
    CHECK_EQ(mawBody.resistanceBonus, table.resistanceBonus("maw", SkillMastery::Expert));
    CHECK(mawBody.setsRulesetFacts);
    CHECK_FALSE(mawBody.meleeAlwaysHits);
}

TEST_CASE("Summoner pets share active party and owner buffs without changing their base stats")
{
    Party party = summonerParty(SkillMastery::Expert);
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Expert, petMonsters()).summoned);
    SummonedPet &pet = party.summonedPets().front();
    pet.bodyActorId = 501;
    const PetBodyNumbers base = petBodyNumbers(party, pet);
    const double regen = pet.regenPerSecond;
    const int hit = summonerPetHitDamage(party, 600, 501, 1000);

    party.applyPartyBuff(PartyBuffId::Heroism, 60, 12, 51, 5, SkillMastery::Expert, 1);
    party.applyPartyBuff(PartyBuffId::FireResistance, 60, 20, 3, 5, SkillMastery::Expert, 1);
    party.applyCharacterBuff(1, CharacterBuffId::Stoneskin, 60, 99, 38, 5, SkillMastery::Expert, 1);
    CHECK_EQ(petBodyNumbers(party, pet).armorClass, base.armorClass);
    party.applyCharacterBuff(0, CharacterBuffId::Stoneskin, 60, 18, 38, 5, SkillMastery::Expert, 0);
    party.applyCharacterBuff(0, CharacterBuffId::Haste, 60, 0, 5, 5, SkillMastery::Expert, 0);
    party.applyCharacterBuff(0, CharacterBuffId::Shield, 60, 0, 17, 5, SkillMastery::Expert, 0);
    party.applyCharacterBuff(0, CharacterBuffId::Regeneration, 60, 4, 71, 5, SkillMastery::Expert, 0);
    REQUIRE(computeSummonedPetNumbers(party, 0, petMonsters(), false, pet));
    const PetBodyNumbers buffed = petBodyNumbers(party, pet);
    CHECK_EQ(buffed.damage, base.damage + 12);
    CHECK_EQ(buffed.armorClass, base.armorClass + 18);
    CHECK_EQ(petBodyResistance(0, buffed, CombatDamageType::Fire), base.resistanceBonus + 20);
    CHECK_EQ(petBodyResistance(0, buffed, CombatDamageType::Water), base.resistanceBonus);
    CHECK_EQ(pet.regenPerSecond, doctest::Approx(regen + 2));
    CHECK_EQ(summonerPetHitDamage(party, 600, 501, 1000, CombatDamageType::Physical, true), hit / 2);
    CHECK_EQ(summonerPetHitDamage(party, 600, 501, 1000), hit);
    CHECK_EQ(summonerPetHitDamage(party, 600, 501, 1000, CombatDamageType::Fire, true), hit);
    const float haste = party.rules().spells.petBuffs(party, 0, pet.maxHp).haste;
    CHECK_EQ(haste, 1.5f);
    GameplayActorSpellEffectState effects;
    effects.hasteRemainingSeconds = 10;
    CHECK_EQ(GameplayActorService{}.effectiveRecoveryProgressMultiplier(effects, haste), 1.5f);

    party.advanceTimedStates(61);
    REQUIRE(computeSummonedPetNumbers(party, 0, petMonsters(), false, pet));
    CHECK(petBodyNumbers(party, pet) == base);
    CHECK_EQ(pet.regenPerSecond, regen);
    CHECK_EQ(summonerPetHitDamage(party, 600, 501, 1000, CombatDamageType::Physical, true), hit);
}

TEST_CASE("Summoner pets inherit MAW auras on summon and lose them on release")
{
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    Party party = summonerParty(SkillMastery::Expert, &maw.gameRules());
    const SpellRules &spells = party.rules().spells;
    for (uint32_t spell : {51, 71, 85, 86})
    {
        REQUIRE(spells.castSourceBuff(party, spell, BuffSource::Temple));
    }
    spells.updateAuras(party, 0.5f);
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Expert, petMonsters()).summoned);
    SummonedPet &pet = party.summonedPets().front();
    pet.bodyActorId = 501;
    const PetBodyNumbers buffed = petBodyNumbers(party, pet);
    CHECK_GT(buffed.damage, pet.damage);
    CHECK_GT(buffed.armorClass, pet.armorClass);
    CHECK_GT(petBodyResistance(0, buffed, CombatDamageType::Air), buffed.resistanceBonus);
    CHECK_GT(spells.petBuffs(party, 0, pet.maxHp).haste, 1.0f);
    const double regen = pet.regenPerSecond;
    const int hit = summonerPetHitDamage(party, 600, 501, 1000);
    CHECK_LT(summonerPetHitDamage(party, 600, 501, 1000, CombatDamageType::Fire, true), hit);
    CHECK_EQ(summonerPetHitDamage(party, 600, 501, 1000, CombatDamageType::Physical, true), hit);

    spells.removeAllBuffs(party);
    spells.updateAuras(party, 0.5f);
    REQUIRE(computeSummonedPetNumbers(party, 0, petMonsters(), false, pet));
    const PetBodyNumbers base = petBodyNumbers(party, pet);
    CHECK_EQ(base.damage, pet.damage);
    CHECK_EQ(base.armorClass, pet.armorClass);
    CHECK_EQ(petBodyResistance(0, base, CombatDamageType::Air), base.resistanceBonus);
    CHECK_LT(pet.regenPerSecond, regen);
    CHECK_EQ(spells.petBuffs(party, 0, pet.maxHp).haste, 1.0f);
    CHECK_EQ(summonerPetHitDamage(party, 600, 501, 1000, CombatDamageType::Fire, true), hit);
}

TEST_CASE("Only pets fighting as Beasts skip the melee armour roll")
{
    CHECK_FALSE(PetBodyNumbers{}.meleeAlwaysHits);
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    Party party = summonerParty(SkillMastery::Grandmaster, &maw.gameRules());
    SummonedPet pet;
    pet.kind = SummonedPetKind::Beast;
    CHECK(petBodyNumbers(party, pet).meleeAlwaysHits);
    for (const SummonedPetKind kind : {SummonedPetKind::Swarm, SummonedPetKind::Champion})
    {
        pet.kind = kind;
        pet.role = SummonedPetKind::Beast;
        CHECK(petBodyNumbers(party, pet).meleeAlwaysHits);
        pet.role = SummonedPetKind::Fiend;
        CHECK_FALSE(petBodyNumbers(party, pet).meleeAlwaysHits);
    }
}

namespace
{
PetThreat threatAt(uint32_t actorId, float x, float y)
{
    PetThreat threat;
    threat.actorId = actorId;
    threat.x = x;
    threat.y = y;
    threat.aggressive = true;
    threat.visible = true;
    threat.fightsParty = true;
    threat.partyEdgeDistance = std::hypot(x, y);
    threat.petEdgeDistance = std::numeric_limits<float>::max();
    return threat;
}

uint32_t chosen(const PetActorOrders &orders, SummonedPetKind kind, const std::vector<PetThreat> &threats,
    float petX = 0.0f, float petY = 0.0f)
{
    bool ended = false;
    return choosePetTarget(orders, kind, petX, petY, 0, threats, ended);
}
}

TEST_CASE("Move To overrides formation for the trip and gives the interceptor priority")
{
    PetActorOrders orders;
    orders.stayX = 2700;
    const PetThreat archer = threatAt(1, 1300, 0);
    orders.assistActorId = archer.actorId;
    PetThreat blocker = threatAt(2, 2650, 0);
    blocker.aggressive = false;
    blocker.fightsParty = false;

    for (SummonedPetKind kind : {SummonedPetKind::Beast, SummonedPetKind::Fiend})
    {
        for (PetMode mode : {PetMode::Defend, PetMode::Aggressive, PetMode::Follow})
        {
            orders.mode = mode;
            orders.movingToPoint = true;
            orders.interceptedBy = 0;
            float x = 0;
            float y = 0;
            petHomePoint(orders, kind, {}, 32, x, y);
            CHECK_EQ(x, 2700);
            CHECK_EQ(chosen(orders, kind, {archer}, 350, 0), 0u);
            orders.movingToPoint = false;
            petHomePoint(orders, kind, {}, 32, x, y);
            CHECK_LT(x, 500);
            orders.interceptedBy = blocker.actorId;
            CHECK_EQ(chosen(orders, kind, {archer, blocker}, 2400, 0), mode == PetMode::Follow ? 0u : blocker.actorId);
            CHECK_EQ(chosen(orders, kind, {blocker}, 350, 0), 0u);
        }
    }
}

TEST_CASE("pet targets: the threat rule, the Beast's guard and the Fiend's range, Stay, Follow and Attack")
{
    PetActorOrders orders;
    orders.engageRadius = 1536.0f;
    orders.guardRadius = 768.0f;
    orders.leash = 2048.0f;
    orders.fiendRange = 1536.0f;
    const SummonedPetKind beast = SummonedPetKind::Beast;
    const SummonedPetKind fiend = SummonedPetKind::Fiend;

    // An idle monster beside the party is no threat; one that fights the party, seen within the radius, is.
    PetThreat idle = threatAt(1, 300.0f, 0.0f);
    idle.aggressive = false;
    CHECK_EQ(chosen(orders, beast, {idle}), 0u);
    CHECK_EQ(chosen(orders, fiend, {idle}), 0u);
    CHECK_EQ(chosen(orders, beast, {threatAt(1, 300.0f, 0.0f)}), 1u);

    // A chaser the party cannot see waits: the pets hold by the party.
    PetThreat hidden = threatAt(2, 600.0f, 0.0f);
    hidden.visible = false;
    CHECK_EQ(chosen(orders, beast, {hidden}), 0u);
    CHECK_EQ(chosen(orders, fiend, {hidden}), 0u);

    // Beyond the guard radius the Beast stays (even for a shooter); the Fiend shoots within its range only.
    PetThreat archer = threatAt(3, 1200.0f, 0.0f);
    archer.ranged = true;
    CHECK_EQ(chosen(orders, beast, {archer}), 0u);
    CHECK_EQ(chosen(orders, fiend, {archer}), 3u);
    CHECK_EQ(chosen(orders, fiend, {archer}, -600.0f, 0.0f), 0u);
    // Beyond the engage radius nothing is a threat, a monster on a pet neither.
    PetThreat onPet = threatAt(4, 1700.0f, 0.0f);
    onPet.fightsParty = false;
    onPet.attackingPet = true;
    onPet.petEdgeDistance = 50.0f;
    CHECK_EQ(chosen(orders, beast, {onPet}, 1650.0f, 0.0f), 0u);

    // A Fiend assists the party within its range and falls back to the closest threat.
    const PetThreat melee = threatAt(5, 100.0f, 0.0f);
    PetThreat nearShooter = threatAt(6, 600.0f, 0.0f);
    nearShooter.ranged = true;
    CHECK_EQ(chosen(orders, beast, {nearShooter, melee}), 5u);
    CHECK_EQ(chosen(orders, fiend, {melee, nearShooter}), 5u);
    orders.assistActorId = 6;
    CHECK_EQ(chosen(orders, fiend, {melee, nearShooter}), 6u);
    CHECK_EQ(chosen(orders, beast, {melee, nearShooter}), 5u);
    orders.assistActorId = 1;
    CHECK_EQ(chosen(orders, fiend, {melee, idle}), 1u);
    orders.assistActorId = 2;
    CHECK_EQ(chosen(orders, fiend, {melee, hidden}), 5u);
    orders.assistActorId = 0;

    // Follow: no one, even a monster that hits the party.
    orders.mode = PetMode::Follow;
    CHECK_EQ(chosen(orders, beast, {melee}), 0u);

    // Stay: around the stay point.
    orders.mode = PetMode::Stay;
    orders.stayX = 2000.0f;
    orders.stayY = 0.0f;
    CHECK_EQ(chosen(orders, beast, {melee}, 2000.0f, 0.0f), 0u);
    CHECK_EQ(chosen(orders, beast, {threatAt(7, 1500.0f, 0.0f)}, 2000.0f, 0.0f), 7u);

    // Attack: its actor even when idle, only it, and it ends past the leash or once gone.
    orders.mode = PetMode::Defend;
    orders.attackActorId = 1;
    bool ended = false;
    CHECK_EQ(choosePetTarget(orders, beast, 0.0f, 0.0f, 0, {idle, melee}, ended), 1u);
    CHECK_FALSE(ended);
    PetThreat far = idle;
    far.x = 2100.0f;
    CHECK_EQ(choosePetTarget(orders, beast, 0.0f, 0.0f, 0, {far, melee}, ended), 5u);
    CHECK(ended);
    CHECK_EQ(choosePetTarget(orders, beast, 0.0f, 0.0f, 0, {melee}, ended), 5u);
    CHECK(ended);
    // The Fiend keeps its place: it shoots the actor once in range.
    orders.attackActorId = 3;
    CHECK_EQ(choosePetTarget(orders, fiend, -600.0f, 0.0f, 0, {archer}, ended), 0u);
    CHECK_FALSE(ended);
    CHECK_EQ(choosePetTarget(orders, fiend, 0.0f, 0.0f, 0, {archer}, ended), 3u);

    // Home points: the Fiend behind, the Beast ahead and guard_angle aside (of the facing, or of the nearest threat),
    // Stay its point. A body of no radius stands at guard_distance (SummonerCommandTests: the radius and the view).
    orders.attackActorId = 0;
    orders.mode = PetMode::Defend;
    orders.ownerYawRadians = 0.0f;
    float x = 0.0f;
    float y = 0.0f;
    const float aside = orders.guardAngleDegrees * 3.14159265f / 180.0f;
    petHomePoint(orders, fiend, {}, 0.0f, x, y);
    CHECK_LT(x, 0.0f);
    petHomePoint(orders, beast, {}, 0.0f, x, y);
    CHECK_EQ(x, doctest::Approx(orders.guardDistance * std::cos(aside)));
    CHECK_EQ(y, doctest::Approx(orders.guardDistance * std::sin(aside)));
    petHomePoint(orders, beast, {threatAt(8, 0.0f, 500.0f)}, 0.0f, x, y);
    CHECK_EQ(y, doctest::Approx(orders.guardDistance * std::cos(aside)));
    orders.mode = PetMode::Stay;
    petHomePoint(orders, beast, {}, 0.0f, x, y);
    CHECK_EQ(x, doctest::Approx(orders.stayX));
    CHECK(petMayTarget(9, 9));
    CHECK_FALSE(petMayTarget(0, 0));
    CHECK_FALSE(petMayTarget(9, 8));
}

TEST_CASE("pet threats: a monster on a pet waives the party's sight only with a clear line to the pet")
{
    ActorAiFrameFacts facts;
    facts.deltaSeconds = 0.1f;
    ActorAiFacts pet;
    pet.actorIndex = 0;
    pet.actorId = 10;
    pet.pet = PetActorOrders{};
    ActorAiFacts monster;
    monster.actorIndex = 1;
    monster.actorId = 11;
    monster.status.hostileToParty = true;
    monster.runtime.motionState = ActorAiMotionState::Pursuing;
    monster.target.currentKind = ActorAiTargetKind::Actor;
    monster.target.currentActorIndex = 0;
    monster.target.currentCanSense = true;
    monster.target.currentHasAttackLineOfSight = false;
    facts.activeActors = {pet, monster};

    // Behind a wall (detected through the portals, no combat line): no attacker of a pet, so it needs the party's
    // sight like any chaser; the Fiend does not shoot it.
    PetThreatMemory memory;
    std::vector<PetThreat> threats = collectPetThreats(facts, memory, 4.0f);
    REQUIRE_EQ(threats.size(), 1u);
    CHECK_FALSE(threats[0].attackingPet);
    CHECK_FALSE(threats[0].visible);
    CHECK(memory.empty());
    PetActorOrders orders;
    orders.engageRadius = 1536.0f;
    orders.fiendRange = 1536.0f;
    orders.leash = 2048.0f;
    bool ended = false;
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Fiend, 0.0f, 0.0f, 0, threats, ended), 0u);

    // In the open it is on the pet: a threat the pets take.
    facts.activeActors[1].target.currentHasAttackLineOfSight = true;
    memory.clear();
    threats = collectPetThreats(facts, memory, 4.0f);
    REQUIRE_EQ(threats.size(), 1u);
    CHECK(threats[0].attackingPet);
    CHECK(threats[0].aggressive);
    REQUIRE(memory.contains(monster.actorId));
    CHECK_EQ(memory.at(monster.actorId).pursuedPetId, pet.actorId);
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Fiend, 0.0f, 0.0f, 0, threats, ended), 11u);

    // A melee monster that only chases a pet out of the party's sight (pets_wall: a Queen Cobra seeing the Beast
    // down a neck the party cannot see) is waited for; a shooter on a pet along its line is taken.
    PetThreat chaser = threats[0];
    chaser.petEdgeDistance = 634.0f;
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Fiend, 0.0f, 0.0f, 0, {chaser}, ended), 0u);
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Beast, 0.0f, 0.0f, 0, {chaser}, ended), 0u);
    chaser.ranged = true;
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Fiend, 0.0f, 0.0f, 0, {chaser}, ended), 11u);

    // The party sees a monster whatever it targets: a melee chaser on the Beast in the open is in sight.
    facts.activeActors[1].target.currentEdgeDistance = 634.0f;
    facts.activeActors[1].target.partyLineOfSight = true;
    threats = collectPetThreats(facts, memory, 4.0f);
    REQUIRE_EQ(threats.size(), 1u);
    CHECK(threats[0].visible);
    CHECK_FALSE(threats[0].ranged);
    CHECK_EQ(choosePetTarget(orders, SummonedPetKind::Fiend, 0.0f, 0.0f, 0, threats, ended), 11u);

    // Pursuit survives a corner briefly, but cannot renew itself out of sight.
    facts.activeActors[1].target.currentHasAttackLineOfSight = false;
    facts.deltaSeconds = 2.1f;
    threats = collectPetThreats(facts, memory, 4.0f);
    CHECK_FALSE(threats[0].attackingPet);
    REQUIRE(memory.contains(monster.actorId));
    CHECK_EQ(memory.at(monster.actorId).pursuedPetId, pet.actorId);
    collectPetThreats(facts, memory, 4.0f);
    CHECK(memory.empty());
}

TEST_CASE("pet targets in Aggressive: whatever fights the party out to its yellow alert; Defend near the party")
{
    // pets.yml's numbers indoors (outdoors the same).
    const SummonerPetTable &table = petTable();
    PetActorOrders orders;
    orders.engageRadius = table.engageRadiusIndoor;
    orders.guardRadius = table.guardRadiusIndoor;
    orders.leash = table.leashIndoor;
    orders.aggressiveEngageRadius = table.aggressiveEngageRadiusIndoor;
    orders.aggressiveLeash = table.aggressiveLeashIndoor;
    orders.fiendRange = table.fiendRange;
    const SummonedPetKind beast = SummonedPetKind::Beast;
    const SummonedPetKind fiend = SummonedPetKind::Fiend;

    // Defend now takes a threat about 1400 from the party indoors (before: 512 for the Beast, 1024 for any).
    CHECK_EQ(chosen(orders, beast, {threatAt(1, 1400.0f, 0.0f)}), 1u);
    CHECK_EQ(chosen(orders, fiend, {threatAt(1, 1400.0f, 0.0f)}), 1u);

    // A monster 3000 away with the party as its target, which the party does not see and which does not fight yet:
    // Defend leaves it alone; Aggressive's Beast takes it, and so does its Fiend (applySummonerPets walks it closer).
    PetThreat stalker = threatAt(2, 3000.0f, 0.0f);
    stalker.aggressive = false;
    stalker.visible = false;
    CHECK_EQ(chosen(orders, beast, {stalker}), 0u);
    CHECK_EQ(chosen(orders, fiend, {stalker}), 0u);
    orders.mode = PetMode::Aggressive;
    CHECK_EQ(chosen(orders, beast, {stalker}), 2u);
    CHECK_EQ(chosen(orders, fiend, {stalker}), 2u);

    // Beyond the yellow alert (6000): no one.
    PetThreat far = stalker;
    far.actorId = 3;
    far.x = 6000.0f;
    CHECK_EQ(chosen(orders, beast, {far}), 0u);
    CHECK_EQ(chosen(orders, fiend, {far}), 0u);

    // A hostile monster with no target (or another target), 3000 away: no one.
    PetThreat idle = stalker;
    idle.actorId = 4;
    idle.fightsParty = false;
    CHECK_EQ(chosen(orders, beast, {idle}), 0u);
    CHECK_EQ(chosen(orders, fiend, {idle}), 0u);
    // One fighting another player's party (co-op): not these pets' fight.
    PetThreat otherParty = stalker;
    otherParty.actorId = 5;
    otherParty.partyX = 3500.0f;
    CHECK_EQ(chosen(orders, beast, {otherParty}), 0u);
    // One attacking a pet 4000 away: taken.
    PetThreat onPet = idle;
    onPet.actorId = 6;
    onPet.x = 4000.0f;
    onPet.aggressive = true;
    onPet.attackingPet = true;
    onPet.petEdgeDistance = 50.0f;
    CHECK_EQ(chosen(orders, beast, {onPet}, 3950.0f, 0.0f), 6u);

    // Both kinds turn back for the closest threat to the party, even mid-fight with a distant attacker.
    const PetThreat melee = threatAt(7, 100.0f, 0.0f);
    const PetThreat closer = threatAt(8, -2500.0f, 0.0f);
    PetThreat shooter = stalker;
    shooter.ranged = true;
    for (SummonedPetKind kind : {beast, fiend})
    {
        bool ended = false;
        CHECK_EQ(chosen(orders, kind, {stalker, closer}, 2900.0f, 0.0f), 8u);
        CHECK_EQ(choosePetTarget(orders, kind, 2900.0f, 0.0f, 2, {shooter, melee}, ended), 7u);
        CHECK_EQ(choosePetTarget(orders, kind, 3950.0f, 0.0f, 6, {onPet, closer}, ended), 8u);
        const PetThreat opposite = threatAt(9, -100.0f, 0.0f);
        CHECK_EQ(choosePetTarget(orders, kind, 0.0f, 0.0f, 9, {melee, opposite}, ended), 9u);
        orders.attackActorId = 10;
        CHECK_EQ(chosen(orders, kind, {melee, threatAt(10, 1000.0f, 0.0f)}), 10u);
        orders.attackActorId = 0;
    }

    // The leash: a pet past 5632 from the party drops it; Defend's 2048 does not hold in Aggressive.
    CHECK_EQ(chosen(orders, beast, {stalker}, 5700.0f, 0.0f), 0u);
    CHECK_EQ(chosen(orders, beast, {stalker}, 2500.0f, 0.0f), 2u);
    orders.mode = PetMode::Defend;
    CHECK_EQ(chosen(orders, beast, {threatAt(9, 1400.0f, 0.0f)}, 2500.0f, 0.0f), 0u);

    // A walking Beast under a flier 3000 away leaves it to the pets that reach it.
    orders.mode = PetMode::Aggressive;
    PetThreat flier = stalker;
    flier.z = 900.0f;
    const PetReach walker{.flies = false, .ranged = false, .footZ = 0.0f, .height = 100.0f};
    bool ended = false;
    CHECK_EQ(choosePetTarget(orders, beast, 0.0f, 0.0f, 0, {flier}, ended, walker), 0u);
    CHECK_EQ(choosePetTarget(orders, fiend, 0.0f, 0.0f, 0, {flier}, ended,
                 PetReach{.flies = false, .ranged = true, .footZ = 0.0f, .height = 100.0f}),
        2u);

    // The Attack command keeps Defend's leash whatever the stance: an idle monster 2100 from the party ends it (one
    // fighting the party there the stance itself would take).
    orders.attackActorId = 4;
    idle.x = 2100.0f;
    CHECK_EQ(choosePetTarget(orders, beast, 0.0f, 0.0f, 0, {idle}, ended), 0u);
    CHECK(ended);
    idle.x = 1900.0f;
    CHECK_EQ(choosePetTarget(orders, beast, 0.0f, 0.0f, 0, {idle}, ended), 4u);
    CHECK_FALSE(ended);

    // The idle spot is Defend's.
    orders.attackActorId = 0;
    float aggressiveX = 0.0f;
    float aggressiveY = 0.0f;
    float defendX = 0.0f;
    float defendY = 0.0f;
    petHomePoint(orders, beast, {}, 40.0f, aggressiveX, aggressiveY);
    orders.mode = PetMode::Defend;
    petHomePoint(orders, beast, {}, 40.0f, defendX, defendY);
    CHECK_EQ(aggressiveX, doctest::Approx(defendX));
    CHECK_EQ(aggressiveY, doctest::Approx(defendY));
}

TEST_CASE("pets' step in Aggressive: the Fiend walks to its target until it has a shot, then stands")
{
    PetActorOrders orders;
    orders.mode = PetMode::Aggressive;
    orders.role = SummonedPetKind::Fiend;
    orders.fiendRange = 1536.0f;
    ActorAiFacts pet;
    pet.actorIndex = 0;
    pet.actorId = 10;
    pet.stats.radius = 40;
    pet.stats.height = 100;
    pet.stats.attackConstraints.attack1IsRanged = true;
    pet.pet = orders;
    ActorAiFacts monster;
    monster.actorIndex = 1;
    monster.actorId = 11;
    monster.status.hostileToParty = true;
    monster.runtime.motionState = ActorAiMotionState::Standing;
    monster.movement.position = {3000.0f, 0.0f, 0.0f};
    monster.target.currentKind = ActorAiTargetKind::Party;
    monster.target.currentCanSense = true;
    monster.target.currentEdgeDistance = 3000.0f;
    // The pet holds the monster as its target (the world gave it the one its last step chose).
    pet.target.currentKind = ActorAiTargetKind::Actor;
    pet.target.currentActorIndex = 1;
    pet.target.currentCanSense = true;
    pet.target.currentHasAttackLineOfSight = true;

    ActorAiFrameFacts facts;
    facts.deltaSeconds = 0.1f;
    facts.activeActors = {pet, monster};
    PetThreatMemory memory;
    std::vector<PetStepDecision> decisions = applySummonerPets(facts, memory);
    REQUIRE_EQ(decisions.size(), 1u);
    CHECK_EQ(decisions[0].targetActorId, 11u);
    // 3000 away: it walks toward the monster.
    REQUIRE(facts.activeActors[0].movement.scriptedMoveTarget.has_value());
    CHECK_EQ(facts.activeActors[0].movement.scriptedMoveTarget->x, doctest::Approx(3000.0f));

    // Within its range with a clear shot: it stands and shoots.
    facts.activeActors = {pet, monster};
    facts.activeActors[0].movement.position = {1600.0f, 0.0f, 0.0f};
    facts.activeActors[0].movement.movementAllowed = true;
    decisions = applySummonerPets(facts, memory);
    REQUIRE_EQ(decisions.size(), 1u);
    CHECK_EQ(decisions[0].targetActorId, 11u);
    CHECK_FALSE(facts.activeActors[0].movement.scriptedMoveTarget.has_value());
    CHECK_FALSE(facts.activeActors[0].movement.movementAllowed);
    CHECK_EQ(facts.activeActors[0].target.currentKind, ActorAiTargetKind::Actor);

    // A changed focus takes effect after the current shot.
    ActorAiFacts focus = monster;
    focus.actorIndex = 2;
    focus.actorId = 12;
    facts.activeActors = {pet, monster, focus};
    facts.activeActors[0].pet->assistActorId = 12;
    facts.activeActors[0].runtime.motionState = ActorAiMotionState::Attacking;
    facts.activeActors[0].runtime.actionSeconds = 0.3f;
    CHECK_EQ(applySummonerPets(facts, memory)[0].targetActorId, 11u);
    facts.activeActors[0].runtime.actionSeconds = 0.0f;
    CHECK_EQ(applySummonerPets(facts, memory)[0].targetActorId, 12u);

    // In range but without a shot: it keeps walking.
    facts.activeActors = {pet, monster};
    facts.activeActors[0].movement.position = {1600.0f, 0.0f, 0.0f};
    facts.activeActors[0].target.currentHasAttackLineOfSight = false;
    applySummonerPets(facts, memory);
    CHECK(facts.activeActors[0].movement.scriptedMoveTarget.has_value());

    // In Defend the same monster is left alone: the Fiend walks to its spot by the party.
    facts.activeActors = {pet, monster};
    facts.activeActors[0].pet->mode = PetMode::Defend;
    decisions = applySummonerPets(facts, memory);
    CHECK_EQ(decisions[0].targetActorId, 0u);
}

TEST_CASE("the Defend button toggles Defend and Aggressive; pet_aggressive sets Aggressive")
{
    // The toggle: Defend to Aggressive, Aggressive to Defend, Stay and Follow to Defend; the other orders are
    // themselves.
    CHECK_EQ(resolvePetCommand(PetCommand::Defend, PetMode::Defend), PetCommand::Aggressive);
    CHECK_EQ(resolvePetCommand(PetCommand::Defend, PetMode::Aggressive), PetCommand::Defend);
    CHECK_EQ(resolvePetCommand(PetCommand::Defend, PetMode::Stay), PetCommand::Defend);
    CHECK_EQ(resolvePetCommand(PetCommand::Defend, PetMode::Follow), PetCommand::Defend);
    CHECK_EQ(resolvePetCommand(PetCommand::Aggressive, PetMode::Aggressive), PetCommand::Aggressive);
    CHECK_EQ(resolvePetCommand(PetCommand::Stay, PetMode::Aggressive), PetCommand::Stay);
    CHECK_EQ(resolvePetCommand(PetCommand::Attack, PetMode::Defend), PetCommand::Attack);

    Party party = summonerParty(SkillMastery::Master);
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Master, petMonsters()).summoned);
    const auto press = [&party](PetCommand command)
    {
        return applyPetCommand(party, resolvePetCommand(command, party.petMode()), std::nullopt, false);
    };

    // Defend is the default; pressed, it goes Aggressive, and back.
    CHECK_EQ(party.petMode(), PetMode::Defend);
    CHECK_EQ(press(PetCommand::Defend), "Pets: Aggressive");
    CHECK_EQ(party.petMode(), PetMode::Aggressive);
    CHECK_EQ(press(PetCommand::Defend), "Pets: Defend");
    CHECK_EQ(party.petMode(), PetMode::Defend);
    // From Stay or Follow it is Defend.
    press(PetCommand::Stay);
    CHECK_EQ(press(PetCommand::Defend), "Pets: Defend");
    CHECK_EQ(party.petMode(), PetMode::Defend);
    press(PetCommand::Follow);
    CHECK_EQ(press(PetCommand::Defend), "Pets: Defend");
    // pet_aggressive sets Aggressive, again and again; it ends an Attack as the modes do.
    CHECK_EQ(applyPetCommand(party, PetCommand::Attack, PetAttackTarget{77, 500.0f}, false), "Pets: Attack");
    CHECK_EQ(press(PetCommand::Aggressive), "Pets: Aggressive");
    CHECK_EQ(party.petAttackActorId(), 0u);
    CHECK_EQ(press(PetCommand::Aggressive), "Pets: Aggressive");
    CHECK_EQ(party.petMode(), PetMode::Aggressive);
    // The Attack command keeps Defend's leash in Aggressive: 2100 is too far.
    CHECK_EQ(applyPetCommand(party, PetCommand::Attack, PetAttackTarget{77, 2100.0f}, false), "Too far for your pets");
}

TEST_CASE("Aggressive is saved with the party, and a co-op merge keeps the host's Aggressive")
{
    GameSaveData save;
    save.party.petMode = PetMode::Aggressive;
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm_summoner_aggressive.oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const std::optional<GameSaveData> restored = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    CHECK_EQ(restored->party.petMode, PetMode::Aggressive);

    // The host runs a guest's pets and does its orders: the mode of a merge is the host's, Aggressive both ways.
    const Party::Snapshot base = summonerParty(SkillMastery::Master).snapshot();
    Party::Snapshot host = base;
    host.petMode = PetMode::Aggressive;
    Party::Snapshot put = base;
    put.petMode = PetMode::Defend;
    CHECK_EQ(mergeGuestCharacter(base, host, put).petMode, PetMode::Aggressive);
    host.petMode = PetMode::Defend;
    put.petMode = PetMode::Aggressive;
    CHECK_EQ(mergeGuestCharacter(base, host, put).petMode, PetMode::Defend);
}

TEST_CASE("pet taunts, follow points and damage dice")
{
    GameplayActorTargetPolicyState pet;
    pet.actorId = 10;
    pet.petKind = SummonedPetKind::Beast;

    // Taunt: a Beast within its reach, never a Fiend (its orders give it no reach).
    GameplayActorTargetPolicyState monster;
    monster.actorId = 20;
    pet.petTauntReach = 512.0f;
    CHECK(petTaunts(monster, pet, 400.0f));
    CHECK_FALSE(petTaunts(monster, pet, 600.0f));
    GameplayActorTargetPolicyState fiend = pet;
    fiend.petKind = SummonedPetKind::Fiend;
    fiend.petTauntReach = 0.0f;
    CHECK_FALSE(petTaunts(monster, fiend, 100.0f));

    // The follow point: behind the summoner, the first pet to the left, the second to the right.
    PetActorOrders follow;
    follow.ownerYawRadians = 0.0f;
    float leftX = 0.0f;
    float leftY = 0.0f;
    float rightX = 0.0f;
    float rightY = 0.0f;
    petFollowPoint(follow, leftX, leftY);
    follow.slot = 1;
    petFollowPoint(follow, rightX, rightY);
    CHECK_LT(leftX, 0.0f);
    CHECK_LT(rightX, 0.0f);
    CHECK_NE(leftY, rightY);
    CHECK_EQ(std::hypot(leftX, leftY), doctest::Approx(follow.followDistance));

    // The dice average the damage.
    int rolls = 0;
    int sides = 0;
    int bonus = 0;
    for (const int rating : {1, 2, 3, 4, 20, 21})
    {
        CAPTURE(rating);
        petDamageDice(rating, rolls, sides, bonus);
        CHECK_EQ(rolls, 1);
        CHECK_GE(sides, 1);
        CHECK_GE(bonus, 0);
        CHECK_EQ(double(rolls) * (sides + 1) / 2.0 + bonus, doctest::Approx(rating));
    }
}

TEST_CASE("a monster takes its Bulwark's Beast, then a taunting Beast, then the nearest")
{
    GameplayActorTargetPolicyState monster;
    monster.actorId = 20;
    monster.hostileToParty = true;
    GameplayActorTargetPolicyState beast;
    beast.actorId = 10;
    beast.petKind = SummonedPetKind::Beast;
    beast.petTauntReach = 512.0f;
    GameplayActorTargetPolicyState otherBeast = beast;
    otherBeast.actorId = 11;
    GameplayActorTargetPolicyState party;

    CHECK_EQ(petTargetRank(monster, beast, 400.0f), PetTargetRankTaunt);
    CHECK_EQ(petTargetRank(monster, beast, 600.0f), PetTargetRankNearest);
    CHECK_EQ(petTargetRank(monster, party, 0.0f), PetTargetRankNearest);

    // Under Bulwark its Beast outranks a nearer taunting Beast, from any distance.
    monster.tauntedByActorId = 10;
    CHECK_EQ(petTargetRank(monster, beast, 5000.0f), PetTargetRankBulwark);
    CHECK_EQ(petTargetRank(monster, otherBeast, 100.0f), PetTargetRankTaunt);
    CHECK_LT(PetTargetRankBulwark, PetTargetRankTaunt);
    CHECK_LT(PetTargetRankTaunt, PetTargetRankNearest);

    // A monster at peace with the party is drawn by no taunt.
    monster.hostileToParty = false;
    CHECK_EQ(petTargetRank(monster, beast, 100.0f), PetTargetRankNearest);
}

TEST_CASE("a monster fights a pet as it fights the party, never by the faction of the pet's row")
{
    MonsterTable monsters = petMonsters();
    const auto relationRows = []()
    {
        std::ifstream file(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/data_tables/hostile.txt");
        std::stringstream text;
        text << file.rdbuf();
        const std::optional<OpenYAMM::Engine::TextTable> table =
            OpenYAMM::Engine::TextTable::parseTabSeparated(text.str());
        REQUIRE(table.has_value());
        std::vector<std::vector<std::string>> result;

        for (size_t index = 0; index < table->getRowCount(); ++index)
        {
            result.push_back(table->getRow(index));
        }

        return result;
    };
    REQUIRE(monsters.loadRelationsFromRows(relationRows()));
    GameplayActorService service;
    service.bindTables(&monsters, nullptr);

    // A pet on a Devil row (MM7's Devil Worker, the Fiend's Master row until it took its own in 2026-12) and a
    // monster at peace with the party whose faction hates Devils (a town's peasants and guards do).
    constexpr int16_t DevilId = 220;
    int16_t townsmanId = 0;

    for (int16_t monsterId = 1; monsterId < 700 && townsmanId == 0; ++monsterId)
    {
        if (monsters.findStatsById(monsterId) != nullptr && monsters.getRelationToParty(monsterId) <= 0
            && monsters.getRelationBetweenMonsters(monsterId, DevilId) > 0)
        {
            townsmanId = monsterId;
        }
    }

    REQUIRE_NE(townsmanId, 0);
    GameplayActorTargetPolicyState pet;
    pet.actorId = 10;
    pet.monsterId = DevilId;
    pet.petKind = SummonedPetKind::Fiend;
    pet.controlMode = GameplayActorControlMode::Enslaved;
    pet.height = 128;
    GameplayActorTargetPolicyState townsman;
    townsman.actorId = 20;
    townsman.monsterId = townsmanId;
    townsman.height = 128;

    // At peace with the party: neither fights the other, whatever their rows' factions.
    CHECK_FALSE(service.resolveActorTargetPolicy(townsman, pet).canTarget);
    CHECK_FALSE(service.resolveActorTargetPolicy(pet, townsman).canTarget);

    // Hostile to the party: it fights the pet, and the pet it.
    townsman.hostileToParty = true;
    CHECK(service.resolveActorTargetPolicy(townsman, pet).canTarget);
    CHECK(service.resolveActorTargetPolicy(pet, townsman).canTarget);

    // A map's relation row between their monsters changes nothing for a pet.
    std::unordered_map<uint32_t, int32_t> overrides;
    overrides[GameplayActorService::relationOverrideKey(uint32_t(townsmanId), uint32_t(DevilId))] = 0;
    CHECK(service.resolveActorTargetPolicy(townsman, pet, &overrides).canTarget);

    // Pets never fight each other, nor a monster turned to the party's side.
    GameplayActorTargetPolicyState otherPet = pet;
    otherPet.actorId = 11;
    CHECK_FALSE(service.resolveActorTargetPolicy(pet, otherPet).canTarget);
    townsman.controlMode = GameplayActorControlMode::Charm;
    CHECK_FALSE(service.resolveActorTargetPolicy(pet, townsman).canTarget);
    CHECK_FALSE(service.resolveActorTargetPolicy(townsman, pet).canTarget);
}

TEST_CASE("a save keeps the pet records and the actors' pet marks; the world's ids start again")
{
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.saveName = "summoner pets";
    SummonedPet pet;
    pet.ownerMemberIndex = 2;
    pet.ownerPlayer = 1;
    pet.kind = SummonedPetKind::Fiend;
    pet.monsterId = 220;
    pet.currentHp = 123;
    pet.maxHp = 456;
    pet.damage = 78;
    pet.armorClass = 9;
    pet.level = 33;
    pet.reservedPercent = 20.0f;
    pet.targetActorId = 5;
    pet.bodyActorId = 6;
    pet.hpToBody = true;
    pet.recallRequested = true;
    pet.hasStayPoint = true;
    pet.stayX = 1.0f;
    save.party.summonedPets.push_back(pet);
    save.party.petMode = PetMode::Stay;
    OutdoorWorldRuntime::MapActorState actor = {};
    actor.petKind = SummonedPetKind::Beast;
    actor.petOwnerPlayer = 3;
    save.outdoorWorld.mapActors.push_back(actor);

    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm_summoner_pets.oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const std::optional<GameSaveData> restored = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE_EQ(restored->party.summonedPets.size(), 1u);
    SummonedPet expected = pet;
    expected.targetActorId = 0;
    expected.bodyActorId = 0;
    expected.hpToBody = false;
    expected.recallRequested = false;
    expected.hasStayPoint = false;
    expected.stayX = 0.0f;
    CHECK(restored->party.summonedPets[0] == expected);
    CHECK_EQ(restored->party.petMode, PetMode::Stay);
    REQUIRE_EQ(restored->outdoorWorld.mapActors.size(), 1u);
    CHECK_EQ(restored->outdoorWorld.mapActors[0].petKind, SummonedPetKind::Beast);
    CHECK_EQ(restored->outdoorWorld.mapActors[0].petOwnerPlayer, 3);
}

TEST_CASE("a pet's kill: Standard pays it as the party's own, MAW splits it as an ally's")
{
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData());
    const ExperienceRules standard;
    MonsterKillReward kill;
    kill.baseExperience = 400;
    kill.baseHitPoints = 50;
    const uint32_t own = standard.grantKillExperience(party, kill);
    CHECK_GT(own, 0u);
    kill.byPartyAlly = true;
    CHECK_EQ(standard.grantKillExperience(party, kill), 0u);
    kill.byPet = true;
    CHECK_EQ(standard.grantKillExperience(party, kill), own);

    MawRules maw(RulesetOptions{}, MawMapLevels{});
    maw.setCurrentMap("d08.blv");
    Party mawParty = OpenYAMM::Tests::makeSpellRegressionParty(gameData());
    mawParty.setRules(&maw.gameRules());
    MonsterKillReward mawKill;
    mawKill.facts.level = 20;
    mawKill.facts.familyLevel = 20;
    mawKill.facts.experience = 4000;
    mawKill.maxHp = 500;
    mawKill.byPartyAlly = true;
    const ExperienceRules &experience = maw.gameRules().experience;
    const uint32_t allyShare = experience.grantKillExperience(mawParty, mawKill);
    CHECK_EQ(allyShare, uint32_t(4000 / mawParty.members().size() * mawParty.members().size()));
    mawKill.byPet = true;
    CHECK_EQ(experience.grantKillExperience(mawParty, mawKill), allyShare);
    CHECK_EQ(maw.state().bankedExperience, 0.0);
}

// The user's level-1 wolf died at once to four New Sorpigal goblins (2026-12-12): Standard's anchor at levels 1-4 is the
// table's rats and bugs (3-9 HP). Below anchor_min_level the anchor is that level's, tapered by the level scale: a
// level-1 Novice wolf stands about 30 HP, and the pets never weaken as their summoner levels.
TEST_CASE("Standard's early pets: the anchor never below its minimum level, a Novice wolf of level 1 a real tank")
{
    const MonsterTable &monsters = petMonsters();
    const SummonerPetTable &table = petTable();
    const int minLevel = table.rulesetRow("standard").anchorMinLevel;
    CHECK_EQ(minLevel, 10);
    CHECK_EQ(table.standardAnchor(monsters, 1).hp, table.standardAnchor(monsters, minLevel).hp);
    CHECK_GT(table.standardAnchor(monsters, minLevel + 2).hp, table.standardAnchor(monsters, minLevel).hp);
    const MonsterTable::MonsterStatsEntry *pWolf = monsters.findStatsById(85);
    REQUIRE(pWolf != nullptr);
    PetNumbers previous = {};

    for (int level = 1; level <= 60; ++level)
    {
        CAPTURE(level);
        PetScalingInput input = scalingInput(false, level, SkillMastery::Normal, 15, SummonedPetKind::Beast,
            table.standardAnchor(monsters, level));
        input.skillLevel = std::max(1, level / 3);
        input.recoveryScale = pWolf->recovery / 100.0;
        const PetNumbers numbers = computePetNumbers(table, input);

        if (level == 1)
        {
            // More than its summoner's 24 HP; a goblin (1D9) needs several blows.
            CHECK_GE(numbers.maxHp, 50);
            CHECK_GE(numbers.damage, 3);
            CHECK_GE(numbers.armorClass, 4);
        }
        else if (level <= 30)
        {
            // Up to Standard's first level-scale fall (30 to 60) the pet never weakens as its summoner levels.
            CHECK_GE(numbers.maxHp, previous.maxHp);
            CHECK_GE(numbers.damage, previous.damage);
            CHECK_GE(numbers.armorClass, previous.armorClass);
        }

        previous = numbers;
    }
}

// Levels 1-12 under both rulesets, Novice (the wolf) and Expert (the Bear): a pet never weakens as its summoner levels
// (the early-level points of both level scales; MAW's anchor solo and for a party of four), and MAW's level-1 wolf
// stands 18 HP and 3 a blow (it had 15 and 2 when the user's died to four goblins, 2026-12-12).
TEST_CASE("early levels in both rulesets: the pets never weaken from one level to the next")
{
    const MonsterTable &monsters = petMonsters();
    const SummonerPetTable &table = petTable();
    MawRules maw(RulesetOptions{}, MawMapLevels{});

    for (const bool isMaw : {false, true})
    {
        for (const int partySize : {1, 4})
        {
            for (const auto &[mastery, monsterId] :
                {std::pair{SkillMastery::Normal, int16_t(85)}, std::pair{SkillMastery::Expert, int16_t(949)}})
            {
                const MonsterTable::MonsterStatsEntry *pRow = monsters.findStatsById(monsterId);
                REQUIRE(pRow != nullptr);
                PetNumbers previous = {};

                for (int level = 1; level <= 12; ++level)
                {
                    CAPTURE(isMaw);
                    CAPTURE(partySize);
                    CAPTURE(monsterId);
                    CAPTURE(level);
                    const SummonedPetAnchor anchor = isMaw
                        ? maw.gameRules().monsters.petAnchor(level, partySize).value()
                        : table.standardAnchor(monsters, level);
                    PetScalingInput input = scalingInput(isMaw, level, mastery, 15, SummonedPetKind::Beast, anchor);
                    input.skillLevel = std::max(1, level / 3);
                    input.recoveryScale = isMaw ? 1.0 : std::max(30, pRow->recovery) / 100.0;
                    const PetNumbers numbers = computePetNumbers(table, input);

                    if (isMaw && partySize == 1 && mastery == SkillMastery::Normal && level == 1)
                    {
                        CHECK_GE(numbers.maxHp, 50);
                        CHECK_GE(numbers.damage, 3);
                    }

                    CHECK_GE(numbers.maxHp, previous.maxHp);
                    CHECK_GE(numbers.damage, previous.damage);
                    CHECK_GE(numbers.armorClass, previous.armorClass);
                    previous = numbers;
                }
            }
        }
    }
}
