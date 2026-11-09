// MAW's later boss affixes (Unstoppable, Berserker, Cryptic, Skilled) and Dragon Fear's Dragon Ability durations
// (docs/maw/UPSTREAM_SYNC_8fbb48d1.md §2, S1).
#include "doctest/doctest.h"
#include "game/maps/SaveGame.h"
#include "game/outdoor/OutdoorWorldRuntime.h"
#include "game/party/Party.h"
#include "game/party/SpellIds.h"
#include "game/rules/CombatRules.h"
#include "game/rules/CorpseLoot.h"
#include "game/rules/DoomfallAffixes.h"
#include "game/rules/GameRules.h"
#include "game/rules/MonsterRules.h"
#include "game/rules/SpellRules.h"
#include "game/rules/maw/MawMonsterRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/rules/maw/MawSpellFormulas.h"
#include "game/tables/ItemTable.h"
#include "game/tables/MapStats.h"
#include "game/tables/MonsterTable.h"
#include "tests/TestTempPath.h"

#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <random>
#include <set>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
std::string readSource(const std::string &path)
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / path);
    return std::string((std::istreambuf_iterator<char>(input)), std::istreambuf_iterator<char>());
}

// The shipped map levels plus exclusiontest.blv excluding Swapper, inside the exclusions block a world may already
// declare (Amber's Castle Amber) or in a new one.
std::string withSwapperExclusion(std::string text)
{
    const std::string entry = "  exclusiontest.blv: [Swapper]\n";
    const size_t key = text.find("\nboss_affix_exclusions:");
    if (key == std::string::npos)
    {
        return text + "\nboss_affix_exclusions:\n" + entry;
    }
    const size_t lineEnd = text.find('\n', key + 1);
    return text.insert(lineEnd == std::string::npos ? text.size() : lineEnd + 1, entry);
}

MawItemData installedItemData()
{
    MawItemData data;
    std::string error;
    REQUIRE_MESSAGE(data.loadFromYaml(readSource("assets_dev/engine/rulesets/maw/data/items.yml"), error), error);
    return data;
}

MawCraftingData installedCraftingData()
{
    MawCraftingData data;
    std::string error;
    REQUIRE_MESSAGE(data.loadFromYaml(readSource("assets_dev/engine/rulesets/maw/data/crafting.yml"), error), error);
    return data;
}

ActorRulesetFacts bossFacts(MawBossAffix affix, MawBossAffix hidden = MawBossAffix::None)
{
    ActorRulesetFacts facts;
    facts.level = 50;
    facts.familyLevel = 40;
    facts.tier = 2;
    facts.bossAffix = uint8_t(affix);
    facts.crypticAffix = uint8_t(hidden);
    return facts;
}

Character member(uint32_t level)
{
    Character character;
    character.name = "Member";
    character.className = "Knight";
    character.level = level;
    character.maxHealth = 1000;
    character.health = 1000;
    return character;
}
}

TEST_CASE("Doomfall chooses eligible Standard bosses by visit seed even without a C tier")
{
    const MonsterRules &monsters = standardGameRules().monsters;
    Party party;
    MapStatsEntry map = {};
    map.fileName = "out05.odm";
    GameplayBolsterRuntimeContext context = {.pMap = &map, .pParty = &party, .visitSeed = 42};
    MonsterTable::MonsterStatsEntry stats;
    stats.id = 11000;
    stats.level = 8;
    stats.pictureName = "Scorpion A";
    MonsterTable::MonsterStatsEntry wimp = stats;
    wimp.aiType = MonsterTable::MonsterAiType::Wimp;
    MonsterTable::MonsterStatsEntry unique = stats;
    unique.pictureName = "zReactor";
    std::vector<ActorRulesetFacts> facts(126);
    std::vector<MapMonsterPlacement> placements;

    for (ActorRulesetFacts &actor : facts)
    {
        placements.push_back({.pStats = &stats, .hostile = true, .pFacts = &actor});
    }

    placements[0].named = true;
    placements[1].scripted = true;
    placements[2].hostile = false;
    placements[3].protectedActor = true;
    placements[4].pStats = &wimp;
    placements[5].pStats = &unique;
    CHECK_FALSE(monsters.placeMapMonsters(context, placements));
    party.setDoomfall({.bosses = 4});
    REQUIRE(monsters.placeMapMonsters(context, placements));
    const auto boss = [](const ActorRulesetFacts &roll) { return roll.bossAffix != 0; };
    CHECK_EQ(std::count_if(facts.begin(), facts.end(), boss), 4);
    CHECK(std::none_of(facts.begin(), facts.begin() + 6, boss));

    const std::vector<ActorRulesetFacts> first = facts;
    std::fill(facts.begin(), facts.end(), ActorRulesetFacts{});
    REQUIRE(monsters.placeMapMonsters(context, placements));
    CHECK(facts == first);

    ++context.visitSeed;
    std::fill(facts.begin(), facts.end(), ActorRulesetFacts{});
    REQUIRE(monsters.placeMapMonsters(context, placements));
    CHECK(facts != first);
}

TEST_CASE("Standard Doomfall makes a place_mon boss its group's one boss")
{
    const MonsterRules &monsters = standardGameRules().monsters;
    Party party;
    MapStatsEntry map = {};
    map.fileName = "7out01.odm";
    GameplayBolsterRuntimeContext context = {.pMap = &map, .pParty = &party, .visitSeed = 42};
    MonsterTable::MonsterStatsEntry stats;
    stats.id = 11000;
    stats.level = 8;
    stats.pictureName = "Scorpion A";
    std::vector<ActorRulesetFacts> facts(400);
    std::vector<MapMonsterPlacement> placements;

    for (size_t index = 0; index < facts.size(); ++index)
    {
        // Index 0 leads the pack of group 33 (indices 0-99): named, its place_mon row marked a boss.
        placements.push_back({.pStats = &stats, .named = index == 0, .hostile = true, .pFacts = &facts[index],
            .uniqueNameId = index == 0 ? 166 : 0, .forcedBoss = index == 0, .group = index < 100 ? 33u : 0u});
    }

    // Without Doomfall's bosses Standard has none, not even the leader.
    CHECK_FALSE(monsters.placeMapMonsters(context, placements));
    CHECK_EQ(facts[0].bossAffix, 0);

    party.setDoomfall({.bosses = 4});
    REQUIRE(monsters.placeMapMonsters(context, placements));
    CHECK_NE(facts[0].bossAffix, 0);
    size_t others = 0;

    for (size_t index = 1; index < facts.size(); ++index)
    {
        CAPTURE(index);

        if (facts[index].bossAffix != 0)
        {
            CHECK_GE(index, 100u);
            ++others;
        }
    }

    // The random picks still happen outside the pack: 1 + (300 - 1) / 30.
    CHECK_EQ(others, 10u);
}

TEST_CASE("Standard Doomfall bosses keep their rolls on resolve and reward once, and older MAW ones their powers")
{
    const GameRules &rules = standardGameRules();
    MonsterTable::MonsterStatsEntry stats;
    stats.id = 195;
    stats.hitPoints = 129;
    stats.speed = 300;
    stats.loot.goldDiceRolls = 5;
    stats.loot.goldDiceSides = 6;
    ActorRulesetFacts facts;
    facts.level = stats.level = 24;
    REQUIRE(rules.monsters.makeBoss(facts, 77, uint8_t(DoomfallAffix::Swift)));
    const GameplayMonsterBolsterResult first =
        rules.monsters.resolveMonster({.pExistingFacts = &facts}, stats, nullptr);
    CHECK_EQ(first.moveSpeed, 525);
    CHECK_GT(first.maxHp, stats.hitPoints * 2);
    CHECK_EQ(first.maxHp, first.rulesetFacts.maxHp);
    CHECK_EQ(first.rewardMultiplier, 1.0f);
    const GameplayMonsterBolsterResult reload =
        rules.monsters.resolveMonster({.pExistingFacts = &first.rulesetFacts}, stats, nullptr);
    CHECK_EQ(reload.maxHp, first.maxHp);
    CHECK_EQ(reload.moveSpeed, first.moveSpeed);
    CHECK_EQ(rules.monsters.actorDisplayName(facts, "Orc"), "Swift Orc");
    CHECK_EQ(rules.monsters.actorBadges(facts), std::vector<std::string>{"maw_boss_skull", "maw_boss_swift"});
    CorpseLootContext corpse = {.pStats = &stats, .pFacts = &facts};
    const CorpseLoot loot = rules.monsters.corpseLoot(corpse);
    CHECK_EQ(loot.loot.goldDiceRolls, 15);
    CHECK_EQ(loot.loot.itemChance, 100);
    corpse.part = CorpseLootPart::Extras;
    CHECK_EQ(rules.monsters.corpseLoot(corpse).loot.itemChance, 0);

    std::mt19937 rng(7);
    const ActorRulesetFacts cryptic = bossFacts(MawBossAffix::Cryptic, MawBossAffix::Adamantite);
    CHECK_EQ(resolveDamageToMonster(rules.combat, 40, CombatDamageType::Irresistible, 0, 0, rng, cryptic), 10);
    CHECK(rules.spells.ignoresCrowdControl(bossFacts(MawBossAffix::Unstoppable)));
}

TEST_CASE("Doomfall runs each boss hit effect once under both Standard and vanilla MAW")
{
    MawRules maw(RulesetOptions{}, MawMapLevels{}, installedItemData());
    const GameRules *rules[] = {&standardGameRules(), &maw.gameRules()};

    for (const GameRules *pRules : rules)
    {
        const CombatRules &combat = pRules->combat;
        const std::vector<std::string> outgoing = combat.damageToMonsterStages().stageNames();
        const std::vector<std::string> incoming = combat.damageToCharacterStages().stageNames();
        CHECK_EQ(std::count(outgoing.begin(), outgoing.end(), "boss-affixes"), 1);
        CHECK_EQ(std::count(incoming.begin(), incoming.end(), "boss-affixes"), 1);

        PartySeed seed;
        seed.members.resize(1);
        seed.members[0].health = seed.members[0].maxHealth = 1000;
        Party party;
        party.seed(seed);
        party.setRules(pRules);
        const ActorRulesetFacts target = bossFacts(MawBossAffix::Cryptic, MawBossAffix::Reflecting);
        PartyHitOnMonster hit = {.pTarget = &target, .damage = 100};
        combat.applyPartyHitEffects(party, hit);
        CHECK_EQ(party.members()[0].health, 1000);
        hit.type = CombatDamageType::Irresistible;
        const int expected = combat.reflectedDamage(party, 0, hit.damage, hit.type);
        CHECK_GT(expected, 0);
        combat.applyPartyHitEffects(party, hit);
        CHECK_EQ(party.members()[0].health, 1000 - expected);
    }
}

TEST_CASE("MAW's later affixes are rolled, named, and not part of an Omnipotent boss")
{
    MawRules rules(RulesetOptions{}, MawMapLevels{}, installedItemData());
    const MonsterRules &monsters = rules.gameRules().monsters;
    std::set<uint8_t> rolled;

    for (uint64_t seed = 1; seed <= 4000; ++seed)
    {
        ActorRulesetFacts facts;
        facts.level = 50;
        facts.familyLevel = 40;
        REQUIRE(monsters.makeBoss(facts, seed * 7919, 0));
        rolled.insert(facts.bossAffix);
        // Only a Cryptic boss carries a hidden affix.
        CHECK_EQ(facts.crypticAffix != 0, facts.bossAffix == uint8_t(MawBossAffix::Cryptic));
    }

    // Doomfall's affixes are Standard's alone.
    CHECK(std::none_of(rolled.begin(), rolled.end(),
        [](uint8_t affix) { return findDoomfallAffix(affix) != nullptr; }));

    for (const MawBossAffix affix : {MawBossAffix::Unstoppable, MawBossAffix::Berserker, MawBossAffix::Cryptic,
             MawBossAffix::Skilled, MawBossAffix::Summoner, MawBossAffix::Shadow})
    {
        CHECK(rolled.contains(uint8_t(affix)));
    }

    // The values are saved: appended after Omnipotent.
    CHECK_EQ(int(MawBossAffix::Omnipotent), 17);
    CHECK_EQ(int(MawBossAffix::Skilled), 21);
    CHECK_EQ(mawBossAffixName(MawBossAffix::Unstoppable), "Unstoppable");
    CHECK_EQ(mawBossAffixName(MawBossAffix::Skilled), "Skilled");
    CHECK_EQ(monsters.actorDisplayName(bossFacts(MawBossAffix::Berserker), "Ogre"), "Berserker Ogre");

    const ActorRulesetFacts omnipotent = bossFacts(MawBossAffix::Omnipotent);
    CHECK(mawHasBossAffix(omnipotent, MawBossAffix::Thorn));

    for (const MawBossAffix affix :
        {MawBossAffix::Unstoppable, MawBossAffix::Berserker, MawBossAffix::Cryptic, MawBossAffix::Skilled})
    {
        CHECK_FALSE(mawHasBossAffix(omnipotent, affix));
        CHECK(mawHasBossAffix(bossFacts(affix == MawBossAffix::Cryptic ? MawBossAffix::Cryptic : affix,
                                  affix == MawBossAffix::Cryptic ? MawBossAffix::Skilled : MawBossAffix::None),
                  affix == MawBossAffix::Cryptic ? MawBossAffix::Skilled : affix));
        // No badge art for these yet: the skull alone.
        CHECK_EQ(monsters.actorBadges(bossFacts(affix)), std::vector<std::string>{"maw_boss_skull"});
    }
}

TEST_CASE("MAW Cryptic bosses fight with a hidden other affix, kept by a save")
{
    MawRules rules(RulesetOptions{}, MawMapLevels{}, installedItemData());
    const MonsterRules &monsters = rules.gameRules().monsters;
    std::set<uint8_t> hidden;

    for (uint64_t seed = 1; seed <= 600; ++seed)
    {
        ActorRulesetFacts facts;
        facts.level = 50;
        facts.familyLevel = 40;
        REQUIRE(monsters.makeBoss(facts, seed, uint8_t(MawBossAffix::Cryptic)));
        CHECK_EQ(facts.bossAffix, uint8_t(MawBossAffix::Cryptic));
        const MawBossAffix effect = MawBossAffix(facts.crypticAffix);
        CHECK(effect != MawBossAffix::None);
        CHECK(effect != MawBossAffix::Cryptic);
        CHECK(effect != MawBossAffix::Broodlord);
        CHECK(effect != MawBossAffix::Broodling);
        CHECK(effect != MawBossAffix::Omnipotent);
        CHECK_EQ(mawBossEffectAffix(facts), effect);
        CHECK(mawHasBossAffix(facts, effect));
        hidden.insert(facts.crypticAffix);

        // The same seed draws the same hidden affix.
        ActorRulesetFacts again;
        again.level = 50;
        again.familyLevel = 40;
        REQUIRE(monsters.makeBoss(again, seed, uint8_t(MawBossAffix::Cryptic)));
        CHECK_EQ(again.crypticAffix, facts.crypticAffix);
    }

    // Every other rolled affix, the later ones included.
    CHECK_EQ(hidden.size(), 17u);

    // Named Cryptic, shown with the skull alone; its hidden affix acts.
    const ActorRulesetFacts thorn = bossFacts(MawBossAffix::Cryptic, MawBossAffix::Thorn);
    CHECK_EQ(monsters.actorDisplayName(thorn, "Ogre"), "Cryptic Ogre");
    CHECK_EQ(monsters.actorBadges(thorn), std::vector<std::string>{"maw_boss_skull"});
    CHECK(mawHasBossAffix(thorn, MawBossAffix::Thorn));
    CHECK_FALSE(mawHasBossAffix(thorn, MawBossAffix::Reflecting));

    // A save keeps the hidden affix.
    OutdoorWorldRuntime::MapActorState actor;
    actor.rulesetFacts = thorn;
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.hasOutdoorRuntimeState = true;
    save.outdoorWorld.mapActors.push_back(actor);
    save.outdoorWorldStates[save.mapFileName] = save.outdoorWorld;
    const std::filesystem::path path = OpenYAMM::Tests::processTempPath("openyamm_cryptic_boss.oysav");
    std::string error;
    REQUIRE_MESSAGE(saveGameDataToPath(path, save, error), error.c_str());
    const std::optional<GameSaveData> restored = loadGameDataFromPath(path, error);
    std::filesystem::remove(path);
    REQUIRE_MESSAGE(restored.has_value(), error.c_str());
    REQUIRE_EQ(restored->outdoorWorldStates.at("oute3.odm").mapActors.size(), 1u);
    const ActorRulesetFacts &loaded = restored->outdoorWorldStates.at("oute3.odm").mapActors[0].rulesetFacts;
    CHECK_EQ(loaded.bossAffix, uint8_t(MawBossAffix::Cryptic));
    CHECK_EQ(loaded.crypticAffix, uint8_t(MawBossAffix::Thorn));
}

TEST_CASE("MAW Unstoppable bosses shrug off crowd control")
{
    MawRules rules(RulesetOptions{}, MawMapLevels{});
    const SpellRules &spells = rules.gameRules().spells;
    Character caster = member(20);
    caster.className = "Cleric";
    const ActorRulesetFacts plain = bossFacts(MawBossAffix::Thorn);
    const ActorRulesetFacts unstoppable = bossFacts(MawBossAffix::Unstoppable);
    const ActorRulesetFacts cryptic = bossFacts(MawBossAffix::Cryptic, MawBossAffix::Unstoppable);
    uint64_t key = 1;

    const auto cast = [&](uint32_t spellId, const ActorRulesetFacts &target)
    {
        CrowdControlCast spell;
        spell.spellId = spellId;
        spell.mastery = SkillMastery::Grandmaster;
        spell.skillLevel = 10;
        spell.pCaster = &caster;
        spell.boss = true;
        spell.targetLevel = 1;
        spell.pTargetFacts = &target;
        spell.targetKey = key++;
        spell.partySize = 4;
        return spells.crowdControlSeconds(spell);
    };

    // Slow, Charm, Mass Fear, Paralyze, Dark Grasp, Turn Undead and Dragon Fear hold any other boss.
    for (const uint32_t spellId : {35u, 60u, 63u, 81u, 96u, 48u, 122u})
    {
        CAPTURE(spellId);
        CHECK(cast(spellId, plain).value_or(0) > 0);
        CHECK_EQ(cast(spellId, unstoppable).value_or(-1), 0.0f);
        CHECK_EQ(cast(spellId, cryptic).value_or(-1), 0.0f);
    }

    // Stun (34) always fails on one.
    for (int trial = 0; trial < 50; ++trial)
    {
        CHECK_EQ(cast(34, unstoppable).value_or(-1), 0.0f);
    }

    // Spells that are not crowd control keep the engine's own handling.
    CHECK_FALSE(cast(spellIdValue(SpellId::DispelMagic), unstoppable).has_value());

    // CC targeting and splash pass it over.
    CHECK(spells.ignoresCrowdControl(unstoppable));
    CHECK(spells.ignoresCrowdControl(cryptic));
    CHECK_FALSE(spells.ignoresCrowdControl(plain));
    CHECK_FALSE(spells.ignoresCrowdControl(bossFacts(MawBossAffix::Omnipotent)));
    CHECK(standardGameRules().spells.ignoresCrowdControl(unstoppable));
    CHECK_FALSE(standardGameRules().spells.ignoresCrowdControl(plain));

    // Retaliation's stun: a Grandmaster's three stacks stun 75 % of blows, never an Unstoppable boss.
    ItemTable items;
    Character knight = member(20);
    knight.skills["Retaliation"] = {"Retaliation", 10, SkillMastery::Grandmaster};
    std::mt19937 rng(5);
    const auto paralyses = [&](const ActorRulesetFacts &target)
    {
        int count = 0;

        for (int blow = 0; blow < 200; ++blow)
        {
            knight.rulesetState.runtime.retaliationStacks = 3;
            CharacterAttackOnMonster context;
            context.pCharacter = &knight;
            context.pItemTable = &items;
            context.pTargetFacts = &target;
            context.minimumDamage = 10;
            context.maximumDamage = 20;
            context.pRng = &rng;
            CharacterAttackResult attack;
            attack.mode = CharacterAttackMode::Melee;
            attack.canAttack = true;
            attack.attackBonus = 100000;
            rules.gameRules().combat.resolveCharacterAttack(attack, context);
            count += attack.hit && attack.paralyzeTarget ? 1 : 0;
        }

        return count;
    };
    CHECK_GT(paralyses(plain), 100);
    CHECK_EQ(paralyses(unstoppable), 0);
}

TEST_CASE("A solo talent's extra blow leaves Retaliation's stacks to the main blow and paralyses nothing")
{
    RulesetOptions soloOptions;
    soloOptions.soloRun = true;
    MawRules rules(soloOptions, MawMapLevels{});
    ItemTable items;
    Character knight = member(20);
    knight.skills["Retaliation"] = {"Retaliation", 10, SkillMastery::Grandmaster};
    const ActorRulesetFacts target = bossFacts(MawBossAffix::Thorn);
    std::mt19937 rng(5);
    const auto strike = [&](bool extraBlow)
    {
        CharacterAttackOnMonster context;
        context.pCharacter = &knight;
        context.pItemTable = &items;
        context.pTargetFacts = &target;
        context.minimumDamage = 10;
        context.maximumDamage = 20;
        context.pRng = &rng;
        context.extraBlow = extraBlow;
        CharacterAttackResult attack;
        attack.mode = CharacterAttackMode::Melee;
        attack.canAttack = true;
        attack.attackBonus = 100000;
        rules.gameRules().combat.resolveCharacterAttack(attack, context);
        return attack;
    };

    // The extra blows struck first (Sweeping Blows' and Cleave's other monsters) neither spend the stacks nor
    // paralyse; the main blow after them does both.
    int extraParalyses = 0;
    int mainParalyses = 0;
    for (int swing = 0; swing < 100; ++swing)
    {
        knight.rulesetState.runtime.retaliationStacks = 3;
        for (int extra = 0; extra < 3; ++extra)
        {
            extraParalyses += strike(true).paralyzeTarget ? 1 : 0;
        }
        CHECK_EQ(knight.rulesetState.runtime.retaliationStacks, 3);
        mainParalyses += strike(false).paralyzeTarget ? 1 : 0;
        CHECK_EQ(knight.rulesetState.runtime.retaliationStacks, 0);
    }
    CHECK_EQ(extraParalyses, 0);
    CHECK_GT(mainParalyses, 50);

    // Outside a solo run a blow marked extra is an ordinary blow.
    rules.setOptions(RulesetOptions{});
    knight.rulesetState.runtime.retaliationStacks = 3;
    strike(true);
    CHECK_EQ(knight.rulesetState.runtime.retaliationStacks, 0);
}

TEST_CASE("MAW Berserker bosses hit up to twice as hard as their health runs out")
{
    CHECK(mawBerserkerDamageMultiplier(100, 100) == doctest::Approx(1));
    CHECK(mawBerserkerDamageMultiplier(25, 100) == doctest::Approx(1.75));
    CHECK(mawBerserkerDamageMultiplier(0, 100) == doctest::Approx(2));

    MawRules rules(RulesetOptions{}, MawMapLevels{});
    const CombatRules &combat = rules.gameRules().combat;
    const Character target = member(20);
    const auto taken = [&](MawBossAffix affix, int currentHp)
    {
        CharacterDamageHit hit;
        hit.amount = 100;
        hit.pCharacter = &target;
        hit.monsterAttack = true;
        hit.attackerLevel = 20;
        hit.attackerFacts = bossFacts(affix);
        hit.attackerFacts.level = 20;
        hit.attackerFacts.familyLevel = 20;
        hit.attackerFacts.attack1Damage = 200;
        hit.attackerCurrentHp = currentHp;
        hit.attackerMaxHp = 1000;
        std::mt19937 rng(9);
        hit.pRng = &rng;
        return combat.damageToCharacter(hit);
    };
    const int full = taken(MawBossAffix::Berserker, 1000);
    REQUIRE(full > 20);
    CHECK(taken(MawBossAffix::Berserker, 500) == doctest::Approx(full * 1.5).epsilon(0.03));
    CHECK(taken(MawBossAffix::Berserker, 0) == doctest::Approx(full * 2).epsilon(0.03));
    CHECK_EQ(taken(MawBossAffix::Thorn, 0), taken(MawBossAffix::Thorn, 1000));
    CHECK_EQ(taken(MawBossAffix::Thorn, 1000), full);
}

TEST_CASE("MAW Skilled bosses dodge the party's weapons and cannot be dodged")
{
    MawRules rules(RulesetOptions{}, MawMapLevels{});
    const CombatRules &combat = rules.gameRules().combat;
    ItemTable items;
    Character knight = member(20);
    std::mt19937 rng(3);
    const ActorRulesetFacts plain = bossFacts(MawBossAffix::Thorn);
    const ActorRulesetFacts skilled = bossFacts(MawBossAffix::Skilled);
    const ActorRulesetFacts cryptic = bossFacts(MawBossAffix::Cryptic, MawBossAffix::Skilled);
    constexpr int Trials = 4000;

    const auto meleeHitShare = [&](const ActorRulesetFacts &target)
    {
        int hits = 0;

        for (int trial = 0; trial < Trials; ++trial)
        {
            CharacterAttackOnMonster context;
            context.pCharacter = &knight;
            context.pItemTable = &items;
            context.pTargetFacts = &target;
            context.minimumDamage = 10;
            context.maximumDamage = 20;
            context.pRng = &rng;
            CharacterAttackResult attack;
            attack.mode = CharacterAttackMode::Melee;
            attack.canAttack = true;
            attack.attackBonus = 100000;
            combat.resolveCharacterAttack(attack, context);
            hits += attack.hit ? 1 : 0;
        }

        return double(hits) / Trials;
    };
    const double plainShare = meleeHitShare(plain);
    REQUIRE(plainShare > 0.9);
    CHECK(meleeHitShare(skilled) == doctest::Approx(plainShare * 0.6).epsilon(0.05));
    CHECK(meleeHitShare(cryptic) == doctest::Approx(plainShare * 0.6).epsilon(0.05));

    const auto missileHitShare = [&](const ActorRulesetFacts &target)
    {
        int hits = 0;

        for (int trial = 0; trial < Trials; ++trial)
        {
            CharacterMissileOnMonster missile;
            missile.attackBonus = 100000;
            missile.targetFacts = target;
            missile.pRng = &rng;
            hits += combat.characterMissileHits(missile) ? 1 : 0;
        }

        return double(hits) / Trials;
    };
    const double plainMissiles = missileHitShare(plain);
    REQUIRE(plainMissiles > 0.9);
    CHECK(missileHitShare(skilled) == doctest::Approx(plainMissiles * 0.6).epsilon(0.05));

    // A fast Grandmaster dodger evades other monsters now and then, a Skilled boss never.
    Character dodger = member(20);
    dodger.speed = 500;
    dodger.skills["Dodging"] = {"Dodging", 60, SkillMastery::Grandmaster};
    const auto evasions = [&](const ActorRulesetFacts &attacker)
    {
        int evaded = 0;

        for (int trial = 0; trial < 1000; ++trial)
        {
            MonsterAttackOnCharacter attack;
            attack.pCharacter = &dodger;
            attack.monsterLevel = 5;
            attack.missileToken = "Arrow";
            attack.pAttackerFacts = &attacker;
            attack.pRng = &rng;
            evaded += combat.characterEvades(attack) ? 1 : 0;
        }

        return evaded;
    };
    CHECK_GT(evasions(plain), 100);
    CHECK_EQ(evasions(skilled), 0);
    CHECK_EQ(evasions(cryptic), 0);
}

TEST_CASE("MAW Skilled bosses drop four Horseshoes")
{
    constexpr uint32_t Horseshoe = 656;
    MonsterTable monsterTable;
    std::vector<std::string> row(38);
    row[0] = "195";
    row[1] = row[2] = "Human Mercenary C";
    row[3] = "24";
    row[4] = "100";
    row[10] = "Short";
    row[11] = "Normal";
    row[17] = "Phys";
    row[18] = "1d6";
    REQUIRE(monsterTable.loadStatsFromRows({row}));
    MapStatsEntry map = {};
    map.fileName = "out05.odm";
    MawRules rules(RulesetOptions{}, MawMapLevels{}, installedItemData(), MawPromotionData{}, installedCraftingData());
    const MonsterRules &monsters = rules.gameRules().monsters;
    const auto horseshoes = [&](const ActorRulesetFacts &facts, CorpseLootPart part)
    {
        CorpseLootContext context;
        context.pStats = monsterTable.findStatsById(195);
        context.pMonsterTable = &monsterTable;
        context.pFacts = &facts;
        context.pMap = &map;
        context.part = part;
        const CorpseLoot loot = monsters.corpseLoot(context);
        return std::count_if(loot.extraItems.begin(), loot.extraItems.end(),
            [](const CorpseLoot::ExtraItem &item) { return item.itemId == Horseshoe; });
    };

    CHECK_EQ(horseshoes(bossFacts(MawBossAffix::Skilled), CorpseLootPart::Extras), 4);
    CHECK_EQ(horseshoes(bossFacts(MawBossAffix::Cryptic, MawBossAffix::Skilled), CorpseLootPart::Extras), 4);
    CHECK_EQ(horseshoes(bossFacts(MawBossAffix::Thorn), CorpseLootPart::Extras), 0);
    // Not at Telepathy's look, nor from a risen one.
    CHECK_EQ(horseshoes(bossFacts(MawBossAffix::Skilled), CorpseLootPart::Table), 0);
    ActorRulesetFacts risen = bossFacts(MawBossAffix::Skilled);
    risen.risen = true;
    CHECK_EQ(horseshoes(risen, CorpseLootPart::Extras), 0);
}

TEST_CASE("MAW Dragon Fear lasts by its Dragon Ability mastery, without Ascension or resistance (S1)")
{
    const MawCrowdControlSpell *pFear = mawCrowdControlSpell(122);
    REQUIRE(pFear != nullptr);
    // Real seconds: 4 x {0.5, 0.65, 0.8, 1} x 2.
    CHECK(2 * mawCrowdControlMinutes(*pFear, SkillMastery::Normal, 0, 0, false) == doctest::Approx(4));
    CHECK(2 * mawCrowdControlMinutes(*pFear, SkillMastery::Expert, 0, 0, false) == doctest::Approx(5.2));
    CHECK(2 * mawCrowdControlMinutes(*pFear, SkillMastery::Master, 50, 100, false) == doctest::Approx(6.4));
    CHECK(2 * mawCrowdControlMinutes(*pFear, SkillMastery::Grandmaster, 50, 100, false) == doctest::Approx(8));
    CHECK(2 * mawCrowdControlMinutes(*pFear, SkillMastery::Grandmaster, 0, 0, true) == doctest::Approx(16));

    // Through the rules: the cast's mastery is its Dragon Ability's; diminishing returns still apply.
    MawRules rules(RulesetOptions{}, MawMapLevels{});
    Character dragon = member(20);
    dragon.className = "Dragon";
    dragon.raceId = 5;
    CrowdControlCast cast;
    cast.spellId = 122;
    cast.mastery = SkillMastery::Grandmaster;
    cast.skillLevel = 20;
    cast.pCaster = &dragon;
    cast.resistance = 50;
    cast.targetKey = 9;
    cast.partySize = 4;
    CHECK(rules.gameRules().spells.crowdControlSeconds(cast).value_or(0) == doctest::Approx(8));
    cast.nowSeconds = 8;
    CHECK(rules.gameRules().spells.crowdControlSeconds(cast).value_or(0) == doctest::Approx(4));
}


TEST_CASE("a map's boss affix exclusion removes Swapper from rolled, forced and Cryptic bosses")
{
    MawMapLevels maps;
    std::string error;
    REQUIRE_MESSAGE(maps.loadFromYaml(withSwapperExclusion(readSource("assets_dev/engine/rulesets/maw/data/map_levels.yml")), error), error);
    CHECK_FALSE(maps.bossAffixAllowed("EXCLUSIONTEST.BLV", MawBossAffix::Swapper));
    CHECK(maps.bossAffixAllowed("control.blv", MawBossAffix::Swapper));
    CHECK(maps.bossAffixAllowed("exclusiontest.blv", MawBossAffix::Puller));
    MawRules restricted(RulesetOptions{}, maps, installedItemData());
    restricted.setCurrentMap("exclusiontest.blv");
    MawRules control(RulesetOptions{}, maps, installedItemData());
    control.setCurrentMap("control.blv");
    MawRules original(RulesetOptions{}, MawMapLevels{}, installedItemData());
    original.setCurrentMap("control.blv");
    bool controlSwapper = false;
    bool controlHiddenSwapper = false;
    for (uint64_t seed = 1; seed <= 4000; ++seed)
    {
        for (const MawBossAffix forced : {MawBossAffix::None, MawBossAffix::Cryptic, MawBossAffix::Swapper})
        {
            ActorRulesetFacts facts = bossFacts(MawBossAffix::None);
            REQUIRE(restricted.gameRules().monsters.makeBoss(facts, seed, uint8_t(forced)));
            CHECK_NE(facts.bossAffix, uint8_t(MawBossAffix::Swapper));
            CHECK_NE(facts.crypticAffix, uint8_t(MawBossAffix::Swapper));
        }
        ActorRulesetFacts other = bossFacts(MawBossAffix::None);
        ActorRulesetFacts before = other;
        REQUIRE(control.gameRules().monsters.makeBoss(other, seed, 0));
        REQUIRE(original.gameRules().monsters.makeBoss(before, seed, 0));
        CHECK_EQ(other.bossAffix, before.bossAffix);
        CHECK_EQ(other.crypticAffix, before.crypticAffix);
        CHECK_EQ(other.level, before.level);
        CHECK_EQ(other.bossHealthMultiplier, before.bossHealthMultiplier);
        controlSwapper |= other.bossAffix == uint8_t(MawBossAffix::Swapper);
        controlHiddenSwapper |= other.crypticAffix == uint8_t(MawBossAffix::Swapper);
    }
    CHECK(controlSwapper);
    CHECK(controlHiddenSwapper);
}

TEST_CASE("MAW boss exclusions reject invalid affix names and value shapes")
{
    MawMapLevels maps;
    std::string error;
    const std::string base = "bands: {test.blv: [1, 1, 1]}\nhorizontal_starter_maps: []\n"
        "madness: {starting_maps: [], levels: {}}\n";
    CHECK_FALSE(maps.loadFromYaml(base + "boss_affix_exclusions: {test.blv: [Swappr]}\n", error));
    CHECK(error.find("unknown excluded boss affix") != std::string::npos);
    CHECK_FALSE(maps.loadFromYaml(base + "boss_affix_exclusions: {test.blv: Swapper}\n", error));
    REQUIRE_MESSAGE(maps.loadFromYaml(base + "boss_affix_exclusions: {TEST.BLV: [swapper]}\n", error), error);
    CHECK_FALSE(maps.bossAffixAllowed("test.blv", MawBossAffix::Swapper));
    REQUIRE(maps.loadFromYaml(base, error));
    CHECK(maps.bossAffixAllowed("test.blv", MawBossAffix::Swapper));
}
