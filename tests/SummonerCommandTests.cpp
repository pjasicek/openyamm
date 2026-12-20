#include "doctest/doctest.h"

#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/gameplay/SummonerPetRules.h"
#include "game/gameplay/SummonerPetRuntime.h"
#include "game/gameplay/SummoningSpellCasts.h"
#include "game/maps/SaveGame.h"
#include "game/party/Party.h"
#include "game/party/SpellCooldowns.h"
#include "game/party/SpellIds.h"
#include "game/party/SummonerPets.h"
#include "game/rules/GameRules.h"
#include "game/rules/SoloTalents.h"
#include "game/rules/SummoningSpellRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/rules/maw/MawSoloTalents.h"
#include "tests/PartySpellTestHarness.h"
#include "tests/RegressionGameData.h"
#include "tests/SummonerTestTables.h"
#include "tests/TestTempPath.h"

#include <cmath>
#include <filesystem>
#include <fstream>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

// The solo Command path (devdocs/plans/summoner_implementation/PHASE4_COMMAND.md): the fourth path in the shipped
// table, its offer and lock, each talent's number on the pets, the bond meter, Last Stand and its saved cooldown, Twin
// Bond's cap, and the pets' spots out of the crosshair's line.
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

std::string sourceText(const char *pPath)
{
    std::ifstream file(std::filesystem::path(OPENYAMM_SOURCE_DIR) / pPath);
    std::stringstream text;
    text << file.rdbuf();
    return text.str();
}

const MonsterTable &commandMonsters()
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

const SummonerPetTable &commandPetTable()
{
    static const std::optional<SummonerPetTable> table = []()
    {
        std::string error;
        std::optional<SummonerPetTable> parsed =
            SummonerPetTable::parse(sourceText("assets_dev/engine/layers/summoner/pets.yml"), error);
        REQUIRE_MESSAGE(parsed.has_value(), error);
        return parsed;
    }();
    return *table;
}

// The shipped talents.yml, bound for one test and unbound after.
struct ShippedTalents
{
    SoloTalentTable table;

    ShippedTalents()
    {
        std::string error;
        REQUIRE_MESSAGE(table.loadFromYaml(sourceText("assets_dev/engine/data_tables/talents.yml"), error), error);
        bindSoloTalentTable(&table);
    }

    ~ShippedTalents()
    {
        bindSoloTalentTable(nullptr);
    }
};

// MAW's rules for a solo run (the Command path's talents apply) or a party.
std::unique_ptr<MawRules> mawRules(bool solo)
{
    RulesetOptions options;
    options.soloRun = solo;
    return std::make_unique<MawRules>(options, MawMapLevels{});
}

// A Summoner of level 60 with Summoning 10 at the mastery and points for the whole path, alone in a solo run when
// `solo` (the party's other members stay, their indexes unused).
Party summoner(SkillMastery mastery, const GameRules *pRules, bool solo)
{
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData());
    party.setRules(pRules);
    party.setSoloRun(solo);
    party.setSummonerPetTable(&commandPetTable());
    Character &member = *party.member(0);
    member.className = "Summoner";
    member.level = 200;
    member.intellect = 40;
    member.personality = 30;
    member.maxSpellPoints = 400;
    member.spellPoints = 400;
    member.maxHealth = 100;
    member.health = 100;
    member.skills["Summoning"] = CharacterSkill{.name = "Summoning", .level = 10, .mastery = mastery};
    return party;
}

void learn(Character &member, const char *pId, int rank)
{
    for (int step = 0; step < rank; ++step)
    {
        REQUIRE_MESSAGE(learnTalent(soloTalentTable(), member, pId),
            talentLearnRefusal(soloTalentTable(), member, *soloTalentTable().find(pId)));
    }
}

// The spell harness's world with a monster that dies of the first spell it takes (Bloodied Pact).
class CommandTestWorld : public OpenYAMM::Tests::PartySpellTestWorldRuntime
{
public:
    bool applyPartySpellToActor(size_t actorIndex, uint32_t spellId, uint32_t skillLevel, SkillMastery skillMastery,
        int damage, float partyX, float partyY, float partyZ, uint32_t sourcePartyMemberIndex, bool critical,
        bool execution = false) override
    {
        const bool applied = PartySpellTestWorldRuntime::applyPartySpellToActor(actorIndex, spellId, skillLevel,
            skillMastery, damage, partyX, partyY, partyZ, sourcePartyMemberIndex, critical, execution);

        if (applied && damage >= actor(actorIndex).currentHp)
        {
            actor(actorIndex).currentHp = 0;
            actor(actorIndex).isDead = true;
        }

        return applied;
    }

    bool removePetBody(uint32_t, bool) override
    {
        return true;
    }

    bool applyActorArcaneEffect(size_t actorIndex, const GameplayActorArcaneEffect &effect) override
    {
        effects.emplace_back(actorIndex, effect);
        return true;
    }

    std::vector<std::pair<size_t, GameplayActorArcaneEffect>> effects;
};

size_t addBody(CommandTestWorld &world, Party &party, size_t petIndex, uint32_t actorId, float x, float y)
{
    GameplayRuntimeActorState actor;
    actor.actorId = actorId;
    actor.petKind = party.summonedPets()[petIndex].kind;
    actor.summonerMemberIndex = int32_t(party.summonedPets()[petIndex].ownerMemberIndex);
    actor.preciseX = x;
    actor.preciseY = y;
    actor.currentHp = party.summonedPets()[petIndex].currentHp;
    actor.maxHp = party.summonedPets()[petIndex].maxHp;
    party.summonedPets()[petIndex].bodyActorId = actorId;
    return world.addActor(actor);
}

size_t addMonster(CommandTestWorld &world, uint32_t actorId, float x, float y, int hp)
{
    GameplayRuntimeActorState actor;
    actor.actorId = actorId;
    actor.monsterId = 85;
    actor.hostileToParty = true;
    actor.preciseX = x;
    actor.preciseY = y;
    actor.currentHp = hp;
    actor.maxHp = hp;
    return world.addActor(actor);
}

SummoningSpellCast castOf(SpellId spellId, SkillMastery mastery)
{
    return SummoningSpellCast{.spellId = spellIdValue(spellId), .casterMemberIndex = 0, .skillLevel = 10,
        .skillMastery = mastery};
}
}

TEST_CASE("Command path: the shipped table has the fourth path and its nine talents, appended")
{
    const ShippedTalents shipped;
    const SoloTalentTable &table = shipped.table;
    CHECK(table.isPath(TalentTree::Command));
    CHECK_EQ(table.paths().size(), 4u);
    const std::vector<std::string> command = {"pack_leader", "mark_prey", "feeding_frenzy", "bloodied_pact",
        "swift_return", "kinship", "iron_hide", "twin_bond", "last_stand"};
    // Appended after the 32 of the archetypes: the bar keeps a talent by its place.
    REQUIRE_EQ(table.talents().size(), 32u + command.size());

    for (size_t place = 0; place < command.size(); ++place)
    {
        const TalentDefinition &talent = table.talents()[32 + place];
        CHECK_EQ(talent.id, command[place]);
        CHECK(talent.tree == TalentTree::Command);
        CHECK_FALSE(talent.iconItem.empty());
        CHECK_EQ(talent.maxRank, talent.id == "bloodied_pact" || talent.id == "twin_bond" ? 1 : 3);
    }

    const auto value = [&table](const char *pId, int rank) { return talentValue(*table.find(pId), rank); };
    CHECK_EQ(value("pack_leader", 1), doctest::Approx(5.0f));
    CHECK_EQ(value("pack_leader", 3), doctest::Approx(15.0f));
    CHECK_EQ(value("mark_prey", 2), doctest::Approx(20.0f));
    CHECK_EQ(table.find("mark_prey")->duration, doctest::Approx(5.0f));
    CHECK_EQ(value("swift_return", 1), doctest::Approx(20.0f));
    CHECK_EQ(value("swift_return", 2), doctest::Approx(35.0f));
    CHECK_EQ(value("swift_return", 3), doctest::Approx(50.0f));
    CHECK_EQ(value("kinship", 1), doctest::Approx(10.0f));
    CHECK_EQ(value("kinship", 3), doctest::Approx(20.0f));
    CHECK_EQ(value("iron_hide", 3), doctest::Approx(30.0f));
    CHECK_EQ(talentDurationSeconds(*table.find("iron_hide"), 2), doctest::Approx(2.0f));
    CHECK_EQ(value("last_stand", 1), doctest::Approx(5.0f));
    CHECK_EQ(value("last_stand", 3), doctest::Approx(3.0f));
    const TalentDefinition &frenzy = *table.find("feeding_frenzy");
    CHECK(frenzy.kind == TalentKind::Active);
    CHECK_EQ(frenzy.bondCost, doctest::Approx(100.0f));
    CHECK_EQ(talentDurationSeconds(frenzy, 1), doctest::Approx(6.0f));
    CHECK_EQ(talentDurationSeconds(frenzy, 3), doctest::Approx(10.0f));
    CHECK_EQ(talentEffectText(frenzy, 2).find("8 s") != std::string::npos, true);
    CHECK_EQ(table.bond().maximum, doctest::Approx(100.0f));
    CHECK_GT(table.bond().perHitDealt, 0.0f);
    CHECK_GT(table.bond().perHitTaken, 0.0f);
    CHECK_GT(table.bond().drainPerSecond, 0.0f);

    // An old table whose paths do not name command still loads; a wrong path word does not.
    SoloTalentTable bad;
    std::string error;
    CHECK_FALSE(bad.loadFromYaml("paths: [arms, summoning]\ntalents: []\n", error));
    CHECK_NE(error.find("command"), std::string::npos);
}

TEST_CASE("Command path: offered only with Summoning; the first rank locks it; the page's suggested path")
{
    const ShippedTalents shipped;
    const SoloTalentTable &table = shipped.table;
    Character fighter;
    fighter.level = 200;
    fighter.skills["Sword"] = CharacterSkill{.name = "Sword", .level = 12, .mastery = SkillMastery::Master};
    CHECK_FALSE(talentPathOffered(table, fighter, TalentTree::Command));
    CHECK(talentPathOffered(table, fighter, TalentTree::Arms));
    CHECK(talentPathOffered(table, fighter, TalentTree::Any));
    CHECK_EQ(talentLearnRefusal(table, fighter, *table.find("pack_leader")),
        "Only a hero with the Summoning skill can take the Command path");
    CHECK(suggestedTalentPath(table, fighter) == TalentTree::Arms);

    Character archer = fighter;
    archer.skills["Bow"] = CharacterSkill{.name = "Bow", .level = 20, .mastery = SkillMastery::Master};
    CHECK(suggestedTalentPath(table, archer) == TalentTree::Archery);
    Character caster;
    caster.level = 200;
    caster.skills["FireMagic"] = CharacterSkill{.name = "FireMagic", .level = 15, .mastery = SkillMastery::Expert};
    caster.skills["Staff"] = CharacterSkill{.name = "Staff", .level = 4, .mastery = SkillMastery::Normal};
    CHECK(suggestedTalentPath(table, caster) == TalentTree::Arcana);

    Character hero = caster;
    hero.skills["Summoning"] = CharacterSkill{.name = "Summoning", .level = 6, .mastery = SkillMastery::Expert};
    CHECK(talentPathOffered(table, hero, TalentTree::Command));
    CHECK(suggestedTalentPath(table, hero) == TalentTree::Command);
    CHECK_FALSE(hasBondMeter(table, hero));
    // The tree's skill is Summoning: Expert opens Feeding Frenzy, Master the Master talents.
    CHECK_EQ(talentTreeMastery(hero, TalentTree::Command), int(SkillMastery::Expert));
    CHECK_NE(talentLearnRefusal(table, hero, *table.find("twin_bond")).find("Summoning"), std::string::npos);
    REQUIRE(learnTalent(table, hero, "pack_leader"));
    CHECK(talentPath(table, hero) == TalentTree::Command);
    CHECK(hasBondMeter(table, hero));
    CHECK_FALSE(hasRageBar(table, hero));
    CHECK_NE(talentLearnRefusal(table, hero, *table.find("cleave")).find("Command"), std::string::npos);
    CHECK(talentLearnRefusal(table, hero, *table.find("onslaught")).empty());
    // Feeding Frenzy, an active, goes on the bar as the other paths' do.
    REQUIRE(learnTalent(table, hero, "feeding_frenzy"));
    const uint32_t frenzyPlace = uint32_t(table.find("feeding_frenzy") - table.talents().data());
    CHECK(std::any_of(hero.actionBar.begin(), hero.actionBar.end(), [frenzyPlace](const ActionBarSlot &slot)
        { return slot.kind == ActionBarSlotKind::Talent && slot.id == frenzyPlace; }));
    // It needs the full bond meter.
    CHECK_FALSE(talentReady(table, hero, "feeding_frenzy"));
    hero.talentState.bond = table.bond().maximum;
    CHECK(talentReady(table, hero, "feeding_frenzy"));
    resetTalents(hero);
    CHECK_FALSE(talentPath(table, hero).has_value());
}

TEST_CASE("Command path numbers on the pets: Pack Leader, Twin Bond, Swift Return, Kinship, Iron Hide")
{
    const ShippedTalents shipped;
    const std::unique_ptr<MawRules> solo = mawRules(true);
    const std::unique_ptr<MawRules> party = mawRules(false);
    const MonsterTable &monsters = commandMonsters();

    // Pack Leader: the pet's HP and damage in its record, in a MAW solo run only.
    Party plain = summoner(SkillMastery::Master, &solo->gameRules(), true);
    Party leader = summoner(SkillMastery::Master, &solo->gameRules(), true);
    Party mawParty = summoner(SkillMastery::Master, &party->gameRules(), false);
    learn(*leader.member(0), "pack_leader", 3);
    learn(*mawParty.member(0), "pack_leader", 3);
    REQUIRE(summonPet(plain, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Master, monsters).summoned);
    REQUIRE(summonPet(leader, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Master, monsters).summoned);
    const SummonedPet base = plain.summonedPets()[0];
    const SummonedPet led = leader.summonedPets()[0];
    CHECK_EQ(led.maxHp, doctest::Approx(base.maxHp * 1.15).epsilon(0.01));
    CHECK_EQ(led.damage, doctest::Approx(base.damage * 1.15).epsilon(0.05));
    CHECK_EQ(led.currentHp, led.maxHp);
    CHECK_FALSE(MawSoloTalents::commandTalentsApply(mawParty));
    CHECK(MawSoloTalents::commandTalentsApply(leader));

    // Twin Bond opens same-kind pairs at Master for a solo Summoner only.
    CHECK_FALSE(canSummonPet(leader, 0, SkillMastery::Master, SummonedPetKind::Beast, false));
    learn(*leader.member(0), "twin_bond", 1);
    CHECK(canSummonPet(leader, 0, SkillMastery::Master, SummonedPetKind::Beast, false));
    CHECK_FALSE(canSummonPet(leader, 0, SkillMastery::Master, SummonedPetKind::Beast, true));
    CHECK_FALSE(canSummonPet(leader, 0, SkillMastery::Expert, SummonedPetKind::Beast, false));
    REQUIRE(summonPet(leader, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Master, monsters).summoned);
    CHECK_EQ(leader.summonedPets().size(), 2u);
    CHECK_LE(leader.summonedPets()[0].maxHp, led.maxHp);
    REQUIRE(summonPet(plain, 0, LocalPlayer, SummonedPetKind::Fiend, SkillMastery::Master, monsters).summoned);
    CHECK_EQ(plain.summonedPets().size(), 2u);
    learn(*mawParty.member(0), "twin_bond", 1);
    REQUIRE(summonPet(mawParty, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Master, monsters).summoned);
    CHECK_FALSE(canSummonPet(mawParty, 0, SkillMastery::Master, SummonedPetKind::Beast, false));

    // Swift Return: 20 / 35 / 50 % off a fallen pet's summon cooldown.
    Character &hero = *leader.member(0);
    CHECK_EQ(MawSoloTalents::swiftReturnScale(hero), doctest::Approx(1.0f));
    learn(hero, "swift_return", 2);
    CHECK_EQ(MawSoloTalents::swiftReturnScale(hero), doctest::Approx(0.65f));

    // Kinship: Spirit Link passes more (added to its share).
    CommandTestWorld world;
    world.bindMonsterTable(&monsters);
    REQUIRE(castSummoningSpell(leader, world, castOf(SpellId::SummonSpiritLink, SkillMastery::Master)).succeeded);
    const int linked = hero.spiritLinkPercent;
    learn(hero, "kinship", 3);
    REQUIRE(castSummoningSpell(leader, world, castOf(SpellId::SummonSpiritLink, SkillMastery::Master)).succeeded);
    CHECK_EQ(hero.spiritLinkPercent, linked + 20);

    // Iron Hide: Bulwark lasts longer, and the taunting Beast takes less while it runs.
    learn(hero, "iron_hide", 3);
    addBody(world, leader, 0, 501, 300.0f, 0.0f);
    addMonster(world, 601, 600.0f, 0.0f, 50);
    REQUIRE(castSummoningSpell(leader, world, castOf(SpellId::SummonBulwark, SkillMastery::Master)).succeeded);
    REQUIRE_EQ(world.effects.size(), 1u);
    const float plainSeconds = SummoningSpell::bulwarkSeconds(SummoningSpell::numbers(true), SkillMastery::Master,
        false);
    CHECK_EQ(world.effects[0].second.seconds, doctest::Approx(plainSeconds + 3.0f));
    CHECK_EQ(leader.summonedPets()[0].bulwarkSeconds, doctest::Approx(plainSeconds + 3.0f));
    const int normalHit = 100 - leader.summonedPets()[0].protectionPercent;
    CHECK_EQ(summonerPetHitDamage(leader, 601, 501, 100), int(std::lround(0.7 * normalHit)));
    advanceSummonedPetTimers(leader.summonedPets(), plainSeconds + 3.0f);
    CHECK_EQ(summonerPetHitDamage(leader, 601, 501, 100), normalHit);
}

TEST_CASE("Mark Prey and the bond meter: a pet's hits on the marked monster, the fill, its limit and its drain")
{
    const ShippedTalents shipped;
    const std::unique_ptr<MawRules> solo = mawRules(true);
    const MonsterTable &monsters = commandMonsters();
    Party party = summoner(SkillMastery::Expert, &solo->gameRules(), true);
    Character &hero = *party.member(0);
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Expert, monsters).summoned);
    party.summonedPets()[0].bodyActorId = 501;

    // Before the path: no meter, no fill.
    CHECK_EQ(summonerPetHitDamage(party, 501, 700, 100), 100);
    CHECK_EQ(hero.talentState.bond, 0.0f);

    // Mark Prey: the hero's hit marks the monster; the pets are sent at it and deal more to it alone.
    learn(hero, "mark_prey", 2);
    MawSoloTalents::markPrey(party, 0, 700);
    CHECK_EQ(party.petAttackActorId(), 700u);
    CHECK_EQ(hero.talentState.markSeconds, doctest::Approx(5.0f));
    CHECK_EQ(summonerPetHitDamage(party, 501, 700, 100), 120);
    CHECK_EQ(summonerPetHitDamage(party, 501, 701, 100), 100);
    // The bond meter (on the path now): the pet's hits gave per_hit_dealt each, at most the limit a second.
    const SoloBondRules &bond = soloTalentTable().bond();
    CHECK_EQ(hero.talentState.bond, doctest::Approx(std::min(2 * bond.perHitDealt, bond.limitPerSecond)));
    for (int hit = 0; hit < 10; ++hit)
    {
        summonerPetHitDamage(party, 600, 501, 10);
    }
    CHECK_EQ(hero.talentState.bond, doctest::Approx(bond.limitPerSecond));
    // A new second, more room; the meter stops at its maximum.
    for (int second = 0; second < 10; ++second)
    {
        MawSoloTalents::update(party, 0.0f, 0.0f, false, 1.0f);
        summonerPetHitDamage(party, 600, 501, 10);
        summonerPetHitDamage(party, 600, 501, 10);
        summonerPetHitDamage(party, 600, 501, 10);
        summonerPetHitDamage(party, 600, 501, 10);
        summonerPetHitDamage(party, 600, 501, 10);
    }
    CHECK_EQ(hero.talentState.bond, doctest::Approx(bond.maximum));
    // The mark ran out: so did the Attack it gave.
    CHECK_EQ(hero.talentState.markSeconds, 0.0f);
    CHECK_EQ(party.petAttackActorId(), 0u);
    CHECK_EQ(summonerPetHitDamage(party, 501, 700, 100), 100);
    // A mark does not end an Attack the player gave to another monster since.
    MawSoloTalents::markPrey(party, 0, 702);
    party.setPetAttackActorId(703);
    MawSoloTalents::update(party, 0.0f, 0.0f, false, 6.0f);
    CHECK_EQ(party.petAttackActorId(), 703u);
    // Calm: the meter drains as rage does.
    hero.talentState.bond = bond.maximum;
    MawSoloTalents::update(party, 0.0f, 0.0f, true, 2.0f);
    CHECK_EQ(hero.talentState.bond, doctest::Approx(bond.maximum - 2.0f * bond.drainPerSecond));
    // Not in combat-free time: no drain.
    MawSoloTalents::update(party, 0.0f, 0.0f, false, 2.0f);
    CHECK_EQ(hero.talentState.bond, doctest::Approx(bond.maximum - 2.0f * bond.drainPerSecond));
    // Feeding Frenzy's seconds run down there too.
    hero.talentState.frenzySeconds = 3.0f;
    MawSoloTalents::update(party, 0.0f, 0.0f, false, 1.0f);
    CHECK_EQ(hero.talentState.frenzySeconds, doctest::Approx(2.0f));
    CHECK_EQ(MawSoloTalents::feedingFrenzySeconds(hero), 0.0f);
    learn(hero, "feeding_frenzy", 3);
    CHECK_EQ(MawSoloTalents::feedingFrenzySeconds(hero), doctest::Approx(10.0f));
}

TEST_CASE("Bloodied Pact: a Sacrifice whose blast kills leaves the spell ready")
{
    const ShippedTalents shipped;
    const std::unique_ptr<MawRules> solo = mawRules(true);
    const MonsterTable &monsters = commandMonsters();

    for (const bool pact : {false, true})
    {
        for (const bool kills : {false, true})
        {
            CAPTURE(pact);
            CAPTURE(kills);
            Party party = summoner(SkillMastery::Master, &solo->gameRules(), true);

            if (pact)
            {
                learn(*party.member(0), "bloodied_pact", 1);
            }

            REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Master, monsters)
                        .summoned);
            CommandTestWorld world;
            world.bindMonsterTable(&monsters);
            addBody(world, party, 0, 501, 300.0f, 0.0f);
            addMonster(world, 601, 400.0f, 0.0f, kills ? 1 : 1000000);
            const SummoningCastResult result =
                castSummoningSpell(party, world, castOf(SpellId::SummonSacrificeAlly, SkillMastery::Master));
            REQUIRE(result.succeeded);
            CHECK_EQ(result.cooldownReset, pact && kills);
        }
    }
}

TEST_CASE("Last Stand: a killing blow takes a pet instead, once per cooldown; the cooldown is saved")
{
    const ShippedTalents shipped;
    const std::unique_ptr<MawRules> solo = mawRules(true);
    const MonsterTable &monsters = commandMonsters();
    Party party = summoner(SkillMastery::Grandmaster, &solo->gameRules(), true);
    Character &hero = *party.member(0);

    // Without the talent nothing happens.
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Grandmaster, monsters).summoned);
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Fiend, SkillMastery::Grandmaster, monsters).summoned);
    CHECK_EQ(MawSoloTalents::lastStand(party, 0, 150, 100), 150);
    learn(hero, "last_stand", 2);
    // A blow that does not kill is not its business.
    CHECK_EQ(MawSoloTalents::lastStand(party, 0, 50, 100), 50);
    // A killing blow: the weaker pet dies for the hero, and the 4 minutes start.
    party.summonedPets()[1].currentHp = 5;
    CHECK_EQ(MawSoloTalents::lastStand(party, 0, 150, 100), 0);
    CHECK_FALSE(party.summonedPets()[0].killRequested);
    CHECK(party.summonedPets()[1].killRequested);
    CHECK_EQ(talentCooldownRemaining(hero, "last_stand"), doctest::Approx(240.0f));
    // Not again while it cools down.
    CHECK_EQ(MawSoloTalents::lastStand(party, 0, 150, 100), 150);
    MawSoloTalents::update(party, 0.0f, 0.0f, false, 100.0f);
    CHECK_EQ(talentCooldownRemaining(hero, "last_stand"), doctest::Approx(140.0f));

    // The cooldown rides in the saved talent state; the bond meter and the mark are not saved.
    hero.talentState.bond = 40.0f;
    hero.talentState.markActorId = 9;
    hero.talentState.markSeconds = 3.0f;
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.saveName = "last stand";
    save.party = party.snapshot();
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm_summoner_command.oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const std::optional<GameSaveData> restored = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    const Character &loaded = restored->party.members[0];
    CHECK_EQ(talentCooldownRemaining(loaded, "last_stand"), doctest::Approx(140.0f));
    CHECK_EQ(talentRank(loaded, "last_stand"), 2);
    CHECK_EQ(loaded.talentState.bond, 0.0f);
    CHECK_EQ(loaded.talentState.markActorId, 0u);

    // Without a living pet the hero falls.
    party.summonedPets().clear();
    hero.talentState.cooldownSeconds.erase("last_stand");
    CHECK_EQ(MawSoloTalents::lastStand(party, 0, 150, 100), 150);
}

TEST_CASE("pet spots: the Beast ahead and aside, away from the Fiend; nothing idle in the crosshair's line")
{
    PetActorOrders orders;
    orders.ownerYawRadians = 0.0f;
    const float beastRadius = 100.0f;
    float beastX = 0.0f;
    float beastY = 0.0f;
    float fiendX = 0.0f;
    float fiendY = 0.0f;
    // The Beast summoned first (slot 0), the Fiend second (slot 1).
    petHomePoint(orders, SummonedPetKind::Beast, {}, beastRadius, beastX, beastY);
    orders.slot = 1;
    petHomePoint(orders, SummonedPetKind::Fiend, {}, 0.0f, fiendX, fiendY);
    orders.slot = 0;
    // About 350 out for a radius of 100, 40 degrees off the facing, ahead; the Fiend behind on the other side.
    CHECK_EQ(std::hypot(beastX, beastY), doctest::Approx(orders.guardDistance + orders.guardSizeShare * beastRadius));
    CHECK_EQ(std::hypot(beastX, beastY), doctest::Approx(350.0f));
    CHECK_EQ(std::atan2(beastY, beastX) * 180.0f / 3.14159265f, doctest::Approx(40.0f).epsilon(0.01));
    CHECK_GT(beastX, 0.0f);
    CHECK_LT(fiendX, 0.0f);
    CHECK_LT(beastY * fiendY, 0.0f);
    CHECK_FALSE(petBlocksView(orders, beastX, beastY, beastRadius));
    CHECK_FALSE(petBlocksView(orders, fiendX, fiendY, 80.0f));
    // A bigger body stands further out.
    float bigX = 0.0f;
    float bigY = 0.0f;
    petHomePoint(orders, SummonedPetKind::Beast, {}, 200.0f, bigX, bigY);
    CHECK_GT(std::hypot(bigX, bigY), std::hypot(beastX, beastY));
    CHECK_FALSE(petBlocksView(orders, bigX, bigY, 200.0f));
    // A second Beast takes the other side.
    orders.slot = 1;
    float secondX = 0.0f;
    float secondY = 0.0f;
    petHomePoint(orders, SummonedPetKind::Beast, {}, beastRadius, secondX, secondY);
    CHECK_LT(secondY * beastY, 0.0f);
    orders.slot = 0;
    // Facing a threat straight ahead the Beast still stands aside of the line of sight.
    PetThreat threat;
    threat.actorId = 7;
    threat.x = 600.0f;
    threat.y = 10.0f;
    threat.partyX = 0.0f;
    threat.partyY = 0.0f;
    threat.aggressive = true;
    threat.visible = true;
    threat.fightsParty = true;
    petHomePoint(orders, SummonedPetKind::Beast, {threat}, beastRadius, beastX, beastY);
    CHECK_FALSE(petBlocksView(orders, beastX, beastY, beastRadius));
    // A body straight ahead blocks the view; one well to the side does not.
    CHECK(petBlocksView(orders, 300.0f, 0.0f, 100.0f));
    CHECK(petBlocksView(orders, 300.0f, 120.0f, 100.0f));
    CHECK_FALSE(petBlocksView(orders, 300.0f, 400.0f, 100.0f));
    CHECK_FALSE(petBlocksView(orders, -300.0f, 0.0f, 100.0f));
}
