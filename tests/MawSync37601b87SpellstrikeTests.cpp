// Austerity's Spellstrike of the MAW 37601b87 sync (devdocs/maw/UPSTREAM_SYNC_37601b87.md: S1-S7, P3; MAW
// Modules/MawCore/Spellstrike.lua, 620334fa, 61a16bab, ce16e7a7, e3713aa9, fc6125c9): who has it, the divisor, the
// weapon part of offensive spells, the channeled heal, the hit lines, the Skill Points text, the H key's hold-back of
// auto-mastery and its save field (version 208).
#include "doctest/doctest.h"
#include "game/gameplay/GameplayCombatController.h"
#include "game/maps/SaveGame.h"
#include "game/party/Party.h"
#include "game/rules/CombatRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/SkillRules.h"
#include "game/rules/SpellRules.h"
#include "game/rules/maw/MawClassRules.h"
#include "game/rules/maw/MawItemData.h"
#include "game/rules/maw/MawRules.h"
#include "game/tables/ClassMultiplierTable.h"
#include "game/tables/ClassSkillTable.h"
#include "game/tables/ItemTable.h"
#include "game/tables/SpellTable.h"
#include "tests/RegressionGameData.h"
#include "tests/SaveIndoorResetCarryCuts.h"
#include "tests/TestTempPath.h"

#include <algorithm>
#include <bit>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <memory>
#include <optional>
#include <random>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

namespace
{
RulesetOptions austerity()
{
    RulesetOptions options;
    options.challengeMode = RulesetChallengeMode::Austerity;
    return options;
}

// The installed weapon data: a bow's damage comes from it.
MawItemData installedItemData()
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/rulesets/maw/data/items.yml");
    const std::string text((std::istreambuf_iterator<char>(input)), std::istreambuf_iterator<char>());
    MawItemData data;
    std::string error;
    REQUIRE_MESSAGE(data.loadFromYaml(text, error), error);
    return data;
}

std::unique_ptr<MawRules> mawRules(const RulesetOptions &options)
{
    const OpenYAMM::Tests::RegressionGameData &data = OpenYAMM::Tests::regressionGameData();
    std::unique_ptr<MawRules> pRules = std::make_unique<MawRules>(options, MawMapLevels{}, installedItemData());
    pRules->setItemTable(&data.itemTable);
    pRules->setSpellTable(&data.spellTable);
    pRules->setClassMultiplierTable(&data.classMultiplierTable);
    pRules->setItemEnchantTables(&data.standardItemEnchantTable, &data.specialItemEnchantTable);
    return pRules;
}

Character member(const std::string &name, const std::string &className)
{
    Character character;
    character.name = name;
    character.className = className;
    character.level = 30;
    character.maxHealth = 200;
    character.health = 200;
    character.maxSpellPoints = 200;
    character.spellPoints = 200;
    character.might = 30;
    character.accuracy = 30;
    character.speed = 30;
    character.luck = 30;
    character.endurance = 30;
    character.birthYear = CharacterAgeReferenceYear - 30;
    return character;
}

Party partyOf(const GameRules &rules, const std::vector<Character> &members)
{
    const OpenYAMM::Tests::RegressionGameData &data = OpenYAMM::Tests::regressionGameData();
    PartySeed seed;
    seed.members = members;
    Party party;
    party.seed(seed);
    party.setItemTable(&data.itemTable);
    party.setClassSkillTable(&data.classSkillTable);
    party.setClassMultiplierTable(&data.classMultiplierTable);
    party.setItemEnchantTables(&data.standardItemEnchantTable, &data.specialItemEnchantTable);
    party.setRules(&rules);

    for (size_t index = 0; index < members.size(); ++index)
    {
        Character &seeded = *party.member(index);
        const Character &wanted = members[index];
        seeded.health = wanted.health;
        seeded.spellPoints = wanted.spellPoints;
        seeded.conditions = wanted.conditions;
        seeded.rulesetState = wanted.rulesetState;
        seeded.extraQuickSpellNames = wanted.extraQuickSpellNames;
    }

    return party;
}

// The first weapon of a skill in the item table.
uint32_t weaponOf(const std::string &skill)
{
    for (const ItemDefinition &definition : OpenYAMM::Tests::regressionGameData().itemTable.entries())
    {
        if (definition.skillGroup == skill && definition.equipStat != "Missile")
        {
            return definition.itemId;
        }
    }

    FAIL("no weapon of " << skill);
    return 0;
}

constexpr uint32_t BowItem = 56;

// The part a spell's weapon added, from the share the pipeline kept: w / (amount + w) = share.
double weaponPart(double spellAmount, double share)
{
    return share >= 1 ? 0 : spellAmount * share / (1 - share);
}

struct SpellHit
{
    int amount = 0;
    double weaponShare = 0;
};

// A spell's hit of `amount` on a level 20 monster with no resistance: the mean of every roll and no crit (no rng).
SpellHit spellHit(const MawRules &rules, const Party &party, size_t caster, uint32_t spellId, int amount = 100,
    float edgeDistance = 100.0f)
{
    MonsterDamageHit hit;
    hit.amount = amount;
    hit.type = CombatDamageType::Fire;
    hit.pMissileAttacker = party.member(caster);
    hit.pItemTable = party.itemTable();
    hit.missileSpellId = spellId;
    hit.targetFacts.level = 20;
    hit.targetFacts.maxHp = 100000;
    hit.targetCurrentHp = 100000;
    hit.pParty = &party;
    hit.attackerMemberIndex = caster;
    hit.targetEdgeDistance = edgeDistance;
    SpellHit result;
    result.amount = rules.gameRules().combat.damageToMonster(hit);
    result.weaponShare = hit.weaponShare;
    return result;
}

// The recovery the caster's cast of the spell takes, as the rules set it.
int recoveryOf(const MawRules &rules, const Party &party, const Character &caster, uint32_t spellId)
{
    const SpellEntry *pSpell = OpenYAMM::Tests::regressionGameData().spellTable.findById(int(spellId));
    REQUIRE(pSpell != nullptr);
    CharacterSpellCast cast;
    cast.pCaster = &caster;
    cast.pItemTable = party.itemTable();
    cast.pStandardItemEnchantTable = party.standardItemEnchantTable();
    cast.pSpecialItemEnchantTable = party.specialItemEnchantTable();
    cast.pSpell = pSpell;
    cast.mastery = SkillMastery::Normal;
    cast.partyCount = int(party.members().size());
    return rules.gameRules().spells.recoveryTicks(cast, spellNumbersAtMastery(*pSpell, cast.mastery).recoveryTicks);
}

std::vector<uint8_t> readBytes(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);
    return {std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>()};
}

std::vector<uint8_t> savedBytes(const GameSaveData &save, const std::string &name)
{
    const std::filesystem::path path =
        OpenYAMM::Tests::processTempPath("openyamm_spellstrike_" + name + ".oysav");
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
        OpenYAMM::Tests::processTempPath("openyamm_spellstrike_" + name + ".oysav");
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

GameSaveData saveWithHoldBack(bool hold)
{
    GameSaveData save;
    save.mapFileName = "oute3.odm";
    save.saveName = "spellstrike check";
    save.party.members.resize(1);
    Character &cleric = save.party.members[0];
    cleric.className = "Cleric";
    cleric.rulesetState.coverDisabled = true;
    cleric.rulesetState.holdDivisorMasteries = hold;
    return save;
}
}

TEST_CASE("Spellstrike: Austerity's Archer, Cleric, Dark Elf, Druid, Minotaur, Monk, Paladin, Ranger, Sorcerer, "
          "Necromancer and Seraphim lines (S1)")
{
    REQUIRE_MESSAGE(OpenYAMM::Tests::regressionGameDataLoaded(), OpenYAMM::Tests::regressionGameDataFailure().c_str());
    const std::unique_ptr<MawRules> pAusterity = mawRules(austerity());
    const std::unique_ptr<MawRules> pNormal = mawRules(RulesetOptions{});

    for (const char *pClass : {"Archer", "Sniper", "Cleric", "Priest", "DarkElf", "Druid", "Minotaur", "Monk",
             "Paladin", "Ranger", "Sorcerer", "Necromancer", "Seraph"})
    {
        CAPTURE(pClass);
        const Character character = member("A", pClass);
        const ClassMultiplierEntry *pEntry =
            OpenYAMM::Tests::regressionGameData().classMultiplierTable.get(character.className);

        // Only classes the table knows: their kinds decide.
        if (pEntry == nullptr)
        {
            continue;
        }

        CHECK(mawHasSpellstrike(*pAusterity, character));
        CHECK_FALSE(mawHasSpellstrike(*pNormal, character));
    }

    for (const char *pClass : {"Knight", "Thief", "Assassin", "Dragon", "Troll", "Vampire", "Peasant", "DeathKnight"})
    {
        CAPTURE(pClass);
        CHECK_FALSE(mawHasSpellstrike(*pAusterity, member("A", pClass)));
    }

    CHECK(mawHasSpellstrike(*pAusterity, member("A", "Cleric")));
}

TEST_CASE("Spellstrike's divisor: 1 + 0.5 per counted mastery, weapons and schools once each (S3, S7)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const ClassSkillTable &classSkills = OpenYAMM::Tests::regressionGameData().classSkillTable;
    Character cleric = member("Cleric", "Cleric");
    const auto divisorOf = [&](const Character &character)
    {
        return mawSpellstrikeDivisor(character, &classSkills);
    };

    CHECK_EQ(divisorOf(cleric).counted, 0);
    CHECK(divisorOf(cleric).divisor == doctest::Approx(1.0));

    // Meditation at Master, again at Grandmaster.
    cleric.skills["Meditation"] = {"Meditation", 12, SkillMastery::Master};
    CHECK_EQ(divisorOf(cleric).counted, 1);
    cleric.skills["Meditation"].mastery = SkillMastery::Grandmaster;
    CHECK_EQ(divisorOf(cleric).counted, 2);
    CHECK(divisorOf(cleric).divisor == doctest::Approx(2.0));

    // Armsmaster at Grandmaster only; Ascension (Learning) from Master.
    cleric.skills["Armsmaster"] = {"Armsmaster", 12, SkillMastery::Master};
    CHECK_EQ(divisorOf(cleric).counted, 2);
    cleric.skills["Armsmaster"].mastery = SkillMastery::Grandmaster;
    CHECK_EQ(divisorOf(cleric).counted, 3);
    cleric.skills["Learning"] = {"Learning", 12, SkillMastery::Master};
    CHECK_EQ(divisorOf(cleric).counted, 4);

    // A weapon at the class's highest mastery counts once, however many are.
    std::vector<std::string> cappedWeapons;

    for (const char *pSkill : {"Staff", "Sword", "Dagger", "Axe", "Spear", "Bow", "Mace", "Blaster", "Unarmed"})
    {
        if (classSkills.getClassCap(cleric.className, pSkill) >= SkillMastery::Expert)
        {
            cappedWeapons.push_back(pSkill);
        }
    }

    REQUIRE_FALSE(cappedWeapons.empty());
    const std::string weapon = cappedWeapons.front();
    const SkillMastery weaponCap = classSkills.getClassCap(cleric.className, weapon);
    cleric.skills[weapon] = {weapon, 12, SkillMastery(int(weaponCap) - 1)};
    CHECK_EQ(divisorOf(cleric).counted, 4);
    // The what-if asks with that mastery.
    CHECK_EQ(mawSpellstrikeDivisor(cleric, &classSkills, weapon, weaponCap).counted, 5);
    cleric.skills[weapon].mastery = weaponCap;
    CHECK_EQ(divisorOf(cleric).counted, 5);

    for (const std::string &other : cappedWeapons)
    {
        cleric.skills[other] = {other, 12, classSkills.getClassCap(cleric.className, other)};
    }

    CHECK_EQ(divisorOf(cleric).counted, 5);

    // A magic school at the class's highest mastery, once.
    cleric.skills["SpiritMagic"] = {"SpiritMagic", 12, classSkills.getClassCap(cleric.className, "SpiritMagic")};
    cleric.skills["BodyMagic"] = {"BodyMagic", 12, classSkills.getClassCap(cleric.className, "BodyMagic")};
    REQUIRE(classSkills.getClassCap(cleric.className, "SpiritMagic") >= SkillMastery::Expert);
    CHECK_EQ(divisorOf(cleric).counted, 6);
    CHECK(divisorOf(cleric).divisor == doctest::Approx(4.0));

    // Without a class skill table nothing is at its class's highest mastery.
    CHECK_EQ(mawSpellstrikeDivisor(cleric, nullptr).counted, 4);
}

TEST_CASE("Spellstrike's weapon part: offensive spells only, Austerity's Spellstrike classes only (S2)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pAusterity = mawRules(austerity());
    const std::unique_ptr<MawRules> pNormal = mawRules(RulesetOptions{});
    Character cleric = member("Cleric", "Cleric");
    cleric.equipment.mainHand = weaponOf("Mace");
    cleric.skills["Mace"] = {"Mace", 10, SkillMastery::Expert};
    Character knight = cleric;
    knight.className = "Knight";

    const Party austerityParty = partyOf(pAusterity->gameRules(), {cleric, knight});
    const Party normalParty = partyOf(pNormal->gameRules(), {cleric, knight});
    constexpr uint32_t FireBolt = 2;
    constexpr uint32_t Heal = 68;
    constexpr uint32_t MassDistortion = 44;

    const SpellHit strike = spellHit(*pAusterity, austerityParty, 0, FireBolt);
    const SpellHit plain = spellHit(*pAusterity, austerityParty, 1, FireBolt);
    CHECK(strike.weaponShare > 0);
    CHECK(strike.weaponShare < 1);
    CHECK(strike.amount > plain.amount);
    CHECK(plain.weaponShare == 0);
    CHECK_EQ(plain.amount, 100);

    // Other modes: the same hit stays as it was.
    const SpellHit normal = spellHit(*pNormal, normalParty, 0, FireBolt);
    CHECK(normal.weaponShare == 0);
    CHECK_EQ(normal.amount, spellHit(*pNormal, normalParty, 1, FireBolt).amount);

    // A heal is no offensive spell; Mass Distortion is, after its share (here: the amount it brings).
    CHECK(spellHit(*pAusterity, austerityParty, 0, Heal).weaponShare == 0);
    CHECK(spellHit(*pAusterity, austerityParty, 0, MassDistortion).weaponShare > 0);

    // A hit without its party (a trap, an aura) adds none.
    MonsterDamageHit orphan;
    orphan.amount = 100;
    orphan.pMissileAttacker = austerityParty.member(0);
    orphan.pItemTable = austerityParty.itemTable();
    orphan.missileSpellId = FireBolt;
    CHECK_EQ(pAusterity->gameRules().combat.damageToMonster(orphan), 100);
    CHECK(orphan.weaponShare == 0);
}

TEST_CASE("Spellstrike's weapon part: the divisor, area spells / 2.5, the bow past 400 (S2, S3)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = mawRules(austerity());
    Character cleric = member("Cleric", "Cleric");
    cleric.equipment.mainHand = weaponOf("Mace");
    cleric.skills["Mace"] = {"Mace", 10, SkillMastery::Expert};
    cleric.skills["Bow"] = {"Bow", 10, SkillMastery::Normal};
    constexpr uint32_t FireBolt = 2;
    constexpr uint32_t Fireball = 6;
    constexpr int Amount = 1000;

    const auto partFor = [&](const Character &caster, uint32_t spellId, float distance)
    {
        const Party party = partyOf(pRules->gameRules(), {caster});
        return weaponPart(Amount, spellHit(*pRules, party, 0, spellId, Amount, distance).weaponShare);
    };

    const double base = partFor(cleric, FireBolt, 100);
    REQUIRE(base > 0);

    // Meditation at Master: / 1.5.
    Character meditating = cleric;
    meditating.skills["Meditation"] = {"Meditation", 12, SkillMastery::Master};
    CHECK(partFor(meditating, FireBolt, 100) == doctest::Approx(base / 1.5).epsilon(0.01));

    // An area spell: its own recovery, / 2.5.
    const Party party = partyOf(pRules->gameRules(), {cleric});
    const double recoveryRatio = double(recoveryOf(*pRules, party, cleric, Fireball))
        / recoveryOf(*pRules, party, cleric, FireBolt);
    CHECK(partFor(cleric, Fireball, 100) == doctest::Approx(base * recoveryRatio / 2.5).epsilon(0.01));

    // Mace and bow held: the mace up to 400 from the monster's edge, the bow past it; a bow alone always.
    Character archer = cleric;
    archer.equipment.bow = BowItem;
    CHECK(partFor(archer, FireBolt, 100) == doctest::Approx(base).epsilon(0.001));
    const double bowPart = partFor(archer, FireBolt, 1000);
    CHECK(bowPart > 0);
    CHECK(bowPart != doctest::Approx(base).epsilon(0.001));
    Character bowOnly = archer;
    bowOnly.equipment.mainHand = 0;
    CHECK(partFor(bowOnly, FireBolt, 100) == doctest::Approx(bowPart).epsilon(0.001));
}

TEST_CASE("Spellstrike's channeled heal: a weapon hit casts the keyed heal at its share, paying its mana (S4)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const SpellTable &spells = OpenYAMM::Tests::regressionGameData().spellTable;
    const SpellEntry *pHeal = spells.findById(68);
    const SpellEntry *pPowerCure = spells.findById(77);
    REQUIRE(pHeal != nullptr);
    REQUIRE(pPowerCure != nullptr);
    const std::unique_ptr<MawRules> pRules = mawRules(austerity());

    Character cleric = member("Cleric", "Cleric");
    cleric.equipment.mainHand = weaponOf("Mace");
    cleric.skills["Mace"] = {"Mace", 10, SkillMastery::Expert};
    cleric.skills["BodyMagic"] = {"BodyMagic", 10, SkillMastery::Master};
    cleric.learnSpell(68);
    cleric.learnSpell(77);
    cleric.extraQuickSpellNames[0] = pHeal->name;
    REQUIRE(cleric.knowsSpell(68));
    REQUIRE(spells.findByName(pHeal->name, spellKnownBy(cleric)) == pHeal);
    REQUIRE(pHeal->requiredMastery <= SkillMastery::Master);
    {
        Party probe = partyOf(pRules->gameRules(), {cleric});
        REQUIRE(probe.member(0)->knowsSpell(68));
        REQUIRE_EQ(probe.member(0)->extraQuickSpellNames[0], pHeal->name);
        CharacterSpellCast cast;
        cast.pCaster = probe.member(0);
        cast.pItemTable = probe.itemTable();
        cast.pSpell = pHeal;
        cast.mastery = SkillMastery::Master;
        cast.skillLevel = 10;
        cast.partyCount = 1;
        REQUIRE(pRules->gameRules().spells.healAmount(cast).value_or(0) > 0);
    }
    Character hurt = member("Hurt", "Knight");
    hurt.health = 20;
    hurt.conditions.set(size_t(CharacterCondition::Cursed));
    Character other = member("Other", "Knight");
    other.health = 100;

    ActorRulesetFacts target;
    target.level = 20;
    target.maxHp = 10000;
    const auto blow = [&](Party &party, CombatDamageType type, bool melee)
    {
        PartyHitOnMonster hit;
        hit.memberIndex = 0;
        hit.pTarget = &target;
        hit.damage = 50;
        hit.type = type;
        hit.melee = melee;
        party.rules().combat.applyPartyHitEffects(party, hit);
    };

    {
        Party party = partyOf(pRules->gameRules(), {cleric, hurt, other});
        blow(party, CombatDamageType::Physical, true);
        const int healed = party.member(0)->rulesetState.runtime.spellstrikeHealShown;
        CHECK(healed > 0);
        CHECK_EQ(party.member(1)->health, 20 + healed);
        CHECK_EQ(party.member(2)->health, 100);
        // Its mana, the parts of a point carried.
        CHECK(party.member(0)->spellPoints <= 200);
        CHECK((party.member(0)->spellPoints < 200 || party.member(0)->rulesetState.runtime.spellstrikeManaCarry > 0));
        // Heal clears nothing; Remove Curse would.
        CHECK(party.member(1)->conditions.test(size_t(CharacterCondition::Cursed)));

        // A fire blow (an enchantment's part) and a fire arrow channel nothing.
        party.member(0)->rulesetState.runtime.spellstrikeHealShown = 0;
        blow(party, CombatDamageType::Fire, true);
        blow(party, CombatDamageType::Fire, false);
        CHECK_EQ(party.member(0)->rulesetState.runtime.spellstrikeHealShown, 0);
    }

    // Short of mana: nothing.
    {
        Character dry = cleric;
        dry.spellPoints = 0;
        Party party = partyOf(pRules->gameRules(), {dry, hurt});
        blow(party, CombatDamageType::Physical, true);
        CHECK_EQ(party.member(1)->health, 20);
        CHECK_EQ(party.member(0)->rulesetState.runtime.spellstrikeHealShown, 0);
    }

    // Power Cure heals every living member.
    {
        Character curer = cleric;
        curer.extraQuickSpellNames[0] = pPowerCure->name;
        curer.skills["BodyMagic"].mastery = SkillMastery::Grandmaster;
        REQUIRE(pPowerCure->requiredMastery <= SkillMastery::Grandmaster);
        Party party = partyOf(pRules->gameRules(), {curer, hurt, other});
        blow(party, CombatDamageType::Physical, true);
        const int healed = party.member(0)->rulesetState.runtime.spellstrikeHealShown;
        CHECK(healed > 0);
        CHECK_EQ(party.member(1)->health, 20 + healed);
        CHECK_EQ(party.member(2)->health, 100 + healed);
    }

    // Other modes and classes: nothing.
    {
        const std::unique_ptr<MawRules> pNormal = mawRules(RulesetOptions{});
        Party party = partyOf(pNormal->gameRules(), {cleric, hurt});
        blow(party, CombatDamageType::Physical, true);
        CHECK_EQ(party.member(1)->health, 20);
        Character knight = cleric;
        knight.className = "Knight";
        Party knights = partyOf(pRules->gameRules(), {knight, hurt});
        blow(knights, CombatDamageType::Physical, true);
        CHECK_EQ(knights.member(1)->health, 20);
    }
}

TEST_CASE("Spellstrike's hit lines: a spell's spell and weapon parts, a weapon hit's heal (S5)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = mawRules(austerity());
    const CombatRules &combat = pRules->gameRules().combat;
    const std::string fireBolt = OpenYAMM::Tests::regressionGameData().spellTable.findById(2)->name;

    PartyHitStatus status;
    status.attackerName = "Cleric";
    status.targetName = "Goblin";
    status.damage = 30;
    status.spellId = 2;
    status.weaponDamage = 9.6;
    CHECK_EQ(combat.partyHitStatusText(status).value_or(""),
        fireBolt + " hits Goblin for 30 points (20 spell + 10 weapon)!");
    status.killed = true;
    CHECK_EQ(combat.partyHitStatusText(status).value_or(""),
        fireBolt + " inflicts 30 points killing Goblin (20 spell + 10 weapon)!");
    status.killed = false;
    status.monstersHit = 3;
    CHECK_EQ(combat.partyHitStatusText(status).value_or(""),
        fireBolt + " hits for a total of 30 points (20 spell + 10 weapon)!");

    // Without a weapon part the line is MAW's own.
    status.monstersHit = 1;
    status.weaponDamage = 0;
    CHECK_EQ(combat.partyHitStatusText(status).value_or(""), fireBolt + " hits Goblin for 30 points!");

    // A weapon hit tells what its channeled heal healed, once.
    Character cleric = member("Cleric", "Cleric");
    cleric.rulesetState.runtime.spellstrikeHealShown = 5;
    PartyHitStatus blow;
    blow.attackerName = "Cleric";
    blow.targetName = "Goblin";
    blow.damage = 15;
    blow.pAttacker = &cleric;
    CHECK_EQ(combat.partyHitStatusText(blow).value_or(""), "Cleric hits Goblin for 15 points and heals 5!");
    CHECK_EQ(cleric.rulesetState.runtime.spellstrikeHealShown, 0);
    CHECK_EQ(combat.partyHitStatusText(blow).value_or(""), "Cleric hits Goblin for 15 points!");
    cleric.rulesetState.runtime.spellstrikeHealShown = 4;
    blow.missile = true;
    CHECK_EQ(combat.partyHitStatusText(blow).value_or(""), "Cleric shoots Goblin for 15 points and heals 4!");
    cleric.rulesetState.runtime.spellstrikeHealShown = 3;
    blow.killed = true;
    CHECK_EQ(combat.partyHitStatusText(blow).value_or(""), "Cleric inflicts 15 points killing Goblin and heals 3!");

    // The projectile line carries the event's weapon part, or an area spell's total of them.
    GameplayCombatController::CombatEvent event;
    event.type = GameplayCombatController::CombatEventType::PartyProjectileActorImpact;
    event.hit = true;
    event.damage = 30;
    event.spellId = 2;
    event.weaponDamage = 10;
    CHECK_EQ(GameplayCombatController::formatPartyProjectileActorImpactStatusText("Cleric", "Goblin", event, &combat),
        fireBolt + " hits Goblin for 30 points (20 spell + 10 weapon)!");
    CHECK_EQ(GameplayCombatController::formatPartyProjectileActorImpactStatusText(
                 "Cleric", "Goblin", event, &combat, 2, 70, 21.0),
        fireBolt + " hits for a total of 70 points (49 spell + 21 weapon)!");

    // The world records the weapon part with the hit; a miss has none.
    GameplayCombatController controller;
    controller.recordPartyProjectileActorImpact(0, 0, 7, 30, CombatDamageType::Fire, 2, true, false, false, nullptr, 9.5);
    controller.recordPartyProjectileActorImpact(0, 0, 7, 0, CombatDamageType::Fire, 2, false, false, false, nullptr, 9.5);
    REQUIRE_EQ(controller.pendingCombatEvents().size(), 2u);
    CHECK(controller.pendingCombatEvents()[0].weaponDamage == doctest::Approx(9.5));
    CHECK(controller.pendingCombatEvents()[1].weaponDamage == 0);
}

TEST_CASE("Austerity's Skill Points popup explains Spellstrike's divisor and the H key (S6)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = mawRules(austerity());
    Character cleric = member("Cleric", "Cleric");
    cleric.skills["Meditation"] = {"Meditation", 12, SkillMastery::Master};
    Character knight = member("Knight", "Knight");
    const Party party = partyOf(pRules->gameRules(), {cleric, knight});
    const SkillRules &skills = pRules->gameRules().skills;

    const std::string text = skills.statTooltip(party, party.members()[0], "SkillPoints", "Table.");
    CHECK_EQ(text.rfind("Table.\n\nEvery character without special rules for spells has spellstrike; ", 0), 0u);
    CHECK_NE(text.find("\n- Ascension at Master or Grandmaster"), std::string::npos);
    CHECK_NE(text.find("This character: weapon damage divided by 1.5 (1 counted)."), std::string::npos);
    CHECK_NE(text.find("Press H to hold those back."), std::string::npos);

    Party holding = partyOf(pRules->gameRules(), {cleric});
    holding.member(0)->rulesetState.holdDivisorMasteries = true;
    CHECK_NE(skills.statTooltip(holding, holding.members()[0], "SkillPoints", "Table.")
                 .find("Press H to stop holding back."),
        std::string::npos);

    CHECK_NE(skills.statTooltip(party, party.members()[1], "SkillPoints", "Table.")
                 .find("This character has no spellstrike."),
        std::string::npos);

    // Other modes: no Spellstrike text.
    const std::unique_ptr<MawRules> pNormal = mawRules(RulesetOptions{});
    const Party normalParty = partyOf(pNormal->gameRules(), {cleric});
    CHECK_EQ(pNormal->gameRules().skills.statTooltip(normalParty, normalParty.members()[0], "SkillPoints", "Table.")
                 .find("spellstrike"),
        std::string::npos);
}

TEST_CASE("H holds back auto-mastery's divisor masteries for a Spellstrike character (P3, S7)")
{
    REQUIRE(OpenYAMM::Tests::regressionGameDataLoaded());
    const std::unique_ptr<MawRules> pRules = mawRules(austerity());
    const SkillRules &skills = pRules->gameRules().skills;
    CHECK(skills.hasMasteryHoldBack());

    // The switch: only for a Spellstrike character.
    Character knight = member("Knight", "Knight");
    CHECK_EQ(skills.toggleMasteryHoldBack(knight).value_or(""), "No spellstrike: auto-mastery gives every mastery");
    CHECK_FALSE(knight.rulesetState.holdDivisorMasteries);
    Character cleric = member("Cleric", "Cleric");
    CHECK_EQ(skills.toggleMasteryHoldBack(cleric).value_or(""), "Auto-mastery: holding back divisor masteries");
    CHECK(cleric.rulesetState.holdDivisorMasteries);
    CHECK(mawHoldsBackDivisorMasteries(*pRules, cleric));

    // Holding: Meditation's Master waits, Perception's does not.
    cleric.skills["Meditation"] = {"Meditation", 10, SkillMastery::Expert};
    CHECK(skills.afterSkillRaised(cleric, "Meditation", nullptr).empty());
    CHECK(cleric.findSkill("Meditation")->mastery == SkillMastery::Expert);
    cleric.skills["Perception"] = {"Perception", 10, SkillMastery::Expert};
    CHECK_FALSE(skills.afterSkillRaised(cleric, "Perception", nullptr).empty());
    CHECK(cleric.findSkill("Perception")->mastery == SkillMastery::Master);

    // Off again: every mastery.
    CHECK_EQ(skills.toggleMasteryHoldBack(cleric).value_or(""), "Auto-mastery: every mastery");
    CHECK_FALSE(skills.afterSkillRaised(cleric, "Meditation", nullptr).empty());
    CHECK(cleric.findSkill("Meditation")->mastery == SkillMastery::Master);

    // A flag left on a character without Spellstrike holds nothing back.
    knight.rulesetState.holdDivisorMasteries = true;
    knight.skills["Meditation"] = {"Meditation", 10, SkillMastery::Expert};
    skills.afterSkillRaised(knight, "Meditation", nullptr);
    CHECK(knight.findSkill("Meditation")->mastery == SkillMastery::Master);

    // Other modes: no key.
    const std::unique_ptr<MawRules> pNormal = mawRules(RulesetOptions{});
    CHECK_FALSE(pNormal->gameRules().skills.hasMasteryHoldBack());
    CHECK_FALSE(pNormal->gameRules().skills.toggleMasteryHoldBack(cleric).has_value());
}

TEST_CASE("Save version 208 keeps the hold-back switch; a 207 save holds nothing back (P3)")
{
    std::vector<uint8_t> bytes = savedBytes(saveWithHoldBack(true), "208");
    uint32_t version = 0;
    REQUIRE_GT(bytes.size(), 12u);
    std::memcpy(&version, bytes.data() + 8, sizeof(version));
    CHECK_GE(version, 208u);  // the current version; later versions add fields after these

    const std::optional<GameSaveData> restored = loadBytes(bytes, "208_load");
    REQUIRE(restored.has_value());
    REQUIRE_EQ(restored->party.members.size(), 1u);
    CHECK(restored->party.members[0].rulesetState.holdDivisorMasteries);
    CHECK(restored->party.members[0].rulesetState.coverDisabled);

    // A version 207 save is the same save without the switch (the one byte that differs from a save without it) and
    // without what version 211 added.
    const std::vector<uint8_t> without = savedBytes(saveWithHoldBack(false), "208_off");
    REQUIRE_EQ(without.size(), bytes.size());
    std::vector<size_t> differing;

    for (size_t index = 0; index < bytes.size(); ++index)
    {
        if (bytes[index] != without[index])
        {
            differing.push_back(index);
        }
    }

    REQUIRE_EQ(differing.size(), 1u);
    std::vector<size_t> cuts = timeStopOffsets(saveWithHoldBack(true), bytes);
    cuts.push_back(differing[0]);
    // Version 224 adds the one-hero flag immediately after the hold-back switch.
    cuts.push_back(differing[0] + 1);
    // Nor what version 214 added.
    const std::vector<size_t> resetCarryBytes = SaveIndoorResetCarryCuts::offsets(saveWithHoldBack(true));
    cuts.insert(cuts.end(), resetCarryBytes.begin(), resetCarryBytes.end());
    std::sort(cuts.rbegin(), cuts.rend());

    for (const size_t offset : cuts)
    {
        bytes.erase(bytes.begin() + std::ptrdiff_t(offset));
    }

    SaveIndoorResetCarryCuts::eraseDoomfall(saveWithHoldBack(true), bytes);
    const uint32_t previousVersion = 207;
    std::memcpy(bytes.data() + 8, &previousVersion, sizeof(previousVersion));
    const std::optional<GameSaveData> old = loadBytes(bytes, "207_load");
    REQUIRE(old.has_value());
    REQUIRE_EQ(old->party.members.size(), 1u);
    CHECK_FALSE(old->party.members[0].rulesetState.holdDivisorMasteries);
    CHECK(old->party.members[0].rulesetState.coverDisabled);
    CHECK_EQ(old->saveName, "spellstrike check");
}
