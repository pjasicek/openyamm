// Doomfall's boss affixes under the Standard rules (game/rules/DoomfallAffixes.h, devdocs/hotn/MUTATORS.md).
#include "doctest/doctest.h"
#include "game/gameplay/ActorNameText.h"
#include "game/gameplay/GameplayMonsterSpawn.h"
#include "game/maps/SaveGame.h"
#include "game/outdoor/OutdoorWorldRuntime.h"
#include "game/rules/BossAffixes.h"
#include "game/rules/BossRuntime.h"
#include "game/rules/CombatRules.h"
#include "game/rules/DoomfallAffixes.h"
#include "game/rules/GameRules.h"
#include "game/rules/MonsterRules.h"
#include "game/rules/RandomStreams.h"
#include "tests/PartySpellTestHarness.h"
#include "tests/TestTempPath.h"

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <map>
#include <optional>
#include <random>
#include <set>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
ActorRulesetFacts bossOf(DoomfallAffix affix, int level = 50)
{
    ActorRulesetFacts facts;
    facts.level = level;
    facts.bossAffix = uint8_t(affix);
    return facts;
}

// A flat map with one boss on it, recording what its powers ask of the world.
class BossWorld : public OpenYAMM::Tests::PartySpellTestWorldRuntime
{
public:
    struct Launch
    {
        float heading = 0;
        float horizontal = 0;
        float vertical = 0;
    };

    BossWorld(DoomfallAffix affix, float bossX, int currentHp = 1000)
    {
        PartySeed seed;
        seed.members.resize(2);

        for (Character &member : seed.members)
        {
            member.health = member.maxHealth = 1000;
            member.spellPoints = member.maxSpellPoints = 200;
        }

        party_.seed(seed);
        bindParty(&party_);
        bindEventRuntimeState(&events_);
        setPartyPosition(0, 0, 0);
        boss.actorId = 7;
        boss.monsterId = 195;
        boss.preciseX = bossX;
        boss.currentHp = currentHp;
        boss.maxHp = 1000;
        boss.hostileToParty = true;
        boss.hasDetectedParty = true;
        boss.rulesetFacts = bossOf(affix);
        GameplayRuntimeActorState state = {};
        state.actorId = boss.actorId;
        state.monsterId = boss.monsterId;
        state.preciseX = bossX;
        state.currentHp = currentHp;
        state.maxHp = 1000;
        addActor(state);
    }

    bool actorRulesView(size_t index, GameplayActorRulesView &view) const override
    {
        view = boss;
        return index == 0;
    }

    ActorRulesetFacts *mutableActorRulesetFacts(size_t) override { return &boss.rulesetFacts; }

    bool healMapActor(size_t, int amount) override
    {
        healed += amount;
        boss.currentHp = std::min(boss.maxHp, boss.currentHp + amount);
        return true;
    }

    bool launchParty(float heading, float horizontal, float vertical) override
    {
        launches.push_back({heading, horizontal, vertical});
        return true;
    }

    std::vector<size_t> spawnMonsters(const GameplayMonsterSpawnRequest &request) override
    {
        spawned += int(request.count);
        return {};
    }

    bool blinkActorTo(size_t, float x, float y, float) override
    {
        boss.preciseX = x;
        boss.preciseY = y;
        ++blinks;
        return true;
    }

    void hitMember(CombatDamageType type = CombatDamageType::Physical)
    {
        standardGameRules().combat.applyMonsterHitEffects(
            party_, this, 0, boss.rulesetFacts, boss.actorId, 10, type);
    }

    void run(float seconds)
    {
        for (float time = 0; time < seconds; time += 0.25f)
        {
            bossRuntime().updateDoomfall(*this, 0.25f);
        }
    }

    Party party_;
    EventRuntimeState events_;
    GameplayActorRulesView boss;
    std::vector<Launch> launches;
    int healed = 0;
    int spawned = 0;
    int blinks = 0;
};

bool has(const Character &member, CharacterCondition condition)
{
    return member.conditions.test(size_t(condition));
}
}

TEST_CASE("Standard Doomfall bosses roll every Doomfall affix and never a MAW one")
{
    const MonsterRules &monsters = standardGameRules().monsters;
    std::map<uint8_t, int> rolled;
    constexpr int Rolls = 20000;

    for (uint64_t seed = 1; seed <= Rolls; ++seed)
    {
        ActorRulesetFacts facts;
        facts.level = 50;
        REQUIRE(monsters.makeBoss(facts, seed * 7919, 0));
        REQUIRE(findDoomfallAffix(facts.bossAffix) != nullptr);
        CHECK_EQ(facts.crypticAffix, 0);
        ++rolled[facts.bossAffix];
    }

    int elites = 0;

    for (const DoomfallAffixEntry &entry : doomfallAffixes())
    {
        CHECK_MESSAGE(rolled.contains(uint8_t(entry.affix)), entry.name);
        CHECK_EQ(findDoomfallAffix(uint8_t(entry.affix)), &entry);
        CHECK_EQ(bossAffixName(uint8_t(entry.affix)), entry.name);
        elites += entry.elite() ? rolled[uint8_t(entry.affix)] : 0;
    }

    CHECK_EQ(doomfallAffixes().size(), 55);
    CHECK(double(elites) / Rolls == doctest::Approx(0.15).epsilon(0.1));
    CHECK_LT(rolled[uint8_t(DoomfallAffix::Stinky)] * 4, rolled[uint8_t(DoomfallAffix::Terror)]);

    for (const uint8_t unknown : {uint8_t(0), uint8_t(21), uint8_t(63), uint8_t(107), uint8_t(127), uint8_t(140)})
    {
        CHECK(findDoomfallAffix(unknown) == nullptr);
    }

    ActorRulesetFacts facts;
    CHECK_FALSE(monsters.makeBoss(facts, 5, 120));
}

TEST_CASE("Doomfall elites have their powers, more health and their name")
{
    const MonsterRules &monsters = standardGameRules().monsters;
    ActorRulesetFacts plain;
    ActorRulesetFacts elite;
    ActorRulesetFacts colossus;
    plain.level = elite.level = colossus.level = 50;
    REQUIRE(monsters.makeBoss(plain, 9, uint8_t(DoomfallAffix::Terror)));
    REQUIRE(monsters.makeBoss(elite, 9, uint8_t(DoomfallAffix::ElitePhantom)));
    REQUIRE(monsters.makeBoss(colossus, 9, uint8_t(DoomfallAffix::EliteColossus)));
    CHECK(elite.bossHealthMultiplier == doctest::Approx(plain.bossHealthMultiplier * 1.25f));
    CHECK(colossus.bossHealthMultiplier == doctest::Approx(plain.bossHealthMultiplier * 1.5f));

    for (const DoomfallAffix power : {DoomfallAffix::VoidStalker, DoomfallAffix::Shadow, DoomfallAffix::Terror,
             DoomfallAffix::Elusive})
    {
        CHECK(doomfallHasAffix(elite, power));
    }

    CHECK_FALSE(doomfallHasAffix(elite, DoomfallAffix::Berserker));
    CHECK_FALSE(doomfallHasAffix(elite, DoomfallAffix::None));
    CHECK_FALSE(mawHasBossAffix(elite, MawBossAffix::Shadow));
    CHECK_EQ(monsters.actorDisplayName(elite, "Ogre"), "Elite Phantom Ogre");
    CHECK_EQ(localizedActorName("Elite Phantom Ogre"), "Elite Phantom Ogre");
    CHECK_EQ(monsters.actorBadges(elite), std::vector<std::string>{"maw_boss_skull"});
    CHECK_EQ(monsters.actorBadges(bossOf(DoomfallAffix::Thorn)),
        std::vector<std::string>{"maw_boss_skull", "maw_boss_thorn"});
    CHECK_EQ(monsters.actorBadges(bossOf(DoomfallAffix::Morpheus)), std::vector<std::string>{"maw_boss_skull"});
    CHECK_GT(monsters.actorDrawScale(elite, false), monsters.actorDrawScale(plain, false));
}

TEST_CASE("Doomfall wards stop the damage they name")
{
    const CombatRules &combat = standardGameRules().combat;
    std::mt19937 rng(7);
    const auto deal = [&](DoomfallAffix affix, int amount, CombatDamageType type, int fire = 0)
    {
        MonsterDamageHit hit = {};
        hit.amount = amount;
        hit.type = type;
        hit.targetFacts = bossOf(affix);
        hit.pRng = &rng;

        if (fire > 0)
        {
            hit.weaponElements.emplace();
            hit.weaponElements->fire = fire;
        }

        return combat.damageToMonster(hit);
    };

    CHECK_EQ(deal(DoomfallAffix::Stormshell, 100, CombatDamageType::Fire), 0);
    CHECK_EQ(deal(DoomfallAffix::Stormshell, 100, CombatDamageType::Physical), 100);
    CHECK_EQ(deal(DoomfallAffix::Stormshell, 100, CombatDamageType::Physical, 30), 70);
    CHECK_EQ(deal(DoomfallAffix::Diamondskin, 100, CombatDamageType::Physical), 45);
    CHECK_EQ(deal(DoomfallAffix::Diamondskin, 100, CombatDamageType::Fire), 100);
    const int heavy = int(std::lround(1000 - 2.2 * std::pow(50, 1.05)));
    CHECK_EQ(deal(DoomfallAffix::Diamondskin, 1000, CombatDamageType::Physical), heavy);

    int parried = 0;

    for (int blow = 0; blow < 3000; ++blow)
    {
        parried += deal(DoomfallAffix::Elusive, 100, CombatDamageType::Physical) == 0 ? 1 : 0;
    }

    CHECK(parried / 3000.0 == doctest::Approx(0.33).epsilon(0.1));
}

TEST_CASE("Doomfall Berserkers and Smashers hit harder")
{
    CHECK(doomfallBerserkerFactor(1) == doctest::Approx(1));
    CHECK(doomfallBerserkerFactor(0.5) == doctest::Approx(1.4));
    CHECK(doomfallBerserkerFactor(0.3) == doctest::Approx(1.56));
    CHECK(doomfallBerserkerFactor(0.1) == doctest::Approx(2.5));
    CHECK(doomfallBerserkerFactor(0) == doctest::Approx(2.5));
    CHECK_EQ(doomfallMoveSpeedFactor(bossOf(DoomfallAffix::Berserker), 299, 1000), 1.25f);
    CHECK_EQ(doomfallMoveSpeedFactor(bossOf(DoomfallAffix::Berserker), 300, 1000), 1.0f);
    CHECK_EQ(doomfallBaseMoveSpeed(bossOf(DoomfallAffix::Swift), 400), 700);
    CHECK_EQ(doomfallBaseMoveSpeed(bossOf(DoomfallAffix::Swift), 100), 250);
    CHECK_EQ(doomfallBaseMoveSpeed(bossOf(DoomfallAffix::Swift), 0), 0);

    std::mt19937 rng(7);
    int smashed = 0;

    for (int blow = 0; blow < 3000; ++blow)
    {
        CharacterDamageHit hit = {};
        hit.amount = 100;
        hit.attackerFacts = bossOf(DoomfallAffix::Smasher);
        hit.pRng = &rng;
        applyDoomfallBlow(hit);
        CHECK((hit.amount == 100 || hit.amount == 300));
        smashed += hit.amount == 300 ? 1 : 0;
    }

    CHECK(smashed / 3000.0 == doctest::Approx(0.33).epsilon(0.1));
}

TEST_CASE("Doomfall bosses' blows leave their conditions")
{
    const std::vector<std::pair<DoomfallAffix, CharacterCondition>> certain = {
        {DoomfallAffix::Enfeebler, CharacterCondition::Weak}, {DoomfallAffix::Morpheus, CharacterCondition::Asleep},
        {DoomfallAffix::Terror, CharacterCondition::Fear}, {DoomfallAffix::Brewmaster, CharacterCondition::Drunk},
        {DoomfallAffix::Horror, CharacterCondition::Insane},
        {DoomfallAffix::Venomous, CharacterCondition::PoisonSevere},
        {DoomfallAffix::Plagueborn, CharacterCondition::DiseaseSevere}};

    for (const auto &[affix, condition] : certain)
    {
        BossWorld world(affix, 200);
        world.hitMember();
        CHECK(has(world.party_.members()[0], condition));
        CHECK_FALSE(has(world.party_.members()[1], condition));
    }

    BossWorld punisher(DoomfallAffix::Punisher, 200);
    punisher.hitMember();
    CHECK_FALSE(has(punisher.party_.members()[0], CharacterCondition::Eradicated));
    punisher.party_.member(0)->health = 300;
    punisher.hitMember(CombatDamageType::Fire);
    CHECK_FALSE(has(punisher.party_.members()[0], CharacterCondition::Eradicated));
    punisher.hitMember();
    CHECK(has(punisher.party_.members()[0], CharacterCondition::Eradicated));
}

TEST_CASE("Doomfall bosses' blows drain and wound")
{
    BossWorld bleeder(DoomfallAffix::Bleeder, 200);
    bleeder.hitMember();
    CHECK_EQ(bleeder.party_.members()[0].health, 900);

    BossWorld vampire(DoomfallAffix::ManaVampire, 200);
    vampire.hitMember();
    CHECK_EQ(vampire.party_.members()[0].spellPoints, 0);
    CHECK_EQ(vampire.party_.members()[1].spellPoints, 200);

    BossWorld ager(DoomfallAffix::Souldrinker, 200);
    ager.hitMember();
    CHECK_EQ(ager.party_.members()[0].ageModifier, 1);

    // An attack on the whole party heals it once.
    BossWorld drinker(DoomfallAffix::Lifedrinker, 200, 500);
    drinker.hitMember();
    drinker.hitMember();
    CHECK_EQ(drinker.healed, 70);
}

TEST_CASE("Doomfall bosses throw the party they strike")
{
    BossWorld ram(DoomfallAffix::Ironram, 200);
    ram.hitMember();
    ram.hitMember();
    REQUIRE_EQ(ram.launches.size(), 1u);
    // Straight away from the boss, which stands to the east.
    CHECK(std::cos(ram.launches[0].heading) == doctest::Approx(-1));
    CHECK_GT(ram.launches[0].horizontal, 1000);

    BossWorld shaker(DoomfallAffix::Skyshaker, 200);
    shaker.hitMember();
    REQUIRE_EQ(shaker.launches.size(), 1u);
    CHECK_GT(shaker.launches[0].vertical, 1000);

    BossWorld puller(DoomfallAffix::Puller, 200);
    const PartyHitOnMonster hit = {
        .pTarget = &puller.boss.rulesetFacts, .damage = 10, .pWorld = &puller, .targetActorIndex = 0};
    standardGameRules().combat.applyPartyHitEffects(puller.party_, hit);
    REQUIRE_EQ(puller.launches.size(), 1u);
    CHECK(std::cos(puller.launches[0].heading) == doctest::Approx(1));

    // Another player's party is struck: this game's party stays where it is.
    BossWorld elsewhere(DoomfallAffix::Ironram, 200);
    Party guest = elsewhere.party_;
    standardGameRules().combat.applyMonsterHitEffects(
        guest, &elsewhere, 0, elsewhere.boss.rulesetFacts, 7, 10, CombatDamageType::Physical);
    CHECK(elsewhere.launches.empty());
}

TEST_CASE("Doomfall Thorn and Reflecting bosses return what strikes them")
{
    const auto left = [](DoomfallAffix affix, CombatDamageType type)
    {
        BossWorld world(affix, 200);
        const PartyHitOnMonster hit = {.pTarget = &world.boss.rulesetFacts, .damage = 100, .type = type};
        standardGameRules().combat.applyPartyHitEffects(world.party_, hit);
        return world.party_.members()[0].health;
    };
    CHECK_EQ(left(DoomfallAffix::Thorn, CombatDamageType::Physical), 900);
    CHECK_EQ(left(DoomfallAffix::Thorn, CombatDamageType::Fire), 1000);
    CHECK_EQ(left(DoomfallAffix::Reflecting, CombatDamageType::Fire), 900);
    CHECK_EQ(left(DoomfallAffix::Reflecting, CombatDamageType::Physical), 1000);
}

TEST_CASE("Doomfall auras reach the party by distance")
{
    BossWorld near(DoomfallAffix::Leecher, 100, 500);
    near.run(5);
    CHECK_LT(near.party_.members()[0].health, 900);
    CHECK_LT(near.party_.members()[0].spellPoints, 180);
    CHECK_GT(near.healed, 100);
    near.run(120);
    CHECK_GE(near.party_.members()[0].health, 1);

    BossWorld far(DoomfallAffix::Leecher, 1600, 500);
    far.run(5);
    CHECK_EQ(far.party_.members()[0].health, 1000);

    BossWorld mana(DoomfallAffix::ManaLeecher, 100);
    mana.run(5);
    CHECK_EQ(mana.party_.members()[0].health, 1000);
    CHECK_LT(mana.party_.members()[0].spellPoints, 150);

    BossWorld mud(DoomfallAffix::Mudguard, 1000);
    mud.run(0.25f);
    CHECK(mud.bossRuntime().mudNearby());
    mud.boss.preciseX = 1300;
    mud.run(0.25f);
    CHECK_FALSE(mud.bossRuntime().mudNearby());

    BossWorld immolator(DoomfallAffix::Immolator, 300);
    immolator.run(9);
    CHECK_EQ(immolator.party_.members()[1].health, 900);
    immolator.run(2);
    CHECK_EQ(immolator.party_.members()[1].health, 800);

    BossWorld stinky(DoomfallAffix::Stinky, 1000);
    stinky.run(1);
    CHECK(has(stinky.party_.members()[1], CharacterCondition::PoisonSevere));
    CHECK(has(stinky.party_.members()[1], CharacterCondition::DiseaseSevere));
}

TEST_CASE("Doomfall bosses recover, bud and blink on their own")
{
    BossWorld survivor(DoomfallAffix::Survivor, 200, 250);
    survivor.run(9);
    CHECK_EQ(survivor.boss.currentHp, 250);
    survivor.run(2);
    CHECK_EQ(survivor.boss.currentHp, 1000);
    survivor.boss.currentHp = 100;
    survivor.run(20);
    CHECK_EQ(survivor.boss.currentHp, 100);

    BossWorld regenerating(DoomfallAffix::Regenerating, 200, 500);
    regenerating.run(10);
    CHECK_GT(regenerating.healed, 100);
    CHECK_LT(regenerating.healed, 140);

    BossWorld healer(DoomfallAffix::Healer, 200, 100);
    healer.run(24);
    CHECK_EQ(healer.boss.currentHp, 350);
    healer.run(3);
    CHECK_EQ(healer.boss.currentHp, 600);

    BossWorld clayey(DoomfallAffix::Clayey, 200, 590);
    clayey.run(3);
    CHECK_EQ(clayey.spawned, 2);
    clayey.boss.currentHp = 0;
    clayey.boss.isDead = true;
    clayey.run(3);
    CHECK_EQ(clayey.spawned, 2 + 5);

    BossWorld blinker(DoomfallAffix::Blinker, 1000);
    blinker.run(1);
    CHECK_EQ(blinker.blinks, 1);
    CHECK_GT(blinker.boss.preciseX, 0);

    BossWorld stalker(DoomfallAffix::VoidStalker, 1000);
    stalker.run(1);
    CHECK_EQ(stalker.blinks, 1);
    CHECK_LT(stalker.boss.preciseX, 0);

    BossWorld distant(DoomfallAffix::Blinker, 2500);
    distant.run(10);
    CHECK_EQ(distant.blinks, 0);
}

TEST_CASE("a save keeps a Doomfall boss's affix and how often it used its power")
{
    OutdoorWorldRuntime::MapActorState actor;
    actor.rulesetFacts = bossOf(DoomfallAffix::EliteColossus);
    actor.rulesetFacts.bossPowerUses = 3;
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.hasOutdoorRuntimeState = true;
    save.outdoorWorld.mapActors.push_back(actor);
    save.outdoorWorldStates[save.mapFileName] = save.outdoorWorld;
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm_doomfall_boss.oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error);
    const std::optional<GameSaveData> restored = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error);
    REQUIRE_EQ(restored->outdoorWorldStates.at("oute3.odm").mapActors.size(), 1u);
    const ActorRulesetFacts &loaded = restored->outdoorWorldStates.at("oute3.odm").mapActors[0].rulesetFacts;
    CHECK_EQ(loaded.bossAffix, uint8_t(DoomfallAffix::EliteColossus));
    CHECK_EQ(loaded.bossPowerUses, 3);
    CHECK(loaded == actor.rulesetFacts);
}
