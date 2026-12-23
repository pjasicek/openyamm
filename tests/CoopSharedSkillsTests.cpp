// A co-op session's rules and the four skills its players share (CoopRules.h, LentSkills.h): a party with a lent
// skill works as one party of both players would.
#include "doctest/doctest.h"

#include "engine/net/ByteStream.h"
#include "game/app/GameSettings.h"
#include "game/coop/CoopCodec.h"
#include "game/items/ItemRuntime.h"
#include "game/items/PriceCalculator.h"
#include "game/party/LentSkills.h"
#include "game/party/Party.h"
#include "game/rules/GameRules.h"
#include "game/rules/SkillRules.h"
#include "game/rules/maw/MawItemRules.h"
#include "game/rules/maw/MawRules.h"
#include "tests/RegressionGameData.h"

#include <cstdint>
#include <filesystem>
#include <optional>
#include <string>
#include <vector>

using namespace OpenYAMM;
using namespace OpenYAMM::Game;

namespace
{
const std::vector<std::string> SkillNames = {"RepairItem", "IdentifyItem", "IdentifyMonster", "Merchant"};

Character member(const std::string &name, uint32_t skillLevel, SkillMastery mastery = SkillMastery::Normal)
{
    Character character;
    character.name = name;
    character.className = "Thief";
    character.level = 20;
    character.maxHealth = 100;
    character.health = 100;

    for (const std::string &skillName : skillLevel > 0 ? SkillNames : std::vector<std::string>{})
    {
        character.skills[skillName] = {skillName, skillLevel, mastery};
    }

    return character;
}

Party partyOf(const std::vector<Character> &members, const GameRules &rules = standardGameRules())
{
    PartySeed seed;
    seed.members = members;
    Party party;
    party.setItemTable(&Tests::regressionGameData().itemTable);
    party.seed(seed);
    party.setRules(&rules);
    return party;
}

const LentSkill *lent(const std::vector<LentSkill> &skills, SharedSkill skill)
{
    for (const LentSkill &candidate : skills)
    {
        if (candidate.skill == skill)
        {
            return &candidate;
        }
    }

    return nullptr;
}

// Something that a novice cannot identify, as a drop shows it.
const ItemDefinition &hardItem()
{
    for (const ItemDefinition &definition : Tests::regressionGameData().itemTable.entries())
    {
        if (ItemRuntime::requiresIdentification(definition) && !ItemRuntime::isArtifact(definition)
            && definition.equipStat == "Weapon" && ItemRuntime::identifyRepairDifficulty(definition) > 5)
        {
            return definition;
        }
    }

    FAIL("the item table has no weapon that is hard to identify");
    return Tests::regressionGameData().itemTable.entries().front();
}

bool same(const IdentifyMonsterReveal &left, const IdentifyMonsterReveal &right)
{
    return left.hasSkill == right.hasSkill && left.attackAndDamage == right.attackAndDamage
        && left.spellsAndEffects == right.spellsAndEffects && left.resistances == right.resistances
        && left.identified() == right.identified();
}
}

TEST_CASE("co-op shared skills: the session's rules and the lent skills reach another game as they are")
{
    const CoopRules rules = {.sharedSkills = true, .coverOthers = false, .sharedPouch = true};
    const std::vector<LentSkill> skills = {
        {.skill = SharedSkill::RepairItem, .level = 12, .mastery = 3, .bonus = -2},
        {.skill = SharedSkill::Merchant, .level = 60, .mastery = 4, .bonus = 7, .merchantBonus = 31,
            .glamourPower = 20, .glamourMastery = 2},
    };
    Engine::ByteWriter writer;
    CoopCodec::writeSessionRules(writer, rules, skills);
    Engine::ByteReader reader(writer.bytes());
    CoopRules readRules;
    std::vector<LentSkill> readSkills;
    REQUIRE(CoopCodec::readSessionRules(reader, readRules, readSkills));
    CHECK(readRules == rules);
    CHECK(readSkills == skills);

    // Cut short anywhere, it is refused; so is a rule, a skill or a mastery the game does not know, and a skill twice.
    for (size_t size = 0; size < writer.bytes().size(); ++size)
    {
        CAPTURE(size);
        const std::vector<uint8_t> cut(writer.bytes().begin(), writer.bytes().begin() + std::ptrdiff_t(size));
        Engine::ByteReader cutReader(cut);
        CHECK_FALSE(CoopCodec::readSessionRules(cutReader, readRules, readSkills));
    }

    const auto refused = [&rules](const std::vector<LentSkill> &wrong)
    {
        Engine::ByteWriter wrongWriter;
        CoopCodec::writeSessionRules(wrongWriter, rules, wrong);
        Engine::ByteReader wrongReader(wrongWriter.bytes());
        CoopRules ignoredRules;
        std::vector<LentSkill> ignoredSkills;
        return !CoopCodec::readSessionRules(wrongReader, ignoredRules, ignoredSkills);
    };
    CHECK(refused({{.skill = SharedSkill(SharedSkillCount), .level = 1, .mastery = 1}}));
    CHECK(refused({{.skill = SharedSkill::Merchant, .level = 1, .mastery = 5}}));
    CHECK(refused({skills[0], skills[0]}));
    std::vector<uint8_t> unknownRule(writer.bytes().begin(), writer.bytes().end());
    unknownRule[0] = 0x80;
    Engine::ByteReader unknownReader(unknownRule);
    CHECK_FALSE(CoopCodec::readSessionRules(unknownReader, readRules, readSkills));
}

TEST_CASE("co-op shared skills: a party lends its best able member of each skill, his item bonus with it")
{
    Character smith = member("Smith", 0);
    smith.skills["RepairItem"] = {"RepairItem", 10, SkillMastery::Master};
    Character novice = member("Novice", 2);
    novice.itemSkillBonuses["IdentifyItem"] = 5;
    Party party = partyOf({smith, novice});
    std::vector<LentSkill> skills = skillsToLend(party);
    REQUIRE(lent(skills, SharedSkill::RepairItem) != nullptr);
    CHECK_EQ(lent(skills, SharedSkill::RepairItem)->level, 10);
    CHECK_EQ(lent(skills, SharedSkill::RepairItem)->mastery, uint8_t(SkillMastery::Master));
    REQUIRE(lent(skills, SharedSkill::IdentifyItem) != nullptr);
    CHECK_EQ(lent(skills, SharedSkill::IdentifyItem)->bonus, party.member(1)->skillBonus("IdentifyItem"));

    // Nobody lends what he cannot do himself: the smith asleep, the novice repairs; both down, nothing.
    party.member(0)->conditions.set(size_t(CharacterCondition::Asleep));
    skills = skillsToLend(party);
    REQUIRE(lent(skills, SharedSkill::RepairItem) != nullptr);
    CHECK_EQ(lent(skills, SharedSkill::RepairItem)->level, 2);
    party.member(1)->health = 0;
    CHECK(skillsToLend(party).empty());
    CHECK(skillsToLend(partyOf({member("Plain", 0)})).empty());

    // Of two lenders the better one serves.
    const Party borrower = partyOf({member("Plain", 0)});
    std::vector<LentSkill> best;
    addLentSkill(best, {.skill = SharedSkill::RepairItem, .level = 9, .mastery = 1}, borrower);
    addLentSkill(best, {.skill = SharedSkill::RepairItem, .level = 4, .mastery = 3}, borrower);
    addLentSkill(best, {.skill = SharedSkill::RepairItem, .level = 8, .mastery = 1}, borrower);
    REQUIRE_EQ(best.size(), 1u);
    CHECK_EQ(best[0].level, 4);
}

TEST_CASE("co-op shared skills: a borrowing party works, sees and trades as one party of both players (Standard)")
{
    const Character expert = member("Expert", 10, SkillMastery::Grandmaster);
    const Character plain = member("Plain", 0);
    const Party both = partyOf({plain, expert});
    Party borrower = partyOf({plain});
    const ItemDefinition &item = hardItem();
    CHECK_FALSE(borrower.canIdentifyItem(item));
    CHECK_FALSE(borrower.canRepairItem(item));

    borrower.setLentSkills(skillsToLend(partyOf({expert})));
    CHECK(borrower.canIdentifyItem(item));
    CHECK(borrower.canRepairItem(item));
    CHECK(same(standardSkillRules().identifyMonsterReveal(borrower, 60),
        standardSkillRules().identifyMonsterReveal(both, 60)));
    CHECK_EQ(PriceCalculator::playerMerchant(borrower.bestSharedSkillMember(SharedSkill::Merchant), 0),
        PriceCalculator::playerMerchant(both.bestSharedSkillMember(SharedSkill::Merchant), 0));

    // The item in the pack, by the player's own click.
    InventoryItem broken;
    broken.objectDescriptionId = item.itemId;
    broken.broken = true;
    REQUIRE(borrower.tryGrantInventoryItem(broken));
    const InventoryItem placed = borrower.members()[0].inventory.back();
    std::string status;
    CHECK(borrower.tryRepairMemberInventoryItem(0, placed.gridX, placed.gridY, 0, status));
    CHECK_FALSE(borrower.members()[0].inventory.back().broken);

    // What is not shared stays the party's own.
    CHECK(borrower.bestPartyWideUtilitySkillMember("RepairItem") == nullptr);
    CHECK_EQ(borrower.members().size(), 1u);
}

TEST_CASE("co-op shared skills: the party's own better member wins, and with nothing lent all is as before")
{
    Party party = partyOf({member("Own", 10, SkillMastery::Master)});
    const Character *pOwn = party.member(0);

    for (size_t index = 0; index < SkillNames.size(); ++index)
    {
        CAPTURE(index);
        const SharedSkill skill = SharedSkill(index);
        party.setLentSkills({});
        CHECK(party.bestSharedSkillMember(skill) == pOwn);
        CHECK(party.bestSharedSkillMember(skill) == party.bestPartyWideUtilitySkillMember(SkillNames[index]));
        party.setLentSkills({{.skill = skill, .level = 9, .mastery = 3}});
        CHECK(party.bestSharedSkillMember(skill) == pOwn);
        party.setLentSkills({{.skill = skill, .level = 1, .mastery = 4}});
        CHECK(party.bestSharedSkillMember(skill) == party.lentSkillMember(skill));
    }
}

TEST_CASE("co-op shared skills: a snapshot neither holds the lent skills nor takes them away")
{
    Party party = partyOf({member("Plain", 0)});
    const std::vector<LentSkill> skills = skillsToLend(partyOf({member("Expert", 7, SkillMastery::Expert)}));
    REQUIRE_EQ(skills.size(), SkillNames.size());
    party.setLentSkills(skills);
    const Party::Snapshot snapshot = party.snapshot();

    // The host's state of a guest's party comes while the guest has the skills on loan.
    party.restoreSnapshot(snapshot);
    CHECK(party.lentSkills() == skills);
    Party other = partyOf({member("Other", 0)});
    other.restoreSnapshot(snapshot);
    CHECK(other.lentSkills().empty());
}

TEST_CASE("co-op shared skills: MAW's Identify Monster takes another player's skill at the party's own level")
{
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const SkillRules &skills = maw.gameRules().skills;
    Party borrower = partyOf({member("Plain", 0)}, maw.gameRules());
    Character expert = member("Expert", 5, SkillMastery::Expert);
    expert.level = 200;
    CHECK_FALSE(skills.identifyMonsterReveal(borrower, 30).identified());
    borrower.setLentSkills(skillsToLend(partyOf({expert}, maw.gameRules())));
    CHECK(skills.identifyMonsterReveal(borrower, 30).attackAndDamage);

    // 5 x 2 against the monster's level less the borrower's 20, not less the mean of both players.
    CHECK_FALSE(skills.identifyMonsterReveal(borrower, 31).identified());
}

TEST_CASE("co-op shared skills: MAW's Merchant and Austerity's factors are those of one party of both players")
{
    for (const bool austerity : {false, true})
    {
        CAPTURE(austerity);
        RulesetOptions options;
        options.challengeMode = austerity ? RulesetChallengeMode::Austerity : RulesetChallengeMode::None;
        MawRules maw(options, MawMapLevels{});
        const Character trader = member("Trader", 8, SkillMastery::Expert);
        const Character plain = member("Plain", 0);
        const Party both = partyOf({plain, trader}, maw.gameRules());
        Party borrower = partyOf({plain}, maw.gameRules());
        const ItemRules &items = maw.gameRules().items;
        const auto value = [&items](const Party &party)
        {
            return items.merchantValue(*PriceCalculator::rulesMerchantMember(party)).value_or(-1);
        };
        REQUIRE_LT(value(borrower), value(both));
        borrower.setLentSkills(skillsToLend(partyOf({trader}, maw.gameRules())));
        CHECK_EQ(value(borrower), value(both));

        // The factors are Austerity's alone.
        if (austerity)
        {
            CHECK_EQ(mawAusterityMerchantFactors(borrower).service,
                doctest::Approx(mawAusterityMerchantFactors(both).service));
            CHECK_EQ(mawAusterityMerchantFactors(borrower).sale,
                doctest::Approx(mawAusterityMerchantFactors(both).sale));
        }
    }
}

TEST_CASE("co-op shared skills: Austerity lends the best at its prices and the best at its shop services")
{
    RulesetOptions options;
    options.challengeMode = RulesetChallengeMode::Austerity;
    MawRules maw(options, MawMapLevels{});
    // A Grandmaster's Glamour buys at cost, whatever the skill; repairs and sales count the skill alone.
    const Character charmer = member("Charmer", 1);
    const Character trader = member("Trader", 10, SkillMastery::Master);
    const Character plain = member("Plain", 0);
    // A new party starts without spells: Glamour is put on its member afterwards.
    const auto partyWithGlamour = [&maw](const std::vector<Character> &members)
    {
        Party party = partyOf(members, maw.gameRules());

        for (size_t index = 0; index < members.size(); ++index)
        {
            if (Character *pMember = party.member(index); pMember->name == "Charmer")
            {
                pMember->glamourMastery = SkillMastery::Grandmaster;
                pMember->glamourPower = 20;
                pMember->merchantBonus = 20;
            }
        }

        return party;
    };
    const Party all = partyWithGlamour({plain, charmer, trader});
    const ItemRules &items = maw.gameRules().items;

    for (const bool charmerFirst : {false, true})
    {
        CAPTURE(charmerFirst);
        Party borrower = partyOf({plain}, maw.gameRules());
        std::vector<LentSkill> skills;

        for (const Character &lender : charmerFirst ? std::vector{charmer, trader} : std::vector{trader, charmer})
        {
            for (const LentSkill &skill : skillsToLend(partyWithGlamour({lender})))
            {
                addLentSkill(skills, skill, borrower);
            }
        }

        borrower.setLentSkills(skills);
        CHECK_EQ(items.merchantValue(*PriceCalculator::rulesMerchantMember(borrower)).value_or(-1), 100);
        CHECK_EQ(mawAusterityMerchantFactors(borrower).service,
            doctest::Approx(mawAusterityMerchantFactors(all).service));
        CHECK_EQ(mawAusterityMerchantFactors(borrower).sale, doctest::Approx(mawAusterityMerchantFactors(all).sale));
    }
}

TEST_CASE("co-op shared skills: MAW's auto-repair mends what a borrowed Repair can")
{
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    const CombatRules &combat = maw.gameRules().combat;
    const ItemDefinition &item = hardItem();
    Party borrower = partyOf({member("Plain", 0)}, maw.gameRules());
    CHECK_FALSE(combat.autoRepairs(borrower, item));
    borrower.setLentSkills(skillsToLend(partyOf({member("Smith", 60, SkillMastery::Grandmaster)}, maw.gameRules())));
    CHECK(combat.autoRepairs(borrower, item));
    borrower.setLentSkills({});
    CHECK_FALSE(combat.autoRepairs(borrower, item));
}

TEST_CASE("co-op shared skills: a character with a mastery the game does not know leaves the message readable")
{
    Party broken = partyOf({member("Broken", 5, SkillMastery(9))});
    broken.member(0)->glamourMastery = SkillMastery(9);
    broken.member(0)->merchantBonus = 5;
    const std::vector<LentSkill> skills = skillsToLend(broken);
    REQUIRE(lent(skills, SharedSkill::Merchant) != nullptr);
    CHECK_EQ(lent(skills, SharedSkill::Merchant)->mastery, uint8_t(SkillMastery::Grandmaster));
    CHECK_EQ(lent(skills, SharedSkill::Merchant)->glamourMastery, uint8_t(SkillMastery::Grandmaster));
    Engine::ByteWriter writer;
    CoopCodec::writeSessionRules(writer, {.coverOthers = true}, skills);
    Engine::ByteReader reader(writer.bytes());
    CoopRules rules;
    std::vector<LentSkill> readSkills;
    REQUIRE(CoopCodec::readSessionRules(reader, rules, readSkills));
    CHECK(rules.coverOthers);
    CHECK(readSkills == skills);
}

TEST_CASE("co-op shared skills: Austerity still knows no click, and the lent specialist is one roller more")
{
    RulesetOptions options;
    options.challengeMode = RulesetChallengeMode::Austerity;
    MawRules maw(options, MawMapLevels{});
    maw.setItemTable(&Tests::regressionGameData().itemTable);
    maw.setRandomRootSeed(7);
    const ItemDefinition &item = hardItem();
    Party borrower = partyOf({member("Plain", 0)}, maw.gameRules());
    InventoryItem drop;
    drop.objectDescriptionId = item.itemId;
    drop.broken = true;
    drop.identified = false;
    drop.rulesetFields.dropLevel = 10;
    borrower.member(0)->inventory.push_back(drop);
    CHECK_FALSE(borrower.canIdentifyItem(item));
    maw.itemRules().rollRepairIdentify(borrower, 1000, 100);
    CHECK(borrower.members()[0].inventory[0].broken);

    borrower.setLentSkills(skillsToLend(partyOf({member("Smith", 60, SkillMastery::Grandmaster)}, maw.gameRules())));
    CHECK_FALSE(borrower.canIdentifyItem(item));
    CHECK_FALSE(borrower.canRepairItem(item));
    maw.itemRules().rollRepairIdentify(borrower, 1000, 100);
    CHECK_FALSE(borrower.members()[0].inventory[0].broken);
    CHECK(borrower.members()[0].inventory[0].identified);
}
