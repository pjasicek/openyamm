#include "doctest/doctest.h"

#include "game/gameplay/SummonerPetRules.h"
#include "game/gameplay/SummonerPetRuntime.h"
#include "game/items/ItemEnchantRuntime.h"
#include "game/items/ItemGenerator.h"
#include "game/party/Party.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SummonerPets.h"
#include "game/rules/GameRules.h"
#include "game/rules/maw/MawItemData.h"
#include "game/rules/maw/MawRules.h"
#include "game/tables/ItemTable.h"
#include "tests/PartySpellTestHarness.h"
#include "tests/RegressionGameData.h"
#include "tests/SummonerTestTables.h"

#include <filesystem>
#include <fstream>
#include <map>
#include <optional>
#include <random>
#include <sstream>
#include <string>
#include <vector>

// The school specials of Arcane Magic and of Summoning (docs/plans/summoner_implementation/
// FOLLOWUP_SCHOOL_ENCHANTS.md): Standard's ids 74 and 75 (MAW's 81 and 82, tests/RulesetTests.cpp), their skill bonus
// in both rulesets, the Arcane damage and the pet numbers it raises, and how often they roll.
namespace
{
using namespace OpenYAMM::Game;

constexpr uint16_t FireMagicSpecial = 30;
constexpr uint16_t ArcaneSpecial = 74;
constexpr uint16_t SummoningStandardSpecial = 75;
constexpr uint16_t ArcaneMawSpecial = 81;
constexpr uint16_t SummoningMawSpecial = 82;
constexpr uint32_t BronzeRing = 137;
constexpr uint32_t MagicArrow = 133;
constexpr size_t Sorcerer = 3;

const OpenYAMM::Tests::RegressionGameData &gameData()
{
    REQUIRE_MESSAGE(
        OpenYAMM::Tests::regressionGameDataLoaded(),
        OpenYAMM::Tests::regressionGameDataFailure().c_str());
    return OpenYAMM::Tests::regressionGameData();
}

// The monster rows with their stats (the regression data loads only the relations), the layer's pet rows among them,
// for the pets' numbers.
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
        std::ifstream file(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/layers/summoner/pets.yml");
        std::stringstream text;
        text << file.rdbuf();
        std::string error;
        std::optional<SummonerPetTable> parsed = SummonerPetTable::parse(text.str(), error);
        REQUIRE_MESSAGE(parsed.has_value(), error);
        return parsed;
    }();
    return *table;
}

// MAW's item data as installed (its inspect lines name a special only on its own base items).
MawItemData installedItemData()
{
    std::ifstream input(std::filesystem::path(OPENYAMM_SOURCE_DIR) / "assets_dev/engine/rulesets/maw/data/items.yml");
    std::stringstream text;
    text << input.rdbuf();
    MawItemData data;
    std::string error;
    REQUIRE_MESSAGE(data.loadFromYaml(text.str(), error), error);
    return data;
}

InventoryItem ring(uint16_t specialId, int itemPower)
{
    InventoryItem item =
        ItemGenerator::makeInventoryItem(BronzeRing, gameData().itemTable, ItemGenerationMode::Generic);
    item.specialEnchantId = specialId;
    item.identified = true;
    item.rulesetFields.itemPower = uint16_t(itemPower);
    return item;
}

// The spell test party under the rules, its Sorcerer an Arcane Grandmaster of skill 10.
Party arcaneParty(const GameRules *pRules)
{
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData());
    party.setRules(pRules);
    Character &caster = *party.member(Sorcerer);
    caster.level = 30;
    caster.skills["ArcaneMagic"] =
        CharacterSkill{.name = "ArcaneMagic", .level = 10, .mastery = SkillMastery::Grandmaster};
    caster.knownSpellIds.insert(MagicArrow);
    return party;
}

// The spell test party with a Summoner of the skill at Expert in front.
Party summonerParty(const GameRules *pRules, int skillLevel = 10)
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
    member.skills["Summoning"] =
        CharacterSkill{.name = "Summoning", .level = uint32_t(skillLevel), .mastery = SkillMastery::Expert};
    return party;
}

double magicArrowAverage(const Party &party)
{
    const std::optional<PartySpellSystem::DamagePreview> preview =
        PartySpellSystem::damagePreview(party, *party.member(Sorcerer), gameData().spellTable, MagicArrow, 100);
    REQUIRE(preview.has_value());
    return preview->hit.average;
}

// A Beast summoned now and its numbers recomputed after the ring goes on, as the pet runtime does each second.
void checkPetRisesWithRing(
    const GameRules *pRules, int skillLevel, uint16_t specialId, int itemPower, int expectedBonus)
{
    Party party = summonerParty(pRules, skillLevel);
    REQUIRE(summonPet(party, 0, LocalPlayer, SummonedPetKind::Beast, SkillMastery::Expert, petMonsters()).summoned);
    REQUIRE_EQ(party.summonedPets().size(), 1u);
    const SummonedPet before = party.summonedPets()[0];

    REQUIRE(party.forceEquippedItem(0, EquipmentSlot::Ring1, ring(specialId, itemPower)));
    CHECK_EQ(party.member(0)->skillBonus("Summoning"), expectedBonus);
    SummonedPet &pet = party.summonedPets()[0];
    REQUIRE(computeSummonedPetNumbers(party, 0, petMonsters(), false, pet));
    CHECK_GT(pet.maxHp, before.maxHp);
    CHECK_GT(pet.damage, before.damage);

    // A Summoning spell's amount scales by the same skill.
    const std::optional<SummonerScaling> scaling = summonerScaling(party, 0, petMonsters());
    REQUIRE(scaling.has_value());
    CHECK_EQ(scaling->skillLevel, skillLevel + expectedBonus);
}
}

TEST_CASE("Arcane Missiles show the volley's cost and hits to a party, one missile's cost to a solo hero")
{
    constexpr uint32_t ArcaneMissiles = 138;
    Party party = arcaneParty(nullptr);
    Character &caster = *party.member(Sorcerer);
    caster.skills["ArcaneMagic"].mastery = SkillMastery::Expert;
    caster.knownSpellIds.insert(ArcaneMissiles);
    // The table's 5 points a missile, three missiles at Expert.
    CHECK_EQ(PartySpellSystem::manaCost(party, caster, gameData().spellTable, ArcaneMissiles), 15u);
    const std::optional<PartySpellSystem::DamagePreview> preview =
        PartySpellSystem::damagePreview(party, caster, gameData().spellTable, ArcaneMissiles, 100);
    REQUIRE(preview.has_value());
    CHECK_EQ(preview->hits, 3);

    party.setSoloRun(true);
    CHECK_EQ(PartySpellSystem::manaCost(party, caster, gameData().spellTable, ArcaneMissiles), 5u);
}

TEST_CASE("of Arcane Magic and of Summoning are Standard's specials 74 and 75, rows as of Fire Magic")
{
    const SpecialItemEnchantTable &table = gameData().specialItemEnchantTable;
    const SpecialItemEnchantEntry *pFire = table.get(FireMagicSpecial);
    const SpecialItemEnchantEntry *pArcane = table.get(ArcaneSpecial);
    const SpecialItemEnchantEntry *pSummoning = table.get(SummoningStandardSpecial);
    REQUIRE(pFire != nullptr);
    REQUIRE(pArcane != nullptr);
    REQUIRE(pSummoning != nullptr);
    CHECK_EQ(pFire->suffix, "of Fire Magic");
    CHECK_EQ(pArcane->suffix, "of Arcane Magic");
    CHECK_EQ(pSummoning->suffix, "of Summoning");
    CHECK_EQ(pArcane->kind, SpecialItemEnchantKind::ArcaneMagic);
    CHECK_EQ(pSummoning->kind, SpecialItemEnchantKind::SummoningMagic);
    CHECK_EQ(table.findId(SpecialItemEnchantKind::ArcaneMagic), ArcaneSpecial);
    CHECK_EQ(table.findId(SpecialItemEnchantKind::SummoningMagic), SummoningStandardSpecial);

    for (const SpecialItemEnchantEntry *pEntry : {pArcane, pSummoning})
    {
        CHECK_EQ(pEntry->slotWeights, pFire->slotWeights);
        CHECK_EQ(pEntry->rarityLevel, pFire->rarityLevel);
    }

    // What the popup says: the amount and the school each one raises, not the authors' notes of the table's last
    // column ("50% increase of spell effect and duration") (OY-705).
    CHECK_EQ(pFire->description, "+50% skill in Fire Magic");
    CHECK_EQ(pArcane->description, "+50% skill in Arcane Magic");
    CHECK_EQ(pSummoning->description, "+50% skill in Summoning");

    // The specials before them keep their ids; nothing follows them (the next free id is 76).
    CHECK_EQ(table.get(73)->suffix, "of Sparking");
    CHECK((table.get(76) == nullptr || table.get(76)->kind == SpecialItemEnchantKind::None));

    // The name an item takes.
    const ItemDefinition *pRing = gameData().itemTable.get(BronzeRing);
    REQUIRE(pRing != nullptr);
    CHECK_EQ(ItemEnchantRuntime::displayName(ring(ArcaneSpecial, 0), *pRing, &gameData().standardItemEnchantTable,
                 &table),
        "Bronze Ring of Arcane Magic");
}

TEST_CASE("Standard: a school special of Arcane Magic or Summoning adds half the trained skill")
{
    Character member;
    member.skills["ArcaneMagic"] = CharacterSkill{.name = "ArcaneMagic", .level = 11, .mastery = SkillMastery::Expert};
    member.skills["Summoning"] = CharacterSkill{.name = "Summoning", .level = 8, .mastery = SkillMastery::Normal};
    ItemEnchantRuntime::applySpecialEnchantBonus(member, SpecialItemEnchantKind::ArcaneMagic);
    ItemEnchantRuntime::applySpecialEnchantBonus(member, SpecialItemEnchantKind::SummoningMagic);
    CHECK_EQ(member.skillBonus("ArcaneMagic"), 5);
    CHECK_EQ(member.skillBonus("Summoning"), 4);
    CHECK_EQ(member.skillBonus("SummoningMagic"), 4);
    CHECK_EQ(member.skillBonus("FireMagic"), 0);

    // Nothing without the skill.
    Character untrained;
    ItemEnchantRuntime::applySpecialEnchantBonus(untrained, SpecialItemEnchantKind::SummoningMagic);
    CHECK_EQ(untrained.skillBonus("Summoning"), 0);

    // Worn: the party's bonuses take it in.
    Party party = arcaneParty(nullptr);
    CHECK_EQ(party.member(Sorcerer)->skillBonus("ArcaneMagic"), 0);
    REQUIRE(party.forceEquippedItem(Sorcerer, EquipmentSlot::Ring1, ring(ArcaneSpecial, 0)));
    CHECK_EQ(party.member(Sorcerer)->skillBonus("ArcaneMagic"), 5);
}

TEST_CASE("Standard: of Protection and of Doom raise all six resistances, Mind and Body too")
{
    Character member;
    ItemEnchantRuntime::applySpecialEnchantBonus(member, SpecialItemEnchantKind::Protection);
    CHECK_EQ(member.magicalBonuses.resistances.fire, 10);
    CHECK_EQ(member.magicalBonuses.resistances.air, 10);
    CHECK_EQ(member.magicalBonuses.resistances.water, 10);
    CHECK_EQ(member.magicalBonuses.resistances.earth, 10);
    CHECK_EQ(member.magicalBonuses.resistances.mind, 10);
    CHECK_EQ(member.magicalBonuses.resistances.body, 10);

    ItemEnchantRuntime::applySpecialEnchantBonus(member, SpecialItemEnchantKind::Doom);
    CHECK_EQ(member.magicalBonuses.resistances.fire, 11);
    CHECK_EQ(member.magicalBonuses.resistances.air, 11);
    CHECK_EQ(member.magicalBonuses.resistances.water, 11);
    CHECK_EQ(member.magicalBonuses.resistances.earth, 11);
    CHECK_EQ(member.magicalBonuses.resistances.mind, 11);
    CHECK_EQ(member.magicalBonuses.resistances.body, 11);
}

TEST_CASE("MAW: of Arcane Magic and of Summoning (81, 82) add MAW's school bonus, capped by the trained skill")
{
    MawRules maw(RulesetOptions{}, MawMapLevels{}, installedItemData());
    Party party = summonerParty(&maw.gameRules());
    Character &member = *party.member(0);
    member.skills["ArcaneMagic"] = CharacterSkill{.name = "ArcaneMagic", .level = 30, .mastery = SkillMastery::Master};

    // Item power 40: 40 / 4 + 5 = 15, as MAW's other schools; Summoning 10 caps it at 10.
    REQUIRE(party.forceEquippedItem(0, EquipmentSlot::Ring1, ring(ArcaneMawSpecial, 40)));
    REQUIRE(party.forceEquippedItem(0, EquipmentSlot::Ring2, ring(SummoningMawSpecial, 40)));
    CHECK_EQ(party.member(0)->skillBonus("ArcaneMagic"), 15);
    CHECK_EQ(party.member(0)->skillBonus("Summoning"), 10);

    // Standard's ids are MAW's class specials: no school bonus from them under MAW.
    Party classSpecial = summonerParty(&maw.gameRules());
    REQUIRE(classSpecial.forceEquippedItem(0, EquipmentSlot::Ring1, ring(SummoningStandardSpecial, 40)));
    CHECK_EQ(classSpecial.member(0)->skillBonus("Summoning"), 0);

    // The inspect popup's line.
    const ItemDefinition *pRing = gameData().itemTable.get(BronzeRing);
    REQUIRE(pRing != nullptr);
    const auto hasLine = [&](const InventoryItem &item, const std::string &text)
    {
        for (const ItemInspectLine &line :
            maw.gameRules().items.inspectLines(item, *pRing, nullptr, nullptr, nullptr, false))
        {
            if (line.text == text)
            {
                return true;
            }
        }

        return false;
    };
    CHECK(hasLine(ring(ArcaneMawSpecial, 40), "Arcane Magic Skill +15"));
    CHECK(hasLine(ring(SummoningMawSpecial, 40), "Summoning Skill +15"));
}

TEST_CASE("a ring of Arcane Magic makes Magic Arrow hit harder, in Standard and MAW")
{
    Party standard = arcaneParty(nullptr);
    const double standardBefore = magicArrowAverage(standard);
    REQUIRE(standard.forceEquippedItem(Sorcerer, EquipmentSlot::Ring1, ring(ArcaneSpecial, 0)));
    CHECK_GT(magicArrowAverage(standard), standardBefore);

    MawRules maw(RulesetOptions{}, MawMapLevels{});
    Party mawParty = arcaneParty(&maw.gameRules());
    const double mawBefore = magicArrowAverage(mawParty);
    REQUIRE(mawParty.forceEquippedItem(Sorcerer, EquipmentSlot::Ring1, ring(ArcaneMawSpecial, 20)));
    CHECK_EQ(mawParty.member(Sorcerer)->skillBonus("ArcaneMagic"), 10);
    CHECK_GT(magicArrowAverage(mawParty), mawBefore);
}

TEST_CASE("a ring of Summoning raises a pet's HP and blow, in Standard and MAW")
{
    // At 16 skill the Standard ring's 8 extra points cross a whole damage step after rounding.
    checkPetRisesWithRing(nullptr, 16, SummoningStandardSpecial, 0, 8);
    // MAW grants 0.25% per skill point, so use a ring worth the full 40 trained points.
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    checkPetRisesWithRing(&maw.gameRules(), 40, SummoningMawSpecial, 140, 40);
}

TEST_CASE("Standard's random rings and amulets roll of Arcane Magic and of Summoning about as often as of Fire Magic")
{
    const OpenYAMM::Tests::RegressionGameData &data = gameData();
    const auto jewellery = [](const ItemDefinition &definition)
    {
        return definition.equipStat == "Ring" || definition.equipStat == "Amulet";
    };

    for (const ItemGenerationMode mode : {ItemGenerationMode::Generic, ItemGenerationMode::Shop})
    {
        for (const int treasureLevel : {5, 6})
        {
            CAPTURE(int(mode));
            CAPTURE(treasureLevel);
            std::mt19937 rng(uint32_t(treasureLevel * 7919 + int(mode)));
            std::map<uint16_t, int> counts;

            for (int roll = 0; roll < 12000; ++roll)
            {
                const std::optional<InventoryItem> item = ItemGenerator::generateRandomInventoryItem(data.itemTable,
                    data.standardItemEnchantTable, data.specialItemEnchantTable,
                    ItemGenerationRequest{.treasureLevel = treasureLevel, .mode = mode, .allowRareItems = false},
                    nullptr, rng, jewellery);

                if (item && item->specialEnchantId != 0)
                {
                    ++counts[item->specialEnchantId];
                }
            }

            const int fire = counts[FireMagicSpecial];
            CAPTURE(fire);
            CAPTURE(counts[ArcaneSpecial]);
            CAPTURE(counts[SummoningStandardSpecial]);
            REQUIRE_GT(fire, 50);
            // The same weights: within a third of Fire's count either way.
            CHECK_GT(counts[ArcaneSpecial] * 3, fire * 2);
            CHECK_LT(counts[ArcaneSpecial] * 3, fire * 4);
            CHECK_GT(counts[SummoningStandardSpecial] * 3, fire * 2);
            CHECK_LT(counts[SummoningStandardSpecial] * 3, fire * 4);
        }
    }
}
