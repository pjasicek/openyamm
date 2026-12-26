#include "doctest/doctest.h"

#include "game/StringUtils.h"
#include "game/events/EvtEnums.h"
#include "game/gameplay/GameplayActorService.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/MonsterSpellSupport.h"
#include "game/gameplay/PartyHostileAlert.h"
#include "game/maps/SaveGame.h"
#include "game/maps/SaveSections.h"
#include "game/party/LloydsBeaconRuntime.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SpellIds.h"
#include "game/party/WorldSpells.h"
#include "game/rules/SpellRules.h"
#include "game/rules/maw/MawRules.h"

#include "tests/PartySpellTestHarness.h"
#include "tests/RegressionGameData.h"
#include "tests/TestTempPath.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <filesystem>
#include <limits>
#include <optional>
#include <random>

namespace
{
const OpenYAMM::Tests::RegressionGameData &requireRegressionGameData()
{
    REQUIRE_MESSAGE(
        OpenYAMM::Tests::regressionGameDataLoaded(),
        OpenYAMM::Tests::regressionGameDataFailure().c_str());
    return OpenYAMM::Tests::regressionGameData();
}

size_t seedDefaultSpellTarget(OpenYAMM::Tests::PartySpellTestWorldRuntime &worldRuntime)
{
    OpenYAMM::Game::GameplayRuntimeActorState actor = {};
    actor.preciseX = 1024.0f;
    actor.preciseY = 0.0f;
    actor.preciseZ = 0.0f;
    actor.height = 160;
    actor.radius = 48;
    actor.hostileToParty = true;
    actor.hasDetectedParty = true;
    return worldRuntime.addActor(actor);
}

OpenYAMM::Game::GameplayWorldHit makeEventTargetHit(uint16_t eventId, const std::string &metadataKind)
{
    OpenYAMM::Game::GameplayEventTargetContextActionMetadata metadata = {};
    metadata.kind = metadataKind;
    metadata.source = "test";

    OpenYAMM::Game::GameplayEventTargetHit eventTarget = {};
    eventTarget.targetKind = OpenYAMM::Game::GameplayWorldEventTargetKind::Decoration;
    eventTarget.eventIdPrimary = eventId;
    eventTarget.eventIdSecondary = eventId;
    eventTarget.triggeredEventId = eventId;
    eventTarget.contextActionMetadata = metadata;

    OpenYAMM::Game::GameplayWorldHit hit = {};
    hit.hasHit = true;
    hit.kind = OpenYAMM::Game::GameplayWorldHitKind::EventTarget;
    hit.eventTarget = eventTarget;
    return hit;
}

uint32_t findFirstWeaponItemId(const OpenYAMM::Game::ItemTable &itemTable)
{
    for (const OpenYAMM::Game::ItemDefinition &entry : itemTable.entries())
    {
        if (entry.itemId != 0
            && entry.skillGroup == "Sword"
            && entry.rarity == OpenYAMM::Game::ItemRarity::Common)
        {
            return entry.itemId;
        }
    }

    return 0;
}

float spellRecoverySecondsFromTicks(int ticks)
{
    return std::max(0.0f, static_cast<float>(ticks) / 128.0f * 2.133333333333333f);
}

class LifedrainTestWorldRuntime : public OpenYAMM::Tests::PartySpellTestWorldRuntime
{
public:
    OpenYAMM::Game::GameplayActorService m_actorService;
    int m_targetHp = 200;
    int m_resistance = 0;

    bool actorInspectState(
        size_t actorIndex,
        uint32_t animationTicks,
        OpenYAMM::Game::GameplayActorInspectState &state) const override
    {
        (void)animationTicks;
        OpenYAMM::Game::GameplayRuntimeActorState actor = {};

        if (!actorRuntimeState(actorIndex, actor))
        {
            return false;
        }

        state = {};
        state.currentHp = m_targetHp;
        return true;
    }

    bool applyPartySpellToActor(
        size_t actorIndex,
        uint32_t spellId,
        uint32_t skillLevel,
        OpenYAMM::Game::SkillMastery skillMastery,
        int damage,
        float partyX,
        float partyY,
        float partyZ,
        uint32_t sourcePartyMemberIndex,
        bool critical,
        bool execution = false) override
    {
        if (!PartySpellTestWorldRuntime::applyPartySpellToActor(
                actorIndex, spellId, skillLevel, skillMastery, damage,
                partyX, partyY, partyZ, sourcePartyMemberIndex, critical, execution))
        {
            return false;
        }

        const OpenYAMM::Game::GameplayActorService::DirectSpellImpactResult impact =
            m_actorService.resolveDirectSpellImpact(spellId, skillLevel, damage, false);

        if (impact.disposition != OpenYAMM::Game::GameplayActorService::DirectSpellImpactDisposition::ApplyDamage)
        {
            return false;
        }

        std::mt19937 rng(1);
        const int appliedDamage = OpenYAMM::Game::GameMechanics::resolveMonsterIncomingDamage(
            impact.damage, OpenYAMM::Game::CombatDamageType::Dark, m_resistance, 0, rng);
        m_targetHp = std::max(0, m_targetHp - appliedDamage);
        return true;
    }
};
}

TEST_CASE("Guardian Angel replaces its ward and protects each party's carried gold once")
{
    using namespace OpenYAMM::Game;
    const auto &data = requireRegressionGameData();
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(data);
    Party guest = OpenYAMM::Tests::makeSpellRegressionParty(data);
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    world.bindParty(&party);
    PartySpellCastRequest request;
    request.spellId = spellIdValue(SpellId::GuardianAngel);
    request.aidParties.push_back(&guest);
    request.applyRecovery = false;
    party.member(0)->skills["SpiritMagic"] = {"SpiritMagic", 9, SkillMastery::Expert};
    CHECK_FALSE(PartySpellSystem::isUpkeepSpell(request.spellId));
    REQUIRE(PartySpellSystem::castSpell(party, world, data.spellTable, request).succeeded());
    CHECK(guest.goldLostOnDefeat() == 100);
    CHECK(party.goldLostOnDefeat() == 100);
    request.aidParties.clear();
    party.member(0)->skills["SpiritMagic"] = {"SpiritMagic", 7, SkillMastery::Master};
    REQUIRE(PartySpellSystem::castSpell(party, world, data.spellTable, request).succeeded());
    REQUIRE(party.partyBuff(PartyBuffId::GuardianAngel) != nullptr);
    CHECK(party.partyBuff(PartyBuffId::GuardianAngel)->remainingSeconds == 7 * 3600);
    CHECK(party.goldLostOnDefeat() == 100);
    CHECK(guest.goldLostOnDefeat() == 100);

    Party::Snapshot read;
    REQUIRE(SaveSections::decodeCharacters(SaveSections::encodeCharacters(party.snapshot()), read));
    party.restoreSnapshot(read);
    CHECK(party.goldLostOnDefeat() == 100);
    party.addGold(-party.goldLostOnDefeat(), GoldReason::Defeat);
    party.reviveAndRestoreAll(true);
    CHECK(party.gold() == 100);
    CHECK(party.goldLostOnDefeat() == 100);
}

TEST_CASE("Guardian Angel restores HP by rank and protects 90 percent of gold at Grandmaster")
{
    using namespace OpenYAMM::Game;
    const auto &data = requireRegressionGameData();
    for (const SkillMastery rank : {SkillMastery::Normal, SkillMastery::Expert,
             SkillMastery::Master, SkillMastery::Grandmaster})
    {
        CAPTURE(int(rank));
        Party party = OpenYAMM::Tests::makeSpellRegressionParty(data);
        OpenYAMM::Tests::PartySpellTestWorldRuntime world;
        world.bindParty(&party);
        PartySpellCastRequest request;
        request.spellId = spellIdValue(SpellId::GuardianAngel);
        Character &member = *party.member(0);
        member.skills["SpiritMagic"] = {"SpiritMagic", 10, rank};
        REQUIRE(PartySpellSystem::castSpell(party, world, data.spellTable, request).succeeded());
        const bool grandmaster = rank == SkillMastery::Grandmaster;
        REQUIRE(party.hasPartyBuff(PartyBuffId::GuardianAngel));
        CHECK_EQ(party.partyBuff(PartyBuffId::GuardianAngel)->power, grandmaster ? 90 : 50);
        CHECK_EQ(party.goldLostOnDefeat(), grandmaster ? 20 : 100);
        member.health = 0;
        party.reviveAndRestoreAll(true);
        const int full = party.effectiveMaximumHealth(member);
        CHECK_EQ(member.health, rank == SkillMastery::Normal ? 1 : rank == SkillMastery::Expert ? full / 2 : full);
        CHECK_FALSE(party.hasPartyBuff(PartyBuffId::GuardianAngel));
    }
}

TEST_CASE("A saved Grandmaster Guardian Angel uses the current gold percentage even for a large purse")
{
    using namespace OpenYAMM::Game;
    Party party;
    Party::Snapshot snapshot = party.snapshot();
    snapshot.gold = 100000001;
    PartyBuffState &ward = snapshot.partyBuffs[size_t(PartyBuffId::GuardianAngel)];
    ward.remainingSeconds = 3600;
    ward.skillMastery = SkillMastery::Grandmaster;
    ward.power = 100;
    party.restoreSnapshot(snapshot);
    CHECK_EQ(party.goldLostOnDefeat(), 10000001);
}

TEST_CASE("Create Food tops up only the shortfall and charges nothing at the target")
{
    using namespace OpenYAMM::Game;
    const auto &data = requireRegressionGameData();
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(data);
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    world.bindParty(&party);
    world.setIndoorMap(true);
    PartySpellCastRequest request;
    request.spellId = spellIdValue(SpellId::CreateFood);
    Character &caster = *party.member(0);
    caster.skills["LightMagic"] = {"LightMagic", 39, SkillMastery::Expert};
    REQUIRE(party.food() == 7);
    CHECK_FALSE(PartySpellSystem::castSpell(party, world, data.spellTable, request).succeeded());
    CHECK(caster.spellPoints == 20);
    CHECK(caster.recoverySecondsRemaining == 0);
    caster.skills["LightMagic"].mastery = SkillMastery::Master;
    REQUIRE(PartySpellSystem::castSpell(party, world, data.spellTable, request).succeeded());
    CHECK(party.food() == 10);
    CHECK(caster.spellPoints == 0);
    CHECK_FALSE(party.rulesetState().createdFoodDay);
}

TEST_CASE("party spell backend rejects cast without spell points")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    const size_t targetActorIndex = seedDefaultSpellTarget(worldRuntime);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);

    pCaster->skills["FireMagic"] = {"FireMagic", 5, OpenYAMM::Game::SkillMastery::Normal};
    pCaster->spellPoints = 0;

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::FireBolt);
    request.targetActorIndex = targetActorIndex;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    CHECK(
        result.status == OpenYAMM::Game::PartySpellCastStatus::NotEnoughSpellPoints);
    CHECK(worldRuntime.projectileRequests().empty());
}

TEST_CASE("party spell mana cost query matches the cost a cast spends")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    const size_t targetActorIndex = seedDefaultSpellTarget(worldRuntime);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);

    const uint32_t fireBoltId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::FireBolt);
    pCaster->skills.erase("FireMagic");
    CHECK_FALSE(
        OpenYAMM::Game::PartySpellSystem::manaCost(party, *pCaster, gameData.spellTable, fireBoltId).has_value());

    pCaster->skills["FireMagic"] = {"FireMagic", 5, OpenYAMM::Game::SkillMastery::Normal};
    pCaster->spellPoints = 100;
    const std::optional<uint32_t> manaCost =
        OpenYAMM::Game::PartySpellSystem::manaCost(party, *pCaster, gameData.spellTable, fireBoltId);
    REQUIRE(manaCost.has_value());
    CHECK(*manaCost > 0);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = fireBoltId;
    request.targetActorIndex = targetActorIndex;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    CHECK(result.manaCost == *manaCost);
    CHECK(pCaster->spellPoints == 100 - int(*manaCost));
}

TEST_CASE("dark magic dragon breath spell uses fire damage so monster fire immunity can resist it")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    CHECK(
        OpenYAMM::Game::GameMechanics::spellCombatDamageType(
            OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::DragonBreath),
            &gameData.spellTable)
        == OpenYAMM::Game::CombatDamageType::Fire);
}

TEST_CASE("Lifedrain damages enemies at full or reduced caster health at every mastery")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    for (const SkillMastery mastery : {SkillMastery::Normal, SkillMastery::Expert,
             SkillMastery::Master, SkillMastery::Grandmaster})
    {
        for (const bool fullHealth : {false, true})
        {
            CAPTURE(mastery);
            CAPTURE(fullHealth);
            Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
            LifedrainTestWorldRuntime worldRuntime;
            worldRuntime.bindParty(&party);
            worldRuntime.m_actorService.bindTables(&gameData.monsterTable, &gameData.spellTable);
            Character *pCaster = party.member(0);
            REQUIRE(pCaster != nullptr);
            pCaster->skills["VampireAbility"] = {"VampireAbility", 1, mastery};
            const int maximumHealth = party.effectiveMaximumHealth(*pCaster);
            pCaster->health = fullHealth ? maximumHealth : 1;
            const int initialHealth = pCaster->health;
            const int initialMana = pCaster->spellPoints;

            PartySpellCastRequest request = {};
            request.spellId = spellIdValue(SpellId::Lifedrain);
            request.targetActorIndex = seedDefaultSpellTarget(worldRuntime);
            const PartySpellCastResult result = PartySpellSystem::castSpell(
                party, worldRuntime, gameData.spellTable, request);

            REQUIRE(result.succeeded());
            REQUIRE_EQ(worldRuntime.appliedSpellRequests().size(), 1u);
            const int damage = worldRuntime.appliedSpellRequests().front().damage;
            const int diceSides = mastery == SkillMastery::Grandmaster ? 7 : mastery == SkillMastery::Master ? 5 : 3;
            CHECK(damage >= diceSides + 1);
            CHECK(damage <= diceSides * 2);
            CHECK_EQ(worldRuntime.m_targetHp, 200 - damage);
            CHECK_EQ(pCaster->health, std::min(maximumHealth, initialHealth + std::max(1, damage / 3)));
            CHECK_EQ(pCaster->spellPoints, initialMana - 5);
            CHECK_EQ(result.affectedCharacterIndices.size(), fullHealth ? 0u : 1u);
        }
    }
}

TEST_CASE("Lifedrain heals only the health drained after resistance and overkill")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    for (const int targetHp : {1, 2, 200})
    {
        for (const int resistance : {0, 100, 200})
        {
            CAPTURE(targetHp);
            CAPTURE(resistance);
            Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
            LifedrainTestWorldRuntime worldRuntime;
            worldRuntime.bindParty(&party);
            worldRuntime.m_actorService.bindTables(&gameData.monsterTable, &gameData.spellTable);
            worldRuntime.m_targetHp = targetHp;
            worldRuntime.m_resistance = resistance;
            Character *pCaster = party.member(0);
            REQUIRE(pCaster != nullptr);
            pCaster->health = 1;
            pCaster->skills["VampireAbility"] = {"VampireAbility", 1, SkillMastery::Normal};

            PartySpellCastRequest request = {};
            request.spellId = spellIdValue(SpellId::Lifedrain);
            request.targetActorIndex = seedDefaultSpellTarget(worldRuntime);
            const PartySpellCastResult result = PartySpellSystem::castSpell(
                party, worldRuntime, gameData.spellTable, request);

            REQUIRE(result.succeeded());
            const int drainedHealth = targetHp - worldRuntime.m_targetHp;
            CHECK_EQ(pCaster->health, 1 + (drainedHealth > 0 ? std::max(1, drainedHealth / 3) : 0));
            CHECK_EQ(result.affectedCharacterIndices.size(), drainedHealth > 0 ? 1u : 0u);

            if (resistance >= 200)
            {
                CHECK_EQ(drainedHealth, 0);
            }
        }
    }
}

TEST_CASE("Mistform is a personal buff that permits spellcasting and expires cleanly")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    const size_t targetActorIndex = seedDefaultSpellTarget(worldRuntime);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    const OpenYAMM::Game::CharacterAttackProfile normalAttackProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            *pCaster,
            &gameData.itemTable,
            &gameData.spellTable);
    CHECK(normalAttackProfile.canMelee);

    pCaster->skills["VampireAbility"] = {
        "VampireAbility",
        5,
        OpenYAMM::Game::SkillMastery::Grandmaster};

    OpenYAMM::Game::PartySpellCastRequest mistformRequest = {};
    mistformRequest.casterMemberIndex = 0;
    mistformRequest.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Mistform);
    mistformRequest.spendMana = false;
    mistformRequest.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult mistformResult =
        OpenYAMM::Game::PartySpellSystem::castSpell(
            party,
            worldRuntime,
            gameData.spellTable,
            mistformRequest);

    REQUIRE(mistformResult.succeeded());
    CHECK(mistformResult.targetKind == OpenYAMM::Game::PartySpellCastTargetKind::None);
    CHECK(party.hasCharacterBuff(0, OpenYAMM::Game::CharacterBuffId::Mistform));
    CHECK_FALSE(party.hasCharacterBuff(1, OpenYAMM::Game::CharacterBuffId::Mistform));
    CHECK(pCaster->physicalAttackDisabled);
    CHECK(pCaster->physicalDamageImmune);
    const OpenYAMM::Game::CharacterAttackProfile mistformAttackProfile =
        OpenYAMM::Game::GameMechanics::buildCharacterAttackProfile(
            *pCaster,
            &gameData.itemTable,
            &gameData.spellTable);
    CHECK_FALSE(mistformAttackProfile.canMelee);

    const OpenYAMM::Game::CharacterBuffState *pMistformBuff =
        party.characterBuff(0, OpenYAMM::Game::CharacterBuffId::Mistform);
    REQUIRE(pMistformBuff != nullptr);
    CHECK(pMistformBuff->remainingSeconds == doctest::Approx(5.0f * 60.0f * 60.0f));

    pCaster->skills["FireMagic"] = {"FireMagic", 5, OpenYAMM::Game::SkillMastery::Normal};
    OpenYAMM::Game::PartySpellCastRequest fireBoltRequest = {};
    fireBoltRequest.casterMemberIndex = 0;
    fireBoltRequest.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::FireBolt);
    fireBoltRequest.targetActorIndex = targetActorIndex;
    fireBoltRequest.spendMana = false;
    fireBoltRequest.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult fireBoltResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        fireBoltRequest);

    REQUIRE(fireBoltResult.succeeded());
    REQUIRE_EQ(worldRuntime.projectileRequests().size(), 1u);

    party.advanceTimedStates(5.0f * 60.0f * 60.0f + 1.0f);
    CHECK_FALSE(party.hasCharacterBuff(0, OpenYAMM::Game::CharacterBuffId::Mistform));
    CHECK_FALSE(pCaster->physicalAttackDisabled);
    CHECK_FALSE(pCaster->physicalDamageImmune);
}

TEST_CASE("Glamour needs no target and buffs every member's Merchant")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    REQUIRE(party.members().size() > 1);
    party.member(0)->skills["DarkElfAbility"] = {"DarkElfAbility", 7, OpenYAMM::Game::SkillMastery::Master};

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Glamour);
    request.spendMana = false;
    request.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult result =
        OpenYAMM::Game::PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request);

    REQUIRE(result.succeeded());
    CHECK(result.targetKind == OpenYAMM::Game::PartySpellCastTargetKind::None);

    for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
    {
        CAPTURE(memberIndex);
        const OpenYAMM::Game::CharacterBuffState *pBuff =
            party.characterBuff(memberIndex, OpenYAMM::Game::CharacterBuffId::Glamour);
        REQUIRE(pBuff != nullptr);
        CHECK_EQ(pBuff->power, 6);
        CHECK_EQ(party.member(memberIndex)->glamourPower, 6);
        CHECK(party.member(memberIndex)->glamourMastery == OpenYAMM::Game::SkillMastery::Master);
    }
}

TEST_CASE("shared actor mind spell effects are rejected by mind immunity")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::GameplayActorService service = {};
    OpenYAMM::Game::GameplayActorSpellEffectState state = {};
    service.bindTables(&gameData.monsterTable, &gameData.spellTable);

    const OpenYAMM::Game::GameplayActorService::SharedSpellEffectResult result =
        service.tryApplySharedSpellEffect(
            OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Fear),
            5,
            OpenYAMM::Game::SkillMastery::Expert,
            false,
            true,
            200,
            state);

    CHECK(
        result.disposition
        == OpenYAMM::Game::GameplayActorService::SharedSpellDisposition::Rejected);
    CHECK_EQ(state.fearRemainingSeconds, 0.0f);
}

TEST_CASE("shared actor berserk keeps the monster hostile to everyone, charm calms it")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::GameplayActorService service = {};
    service.bindTables(&gameData.monsterTable, &gameData.spellTable);

    for (const OpenYAMM::Game::SpellId spell : {OpenYAMM::Game::SpellId::Berserk, OpenYAMM::Game::SpellId::Charm})
    {
        OpenYAMM::Game::GameplayActorSpellEffectState state = {};
        state.hostileToParty = true;
        const OpenYAMM::Game::GameplayActorService::SharedSpellEffectResult result =
            service.tryApplySharedSpellEffect(OpenYAMM::Game::spellIdValue(spell), 5,
                OpenYAMM::Game::SkillMastery::Expert, false, true, 0, state);

        CHECK(result.disposition == OpenYAMM::Game::GameplayActorService::SharedSpellDisposition::Applied);
        const bool berserk = spell == OpenYAMM::Game::SpellId::Berserk;
        CHECK(state.controlMode
            == (berserk ? OpenYAMM::Game::GameplayActorControlMode::Berserk
                        : OpenYAMM::Game::GameplayActorControlMode::Charm));
        CHECK_EQ(state.hostileToParty, berserk);
        CHECK_EQ(service.isPartyControlledActor(state.controlMode), !berserk);
    }
}

TEST_CASE("shared actor blind keeps the monster hostile through and after it, and takes a ruleset duration")
{
    // MM8's Blind makes a monster wander and keeps it from shooting; it stays an enemy (issue #60).
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::GameplayActorService service = {};
    service.bindTables(&gameData.monsterTable, &gameData.spellTable);
    using Service = OpenYAMM::Game::GameplayActorService;
    const uint32_t blind = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Blind);

    OpenYAMM::Game::GameplayActorSpellEffectState state = {};
    state.hostileToParty = true;
    state.hasDetectedParty = true;
    const Service::SharedSpellEffectResult result =
        service.tryApplySharedSpellEffect(blind, 4, OpenYAMM::Game::SkillMastery::Master, false, true, 0, state);
    REQUIRE(result.disposition == Service::SharedSpellDisposition::Applied);
    CHECK(result.effectKind == Service::SharedSpellEffectKind::Blind);
    CHECK(state.hostileToParty);
    CHECK_FALSE(state.hasDetectedParty);
    CHECK_EQ(state.blindRemainingSeconds, doctest::Approx(40.0f));
    service.updateSpellEffectTimers(state, 41.0f, true);
    CHECK_EQ(state.blindRemainingSeconds, 0.0f);
    CHECK(state.hostileToParty);

    OpenYAMM::Game::GameplayActorSpellEffectState ruled = {};
    service.tryApplySharedSpellEffect(blind, 4, OpenYAMM::Game::SkillMastery::Master, false, true, 0, ruled, 12.0f);
    CHECK_EQ(ruled.blindRemainingSeconds, doctest::Approx(12.0f));

    OpenYAMM::Game::GameplayActorSpellEffectState expert = {};
    CHECK(service.tryApplySharedSpellEffect(blind, 4, OpenYAMM::Game::SkillMastery::Expert, false, true, 0, expert)
              .disposition
        == Service::SharedSpellDisposition::Rejected);
}

TEST_CASE("shared actor fate buffs the monster regardless of its spirit resistance")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::GameplayActorService service = {};
    OpenYAMM::Game::GameplayActorSpellEffectState state = {};
    service.bindTables(&gameData.monsterTable, &gameData.spellTable);

    const OpenYAMM::Game::GameplayActorService::SharedSpellEffectResult result =
        service.tryApplySharedSpellEffect(
            OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Fate),
            5,
            OpenYAMM::Game::SkillMastery::Master,
            false,
            true,
            200,
            state);

    CHECK(
        result.disposition
        == OpenYAMM::Game::GameplayActorService::SharedSpellDisposition::Applied);
    CHECK_EQ(state.fatePower, 20);
    CHECK_EQ(state.fateRemainingSeconds, doctest::Approx(10.0f));
}

TEST_CASE("shared actor spell effects last the game minutes of their descriptions, two real seconds each")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    GameplayActorService service = {};
    service.bindTables(&gameData.monsterTable, &gameData.spellTable);

    struct Case
    {
        SpellId spell;
        SkillMastery mastery;
        float GameplayActorSpellEffectState::*pSeconds;
        float gameMinutes;
        bool undead = false;
    };

    // Skill 10 throughout.
    using State = GameplayActorSpellEffectState;
    const std::vector<Case> cases = {
        {SpellId::Paralyze, SkillMastery::Expert, &State::paralyzeRemainingSeconds, 30.0f},
        {SpellId::Slow, SkillMastery::Normal, &State::slowRemainingSeconds, 10.0f},
        {SpellId::Slow, SkillMastery::Expert, &State::slowRemainingSeconds, 50.0f},
        {SpellId::Charm, SkillMastery::Expert, &State::controlRemainingSeconds, 50.0f},
        {SpellId::Charm, SkillMastery::Master, &State::controlRemainingSeconds, 100.0f},
        {SpellId::Berserk, SkillMastery::Master, &State::controlRemainingSeconds, 100.0f},
        {SpellId::Berserk, SkillMastery::Grandmaster, &State::controlRemainingSeconds, 600.0f},
        {SpellId::MassFear, SkillMastery::Master, &State::fearRemainingSeconds, 53.0f},
        {SpellId::MassFear, SkillMastery::Grandmaster, &State::fearRemainingSeconds, 50.0f},
        {SpellId::Fear, SkillMastery::Normal, &State::fearRemainingSeconds, 13.0f},
        {SpellId::Fear, SkillMastery::Expert, &State::fearRemainingSeconds, 15.0f},
        {SpellId::Fear, SkillMastery::Master, &State::fearRemainingSeconds, 15.0f},
        {SpellId::TurnUndead, SkillMastery::Expert, &State::fearRemainingSeconds, 33.0f, true},
        {SpellId::Enslave, SkillMastery::Grandmaster, &State::controlRemainingSeconds, 100.0f},
        {SpellId::ControlUndead, SkillMastery::Expert, &State::controlRemainingSeconds, 30.0f, true},
        {SpellId::ShrinkingRay, SkillMastery::Normal, &State::shrinkRemainingSeconds, 50.0f},
        {SpellId::DarkGrasp, SkillMastery::Master, &State::darkGraspRemainingSeconds, 50.0f},
    };

    for (const Case &entry : cases)
    {
        CAPTURE(int(entry.spell));
        CAPTURE(int(entry.mastery));
        State state = {};
        const GameplayActorService::SharedSpellEffectResult result = service.tryApplySharedSpellEffect(
            spellIdValue(entry.spell), 10, entry.mastery, entry.undead, true, 0, state);
        REQUIRE(result.disposition == GameplayActorService::SharedSpellDisposition::Applied);
        CHECK_EQ(state.*entry.pSeconds, doctest::Approx(entry.gameMinutes * 2.0f));
    }

    // MMerge's Stun: a game minute plus skill x mastery ticks of 1/128 s.
    State stunned = {};
    service.tryApplySharedSpellEffect(
        spellIdValue(SpellId::Stun), 10, SkillMastery::Expert, false, true, 0, stunned);
    CHECK_EQ(stunned.paralyzeRemainingSeconds, doctest::Approx(2.0f + 20.0f / 128.0f));

    // A Grandmaster's Charm holds until the party leaves the map.
    State charmed = {};
    service.tryApplySharedSpellEffect(
        spellIdValue(SpellId::Charm), 1, SkillMastery::Grandmaster, false, true, 0, charmed);
    CHECK_GE(charmed.controlRemainingSeconds, 86400.0f);
}

TEST_CASE("shared actor slow doubles recovery at every mastery")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::GameplayActorService service = {};
    service.bindTables(&gameData.monsterTable, &gameData.spellTable);

    const std::array<std::pair<OpenYAMM::Game::SkillMastery, float>, 3> masteries = {{
        {OpenYAMM::Game::SkillMastery::Normal, 0.5f},
        {OpenYAMM::Game::SkillMastery::Master, 0.25f},
        {OpenYAMM::Game::SkillMastery::Grandmaster, 0.125f},
    }};

    for (const auto &[mastery, moveMultiplier] : masteries)
    {
        OpenYAMM::Game::GameplayActorSpellEffectState state = {};
        const OpenYAMM::Game::GameplayActorService::SharedSpellEffectResult result =
            service.tryApplySharedSpellEffect(
                OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Slow),
                10,
                mastery,
                false,
                true,
                0,
                state);

        REQUIRE(result.disposition == OpenYAMM::Game::GameplayActorService::SharedSpellDisposition::Applied);
        CHECK_EQ(state.slowMoveMultiplier, moveMultiplier);
        CHECK_EQ(service.effectiveRecoveryProgressMultiplier(state), doctest::Approx(0.5f));
    }
}

TEST_CASE("party spell backend applies half recovery on real cast failure")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::GameplayRuntimeActorState actorState = {};
    actorState.isInvisible = true;
    const size_t targetActorIndex = worldRuntime.addActor(actorState);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->skills["FireMagic"] = {"FireMagic", 5, OpenYAMM::Game::SkillMastery::Normal};
    pCaster->spellPoints = 20;

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::FireBolt);
    request.targetActorIndex = targetActorIndex;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    CHECK(result.status == OpenYAMM::Game::PartySpellCastStatus::Failed);
    CHECK(result.recoverySeconds == doctest::Approx(0.916667f));
    CHECK(pCaster->recoverySecondsRemaining == doctest::Approx(result.recoverySeconds));
}

TEST_CASE("dispel magic recovery is reduced by light skill")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->skills["LightMagic"] = {"LightMagic", 10, OpenYAMM::Game::SkillMastery::Normal};
    pCaster->spellPoints = 100;
    party.applyPartyBuff(
        OpenYAMM::Game::PartyBuffId::Haste,
        60.0f,
        0,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Haste),
        1,
        OpenYAMM::Game::SkillMastery::Expert,
        0);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::DispelMagic);

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    CHECK(result.status == OpenYAMM::Game::PartySpellCastStatus::Succeeded);
    CHECK(result.recoverySeconds == doctest::Approx(1.833333f));
    CHECK(party.hasPartyBuff(OpenYAMM::Game::PartyBuffId::Haste));
}

TEST_CASE("turn undead and mass fear spend their mana when no creature is in sight")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->skills["SpiritMagic"] = {"SpiritMagic", 5, OpenYAMM::Game::SkillMastery::Normal};
    pCaster->skills["MindMagic"] = {"MindMagic", 7, OpenYAMM::Game::SkillMastery::Master};
    pCaster->spellPoints = 100;

    for (const OpenYAMM::Game::SpellId spellId : {OpenYAMM::Game::SpellId::TurnUndead,
             OpenYAMM::Game::SpellId::MassFear})
    {
        OpenYAMM::Game::PartySpellCastRequest request = {};
        request.casterMemberIndex = 0;
        request.spellId = OpenYAMM::Game::spellIdValue(spellId);
        request.applyRecovery = false;
        const int spellPointsBefore = pCaster->spellPoints;

        const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
            party,
            worldRuntime,
            gameData.spellTable,
            request);

        CHECK(result.status == OpenYAMM::Game::PartySpellCastStatus::Succeeded);
        CHECK(worldRuntime.appliedSpellRequests().empty());
        CHECK_EQ(pCaster->spellPoints, spellPointsBefore - static_cast<int>(result.manaCost));
    }
}

TEST_CASE("jump spell uses OpenEnroth vertical impulse")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->skills["AirMagic"] = {"AirMagic", 5, OpenYAMM::Game::SkillMastery::Expert};
    pCaster->spellPoints = 100;

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Jump);

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    CHECK(result.status == OpenYAMM::Game::PartySpellCastStatus::Succeeded);
    CHECK(worldRuntime.partyJumpRequested());
    CHECK_EQ(worldRuntime.partyJumpVerticalVelocity(), 1000.0f);
    CHECK_EQ(worldRuntime.partyJumpLift(), 5.0f);
}

TEST_CASE("divine intervention recovery is shortened by light skill")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->skills["LightMagic"] = {"LightMagic", 10, OpenYAMM::Game::SkillMastery::Grandmaster};
    pCaster->spellPoints = 100;

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::DivineIntervention);

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    CHECK(result.status == OpenYAMM::Game::PartySpellCastStatus::Succeeded);
    CHECK(result.recoverySeconds == doctest::Approx(0.833333f));
}

TEST_CASE("party spell backend haste applies party buff and spends mana")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    seedDefaultSpellTarget(worldRuntime);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);

    pCaster->skills["FireMagic"] = {"FireMagic", 6, OpenYAMM::Game::SkillMastery::Expert};
    const int initialSpellPoints = pCaster->spellPoints;

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Haste);

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    CHECK(party.hasPartyBuff(OpenYAMM::Game::PartyBuffId::Haste));
    CHECK_EQ(pCaster->spellPoints, initialSpellPoints - 5);
    CHECK(worldRuntime.syncSpellMovementStatesCalled());
}

TEST_CASE("invisibility uses OpenEnroth mastery duration")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    for (const OpenYAMM::Game::SkillMastery mastery : {
             OpenYAMM::Game::SkillMastery::Master,
             OpenYAMM::Game::SkillMastery::Grandmaster})
    {
        OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
        OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
        worldRuntime.bindParty(&party);
        OpenYAMM::Game::Character *pCaster = party.member(0);
        REQUIRE(pCaster != nullptr);
        pCaster->skills["AirMagic"] = {"AirMagic", 2, mastery};

        OpenYAMM::Game::PartySpellCastRequest request = {};
        request.casterMemberIndex = 0;
        request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Invisibility);

        const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
            party,
            worldRuntime,
            gameData.spellTable,
            request);

        REQUIRE(result.succeeded());
        const OpenYAMM::Game::PartyBuffState *pBuff =
            party.partyBuff(OpenYAMM::Game::PartyBuffId::Invisibility);
        REQUIRE(pBuff != nullptr);
        const float expectedDurationSeconds = mastery == OpenYAMM::Game::SkillMastery::Grandmaster
            ? 2.0f * 60.0f * 60.0f
            : 20.0f * 60.0f;
        CHECK(pBuff->remainingSeconds == doctest::Approx(expectedDurationSeconds));
    }
}

TEST_CASE("invisibility is refused near any living hostile, seen by it or not, as the alert gem shows (OY-473)")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const auto casts = [&gameData](SkillMastery mastery, const std::optional<GameplayRuntimeActorState> &actor)
    {
        Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
        OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
        worldRuntime.bindParty(&party);

        if (actor)
        {
            worldRuntime.addActor(*actor);
        }

        Character *pCaster = party.member(0);
        REQUIRE(pCaster != nullptr);
        pCaster->skills["AirMagic"] = {"AirMagic", 10, mastery};
        const int spellPoints = pCaster->spellPoints;
        PartySpellCastRequest request = {};
        request.casterMemberIndex = 0;
        request.spellId = spellIdValue(SpellId::Invisibility);
        const PartySpellCastResult result =
            PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request);
        CHECK_EQ(result.succeeded(), party.hasPartyBuff(PartyBuffId::Invisibility));
        CHECK_EQ(result.succeeded(), partyHasGreenAlert(worldRuntime));

        if (!result.succeeded())
        {
            CHECK_EQ(result.statusText, "There are hostile creatures nearby!");
            CHECK_EQ(pCaster->spellPoints, spellPoints);
        }

        return result.succeeded();
    };
    GameplayRuntimeActorState unaware = {};
    unaware.preciseX = 5000.0f;
    unaware.radius = 48;
    unaware.hostileToParty = true;
    unaware.hasDetectedParty = false;

    for (const SkillMastery mastery : {SkillMastery::Master, SkillMastery::Grandmaster})
    {
        CHECK(casts(mastery, std::nullopt));
        CHECK_FALSE(casts(mastery, unaware));
    }

    GameplayRuntimeActorState actor = unaware;
    actor.hasDetectedParty = true;
    CHECK_FALSE(casts(SkillMastery::Master, actor));
    // Out of the yellow range, dead or friendly: the gem is green.
    actor = unaware;
    actor.preciseX = 5300.0f;
    CHECK(casts(SkillMastery::Master, actor));
    actor = unaware;
    actor.isDead = true;
    CHECK(casts(SkillMastery::Master, actor));
    actor = unaware;
    actor.hostileToParty = false;
    CHECK(casts(SkillMastery::Master, actor));
}

TEST_CASE("water walk lasts 10 minutes per point at Expert and an hour per point from Master")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    for (const OpenYAMM::Game::SkillMastery mastery : {
             OpenYAMM::Game::SkillMastery::Expert,
             OpenYAMM::Game::SkillMastery::Master,
             OpenYAMM::Game::SkillMastery::Grandmaster})
    {
        OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
        OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
        worldRuntime.bindParty(&party);
        OpenYAMM::Game::Character *pCaster = party.member(0);
        REQUIRE(pCaster != nullptr);
        pCaster->skills["WaterMagic"] = {"WaterMagic", 4, mastery};

        OpenYAMM::Game::PartySpellCastRequest request = {};
        request.casterMemberIndex = 0;
        request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::WaterWalk);

        const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
            party,
            worldRuntime,
            gameData.spellTable,
            request);

        REQUIRE(result.succeeded());
        const OpenYAMM::Game::PartyBuffState *pBuff = party.partyBuff(OpenYAMM::Game::PartyBuffId::WaterWalk);
        REQUIRE(pBuff != nullptr);
        const float expectedDurationSeconds = mastery == OpenYAMM::Game::SkillMastery::Expert
            ? 40.0f * 60.0f
            : 4.0f * 60.0f * 60.0f;
        CHECK(pBuff->remainingSeconds == doctest::Approx(expectedDurationSeconds));
    }
}

TEST_CASE("casting a spell breaks invisibility before resolving the cast")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->skills["FireMagic"] = {"FireMagic", 1, OpenYAMM::Game::SkillMastery::Normal};
    party.applyPartyBuff(
        OpenYAMM::Game::PartyBuffId::Invisibility,
        600.0f,
        0,
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Invisibility),
        1,
        OpenYAMM::Game::SkillMastery::Master,
        0);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::FireBolt);

    OpenYAMM::Game::PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request);

    CHECK_FALSE(party.hasPartyBuff(OpenYAMM::Game::PartyBuffId::Invisibility));
}

TEST_CASE("grandmaster fear casts without target and affects hostile actors in sight")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->skills["DragonAbility"] = {"DragonAbility", 11, OpenYAMM::Game::SkillMastery::Grandmaster};

    OpenYAMM::Game::GameplayRuntimeActorState visibleHostile = {};
    visibleHostile.preciseX = 512.0f;
    visibleHostile.preciseY = 0.0f;
    visibleHostile.preciseZ = 0.0f;
    visibleHostile.radius = 32;
    visibleHostile.height = 128;
    visibleHostile.hostileToParty = true;
    worldRuntime.addActor(visibleHostile);

    OpenYAMM::Game::GameplayRuntimeActorState visibleFriendly = visibleHostile;
    visibleFriendly.preciseY = 64.0f;
    visibleFriendly.hostileToParty = false;
    worldRuntime.addActor(visibleFriendly);

    OpenYAMM::Game::GameplayRuntimeActorState hiddenHostile = visibleHostile;
    hiddenHostile.preciseX = -512.0f;
    worldRuntime.addActor(hiddenHostile);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Fear);
    request.spendMana = false;
    request.applyRecovery = false;
    request.hasViewTransform = true;
    request.viewX = 0.0f;
    request.viewY = 0.0f;
    request.viewZ = 96.0f;
    request.viewYawRadians = 0.0f;
    request.viewPitchRadians = 0.0f;
    request.viewAspectRatio = 4.0f / 3.0f;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    CHECK(result.targetKind == OpenYAMM::Game::PartySpellCastTargetKind::None);
    CHECK(result.effectKind == OpenYAMM::Game::PartySpellCastEffectKind::AreaEffect);
    REQUIRE_EQ(worldRuntime.appliedSpellRequests().size(), 1u);
    CHECK_EQ(worldRuntime.appliedSpellRequests().front().actorIndex, 0u);
}

TEST_CASE("dragon wing buffet casts without target and resolves push velocity")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->skills["DragonAbility"] = {"DragonAbility", 11, OpenYAMM::Game::SkillMastery::Grandmaster};

    OpenYAMM::Game::GameplayRuntimeActorState hostileActor = {};
    hostileActor.preciseX = 512.0f;
    hostileActor.preciseY = 0.0f;
    hostileActor.preciseZ = 0.0f;
    hostileActor.radius = 32;
    hostileActor.height = 128;
    hostileActor.hostileToParty = true;
    worldRuntime.addActor(hostileActor);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::WingBuffet);
    request.spendMana = false;
    request.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    CHECK(result.targetKind == OpenYAMM::Game::PartySpellCastTargetKind::None);
    CHECK(result.effectKind == OpenYAMM::Game::PartySpellCastEffectKind::AreaEffect);
    REQUIRE_EQ(worldRuntime.appliedSpellRequests().size(), 1u);
    CHECK_EQ(worldRuntime.appliedSpellRequests().front().actorIndex, 0u);

    const std::optional<bx::Vec3> pushVelocity = OpenYAMM::Game::GameplayActorService::spellPushVelocity(
        OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::WingBuffet),
        10,
        100.0f,
        0.0f,
        0.0f,
        0.0f);

    REQUIRE(pushVelocity.has_value());
    CHECK(pushVelocity->x == doctest::Approx(560.0f));
    CHECK(pushVelocity->y == doctest::Approx(0.0f));
    CHECK(pushVelocity->z == doctest::Approx(0.0f));
}

TEST_CASE("master fear still requires an actor target")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->skills["DragonAbility"] = {"DragonAbility", 8, OpenYAMM::Game::SkillMastery::Master};

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Fear);
    request.spendMana = false;
    request.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    CHECK(result.status == OpenYAMM::Game::PartySpellCastStatus::NeedActorTarget);
    CHECK(result.targetKind == OpenYAMM::Game::PartySpellCastTargetKind::Actor);
}

TEST_CASE("day of the gods stat bonus increases derived resources")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    OpenYAMM::Game::Character *pCleric = party.member(1);
    REQUIRE(pCaster != nullptr);
    REQUIRE(pCleric != nullptr);

    pCaster->skills["LightMagic"] = {"LightMagic", 250, OpenYAMM::Game::SkillMastery::Grandmaster};
    pCaster->maxSpellPoints = 1000;
    pCaster->spellPoints = 1000;

    const int initialCasterMaximumHealth =
        pCaster->maxHealth + pCaster->permanentBonuses.maxHealth + pCaster->magicalBonuses.maxHealth;
    const int initialClericMaximumSpellPoints =
        pCleric->maxSpellPoints + pCleric->permanentBonuses.maxSpellPoints + pCleric->magicalBonuses.maxSpellPoints;

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::DayOfGods);

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    CHECK_GT(pCaster->magicalBonuses.endurance, 0);
    CHECK_GT(
        pCaster->maxHealth + pCaster->permanentBonuses.maxHealth + pCaster->magicalBonuses.maxHealth,
        initialCasterMaximumHealth);
    CHECK_GT(
        pCleric->maxSpellPoints + pCleric->permanentBonuses.maxSpellPoints + pCleric->magicalBonuses.maxSpellPoints,
        initialClericMaximumSpellPoints);

    const OpenYAMM::Game::CharacterSheetSummary casterSummary =
        OpenYAMM::Game::GameMechanics::buildCharacterSheetSummary(*pCaster, &gameData.itemTable);
    CHECK_EQ(casterSummary.health.maximum,
        pCaster->maxHealth + pCaster->permanentBonuses.maxHealth + pCaster->magicalBonuses.maxHealth);
}

TEST_CASE("party spell backend fire bolt spawns projectile")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    const size_t targetActorIndex = seedDefaultSpellTarget(worldRuntime);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);

    pCaster->skills["FireMagic"] = {"FireMagic", 5, OpenYAMM::Game::SkillMastery::Expert};

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::FireBolt);
    request.targetActorIndex = targetActorIndex;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    REQUIRE_EQ(worldRuntime.projectileRequests().size(), 1u);
    CHECK_EQ(worldRuntime.projectileRequests().front().spellId, request.spellId);
    CHECK_EQ(worldRuntime.projectileRequests().front().casterMemberIndex, 0u);
    CHECK(worldRuntime.projectileRequests().front().damageType == OpenYAMM::Game::CombatDamageType::Fire);
    CHECK_EQ(worldRuntime.projectileRequests().front().targetX, 1024.0f);
}

TEST_CASE("sunray resolves as direct light damage")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::GameplayActorService service = {};
    service.bindTables(&gameData.monsterTable, &gameData.spellTable);

    const OpenYAMM::Game::GameplayActorService::DirectSpellImpactResult result =
        service.resolveDirectSpellImpact(
            OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Sunray),
            10,
            137,
            false);

    CHECK(
        result.disposition
        == OpenYAMM::Game::GameplayActorService::DirectSpellImpactDisposition::ApplyDamage);
    CHECK_EQ(result.damage, 137);
    CHECK(
        OpenYAMM::Game::GameMechanics::spellCombatDamageType(
            OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Sunray),
            &gameData.spellTable)
        == OpenYAMM::Game::CombatDamageType::Light);
}

TEST_CASE("party spell backend blades targets actor but resolves through projectile impact")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    const size_t targetActorIndex = seedDefaultSpellTarget(worldRuntime);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);

    pCaster->skills["EarthMagic"] = {"EarthMagic", 5, OpenYAMM::Game::SkillMastery::Expert};

    OpenYAMM::Game::PartySpellCastRequest missingTargetRequest = {};
    missingTargetRequest.casterMemberIndex = 0;
    missingTargetRequest.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Blades);

    const OpenYAMM::Game::PartySpellCastResult missingTargetResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        missingTargetRequest);

    CHECK(missingTargetResult.status == OpenYAMM::Game::PartySpellCastStatus::NeedActorTarget);
    CHECK(worldRuntime.projectileRequests().empty());
    CHECK(worldRuntime.appliedSpellRequests().empty());

    OpenYAMM::Game::PartySpellCastRequest request = missingTargetRequest;
    request.targetActorIndex = targetActorIndex;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    REQUIRE_EQ(worldRuntime.projectileRequests().size(), 1u);
    CHECK_EQ(worldRuntime.projectileRequests().front().spellId, request.spellId);
    CHECK_EQ(worldRuntime.projectileRequests().front().targetX, 1024.0f);
    CHECK(worldRuntime.appliedSpellRequests().empty());
}

TEST_CASE("party spell backend sparks uses mastery projectiles and recovery")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    struct SparksCase
    {
        OpenYAMM::Game::SkillMastery mastery = OpenYAMM::Game::SkillMastery::None;
        size_t projectileCount = 0;
        int recoveryTicks = 0;
    };

    const std::array<SparksCase, 4> cases = {{
        {OpenYAMM::Game::SkillMastery::Normal, 3, 110},
        {OpenYAMM::Game::SkillMastery::Expert, 5, 100},
        {OpenYAMM::Game::SkillMastery::Master, 7, 90},
        {OpenYAMM::Game::SkillMastery::Grandmaster, 9, 80},
    }};

    for (const SparksCase &testCase : cases)
    {
        INFO("mastery=" << static_cast<int>(testCase.mastery));

        OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
        OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
        worldRuntime.bindParty(&party);

        OpenYAMM::Game::Character *pCaster = party.member(0);
        REQUIRE(pCaster != nullptr);

        pCaster->skills["AirMagic"] = {"AirMagic", 5, testCase.mastery};
        pCaster->spellPoints = 20;

        OpenYAMM::Game::PartySpellCastRequest request = {};
        request.casterMemberIndex = 0;
        request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Sparks);
        request.hasTargetPoint = true;
        request.targetX = 1024.0f;
        request.targetY = 0.0f;
        request.targetZ = 0.0f;

        const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
            party,
            worldRuntime,
            gameData.spellTable,
            request);

        REQUIRE(result.succeeded());

        const float expectedRecoverySeconds = spellRecoverySecondsFromTicks(testCase.recoveryTicks);
        CHECK(result.recoverySeconds == doctest::Approx(expectedRecoverySeconds));
        CHECK(pCaster->recoverySecondsRemaining == doctest::Approx(expectedRecoverySeconds));
        CHECK_EQ(worldRuntime.projectileRequests().size(), testCase.projectileCount);
    }
}

TEST_CASE("Weapon preview matches the inventory owner's sheet without equipping the sword")
{
    using namespace OpenYAMM::Game;
    const auto &data = requireRegressionGameData();
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(data);
    party.setActiveMemberIndex(1);
    Character &wearer = *party.member(0);
    wearer.skills["Sword"] = {"Sword", 4, SkillMastery::Expert};
    wearer.might = 50;
    InventoryItem sword;
    sword.objectDescriptionId = 1;
    sword.specialEnchantId = data.specialItemEnchantTable.findId(SpecialItemEnchantKind::Fire);
    const std::string preview = GameMechanics::weaponDamagePreview(party, 0, sword, false);
    REQUIRE_FALSE(preview.empty());
    CHECK(wearer.equipment.mainHand == 0);
    REQUIRE(party.forceEquippedItem(0, EquipmentSlot::MainHand, sword));
    const auto sheet = GameMechanics::buildCharacterSheetSummary(
        wearer, &data.itemTable, &data.standardItemEnchantTable, &data.specialItemEnchantTable);
    CHECK(preview == sheet.combat.meleeDamageText);
    CHECK(GameMechanics::weaponDamagePreview(party, 0, sword, true) == preview);
    sword.identified = false;
    CHECK(GameMechanics::weaponDamagePreview(party, 0, sword, false).empty());
}

TEST_CASE("party spell backend lets wands bypass learned mastery requirements")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    const size_t targetActorIndex = seedDefaultSpellTarget(worldRuntime);

    OpenYAMM::Game::PartySpellCastRequest blockedRequest = {};
    blockedRequest.casterMemberIndex = 0;
    blockedRequest.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Incinerate);
    blockedRequest.targetActorIndex = targetActorIndex;
    blockedRequest.skillLevelOverride = 8;
    blockedRequest.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Normal;
    blockedRequest.spendMana = false;
    blockedRequest.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult blockedResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        blockedRequest);

    CHECK(blockedResult.status == OpenYAMM::Game::PartySpellCastStatus::NotSkilledEnough);
    CHECK(worldRuntime.projectileRequests().empty());

    OpenYAMM::Game::PartySpellCastRequest wandRequest = blockedRequest;
    wandRequest.bypassRequiredMastery = true;

    const OpenYAMM::Game::PartySpellCastResult wandResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        wandRequest);

    REQUIRE(wandResult.succeeded());
    REQUIRE_EQ(worldRuntime.projectileRequests().size(), 1u);
    CHECK_EQ(worldRuntime.projectileRequests().front().spellId, wandRequest.spellId);
    CHECK_EQ(worldRuntime.projectileRequests().front().skillLevel, 8u);
    CHECK(worldRuntime.projectileRequests().front().skillMastery == OpenYAMM::Game::SkillMastery::Normal);
}

TEST_CASE("party spell backend bless applies character target buff")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);

    pCaster->skills["SpiritMagic"] = {"SpiritMagic", 8, OpenYAMM::Game::SkillMastery::Normal};
    const int initialSpellPoints = pCaster->spellPoints;

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Bless);
    request.targetCharacterIndex = 1;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    CHECK(party.hasCharacterBuff(1, OpenYAMM::Game::CharacterBuffId::Bless));
    CHECK_FALSE(party.hasCharacterBuff(0, OpenYAMM::Game::CharacterBuffId::Bless));
    CHECK_LT(pCaster->spellPoints, initialSpellPoints);
}

TEST_CASE("regeneration spell heals on OE five-minute ticks")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    OpenYAMM::Game::Character *pTarget = party.member(1);
    REQUIRE(pCaster != nullptr);
    REQUIRE(pTarget != nullptr);

    pCaster->skills["BodyMagic"] = {"BodyMagic", 10, OpenYAMM::Game::SkillMastery::Grandmaster};
    pTarget->maxHealth = 200;
    pTarget->health = 1;

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Regeneration);
    request.targetCharacterIndex = 1;
    request.skillLevelOverride = 10;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Grandmaster;
    request.spendMana = false;
    request.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    const OpenYAMM::Game::CharacterBuffState *pRegeneration =
        party.characterBuff(1, OpenYAMM::Game::CharacterBuffId::Regeneration);
    REQUIRE(pRegeneration != nullptr);
    CHECK_EQ(pRegeneration->power, 10);

    party.advanceTimedStates(299.0f);
    CHECK_EQ(pTarget->health, 1);

    party.advanceTimedStates(1.0f);
    CHECK_EQ(pTarget->health, 51);
}

TEST_CASE("the spell popup's heal is what the cast gives, for one member and for Power Cure's all")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &data = requireRegressionGameData();
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(data);
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    world.bindParty(&party);
    Character &caster = *party.member(0);
    const auto preview = [&](SpellId spell)
    {
        return PartySpellSystem::healPreview(party, caster, data.spellTable, spellIdValue(spell));
    };
    caster.skills.erase("BodyMagic");
    CHECK_FALSE(preview(SpellId::Heal));
    CHECK_FALSE(preview(SpellId::PowerCure));
    caster.skills["BodyMagic"] = {"BodyMagic", 12, SkillMastery::Grandmaster};
    // A cure and a damage spell name no amount.
    CHECK_FALSE(preview(SpellId::CurePoison));
    CHECK_FALSE(preview(SpellId::FlyingFist));

    // Shared Life names what it adds to the hit points it shares out.
    for (const SkillMastery mastery : {SkillMastery::Master, SkillMastery::Grandmaster})
    {
        caster.skills["SpiritMagic"] = {"SpiritMagic", 20, mastery};
        const int count = int(party.members().size());

        for (int index = 0; index < count; ++index)
        {
            party.member(size_t(index))->maxHealth = 500;
            party.member(size_t(index))->health = 1;
        }

        const std::optional<PartySpellSystem::HealPreview> pool = preview(SpellId::SharedLife);
        REQUIRE(pool);
        CHECK(pool->reach == PartySpellSystem::HealReach::SharedPool);
        CHECK_EQ(pool->amount, mastery == SkillMastery::Grandmaster ? 80 : 60);
        PartySpellCastRequest request;
        request.spellId = spellIdValue(SpellId::SharedLife);
        request.spendMana = false;
        request.applyRecovery = false;
        REQUIRE(PartySpellSystem::castSpell(party, world, data.spellTable, request).succeeded());
        CHECK_EQ(party.member(1)->health, 1 + (count + pool->amount) / count);
    }

    // Power Cure below Grandmaster cannot be cast.
    caster.skills["BodyMagic"].mastery = SkillMastery::Master;
    CHECK_FALSE(preview(SpellId::PowerCure));
    caster.skills["BodyMagic"].mastery = SkillMastery::Grandmaster;

    for (const SpellId spell : {SpellId::Heal, SpellId::PowerCure})
    {
        for (size_t index = 0; index < party.members().size(); ++index)
        {
            party.member(index)->maxHealth = 500;
            party.member(index)->health = 1;
        }

        const std::optional<PartySpellSystem::HealPreview> heal = preview(spell);
        REQUIRE(heal);
        const bool everyone = heal->reach == PartySpellSystem::HealReach::EveryMember;
        CHECK_EQ(everyone, spell == SpellId::PowerCure);
        PartySpellCastRequest request;
        request.spellId = spellIdValue(spell);
        request.spendMana = false;
        request.applyRecovery = false;
        request.targetCharacterIndex = everyone ? std::nullopt : std::optional<size_t>(1);
        REQUIRE(PartySpellSystem::castSpell(party, world, data.spellTable, request).succeeded());

        for (size_t index = 0; index < party.members().size(); ++index)
        {
            CHECK_EQ(party.member(index)->health, 1 + (everyone || index == 1 ? heal->amount : 0));
        }
    }

    // Power Cure's number is the popup's alone: quick casts and co-op aid ask healAmount who to point a heal at.
    CHECK_FALSE(
        PartySpellSystem::healAmount(party, caster, data.spellTable, spellIdValue(SpellId::PowerCure)).has_value());
}

TEST_CASE("heal reports the selected character for portrait spell FX")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pTarget = party.member(1);
    REQUIRE(pTarget != nullptr);
    pTarget->health = 1;

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Heal);
    request.targetCharacterIndex = 1;
    request.skillLevelOverride = 5;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Normal;
    request.spendMana = false;
    request.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    REQUIRE_EQ(result.affectedCharacterIndices.size(), 1u);
    CHECK_EQ(result.affectedCharacterIndices.front(), 1u);
    CHECK_GT(pTarget->health, 1);
}

TEST_CASE("Fly prevents outdoor fall damage until the buff expires even when walking")
{
    using namespace OpenYAMM::Game;
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(requireRegressionGameData());
    party.applyPartyBuff(PartyBuffId::Fly, 60.0f, 0, spellIdValue(SpellId::Fly), 10, SkillMastery::Master, 0);
    OutdoorMovementEffects landing;
    landing.maxFallDamageDistance = 768.0f;
    const int health = party.member(0)->health;
    party.applyMovementEffects(landing);
    CHECK_EQ(party.member(0)->health, health);
    CHECK_EQ(party.lastFallDamageDistance(), 0.0f);

    OutdoorMovementEffects indoorLanding = landing;
    indoorLanding.indoor = true;
    party.applyMovementEffects(indoorLanding);
    CHECK_LT(party.member(0)->health, health);
    CHECK_EQ(party.lastFallDamageDistance(), landing.maxFallDamageDistance);

    party.advanceTimedStates(60.0f);
    REQUIRE_FALSE(party.hasPartyBuff(PartyBuffId::Fly));
    const int healthBeforeExpiredLanding = party.member(0)->health;
    party.applyMovementEffects(landing);
    CHECK_LT(party.member(0)->health, healthBeforeExpiredLanding);
    CHECK_EQ(party.lastFallDamageDistance(), landing.maxFallDamageDistance);
}

TEST_CASE("party spell backend skips character targeting for mastery-wide character buffs")
{
    struct MasteryWideBuffCase
    {
        OpenYAMM::Game::SpellId spellId;
        OpenYAMM::Game::CharacterBuffId buffId;
        OpenYAMM::Game::SkillMastery singleTargetMastery;
        OpenYAMM::Game::SkillMastery partyTargetMastery;
    };

    const MasteryWideBuffCase cases[] = {
        {
            OpenYAMM::Game::SpellId::Bless,
            OpenYAMM::Game::CharacterBuffId::Bless,
            OpenYAMM::Game::SkillMastery::Normal,
            OpenYAMM::Game::SkillMastery::Expert,
        },
        {
            OpenYAMM::Game::SpellId::Preservation,
            OpenYAMM::Game::CharacterBuffId::Preservation,
            OpenYAMM::Game::SkillMastery::Expert,
            OpenYAMM::Game::SkillMastery::Master,
        },
        {
            OpenYAMM::Game::SpellId::Hammerhands,
            OpenYAMM::Game::CharacterBuffId::Hammerhands,
            OpenYAMM::Game::SkillMastery::Expert,
            OpenYAMM::Game::SkillMastery::Grandmaster,
        },
        {
            OpenYAMM::Game::SpellId::PainReflection,
            OpenYAMM::Game::CharacterBuffId::PainReflection,
            OpenYAMM::Game::SkillMastery::Expert,
            OpenYAMM::Game::SkillMastery::Master,
        },
    };

    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    for (const MasteryWideBuffCase &testCase : cases)
    {
        OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
        OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
        worldRuntime.bindParty(&party);

        OpenYAMM::Game::PartySpellCastRequest singleTargetRequest = {};
        singleTargetRequest.casterMemberIndex = 0;
        singleTargetRequest.spellId = OpenYAMM::Game::spellIdValue(testCase.spellId);
        singleTargetRequest.skillLevelOverride = 8;
        singleTargetRequest.skillMasteryOverride = testCase.singleTargetMastery;
        singleTargetRequest.spendMana = false;
        singleTargetRequest.applyRecovery = false;

        const OpenYAMM::Game::PartySpellCastResult singleTargetResult =
            OpenYAMM::Game::PartySpellSystem::castSpell(
                party,
                worldRuntime,
                gameData.spellTable,
                singleTargetRequest);

        CHECK(singleTargetResult.status == OpenYAMM::Game::PartySpellCastStatus::NeedCharacterTarget);
        CHECK(singleTargetResult.targetKind == OpenYAMM::Game::PartySpellCastTargetKind::Character);

        OpenYAMM::Game::PartySpellCastRequest partyTargetRequest = singleTargetRequest;
        partyTargetRequest.skillMasteryOverride = testCase.partyTargetMastery;

        const OpenYAMM::Game::PartySpellCastResult partyTargetResult =
            OpenYAMM::Game::PartySpellSystem::castSpell(
                party,
                worldRuntime,
                gameData.spellTable,
                partyTargetRequest);

        REQUIRE(partyTargetResult.succeeded());
        CHECK(partyTargetResult.targetKind == OpenYAMM::Game::PartySpellCastTargetKind::None);

        for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
        {
            CHECK(party.hasCharacterBuff(memberIndex, testCase.buffId));
        }
    }
}

TEST_CASE("party spell backend reanimate turns a dead character into a zombie")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    OpenYAMM::Game::Character *pTarget = party.member(1);
    REQUIRE(pCaster != nullptr);
    REQUIRE(pTarget != nullptr);

    pCaster->skills["DarkMagic"] = {"DarkMagic", 6, OpenYAMM::Game::SkillMastery::Expert};
    pTarget->health = 0;
    party.applyMemberCondition(1, OpenYAMM::Game::CharacterCondition::Dead);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Reanimate);
    request.targetCharacterIndex = 1;
    request.spendMana = false;
    request.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    CHECK_FALSE(pTarget->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Dead)));
    CHECK(pTarget->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Zombie)));
    CHECK_GT(pTarget->health, 0);
}

TEST_CASE("party spell backend stone to flesh targets characters and marked world statues")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    OpenYAMM::Game::Party characterParty = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime characterRuntime = {};
    characterRuntime.bindParty(&characterParty);

    REQUIRE(characterParty.applyMemberCondition(1, OpenYAMM::Game::CharacterCondition::Petrified));

    OpenYAMM::Game::PartySpellCastRequest characterRequest = {};
    characterRequest.casterMemberIndex = 0;
    characterRequest.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::StoneToFlesh);
    characterRequest.targetCharacterIndex = 1;
    characterRequest.skillLevelOverride = 8;
    characterRequest.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Expert;
    characterRequest.spendMana = false;
    characterRequest.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult characterResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        characterParty,
        characterRuntime,
        gameData.spellTable,
        characterRequest);

    REQUIRE(characterResult.succeeded());
    const OpenYAMM::Game::Character *pTarget = characterParty.member(1);
    REQUIRE(pTarget != nullptr);
    CHECK_FALSE(pTarget->conditions.test(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Petrified)));
    CHECK_EQ(characterRuntime.activatedWorldHitCount(), 0u);

    OpenYAMM::Game::Party worldParty = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&worldParty);
    worldRuntime.setWorldHitActivationResult(true);

    OpenYAMM::Game::PartySpellCastRequest worldRequest = characterRequest;
    worldRequest.targetCharacterIndex.reset();
    worldRequest.targetWorldHit = makeEventTargetHit(132, "stone_to_flesh");

    const OpenYAMM::Game::PartySpellCastResult worldResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        worldParty,
        worldRuntime,
        gameData.spellTable,
        worldRequest);

    REQUIRE(worldResult.succeeded());
    CHECK_EQ(worldRuntime.activatedWorldHitCount(), 1u);
    CHECK_EQ(
        worldRuntime.activatedWorldHitSpellIds(),
        std::vector<uint32_t>{OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::StoneToFlesh)});

    OpenYAMM::Tests::PartySpellTestWorldRuntime wrongRuntime = {};
    wrongRuntime.bindParty(&worldParty);
    wrongRuntime.setWorldHitActivationResult(true);

    OpenYAMM::Game::PartySpellCastRequest wrongRequest = worldRequest;
    wrongRequest.targetWorldHit = makeEventTargetHit(11, "open_door");

    const OpenYAMM::Game::PartySpellCastResult wrongResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        worldParty,
        wrongRuntime,
        gameData.spellTable,
        wrongRequest);

    CHECK(wrongResult.status == OpenYAMM::Game::PartySpellCastStatus::NeedCharacterOrWorldTarget);
    CHECK_EQ(wrongRuntime.activatedWorldHitCount(), 0u);
}

TEST_CASE("party spell backend supports all defined non utility spells")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    const size_t targetActorIndex = seedDefaultSpellTarget(worldRuntime);

    const uint32_t weaponItemId = findFirstWeaponItemId(gameData.itemTable);
    REQUIRE_NE(weaponItemId, 0u);

    const auto expectedUtilitySelectionStatus =
        [](uint32_t spellId) -> std::optional<OpenYAMM::Game::PartySpellCastStatus>
    {
        if (spellId == OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::RechargeItem)
            || spellId == OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::EnchantItem))
        {
            return OpenYAMM::Game::PartySpellCastStatus::NeedInventoryItemTarget;
        }

        if (spellId == OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Telekinesis))
        {
            return OpenYAMM::Game::PartySpellCastStatus::NeedTelekinesisTarget;
        }

        if (spellId == OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::TownPortal)
            || spellId == OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::LloydsBeacon))
        {
            return OpenYAMM::Game::PartySpellCastStatus::NeedUtilityUi;
        }

        return std::nullopt;
    };

    for (uint32_t spellId = 1;
         spellId <= OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::WingBuffet);
         ++spellId)
    {
        const OpenYAMM::Game::SpellEntry *pSpellEntry =
            gameData.spellTable.findById(static_cast<int>(spellId));

        if (pSpellEntry == nullptr
            || pSpellEntry->name.empty()
            || OpenYAMM::Game::toLowerCopy(pSpellEntry->name).find("unused") != std::string::npos)
        {
            continue;
        }

        OpenYAMM::Game::PartySpellCastRequest request = {};
        request.casterMemberIndex = 0;
        request.spellId = spellId;
        request.targetActorIndex = targetActorIndex;
        request.targetCharacterIndex = 1;
        request.hasTargetPoint = true;
        request.targetX = 1024.0f;
        request.targetY = 0.0f;
        request.targetZ = 0.0f;
        request.skillLevelOverride = 10;
        request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Grandmaster;
        request.spendMana = false;
        request.applyRecovery = false;

        if (spellId == OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::FireAura)
            || spellId == OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::VampiricWeapon))
        {
            OpenYAMM::Game::Character *pCaster = party.member(0);
            REQUIRE(pCaster != nullptr);

            pCaster->equipment.mainHand = weaponItemId;
            pCaster->equipmentRuntime.mainHand = {};
            request.targetItemMemberIndex = 0;
            request.targetEquipmentSlot = OpenYAMM::Game::EquipmentSlot::MainHand;
        }

        const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
            party,
            worldRuntime,
            gameData.spellTable,
            request);

        const std::optional<OpenYAMM::Game::PartySpellCastStatus> expectedUtilityStatus =
            expectedUtilitySelectionStatus(spellId);

        if (expectedUtilityStatus.has_value())
        {
            INFO(pSpellEntry->name);
            CHECK(result.status == *expectedUtilityStatus);
            continue;
        }

        INFO(pSpellEntry->name);
        CHECK(result.status != OpenYAMM::Game::PartySpellCastStatus::InvalidCaster);
        CHECK(result.status != OpenYAMM::Game::PartySpellCastStatus::InvalidSpell);
        CHECK(result.status != OpenYAMM::Game::PartySpellCastStatus::NotSkilledEnough);
        CHECK(result.status != OpenYAMM::Game::PartySpellCastStatus::NeedActorTarget);
        CHECK(result.status != OpenYAMM::Game::PartySpellCastStatus::NeedCharacterTarget);
        CHECK(result.status != OpenYAMM::Game::PartySpellCastStatus::NeedActorOrCharacterTarget);
        CHECK(result.status != OpenYAMM::Game::PartySpellCastStatus::NeedGroundPoint);
        CHECK(result.status != OpenYAMM::Game::PartySpellCastStatus::NeedInventoryItemTarget);
        CHECK(result.status != OpenYAMM::Game::PartySpellCastStatus::NeedUtilityUi);
        CHECK(result.status != OpenYAMM::Game::PartySpellCastStatus::Unsupported);
    }
}

TEST_CASE("party spell backend telepathy reveals the target actor's loot")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    const size_t poorActorIndex = seedDefaultSpellTarget(worldRuntime);
    const size_t richActorIndex = seedDefaultSpellTarget(worldRuntime);

    OpenYAMM::Game::GameplayCorpseViewState loot = {};
    OpenYAMM::Game::GameplayChestItemState gold = {};
    gold.isGold = true;
    gold.goldAmount = 37;
    loot.items.push_back(gold);
    worldRuntime.setActorLoot(richActorIndex, loot);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Telepathy);
    request.skillLevelOverride = 1;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Normal;
    request.spendMana = false;
    request.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult untargeted = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);
    CHECK(untargeted.status == OpenYAMM::Game::PartySpellCastStatus::NeedActorTarget);

    request.targetActorIndex = richActorIndex;
    const OpenYAMM::Game::PartySpellCastResult rich = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);
    REQUIRE(rich.succeeded());
    CHECK_EQ(rich.statusText, "37 gold");

    request.targetActorIndex = poorActorIndex;
    const OpenYAMM::Game::PartySpellCastResult poor = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);
    REQUIRE(poor.succeeded());
    CHECK_EQ(poor.statusText, "Nothing here");
}

TEST_CASE("spell table stays within authoritative merged spell ids")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    CHECK(gameData.spellTable.findById(132) != nullptr);
    // The Arcane and restored spells are in the base. Class spells starting at 144 come from their layers.
    CHECK(gameData.spellTable.findById(143) != nullptr);
    CHECK(gameData.spellTable.findById(144) == nullptr);
    CHECK(gameData.spellTable.findByName("Cannonball") == nullptr);
    CHECK(gameData.spellTable.findByName("Mass Curse") == nullptr);
    CHECK(gameData.spellTable.findByName("Finger of Death") == gameData.spellTable.findById(169));
    CHECK(OpenYAMM::Game::isKnownUnsupportedMonsterSpellName("Mass Curse"));
    CHECK(OpenYAMM::Game::isKnownUnsupportedMonsterSpellName("Finger of Death"));
}

TEST_CASE("restored spells use MM6 skill and resistance rolls for Finger of Death in Standard")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &data = requireRegressionGameData();
    const SpellEntry *pFinger = data.spellTable.findById(spellIdValue(SpellId::FingerOfDeath));
    const SpellEntry *pIncinerate = data.spellTable.findById(spellIdValue(SpellId::Incinerate));
    REQUIRE(pFinger);
    REQUIRE(pIncinerate);
    CHECK_GT(pFinger->masterRecoveryTicks, pIncinerate->grandmasterRecoveryTicks);
    CHECK_GT(pFinger->grandmasterRecoveryTicks, pIncinerate->grandmasterRecoveryTicks);

    class FingerWorld : public OpenYAMM::Tests::PartySpellTestWorldRuntime
    {
    public:
        bool blocked = false;
        bool named = false;
        std::optional<GameplayPartyAttackActorFacts> partyAttackActorFacts(size_t, bool) const override
        {
            GameplayPartyAttackActorFacts aim;
            aim.lineOfSightToParty = !blocked;
            aim.protectedFromExecution = named;
            return aim;
        }
    } world;
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(data);
    world.bindParty(&party);
    MonsterTable monsters;
    const auto row = [](const std::string &id, const std::string &darkResistance)
    {
        std::vector<std::string> cells(39);
        cells[0] = id;
        cells[3] = id == "93" ? "0" : "100"; // A zero-level fixture guarantees a passed save.
        cells[36] = darkResistance;
        return cells;
    };
    REQUIRE(monsters.loadStatsFromRows({row("225", "30"), row("57", "Imm"), row("277", "0"),
        row("235", "0"), row("291", "0"), row("388", "0"), row("622", "0"), row("93", "0")}));
    REQUIRE(monsters.applyKindFlagsFromBolsterMonsterTable(data.mergedBolsterMonsterTable));
    world.bindMonsterTable(&monsters);
    const size_t index = seedDefaultSpellTarget(world);
    GameplayRuntimeActorState &dragon = world.actor(index);
    dragon.monsterId = 225;
    dragon.maxHp = 1300;
    dragon.currentHp = 400;
    Character &caster = *party.member(0);
    caster.skills["DarkMagic"] = {"DarkMagic", 10, SkillMastery::Grandmaster};
    caster.level = 100;
    caster.spellPoints = caster.maxSpellPoints = 180;
    PartySpellCastRequest request;
    request.targetActorIndex = index;
    request.spellId = spellIdValue(SpellId::FingerOfDeath);
    request.applyRecovery = false;
    const auto aim = [&]() { return PartySpellSystem::fingerOfDeathPreview(party, 0, world, index); };
    const auto cast = [&]() { return PartySpellSystem::castSpell(party, world, data.spellTable, request); };

    // The target's level and Dark resistance count. Its HP and the caster's level do not.
    REQUIRE(aim());
    CHECK_FALSE(aim()->woundsOnFailure);
    CHECK_EQ(aim()->skillChance, 0.5);
    CHECK_EQ(aim()->passResistanceChance, doctest::Approx(30.0 / 160));
    CHECK_EQ(aim()->fatalChance(), doctest::Approx(0.5 * 30 / 160));
    dragon.currentHp = dragon.maxHp;
    caster.level = 50;
    CHECK_EQ(aim()->fatalChance(), doctest::Approx(0.5 * 30 / 160));
    PartySpellCastRequest scroll = request;
    scroll.fromScroll = true;
    scroll.spendMana = false;
    scroll.skillLevelOverride = 10;
    const auto scrollChance = [&](SkillMastery mastery)
    {
        scroll.skillMasteryOverride = mastery;
        return PartySpellSystem::fingerOfDeathPreview(party, 0, world, index, scroll).value().skillChance;
    };
    CHECK_EQ(scrollChance(SkillMastery::Normal), doctest::Approx(0.3));
    CHECK_EQ(scrollChance(SkillMastery::Expert), doctest::Approx(0.4));
    CHECK_EQ(scrollChance(SkillMastery::Master), doctest::Approx(0.5));
    request.guestPreview = true;
    request.spendMana = false;
    REQUIRE(cast().succeeded());
    CHECK(world.appliedSpellRequests().empty());
    request.guestPreview = false;
    request.spendMana = true;
    dragon.shield.raised = true;
    CHECK_EQ(aim()->fatalChance(), 0);
    dragon.shield.raised = false;
    dragon.rulesetFacts.bossAffix = 1;
    CHECK_EQ(aim()->fatalChance(), 0);
    REQUIRE(cast().succeeded());
    CHECK(world.appliedSpellRequests().empty());
    dragon.rulesetFacts = {};
    world.named = true;
    CHECK_EQ(aim()->fatalChance(), 0);
    world.named = false;
    for (int16_t id : {235, 291, 277, 388, 622}) // Elemental, undead, golem, MM7 droid and MM6 patrol unit.
    {
        dragon.monsterId = id;
        CHECK_EQ(aim()->fatalChance(), 0);
        CHECK_FALSE(aim()->woundsOnFailure);
    }
    dragon.monsterId = 57;
    CHECK_EQ(aim()->fatalChance(), 0);
    const PartySpellCastResult resisted = PartySpellSystem::castSpell(party, world, data.spellTable, scroll);
    CHECK(resisted.succeeded());
    CHECK_EQ(resisted.statusText, "Immune");
    CHECK(world.appliedSpellRequests().empty());
    dragon.monsterId = 225;
    dragon.isDead = true;
    CHECK_FALSE(cast().succeeded());
    dragon.isDead = false;
    world.blocked = true;
    CHECK_FALSE(aim());
    CHECK_FALSE(cast().succeeded());
    world.blocked = false;
    dragon.hostileToParty = false;
    CHECK_FALSE(cast().succeeded());
    CHECK_EQ(caster.spellPoints, 100);
    dragon.hostileToParty = true;
    caster.skills["DarkMagic"].level = 30;
    CHECK_EQ(aim()->fatalChance(), doctest::Approx(30.0 / 160));
    dragon.monsterId = 93;
    CHECK_EQ(aim()->fatalChance(), 1.0);
    REQUIRE(cast().succeeded());
    CHECK_EQ(caster.spellPoints, 20);
    REQUIRE_EQ(world.appliedSpellRequests().size(), 1);
    CHECK_EQ(world.appliedSpellRequests().back().damage, dragon.maxHp);
    CHECK_FALSE(world.appliedSpellRequests().back().critical);

    MawRules maw(RulesetOptions{}, MawMapLevels{});
    party.setRules(&maw.gameRules());
    caster.skills["DarkMagic"].level = 11;
    CHECK(aim()->woundsOnFailure);
    CHECK_EQ(aim()->fatalChance(), doctest::Approx(0.275));
    CHECK_EQ(scrollChance(SkillMastery::Master), doctest::Approx(0.2));
    dragon.monsterId = 225;
    CHECK_EQ(aim()->fatalChance(), doctest::Approx(0.275 / std::pow(2.0, 0.3)));
    dragon.rulesetFacts.risen = true;
    CHECK_EQ(aim()->fatalChance(), 0);
    dragon.rulesetFacts.risen = false;
    dragon.rulesetFacts.unique = true;
    CHECK_EQ(aim()->fatalChance(), 0);
    dragon.monsterId = 622;
    CHECK_FALSE(aim()->woundsOnFailure);
}

TEST_CASE("restored spells use one safe ring, a Fire Blast fan and Spirit Arrow dice per skill point")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &data = requireRegressionGameData();
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(data);
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    world.bindParty(&party);
    const size_t nearIndex = seedDefaultSpellTarget(world);
    const size_t farIndex = seedDefaultSpellTarget(world);
    const size_t ally = seedDefaultSpellTarget(world);
    world.actor(nearIndex).preciseX = 240;
    world.actor(farIndex).preciseX = 500;
    world.actor(ally).preciseX = 100;
    world.actor(ally).hostileToParty = false;
    PartySpellCastRequest request;
    request.spellId = spellIdValue(SpellId::RingOfFire);
    request.skillLevelOverride = 10;
    request.skillMasteryOverride = SkillMastery::Expert;
    request.applyRecovery = false;
    request.spendMana = false;
    const auto cast = [&]() { return PartySpellSystem::castSpell(party, world, data.spellTable, request); };
    REQUIRE(cast().succeeded());
    REQUIRE_EQ(world.appliedSpellRequests().size(), 1);
    CHECK_EQ(world.appliedSpellRequests().front().actorIndex, nearIndex);
    CHECK_EQ(world.appliedSpellRequests().front().damage, 16);
    request.skillMasteryOverride = SkillMastery::Master;
    REQUIRE(cast().succeeded());
    CHECK_EQ(world.appliedSpellRequests().size(), 3);

    request.spellId = spellIdValue(SpellId::FireBlast);
    request.hasTargetPoint = true;
    request.targetX = 2048;
    request.targetZ = 96;
    REQUIRE(cast().succeeded());
    REQUIRE_EQ(world.projectileRequests().size(), 5);
    for (const GameplayPartySpellProjectileRequest &bolt : world.projectileRequests())
    {
        CHECK_GE(bolt.damage, 14);
        CHECK_LE(bolt.damage, 34);
        CHECK_FALSE(bolt.homing);
    }
    const auto angle = [&](size_t index)
    {
        const GameplayPartySpellProjectileRequest &bolt = world.projectileRequests()[index];
        return std::atan2(bolt.targetY - bolt.sourceY, bolt.targetX - bolt.sourceX);
    };
    CHECK_EQ(world.projectileRequests()[2].targetY, doctest::Approx(0.0f).epsilon(0.0001f));
    CHECK_EQ(angle(4) - angle(0), doctest::Approx(0.62831853f));

    request.spellId = spellIdValue(SpellId::SpiritArrow);
    request.hasTargetPoint = false;
    request.targetActorIndex = farIndex;
    request.skillLevelOverride = 50;
    request.spendMana = true;
    const PartySpellCastResult arrow = cast();
    REQUIRE(arrow.succeeded());
    CHECK_EQ(arrow.manaCost, 0);
    REQUIRE_EQ(world.projectileRequests().size(), 6);
    CHECK_GE(world.projectileRequests().back().damage, 50);
    CHECK_LE(world.projectileRequests().back().damage, 150);
    CHECK_FALSE(world.projectileRequests().back().homing);

    CharacterSpellCast shot;
    shot.pCaster = party.member(0);
    shot.pSpell = data.spellTable.findById(165);
    shot.mastery = SkillMastery::Master;
    shot.skillLevel = 50;
    const auto preview = party.rules().combat.spellDamagePreview(shot);
    REQUIRE(preview);
    CHECK_EQ(preview->minimum, 50);
    CHECK_EQ(preview->maximum, 150);
    MawRules maw(RulesetOptions{}, MawMapLevels{});
    REQUIRE(mawCasterSpellDice(maw, *shot.pCaster, *shot.pSpell, shot.mastery));
    const auto high = maw.gameRules().combat.spellDamagePreview(shot);
    shot.skillLevel = 1;
    const auto low = maw.gameRules().combat.spellDamagePreview(shot);
    REQUIRE(high);
    REQUIRE(low);
    CHECK_GT(high->average, low->average);
}

TEST_CASE("restored spells Moon Ray checks the night boundary and heals once only after HP damage")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &data = requireRegressionGameData();
    class MoonWorld : public OpenYAMM::Tests::PartySpellTestWorldRuntime
    {
    public:
        bool absorb = true;
        bool applyPartySpellToActor(size_t index, uint32_t spellId, uint32_t rank, SkillMastery mastery,
            int damage, float x, float y, float z, uint32_t caster, bool critical, bool execution) override
        {
            if (!absorb)
            {
                actor(index).currentHp -= damage;
            }
            return PartySpellTestWorldRuntime::applyPartySpellToActor(index, spellId, rank, mastery, damage,
                x, y, z, caster, critical, execution);
        }
    } world;
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(data);
    world.bindParty(&party);
    for (int i = 0; i < 6; ++i)
    {
        const size_t index = seedDefaultSpellTarget(world);
        world.actor(index).currentHp = 1000;
        world.actor(index).hostileToParty = i > 0;
    }
    Character &caster = *party.member(0);
    caster.maxHealth = 200;
    caster.health = 1;
    Character &dead = *party.member(1);
    dead.conditions.set(size_t(CharacterCondition::Dead));
    dead.health = 0;
    PartySpellCastRequest request;
    request.spellId = spellIdValue(SpellId::MoonRay);
    request.skillLevelOverride = 10;
    request.skillMasteryOverride = SkillMastery::Master;
    request.applyRecovery = false;
    request.spendMana = false;
    const auto allowed = [&]() { return PartySpellSystem::worldAllowsSpell(party, world, request.spellId); };
    world.setCurrentHour(20);
    CHECK_FALSE(allowed());
    world.setCurrentHour(21);
    CHECK(allowed());
    world.setIndoorMap(true);
    CHECK_FALSE(allowed());
    world.setIndoorMap(false);
    world.setCurrentHour(5);
    CHECK_FALSE(allowed());
    world.setCurrentHour(4);
    REQUIRE(allowed());
    REQUIRE(PartySpellSystem::castSpell(party, world, data.spellTable, request).succeeded());
    CHECK_EQ(caster.health, 1);
    world.absorb = false;
    REQUIRE(PartySpellSystem::castSpell(party, world, data.spellTable, request).succeeded());
    CHECK_EQ(world.appliedSpellRequests().size(), 10);
    CHECK_EQ(world.actor(0).currentHp, 1000);
    CHECK_GE(caster.health, 11);
    CHECK_LE(caster.health, 41);
    CHECK_EQ(dead.health, 0);
}

TEST_CASE("Fire Aura can only extend or make permanent a temporary fire enchantment")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &data = requireRegressionGameData();
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(data);
    OpenYAMM::Tests::PartySpellTestWorldRuntime world;
    world.bindParty(&party);
    Character &owner = *party.member(1);
    const uint32_t sword = findFirstWeaponItemId(data.itemTable);
    REQUIRE_NE(sword, 0u);

    PartySpellCastRequest request;
    request.targetItemMemberIndex = 1;
    request.spendMana = false;
    request.applyRecovery = false;
    const auto cast = [&](SpellId spell, uint32_t skill, SkillMastery mastery)
    {
        request.spellId = spellIdValue(spell);
        request.skillLevelOverride = skill;
        request.skillMasteryOverride = mastery;
        return PartySpellSystem::castSpell(party, world, data.spellTable, request).status;
    };

    SUBCASE("equipped weapon compares with the time left, even across mastery tiers")
    {
        owner.equipment.mainHand = sword;
        request.targetEquipmentSlot = EquipmentSlot::MainHand;
        const EquippedItemRuntimeState &weapon = owner.equipmentRuntime.mainHand;
        REQUIRE_EQ(cast(SpellId::FireAura, 5, SkillMastery::Normal), PartySpellCastStatus::Succeeded);
        CHECK_EQ(cast(SpellId::FireAura, 4, SkillMastery::Expert), PartySpellCastStatus::Failed);
        CHECK_EQ(cast(SpellId::FireAura, 5, SkillMastery::Expert), PartySpellCastStatus::Failed);
        CHECK_EQ(weapon.specialEnchantId, data.specialItemEnchantTable.findId(SpecialItemEnchantKind::Fire));
        CHECK_EQ(weapon.temporaryBonusRemainingSeconds, 5 * 3600);

        party.advanceTimedStates(3601.0f);
        REQUIRE_EQ(cast(SpellId::FireAura, 4, SkillMastery::Expert), PartySpellCastStatus::Succeeded);
        CHECK_EQ(weapon.specialEnchantId, data.specialItemEnchantTable.findId(SpecialItemEnchantKind::Flame));
        CHECK_EQ(weapon.temporaryBonusRemainingSeconds, 4 * 3600);
        CHECK_EQ(cast(SpellId::VampiricWeapon, 10, SkillMastery::Grandmaster), PartySpellCastStatus::Failed);
    }

    SUBCASE("inventory weapon accepts a permanent upgrade but never replaces it")
    {
        InventoryItem item;
        item.objectDescriptionId = sword;
        REQUIRE(owner.addInventoryItemAt(item, 0, 0));
        request.targetInventoryGridX = 0;
        request.targetInventoryGridY = 0;
        REQUIRE_EQ(cast(SpellId::FireAura, 7, SkillMastery::Master), PartySpellCastStatus::Succeeded);
        REQUIRE_EQ(cast(SpellId::FireAura, 8, SkillMastery::Master), PartySpellCastStatus::Succeeded);
        CHECK_EQ(owner.inventoryItemAt(0, 0)->temporaryBonusRemainingSeconds, 8 * 3600);
        REQUIRE_EQ(cast(SpellId::FireAura, 10, SkillMastery::Grandmaster), PartySpellCastStatus::Succeeded);
        CHECK_EQ(owner.inventoryItemAt(0, 0)->temporaryBonusRemainingSeconds, 0.0f);
        CHECK_EQ(owner.inventoryItemAt(0, 0)->specialEnchantId,
            data.specialItemEnchantTable.findId(SpecialItemEnchantKind::Infernos));
        CHECK_EQ(cast(SpellId::FireAura, 12, SkillMastery::Master), PartySpellCastStatus::Failed);
        CHECK_EQ(cast(SpellId::FireAura, 12, SkillMastery::Grandmaster), PartySpellCastStatus::Failed);
    }

    SUBCASE("unrelated temporary enchantments are protected")
    {
        owner.equipment.mainHand = sword;
        request.targetEquipmentSlot = EquipmentSlot::MainHand;
        REQUIRE_EQ(cast(SpellId::VampiricWeapon, 7, SkillMastery::Master), PartySpellCastStatus::Succeeded);
        CHECK_EQ(cast(SpellId::FireAura, 10, SkillMastery::Grandmaster), PartySpellCastStatus::Failed);
    }
}

TEST_CASE("party spell backend recharge item restores wand charges")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->skills["WaterMagic"] = {"WaterMagic", 10, OpenYAMM::Game::SkillMastery::Expert};

    OpenYAMM::Game::InventoryItem wand = {};
    wand.objectDescriptionId = 152;
    wand.currentCharges = 5;
    wand.maxCharges = 20;
    REQUIRE(pCaster->addInventoryItemAt(wand, 0, 0));

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::RechargeItem);
    request.targetItemMemberIndex = 0;
    request.targetInventoryGridX = 0;
    request.targetInventoryGridY = 0;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());

    const OpenYAMM::Game::InventoryItem *pRechargedWand = party.memberInventoryItem(0, 0, 0);
    REQUIRE(pRechargedWand != nullptr);
    CHECK_EQ(pRechargedWand->currentCharges, 12u);
    CHECK_EQ(pRechargedWand->maxCharges, 12u);
}

TEST_CASE("party spell backend recharge item rejects invalid and already charged targets")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->skills["WaterMagic"] = {"WaterMagic", 10, OpenYAMM::Game::SkillMastery::Expert};

    OpenYAMM::Game::InventoryItem sword = {};
    sword.objectDescriptionId = findFirstWeaponItemId(gameData.itemTable);
    REQUIRE_NE(sword.objectDescriptionId, 0u);
    REQUIRE(pCaster->addInventoryItemAt(sword, 0, 0));

    OpenYAMM::Game::PartySpellCastRequest invalidTargetRequest = {};
    invalidTargetRequest.casterMemberIndex = 0;
    invalidTargetRequest.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::RechargeItem);
    invalidTargetRequest.targetItemMemberIndex = 0;
    invalidTargetRequest.targetInventoryGridX = 0;
    invalidTargetRequest.targetInventoryGridY = 0;

    const OpenYAMM::Game::PartySpellCastResult invalidTargetResult =
        OpenYAMM::Game::PartySpellSystem::castSpell(
            party,
            worldRuntime,
            gameData.spellTable,
            invalidTargetRequest);

    CHECK(invalidTargetResult.status == OpenYAMM::Game::PartySpellCastStatus::Failed);

    OpenYAMM::Game::InventoryItem wand = {};
    wand.objectDescriptionId = 152;
    wand.currentCharges = 18;
    wand.maxCharges = 20;
    REQUIRE(pCaster->addInventoryItemAt(wand, 2, 0));

    OpenYAMM::Game::PartySpellCastRequest chargedWandRequest = invalidTargetRequest;
    chargedWandRequest.targetInventoryGridX = 2;
    chargedWandRequest.targetInventoryGridY = 0;

    const OpenYAMM::Game::PartySpellCastResult chargedWandResult =
        OpenYAMM::Game::PartySpellSystem::castSpell(
            party,
            worldRuntime,
            gameData.spellTable,
            chargedWandRequest);

    CHECK(chargedWandResult.status == OpenYAMM::Game::PartySpellCastStatus::Failed);
    CHECK_EQ(chargedWandResult.statusText, "Wand already charged!");
}

TEST_CASE("party spell backend summon wisp keeps each caster's own summons to the mastery's limit (MM8-Rel)")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::SummonWisp);
    request.skillLevelOverride = 3;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Grandmaster;
    request.spendMana = false;
    request.applyRecovery = false;
    const auto cast = [&]()
    {
        return OpenYAMM::Game::PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request);
    };

    // Grandmaster: five wisps C, 15 game minutes a point.
    for (size_t castIndex = 0; castIndex < 5; ++castIndex)
    {
        REQUIRE(cast().succeeded());
        REQUIRE_EQ(worldRuntime.friendlySummonRequests().size(), castIndex + 1);
        CHECK_EQ(worldRuntime.friendlySummonRequests().back().monsterId, 99);
        CHECK_EQ(worldRuntime.friendlySummonRequests().back().count, 1u);
        CHECK_EQ(worldRuntime.friendlySummonRequests().back().durationSeconds, 3.0f * 15.0f * 2.0f);
        CHECK_EQ(worldRuntime.friendlySummonRequests().back().summonerMemberIndex, 0);
    }

    // The sixth is refused: no SP spent, no recovery, nothing replaced.
    request.spendMana = true;
    request.applyRecovery = true;
    OpenYAMM::Game::Character &caster = *party.member(0);
    caster.spellPoints = 100;
    const OpenYAMM::Game::PartySpellCastResult limitResult = cast();
    CHECK(limitResult.status == OpenYAMM::Game::PartySpellCastStatus::Failed);
    CHECK_EQ(limitResult.statusText, "This character can't summon any more monsters!");
    CHECK_EQ(limitResult.recoverySeconds, 0.0f);
    CHECK_EQ(caster.spellPoints, 100);
    CHECK_EQ(worldRuntime.friendlySummonRequests().size(), 5u);
    request.spendMana = false;
    request.applyRecovery = false;

    // The limit is the caster's own: another member still summons, at Master three wisps B for 15 minutes a point.
    request.casterMemberIndex = 1;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Master;

    for (size_t castIndex = 0; castIndex < 3; ++castIndex)
    {
        REQUIRE(cast().succeeded());
        CHECK_EQ(worldRuntime.friendlySummonRequests().back().monsterId, 98);
        CHECK_EQ(worldRuntime.friendlySummonRequests().back().durationSeconds, 3.0f * 15.0f * 2.0f);
    }

    CHECK_FALSE(cast().succeeded());

    // Expert: one wisp A for 5 minutes a point.
    request.casterMemberIndex = 2;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Expert;
    REQUIRE(cast().succeeded());
    CHECK_EQ(worldRuntime.friendlySummonRequests().back().monsterId, 97);
    CHECK_EQ(worldRuntime.friendlySummonRequests().back().durationSeconds, 3.0f * 5.0f * 2.0f);
    CHECK_FALSE(cast().succeeded());

    // A dead wisp no longer counts.
    worldRuntime.actor(worldRuntime.mapActorCount() - 1).isDead = true;
    CHECK(cast().succeeded());
}

TEST_CASE("party spell backend enforces indoor outdoor spell gates in shared spell rules")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.skillLevelOverride = 10;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Grandmaster;
    request.spendMana = false;
    request.applyRecovery = false;
    request.hasTargetPoint = true;
    request.targetX = 512.0f;
    request.targetY = 0.0f;
    request.targetZ = 0.0f;

    worldRuntime.setIndoorMap(true);
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::MeteorShower);
    const OpenYAMM::Game::PartySpellCastResult meteorResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    CHECK(meteorResult.status == OpenYAMM::Game::PartySpellCastStatus::Failed);
    CHECK_EQ(meteorResult.statusText, "Can't cast Meteor Shower indoors!");

    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Starburst);
    const OpenYAMM::Game::PartySpellCastResult starburstResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    CHECK(starburstResult.status == OpenYAMM::Game::PartySpellCastStatus::Failed);
    CHECK_EQ(starburstResult.statusText, "Can't cast Starburst indoors!");

    worldRuntime.setIndoorMap(false);
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Inferno);
    const OpenYAMM::Game::PartySpellCastResult infernoResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    CHECK(infernoResult.status == OpenYAMM::Game::PartySpellCastStatus::Failed);
    CHECK_EQ(infernoResult.statusText, "Can't cast Inferno outdoors!");

    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::PrismaticLight);
    const OpenYAMM::Game::PartySpellCastResult prismaticResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    CHECK(prismaticResult.status == OpenYAMM::Game::PartySpellCastStatus::Failed);
    CHECK_EQ(prismaticResult.statusText, "Can't cast Prismatic Light outdoors!");
}

TEST_CASE("party spell backend gives a map open to the sky the outdoor spell gates")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    worldRuntime.setIndoorMap(true);
    worldRuntime.setOpenAirIndoorMap(true);
    worldRuntime.setCurrentHour(12);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.skillLevelOverride = 10;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Grandmaster;
    request.spendMana = false;
    request.applyRecovery = false;
    request.hasTargetPoint = true;
    request.targetX = 512.0f;
    request.targetY = 0.0f;
    request.targetZ = 0.0f;

    const auto cast = [&](OpenYAMM::Game::SpellId spellId)
    {
        request.spellId = OpenYAMM::Game::spellIdValue(spellId);
        return OpenYAMM::Game::PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request);
    };

    // The outdoor spells work there.
    for (OpenYAMM::Game::SpellId spellId : {OpenYAMM::Game::SpellId::MeteorShower,
             OpenYAMM::Game::SpellId::Starburst, OpenYAMM::Game::SpellId::DeathBlossom,
             OpenYAMM::Game::SpellId::Armageddon})
    {
        CAPTURE(OpenYAMM::Game::spellIdValue(spellId));
        CHECK(OpenYAMM::Game::PartySpellSystem::worldAllowsSpell(
            party, worldRuntime, OpenYAMM::Game::spellIdValue(spellId)));
    }

    const size_t requestsBefore = worldRuntime.projectileRequests().size();
    CHECK(cast(OpenYAMM::Game::SpellId::MeteorShower).succeeded());
    CHECK(cast(OpenYAMM::Game::SpellId::Starburst).succeeded());
    CHECK_EQ(worldRuntime.projectileRequests().size(), requestsBefore + 2);

    // The indoor ones do not.
    const OpenYAMM::Game::PartySpellCastResult infernoResult = cast(OpenYAMM::Game::SpellId::Inferno);
    CHECK(infernoResult.status == OpenYAMM::Game::PartySpellCastStatus::Failed);
    CHECK_EQ(infernoResult.statusText, "Can't cast Inferno outdoors!");
    const OpenYAMM::Game::PartySpellCastResult prismaticResult = cast(OpenYAMM::Game::SpellId::PrismaticLight);
    CHECK(prismaticResult.status == OpenYAMM::Game::PartySpellCastStatus::Failed);
    CHECK_EQ(prismaticResult.statusText, "Can't cast Prismatic Light outdoors!");

    // Fly needs an outdoor map's flight.
    const OpenYAMM::Game::PartySpellCastResult flyResult = cast(OpenYAMM::Game::SpellId::Fly);
    CHECK(flyResult.status == OpenYAMM::Game::PartySpellCastStatus::Failed);
    CHECK_EQ(flyResult.statusText, "Can not cast Fly indoors!");

    // Any other BLV keeps the indoor rules.
    worldRuntime.setOpenAirIndoorMap(false);
    CHECK_FALSE(OpenYAMM::Game::PartySpellSystem::worldAllowsSpell(
        party, worldRuntime, OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::MeteorShower)));
    CHECK(OpenYAMM::Game::PartySpellSystem::worldAllowsSpell(
        party, worldRuntime, OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Inferno)));
}

TEST_CASE("party spell backend limits where meteor shower and starburst fall")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    worldRuntime.setIndoorMap(false);
    worldRuntime.setPartyPosition(1000.0f, 2000.0f, 100.0f);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.skillLevelOverride = 10;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Grandmaster;
    request.spendMana = false;
    request.applyRecovery = false;
    request.hasTargetPoint = true;

    for (OpenYAMM::Game::SpellId spellId :
         {OpenYAMM::Game::SpellId::MeteorShower, OpenYAMM::Game::SpellId::Starburst})
    {
        CAPTURE(OpenYAMM::Game::spellIdValue(spellId));
        request.spellId = OpenYAMM::Game::spellIdValue(spellId);

        // Within reach the point is kept.
        request.targetX = 4000.0f;
        request.targetY = 2000.0f;
        request.targetZ = 300.0f;
        REQUIRE(OpenYAMM::Game::PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request)
                    .succeeded());
        CHECK_EQ(worldRuntime.projectileRequests().back().targetX, doctest::Approx(4000.0f));
        CHECK_EQ(worldRuntime.projectileRequests().back().targetZ, doctest::Approx(300.0f));

        // The cursor on the horizon: the point comes back along the same line to the falling spell range.
        request.targetX = 1000.0f + 30000.0f;
        request.targetY = 2000.0f + 40000.0f;
        request.targetZ = 900.0f;
        REQUIRE(OpenYAMM::Game::PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request)
                    .succeeded());
        const OpenYAMM::Game::GameplayPartySpellProjectileRequest &limited = worldRuntime.projectileRequests().back();
        const float range = OpenYAMM::Game::PartySpellSystem::FallingSpellTargetRange;
        CHECK_EQ(limited.targetX, doctest::Approx(1000.0f + range * 0.6f));
        CHECK_EQ(limited.targetY, doctest::Approx(2000.0f + range * 0.8f));
        CHECK_EQ(limited.targetZ, doctest::Approx(100.0f));
    }
}

TEST_CASE("party spell backend prismatic light damages visible indoor creatures")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    worldRuntime.setIndoorMap(true);

    OpenYAMM::Game::GameplayRuntimeActorState visibleCreature = {};
    visibleCreature.preciseX = 512.0f;
    visibleCreature.preciseY = 0.0f;
    visibleCreature.preciseZ = 0.0f;
    visibleCreature.radius = 32;
    visibleCreature.height = 128;
    visibleCreature.hostileToParty = false;
    worldRuntime.addActor(visibleCreature);

    OpenYAMM::Game::GameplayRuntimeActorState hiddenCreature = visibleCreature;
    hiddenCreature.preciseX = -512.0f;
    hiddenCreature.hostileToParty = true;
    worldRuntime.addActor(hiddenCreature);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::PrismaticLight);
    request.skillLevelOverride = 7;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Expert;
    request.spendMana = false;
    request.applyRecovery = false;
    request.hasViewTransform = true;
    request.viewX = 0.0f;
    request.viewY = 0.0f;
    request.viewZ = 96.0f;
    request.viewYawRadians = 0.0f;
    request.viewPitchRadians = 0.0f;
    request.viewAspectRatio = 4.0f / 3.0f;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    REQUIRE_EQ(worldRuntime.appliedSpellRequests().size(), 1u);
    CHECK_EQ(worldRuntime.appliedSpellRequests().front().actorIndex, 0u);
    CHECK_EQ(worldRuntime.appliedSpellRequests().front().damage, 32);
    REQUIRE(result.screenOverlayRequest.has_value());
    CHECK_EQ(result.screenOverlayRequest->colorAbgr, 0xffe0ffffu);
}

TEST_CASE("shared actor direct spell visuals match indoor area spell sprites")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::GameplayActorService service = {};
    service.bindTables(&gameData.monsterTable, &gameData.spellTable);

    const OpenYAMM::Game::GameplayActorService::DirectSpellImpactResult inferno =
        service.resolveDirectSpellImpact(
            OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Inferno),
            7,
            26,
            false);

    CHECK(
        inferno.disposition
        == OpenYAMM::Game::GameplayActorService::DirectSpellImpactDisposition::ApplyDamage);
    CHECK(
        inferno.visualKind
        == OpenYAMM::Game::GameplayActorService::DirectSpellImpactVisualKind::ActorUpperBody);
    CHECK_EQ(inferno.damage, 26);
    CHECK_FALSE(inferno.preferImpactObject);

    const OpenYAMM::Game::GameplayActorService::DirectSpellImpactResult prismatic =
        service.resolveDirectSpellImpact(
            OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::PrismaticLight),
            7,
            32,
            false);

    CHECK(
        prismatic.disposition
        == OpenYAMM::Game::GameplayActorService::DirectSpellImpactDisposition::ApplyDamage);
    CHECK(
        prismatic.visualKind
        == OpenYAMM::Game::GameplayActorService::DirectSpellImpactVisualKind::ActorUpperBody);
    CHECK_EQ(prismatic.damage, 32);
    CHECK(prismatic.preferImpactObject);
}

TEST_CASE("party spell backend inferno damages visible indoor creatures and flashes orange")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    worldRuntime.setIndoorMap(true);

    OpenYAMM::Game::GameplayRuntimeActorState visibleCreature = {};
    visibleCreature.preciseX = 512.0f;
    visibleCreature.preciseY = 0.0f;
    visibleCreature.preciseZ = 0.0f;
    visibleCreature.radius = 32;
    visibleCreature.height = 128;
    visibleCreature.hostileToParty = false;
    worldRuntime.addActor(visibleCreature);

    OpenYAMM::Game::GameplayRuntimeActorState hiddenCreature = visibleCreature;
    hiddenCreature.preciseX = -512.0f;
    hiddenCreature.hostileToParty = true;
    worldRuntime.addActor(hiddenCreature);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Inferno);
    request.skillLevelOverride = 7;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Master;
    request.spendMana = false;
    request.applyRecovery = false;
    request.hasViewTransform = true;
    request.viewX = 0.0f;
    request.viewY = 0.0f;
    request.viewZ = 96.0f;
    request.viewYawRadians = 0.0f;
    request.viewPitchRadians = 0.0f;
    request.viewAspectRatio = 4.0f / 3.0f;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    REQUIRE_EQ(worldRuntime.appliedSpellRequests().size(), 1u);
    CHECK_EQ(worldRuntime.appliedSpellRequests().front().actorIndex, 0u);
    CHECK_EQ(worldRuntime.appliedSpellRequests().front().damage, 26);
    REQUIRE(result.screenOverlayRequest.has_value());
    CHECK_EQ(result.screenOverlayRequest->colorAbgr, 0xff1838ffu);
    CHECK_EQ(result.screenOverlayRequest->durationSeconds, doctest::Approx(0.52f));
    CHECK_EQ(result.screenOverlayRequest->peakAlpha, doctest::Approx(0.60f));
}

TEST_CASE("party spell backend soul drinker drains visible indoor creatures and heals party")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    worldRuntime.setIndoorMap(true);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->health = 20;

    OpenYAMM::Game::GameplayRuntimeActorState visibleCreature = {};
    visibleCreature.preciseX = 512.0f;
    visibleCreature.preciseY = 0.0f;
    visibleCreature.preciseZ = 0.0f;
    visibleCreature.radius = 32;
    visibleCreature.height = 128;
    visibleCreature.hostileToParty = false;
    worldRuntime.addActor(visibleCreature);

    OpenYAMM::Game::GameplayRuntimeActorState hiddenCreature = visibleCreature;
    hiddenCreature.preciseX = -512.0f;
    hiddenCreature.hostileToParty = true;
    worldRuntime.addActor(hiddenCreature);

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::SoulDrinker);
    request.skillLevelOverride = 1;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Grandmaster;
    request.spendMana = false;
    request.applyRecovery = false;
    request.hasViewTransform = true;
    request.viewX = 0.0f;
    request.viewY = 0.0f;
    request.viewZ = 96.0f;
    request.viewYawRadians = 0.0f;
    request.viewPitchRadians = 0.0f;
    request.viewAspectRatio = 4.0f / 3.0f;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    REQUIRE_EQ(worldRuntime.appliedSpellRequests().size(), 1u);
    CHECK_EQ(worldRuntime.appliedSpellRequests().front().actorIndex, 0u);
    CHECK_GT(worldRuntime.appliedSpellRequests().front().damage, 25);
    CHECK_LT(worldRuntime.appliedSpellRequests().front().damage, 34);
    CHECK_GT(party.members().front().health, 20);
    REQUIRE(result.screenOverlayRequest.has_value());
    CHECK_EQ(result.screenOverlayRequest->colorAbgr, 0xff0c0038u);
}

TEST_CASE("lloyds beacon slots and duration follow water mastery and skill level")
{
    CHECK_EQ(
        OpenYAMM::Game::lloydsBeaconMaxSlotsForMastery(OpenYAMM::Game::SkillMastery::Normal),
        1u);
    CHECK_EQ(
        OpenYAMM::Game::lloydsBeaconMaxSlotsForMastery(OpenYAMM::Game::SkillMastery::Expert),
        3u);
    CHECK_EQ(
        OpenYAMM::Game::lloydsBeaconMaxSlotsForMastery(OpenYAMM::Game::SkillMastery::Master),
        5u);
    CHECK_EQ(
        OpenYAMM::Game::lloydsBeaconDurationSeconds(2),
        14.0f * 24.0f * 60.0f * 60.0f);
}

TEST_CASE("lloyds beacon remaining text floors days like original UI")
{
    constexpr float SecondsPerMinute = 60.0f;
    constexpr float SecondsPerHour = 60.0f * SecondsPerMinute;
    constexpr float SecondsPerDay = 24.0f * SecondsPerHour;

    CHECK_EQ(OpenYAMM::Game::lloydsBeaconRemainingDurationText(7.0f * SecondsPerDay), "7d");
    CHECK_EQ(OpenYAMM::Game::lloydsBeaconRemainingDurationText(7.0f * SecondsPerDay - 1.0f), "6d");
    CHECK_EQ(
        OpenYAMM::Game::lloydsBeaconRemainingDurationText(6.0f * SecondsPerDay + 6.0f * SecondsPerHour),
        "6d");
    CHECK_EQ(
        OpenYAMM::Game::lloydsBeaconRemainingDurationText(23.0f * SecondsPerHour + 59.0f * SecondsPerMinute),
        "23h");
    CHECK_EQ(OpenYAMM::Game::lloydsBeaconRemainingDurationText(59.0f * SecondsPerMinute), "59m");
}

TEST_CASE("lloyds beacon recall mode availability follows active beacons")
{
    OpenYAMM::Game::Character caster = {};
    caster.skills["WaterMagic"] = {"WaterMagic", 10, OpenYAMM::Game::SkillMastery::Master};

    CHECK_FALSE(OpenYAMM::Game::lloydsBeaconHasRecallableBeacon(&caster));

    OpenYAMM::Game::LloydBeacon expiredBeacon = {};
    expiredBeacon.remainingSeconds = 0.0f;
    caster.lloydsBeacons[0] = expiredBeacon;
    CHECK_FALSE(OpenYAMM::Game::lloydsBeaconHasRecallableBeacon(&caster));

    OpenYAMM::Game::LloydBeacon activeBeacon = {};
    activeBeacon.remainingSeconds = 60.0f;
    caster.lloydsBeacons[0] = activeBeacon;
    CHECK(OpenYAMM::Game::lloydsBeaconHasRecallableBeacon(&caster));
}

TEST_CASE("town portal and lloyds beacon fail on a world's no-teleport map")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    for (const OpenYAMM::Game::SpellId spellId :
         {OpenYAMM::Game::SpellId::TownPortal, OpenYAMM::Game::SpellId::LloydsBeacon})
    {
        OpenYAMM::Game::PartySpellCastRequest request = {};
        request.casterMemberIndex = 0;
        request.spellId = OpenYAMM::Game::spellIdValue(spellId);
        request.skillLevelOverride = 10;
        request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Grandmaster;
        request.spendMana = false;

        worldRuntime.setNoTeleportMap(false);
        CHECK_EQ(OpenYAMM::Game::PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request).status,
            OpenYAMM::Game::PartySpellCastStatus::NeedUtilityUi);

        worldRuntime.setNoTeleportMap(true);
        CHECK_EQ(OpenYAMM::Game::PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request).status,
            OpenYAMM::Game::PartySpellCastStatus::Failed);
    }
}

TEST_CASE("lloyds beacon set stores location preview and recall queues map move")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    worldRuntime.setPartyPosition(10.0f, 20.0f, 30.0f);

    OpenYAMM::Game::PartySpellCastRequest setRequest = {};
    setRequest.casterMemberIndex = 0;
    setRequest.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::LloydsBeacon);
    setRequest.skillLevelOverride = 4;
    setRequest.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Grandmaster;
    setRequest.spendMana = false;
    setRequest.utilityAction = OpenYAMM::Game::PartySpellUtilityActionKind::LloydsBeaconSet;
    setRequest.utilitySlotIndex = 0;
    setRequest.utilityMapMoveMapName = "d05.blv";
    setRequest.utilityStatusText = "Spell Test";
    setRequest.utilityMapMoveDirectionDegrees = 90;
    setRequest.utilityPreviewWidth = 2;
    setRequest.utilityPreviewHeight = 1;
    setRequest.utilityPreviewPixelsBgra = {1, 2, 3, 255, 4, 5, 6, 255};

    const OpenYAMM::Game::PartySpellCastResult setResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        setRequest);

    REQUIRE(setResult.succeeded());

    const OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    REQUIRE(pCaster->lloydsBeacons[0].has_value());

    const OpenYAMM::Game::LloydBeacon &beacon = *pCaster->lloydsBeacons[0];
    CHECK_EQ(beacon.mapName, "d05.blv");
    CHECK_EQ(beacon.locationName, "Spell Test");
    CHECK_EQ(beacon.x, 10.0f);
    CHECK_EQ(beacon.y, 20.0f);
    CHECK_EQ(beacon.z, 30.0f);
    CHECK_EQ(beacon.directionDegrees, 90.0f);
    CHECK_EQ(beacon.remainingSeconds, OpenYAMM::Game::lloydsBeaconDurationSeconds(4));
    CHECK_EQ(beacon.previewWidth, 2);
    CHECK_EQ(beacon.previewHeight, 1);
    CHECK_EQ(beacon.previewPixelsBgra, setRequest.utilityPreviewPixelsBgra);

    OpenYAMM::Game::PartySpellCastRequest recallRequest = {};
    recallRequest.casterMemberIndex = 0;
    recallRequest.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::LloydsBeacon);
    recallRequest.skillLevelOverride = 4;
    recallRequest.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Grandmaster;
    recallRequest.spendMana = false;
    recallRequest.utilityAction = OpenYAMM::Game::PartySpellUtilityActionKind::LloydsBeaconRecall;
    recallRequest.utilitySlotIndex = 0;

    OpenYAMM::Game::Character *pMutableCaster = party.member(0);
    REQUIRE(pMutableCaster != nullptr);
    pMutableCaster->levelModifier = 30;
    pMutableCaster->armorClassModifier = 40;
    pMutableCaster->ageModifier = 5;
    pMutableCaster->magicalBonuses.might = 25;

    const OpenYAMM::Game::PartySpellCastResult recallResult = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        recallRequest);

    REQUIRE(recallResult.succeeded());
    REQUIRE(worldRuntime.eventRuntimeState()->pendingMapMove.has_value());
    CHECK_EQ(worldRuntime.eventRuntimeState()->pendingMapMove->mapName, std::optional<std::string>("d05.blv"));
    CHECK_EQ(worldRuntime.eventRuntimeState()->pendingMapMove->x, 10);
    CHECK_EQ(worldRuntime.eventRuntimeState()->pendingMapMove->y, 20);
    CHECK_EQ(worldRuntime.eventRuntimeState()->pendingMapMove->z, 30);
    CHECK_EQ(worldRuntime.eventRuntimeState()->pendingMapMove->directionDegrees, 90);
    CHECK_EQ(pMutableCaster->levelModifier, 30);
    CHECK_EQ(pMutableCaster->armorClassModifier, 40);
    CHECK_EQ(pMutableCaster->ageModifier, 5);
    CHECK_EQ(pMutableCaster->magicalBonuses.might, 25);
}

TEST_CASE("lloyds beacon preview data survives save round trip")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);

    OpenYAMM::Game::LloydBeacon beacon = {};
    beacon.mapName = "spell_test.odm";
    beacon.locationName = "Spell Test";
    beacon.remainingSeconds = OpenYAMM::Game::lloydsBeaconDurationSeconds(3);
    beacon.previewWidth = 2;
    beacon.previewHeight = 1;
    beacon.previewPixelsBgra = {10, 20, 30, 255, 40, 50, 60, 255};
    pCaster->lloydsBeacons[0] = beacon;

    OpenYAMM::Game::GameSaveData saveData = {};
    saveData.mapFileName = "spell_test.odm";
    saveData.party = party.snapshot();

    const std::filesystem::path savePath =
        OpenYAMM::Tests::processTempPath("openyamm_lloyds_beacon_roundtrip.oysav");
    std::string error;
    REQUIRE(OpenYAMM::Game::saveGameDataToPath(savePath, saveData, error));

    const std::optional<OpenYAMM::Game::GameSaveData> loaded =
        OpenYAMM::Game::loadGameDataFromPath(savePath, error);
    std::filesystem::remove(savePath);

    REQUIRE(loaded.has_value());
    REQUIRE_FALSE(loaded->party.members.empty());
    REQUIRE(loaded->party.members[0].lloydsBeacons[0].has_value());

    const OpenYAMM::Game::LloydBeacon &loadedBeacon = *loaded->party.members[0].lloydsBeacons[0];
    CHECK_EQ(loadedBeacon.mapName, beacon.mapName);
    CHECK_EQ(loadedBeacon.locationName, beacon.locationName);
    CHECK_EQ(loadedBeacon.remainingSeconds, beacon.remainingSeconds);
    CHECK_EQ(loadedBeacon.previewWidth, beacon.previewWidth);
    CHECK_EQ(loadedBeacon.previewHeight, beacon.previewHeight);
    CHECK_EQ(loadedBeacon.previewPixelsBgra, beacon.previewPixelsBgra);
}

TEST_CASE("indoor scene runtime state survives save round trip")
{
    OpenYAMM::Game::IndoorSceneRuntime::Snapshot snapshot = {};
    snapshot.mapDeltaData.emplace();
    snapshot.mapDeltaData->actors.push_back({});
    snapshot.mapDeltaData->actors[0].name = "Placed Actor";
    snapshot.mapDeltaData->actors[0].hp = 17;
    snapshot.mapDeltaData->actors[0].x = 100;
    snapshot.mapDeltaData->actors[0].y = 200;
    snapshot.mapDeltaData->actors[0].z = 300;
    snapshot.mapDeltaData->actors[0].currentActionAnimation = 4;
    snapshot.mapDeltaData->spriteObjects.push_back({});
    snapshot.mapDeltaData->spriteObjects[0].objectDescriptionId = 91;
    snapshot.mapDeltaData->spriteObjects[0].x = 11;
    snapshot.mapDeltaData->spriteObjects[0].rawContainingItem = {1, 2, 3, 4};
    snapshot.mapDeltaData->doorSlotCount = 1;
    snapshot.mapDeltaData->doors.push_back({});
    snapshot.mapDeltaData->doors[0].doorId = 7;
    snapshot.mapDeltaData->doors[0].timeSinceTriggered = 1234;
    snapshot.mapDeltaData->doors[0].state = 2;
    snapshot.mapDeltaData->doorsData = {5, 6, 7};
    snapshot.mapDeltaData->mm9Barrels.push_back({
        372,
        OpenYAMM::Game::Mm9BarrelType::BlueMagic,
        true,
    });
    snapshot.mapDeltaData->takenWorldItems = {"inventastorca:Prop2", "inventastorca:Prop0"};

    snapshot.eventRuntimeState.emplace();
    OpenYAMM::Game::RuntimeMechanismState mechanism = {};
    mechanism.state = 2;
    mechanism.timeSinceTriggeredMs = 350.0f;
    mechanism.currentDistance = 64.0f;
    mechanism.isMoving = true;
    snapshot.eventRuntimeState->mechanisms[7] = mechanism;
    OpenYAMM::Game::EventRuntimeState::PendingSound sound = {};
    sound.soundId = 42;
    sound.x = 10;
    sound.y = 20;
    sound.z = 30;
    sound.positional = true;
    sound.hasExplicitZ = true;
    snapshot.eventRuntimeState->pendingSounds.push_back(sound);

    snapshot.worldRuntime.gameMinutes = 123.0f;
    snapshot.worldRuntime.currentLocationReputation = -5;
    snapshot.worldRuntime.sessionChestSeed = 99;
    OpenYAMM::Game::IndoorWorldRuntime::MapActorAiState actorState = {};
    actorState.actorId = 12;
    actorState.monsterId = 34;
    actorState.displayName = "Saved Actor";
    actorState.spriteFrameIndex = 56;
    actorState.actionSpriteFrameIndices = {1, 2, 3, 4, 5, 6, 7, 8};
    actorState.collisionRadius = 48;
    actorState.collisionHeight = 144;
    actorState.movementSpeed = 220;
    actorState.hostileToParty = true;
    actorState.hasDetectedParty = true;
    actorState.motionState = OpenYAMM::Game::ActorAiMotionState::Pursuing;
    actorState.animationState = OpenYAMM::Game::ActorAiAnimationState::GotHit;
    actorState.queuedAttackAbility = OpenYAMM::Game::GameplayActorAttackAbility::Spell2;
    actorState.preciseX = 101.0f;
    actorState.preciseY = 202.0f;
    actorState.preciseZ = 303.0f;
    actorState.homePreciseX = 91.0f;
    actorState.homePreciseY = 92.0f;
    actorState.homePreciseZ = 93.0f;
    actorState.moveDirectionX = 0.25f;
    actorState.moveDirectionY = -0.5f;
    actorState.velocityX = 1.0f;
    actorState.velocityY = 2.0f;
    actorState.velocityZ = 3.0f;
    actorState.sectorId = 4;
    actorState.eyeSectorId = 5;
    actorState.supportFaceIndex = 6;
    actorState.grounded = true;
    actorState.yawRadians = 1.5f;
    actorState.animationTimeTicks = 77.0f;
    actorState.recoverySeconds = 0.8f;
    actorState.attackAnimationSeconds = 0.9f;
    actorState.meleeAttackAnimationSeconds = 0.7f;
    actorState.rangedAttackAnimationSeconds = 0.6f;
    actorState.dyingAnimationSeconds = 1.1f;
    actorState.attackCooldownSeconds = 2.0f;
    actorState.idleDecisionSeconds = 3.0f;
    actorState.actionSeconds = 4.0f;
    actorState.crowdSideLockRemainingSeconds = 0.1f;
    actorState.crowdNoProgressSeconds = 0.2f;
    actorState.crowdLastEdgeDistance = 0.3f;
    actorState.crowdRetreatRemainingSeconds = 0.4f;
    actorState.crowdStandRemainingSeconds = 0.5f;
    actorState.crowdProbeEdgeDistance = 0.6f;
    actorState.crowdProbeElapsedSeconds = 0.7f;
    actorState.idleDecisionCount = 8;
    actorState.pursueDecisionCount = 9;
    actorState.attackDecisionCount = 10;
    actorState.crowdEscapeAttempts = 11;
    actorState.crowdSideSign = -1;
    actorState.attackImpactTriggered = true;
    actorState.suppressLowHealthFlee = true;
    actorState.angeredByParty = true;
    actorState.spellEffects.dayOfProtectionRemainingSeconds = 11.0f;
    actorState.spellEffects.dayOfProtectionPower = 12;
    actorState.spellEffects.hourOfPowerRemainingSeconds = 13.0f;
    actorState.spellEffects.hourOfPowerPower = 14;
    actorState.spellEffects.painReflectionRemainingSeconds = 15.0f;
    actorState.spellEffects.hammerhandsRemainingSeconds = 16.0f;
    actorState.spellEffects.hammerhandsPower = 17;
    actorState.spellEffects.hasteRemainingSeconds = 18.0f;
    actorState.spellEffects.shieldRemainingSeconds = 19.0f;
    actorState.spellEffects.stoneskinRemainingSeconds = 20.0f;
    actorState.spellEffects.stoneskinPower = 21;
    actorState.spellEffects.blessRemainingSeconds = 22.0f;
    actorState.spellEffects.blessPower = 23;
    actorState.spellEffects.fateRemainingSeconds = 24.0f;
    actorState.spellEffects.fatePower = 25;
    actorState.spellEffects.heroismRemainingSeconds = 26.0f;
    actorState.spellEffects.heroismPower = 27;
    snapshot.worldRuntime.mapActorAiStates.push_back(actorState);

    OpenYAMM::Game::GameplayCorpseViewState corpseView = {};
    corpseView.fromSummonedMonster = true;
    corpseView.sourceIndex = 0;
    corpseView.title = "Saved Corpse";
    corpseView.items.push_back({});
    corpseView.items[0].itemId = 540;
    snapshot.worldRuntime.mapActorCorpseViews.push_back(corpseView);

    OpenYAMM::Game::IndoorWorldRuntime::BloodSplatState bloodSplat = {};
    bloodSplat.sourceActorId = 12;
    bloodSplat.x = 1.0f;
    bloodSplat.y = 2.0f;
    bloodSplat.z = 3.0f;
    bloodSplat.radius = 4.0f;
    bloodSplat.vertices.push_back({1.0f, 2.0f, 3.0f, 0.25f, 0.75f});
    snapshot.worldRuntime.bloodSplats.push_back(bloodSplat);
    snapshot.worldRuntime.actorUpdateAccumulatorSeconds = 0.125f;

    OpenYAMM::Game::IndoorSceneRuntime::TimerState timer = {};
    timer.definition.scope = OpenYAMM::Game::ScriptedEventScope::Map;
    timer.definition.origin = OpenYAMM::Game::ScriptedEventTimerOrigin::Native;
    timer.definition.scheduleKind = OpenYAMM::Game::ScriptedEventTimerScheduleKind::Relative;
    timer.definition.eventId = 88;
    timer.definition.sourceEventId = 88;
    timer.definition.registrationIndex = 1;
    timer.definition.repeating = true;
    timer.definition.intervalGameMinutes = 30.0;
    timer.nextAlarmGameMinutes = 12.5;
    timer.hasFired = true;
    snapshot.timers.push_back(timer);
    OpenYAMM::Game::IndoorMoveState moveState = {};
    moveState.x = 10.0f;
    moveState.y = 20.0f;
    moveState.footZ = 30.0f;
    moveState.eyeHeight = 160.0f;
    moveState.verticalVelocity = -4.0f;
    moveState.sectorId = 2;
    moveState.eyeSectorId = 3;
    moveState.supportFaceIndex = 4;
    moveState.grounded = true;
    snapshot.lastProcessedPartyMoveStateForFaceTriggers = moveState;
    snapshot.mechanismAccumulatorMilliseconds = 16.0f;

    OpenYAMM::Game::GameSaveData saveData = {};
    saveData.currentSceneKind = OpenYAMM::Game::SceneKind::Indoor;
    saveData.mapFileName = "save_test.blv";
    saveData.hasIndoorSceneState = true;
    saveData.indoorScene = snapshot;
    saveData.indoorSceneStates[saveData.mapFileName] = snapshot;

    const std::filesystem::path savePath =
        OpenYAMM::Tests::processTempPath("openyamm_indoor_scene_roundtrip.oysav");
    std::string error;
    REQUIRE(OpenYAMM::Game::saveGameDataToPath(savePath, saveData, error));

    const std::optional<OpenYAMM::Game::GameSaveData> loaded =
        OpenYAMM::Game::loadGameDataFromPath(savePath, error);
    std::filesystem::remove(savePath);

    REQUIRE(loaded.has_value());
    REQUIRE(loaded->hasIndoorSceneState);
    const OpenYAMM::Game::IndoorSceneRuntime::Snapshot &loadedSnapshot = loaded->indoorScene;
    REQUIRE(loadedSnapshot.mapDeltaData.has_value());
    REQUIRE_EQ(loadedSnapshot.mapDeltaData->actors.size(), 1u);
    CHECK_EQ(loadedSnapshot.mapDeltaData->actors[0].name, "Placed Actor");
    CHECK_EQ(loadedSnapshot.mapDeltaData->actors[0].currentActionAnimation, 4);
    REQUIRE_EQ(loadedSnapshot.mapDeltaData->spriteObjects.size(), 1u);
    CHECK_EQ(loadedSnapshot.mapDeltaData->spriteObjects[0].rawContainingItem, std::vector<uint8_t>({1, 2, 3, 4}));
    REQUIRE_EQ(loadedSnapshot.mapDeltaData->doors.size(), 1u);
    CHECK_EQ(loadedSnapshot.mapDeltaData->doors[0].state, 2);
    CHECK_EQ(loadedSnapshot.mapDeltaData->doorsData, std::vector<int16_t>({5, 6, 7}));
    REQUIRE_EQ(loadedSnapshot.mapDeltaData->mm9Barrels.size(), 1u);
    CHECK_EQ(loadedSnapshot.mapDeltaData->mm9Barrels[0].sourceObjectIndex, 372u);
    CHECK(loadedSnapshot.mapDeltaData->mm9Barrels[0].type == OpenYAMM::Game::Mm9BarrelType::BlueMagic);
    CHECK(loadedSnapshot.mapDeltaData->mm9Barrels[0].used);
    CHECK_EQ(
        loadedSnapshot.mapDeltaData->takenWorldItems,
        std::vector<std::string>{"inventastorca:Prop2", "inventastorca:Prop0"});

    REQUIRE(loadedSnapshot.eventRuntimeState.has_value());
    REQUIRE(loadedSnapshot.eventRuntimeState->mechanisms.contains(7));
    CHECK(loadedSnapshot.eventRuntimeState->mechanisms.at(7).isMoving);
    CHECK_EQ(loadedSnapshot.eventRuntimeState->mechanisms.at(7).currentDistance, 64.0f);
    REQUIRE_EQ(loadedSnapshot.eventRuntimeState->pendingSounds.size(), 1u);
    CHECK_EQ(loadedSnapshot.eventRuntimeState->pendingSounds[0].z, 30);
    CHECK(loadedSnapshot.eventRuntimeState->pendingSounds[0].hasExplicitZ);

    REQUIRE_EQ(loadedSnapshot.worldRuntime.mapActorAiStates.size(), 1u);
    const OpenYAMM::Game::IndoorWorldRuntime::MapActorAiState &loadedActorState =
        loadedSnapshot.worldRuntime.mapActorAiStates[0];
    CHECK_EQ(loadedActorState.spriteFrameIndex, 56);
    CHECK_EQ(loadedActorState.actionSpriteFrameIndices[7], 8);
    CHECK_EQ(loadedActorState.collisionHeight, 144);
    CHECK_EQ(loadedActorState.sectorId, 4);
    CHECK_EQ(loadedActorState.eyeSectorId, 5);
    CHECK_EQ(loadedActorState.supportFaceIndex, 6u);
    CHECK(loadedActorState.grounded);
    CHECK_EQ(loadedActorState.meleeAttackAnimationSeconds, 0.7f);
    CHECK_EQ(loadedActorState.rangedAttackAnimationSeconds, 0.6f);
    CHECK_EQ(loadedActorState.dyingAnimationSeconds, 1.1f);
    CHECK_EQ(loadedActorState.crowdRetreatRemainingSeconds, 0.4f);
    CHECK_EQ(loadedActorState.crowdEscapeAttempts, 11);
    CHECK_EQ(loadedActorState.crowdSideSign, -1);
    CHECK(loadedActorState.suppressLowHealthFlee);
    CHECK(loadedActorState.angeredByParty);
    CHECK_EQ(loadedActorState.spellEffects.dayOfProtectionRemainingSeconds, 11.0f);
    CHECK_EQ(loadedActorState.spellEffects.dayOfProtectionPower, 12);
    CHECK_EQ(loadedActorState.spellEffects.hourOfPowerRemainingSeconds, 13.0f);
    CHECK_EQ(loadedActorState.spellEffects.hourOfPowerPower, 14);
    CHECK_EQ(loadedActorState.spellEffects.painReflectionRemainingSeconds, 15.0f);
    CHECK_EQ(loadedActorState.spellEffects.hammerhandsRemainingSeconds, 16.0f);
    CHECK_EQ(loadedActorState.spellEffects.hammerhandsPower, 17);
    CHECK_EQ(loadedActorState.spellEffects.hasteRemainingSeconds, 18.0f);
    CHECK_EQ(loadedActorState.spellEffects.shieldRemainingSeconds, 19.0f);
    CHECK_EQ(loadedActorState.spellEffects.stoneskinRemainingSeconds, 20.0f);
    CHECK_EQ(loadedActorState.spellEffects.stoneskinPower, 21);
    CHECK_EQ(loadedActorState.spellEffects.blessRemainingSeconds, 22.0f);
    CHECK_EQ(loadedActorState.spellEffects.blessPower, 23);
    CHECK_EQ(loadedActorState.spellEffects.fateRemainingSeconds, 24.0f);
    CHECK_EQ(loadedActorState.spellEffects.fatePower, 25);
    CHECK_EQ(loadedActorState.spellEffects.heroismRemainingSeconds, 26.0f);
    CHECK_EQ(loadedActorState.spellEffects.heroismPower, 27);

    REQUIRE_EQ(loadedSnapshot.worldRuntime.mapActorCorpseViews.size(), 1u);
    REQUIRE(loadedSnapshot.worldRuntime.mapActorCorpseViews[0].has_value());
    CHECK_EQ(loadedSnapshot.worldRuntime.mapActorCorpseViews[0]->title, "Saved Corpse");
    CHECK_EQ(loadedSnapshot.worldRuntime.mapActorCorpseViews[0]->items[0].itemId, 540u);
    REQUIRE_EQ(loadedSnapshot.worldRuntime.bloodSplats.size(), 1u);
    CHECK_EQ(loadedSnapshot.worldRuntime.bloodSplats[0].sourceActorId, 12u);
    CHECK_EQ(loadedSnapshot.worldRuntime.bloodSplats[0].radius, 4.0f);
    // The triangles are not saved: the map bakes them again when it restores the splat.
    CHECK(loadedSnapshot.worldRuntime.bloodSplats[0].vertices.empty());
    CHECK_EQ(loadedSnapshot.worldRuntime.actorUpdateAccumulatorSeconds, 0.125f);

    REQUIRE_EQ(loadedSnapshot.timers.size(), 1u);
    CHECK_EQ(loadedSnapshot.timers[0].definition.eventId, 88);
    CHECK_EQ(loadedSnapshot.timers[0].nextAlarmGameMinutes, 12.5);
    REQUIRE(loadedSnapshot.lastProcessedPartyMoveStateForFaceTriggers.has_value());
    CHECK_EQ(loadedSnapshot.lastProcessedPartyMoveStateForFaceTriggers->supportFaceIndex, 4u);
    CHECK_EQ(loadedSnapshot.mechanismAccumulatorMilliseconds, 16.0f);
    REQUIRE(loaded->indoorSceneStates.contains("save_test.blv"));
}

TEST_CASE("legacy corpse migration materializes explicit indoor and outdoor markers")
{
    OpenYAMM::Game::GameSaveData saveData = {};
    saveData.hasIndoorSceneState = true;
    saveData.indoorScene.mapDeltaData.emplace();
    saveData.indoorScene.mapDeltaData->actors.resize(2);
    saveData.indoorScene.mapDeltaData->actors[0].hp = 0;
    saveData.indoorScene.mapDeltaData->actors[0].attributes =
        static_cast<uint32_t>(OpenYAMM::Game::EvtActorAttribute::Invisible);
    saveData.indoorScene.mapDeltaData->actors[1].hp = 10;
    saveData.indoorScene.mapDeltaData->actors[1].attributes =
        static_cast<uint32_t>(OpenYAMM::Game::EvtActorAttribute::Invisible);

    saveData.hasOutdoorRuntimeState = true;
    saveData.outdoorWorld.mapActors.resize(2);
    saveData.outdoorWorld.mapActors[0].currentHp = 0;
    saveData.outdoorWorld.mapActors[0].isInvisible = true;
    saveData.outdoorWorld.mapActors[1].currentHp = 10;
    saveData.outdoorWorld.mapActors[1].isInvisible = true;

    saveData.indoorSceneStates["legacy.blv"] = saveData.indoorScene;
    saveData.outdoorWorldStates["legacy.odm"] = saveData.outdoorWorld;
    OpenYAMM::Game::migrateLegacyConsumedCorpseMarkers(saveData, 82);

    REQUIRE_EQ(saveData.indoorScene.worldRuntime.mapActorCorpseViews.size(), 2u);
    REQUIRE(saveData.indoorScene.worldRuntime.mapActorCorpseViews[0].has_value());
    CHECK_EQ(saveData.indoorScene.worldRuntime.mapActorCorpseViews[0]->sourceIndex, 0u);
    CHECK_FALSE(saveData.indoorScene.worldRuntime.mapActorCorpseViews[1].has_value());
    REQUIRE(saveData.indoorSceneStates.at("legacy.blv").worldRuntime.mapActorCorpseViews[0].has_value());

    REQUIRE_EQ(saveData.outdoorWorld.mapActorCorpseViews.size(), 2u);
    REQUIRE(saveData.outdoorWorld.mapActorCorpseViews[0].has_value());
    CHECK_EQ(saveData.outdoorWorld.mapActorCorpseViews[0]->sourceIndex, 0u);
    CHECK_FALSE(saveData.outdoorWorld.mapActorCorpseViews[1].has_value());
    REQUIRE(saveData.outdoorWorldStates.at("legacy.odm").mapActorCorpseViews[0].has_value());
}

TEST_CASE("current save round trip does not infer consumed markers for hidden dead actors")
{
    OpenYAMM::Game::GameSaveData saveData = {};
    saveData.currentSceneKind = OpenYAMM::Game::SceneKind::Indoor;
    saveData.mapFileName = "hidden_dead_actor.blv";
    saveData.hasIndoorSceneState = true;
    saveData.indoorScene.mapDeltaData.emplace();
    saveData.indoorScene.mapDeltaData->actors.push_back({});
    saveData.indoorScene.mapDeltaData->actors[0].hp = 0;
    saveData.indoorScene.mapDeltaData->actors[0].attributes =
        static_cast<uint32_t>(OpenYAMM::Game::EvtActorAttribute::Invisible);

    saveData.hasOutdoorRuntimeState = true;
    saveData.outdoorWorld.mapActors.push_back({});
    saveData.outdoorWorld.mapActors[0].currentHp = 0;
    saveData.outdoorWorld.mapActors[0].isInvisible = true;

    const std::filesystem::path savePath =
        OpenYAMM::Tests::processTempPath("openyamm_hidden_dead_actor_roundtrip.oysav");
    std::string error;
    REQUIRE(OpenYAMM::Game::saveGameDataToPath(savePath, saveData, error));

    const std::optional<OpenYAMM::Game::GameSaveData> loaded =
        OpenYAMM::Game::loadGameDataFromPath(savePath, error);
    std::filesystem::remove(savePath);

    REQUIRE(loaded.has_value());
    CHECK(loaded->indoorScene.worldRuntime.mapActorCorpseViews.empty());
    CHECK(loaded->outdoorWorld.mapActorCorpseViews.empty());
}

TEST_CASE("party spell scroll override cast uses fixed master skill without mana")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    seedDefaultSpellTarget(worldRuntime);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);

    pCaster->skills.clear();
    const int initialSpellPoints = pCaster->spellPoints;

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Haste);
    request.skillLevelOverride = 5;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Master;
    request.spendMana = false;
    request.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    CHECK(party.hasPartyBuff(OpenYAMM::Game::PartyBuffId::Haste));
    CHECK_EQ(pCaster->spellPoints, initialSpellPoints);
}

TEST_CASE("party spell scroll override bypasses required spell mastery")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    const size_t targetActorIndex = seedDefaultSpellTarget(worldRuntime);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);

    pCaster->skills.clear();
    const int initialSpellPoints = pCaster->spellPoints;

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Incinerate);
    request.targetActorIndex = targetActorIndex;
    request.skillLevelOverride = 5;
    request.skillMasteryOverride = OpenYAMM::Game::SkillMastery::Master;
    request.bypassRequiredMastery = true;
    request.spendMana = false;
    request.applyRecovery = false;

    const OpenYAMM::Game::PartySpellCastResult result = OpenYAMM::Game::PartySpellSystem::castSpell(
        party,
        worldRuntime,
        gameData.spellTable,
        request);

    REQUIRE(result.succeeded());
    REQUIRE_EQ(worldRuntime.projectileRequests().size(), 1u);
    CHECK_EQ(worldRuntime.projectileRequests().front().spellId, request.spellId);
    CHECK_EQ(worldRuntime.projectileRequests().front().skillLevel, 5u);
    CHECK(worldRuntime.projectileRequests().front().skillMastery == OpenYAMM::Game::SkillMastery::Master);
    CHECK_EQ(pCaster->spellPoints, initialSpellPoints);
}

TEST_CASE("cursed caster rolls the curse only on the cast that has its target (OY-141)")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    OpenYAMM::Game::Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);

    OpenYAMM::Game::Character *pCaster = party.member(0);
    REQUIRE(pCaster != nullptr);
    pCaster->skills["BodyMagic"] = {"BodyMagic", 5, OpenYAMM::Game::SkillMastery::Normal};
    pCaster->spellPoints = 100;
    pCaster->conditions.set(static_cast<size_t>(OpenYAMM::Game::CharacterCondition::Cursed));

    OpenYAMM::Game::PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = OpenYAMM::Game::spellIdValue(OpenYAMM::Game::SpellId::Heal);

    // Asking for the target never fails the cast, spends mana or recovers: 32 tries would hit a 50 % roll.
    for (int attempt = 0; attempt < 32; ++attempt)
    {
        const OpenYAMM::Game::PartySpellCastResult result =
            OpenYAMM::Game::PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request);
        CHECK(result.status == OpenYAMM::Game::PartySpellCastStatus::NeedCharacterTarget);
    }

    CHECK(pCaster->spellPoints == 100);
    CHECK(pCaster->recoverySecondsRemaining == doctest::Approx(0.0f));
}

TEST_CASE("a quick spell named Charm resolves to the Charm the caster knows (OY-337)")
{
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const OpenYAMM::Game::SpellEntry *pMindCharm = gameData.spellTable.findById(60);
    const OpenYAMM::Game::SpellEntry *pVampireCharm = gameData.spellTable.findById(113);
    REQUIRE(pMindCharm != nullptr);
    REQUIRE(pVampireCharm != nullptr);
    REQUIRE(pMindCharm->name == pVampireCharm->name);

    OpenYAMM::Game::Character vampire = {};
    vampire.learnSpell(113);
    OpenYAMM::Game::Character mindMage = {};
    mindMage.learnSpell(60);

    CHECK(gameData.spellTable.findByName("Charm", OpenYAMM::Game::spellKnownBy(vampire)) == pVampireCharm);
    CHECK(gameData.spellTable.findByName("Charm", OpenYAMM::Game::spellKnownBy(mindMage)) == pMindCharm);
}

TEST_CASE("MM9 Fleet Foot takes Fly's slot only in a Fleet Foot world, indoors too")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const uint32_t fly = spellIdValue(SpellId::Fly);

    struct Case
    {
        SkillMastery mastery;
        int speedPercent;
        float minutes;
    };

    // Air 10: Master 30 minutes a point at 150 %, Grandmaster an hour a point at 175 % (MM9's SPELL.txt row 21).
    for (const Case &testCase : {Case{SkillMastery::Master, 150, 300.0f}, Case{SkillMastery::Grandmaster, 175, 600.0f}})
    {
        Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
        party.setFleetFootWorld(true);
        OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
        worldRuntime.bindParty(&party);
        worldRuntime.setIndoorMap(true);
        Character *pCaster = party.member(0);
        REQUIRE(pCaster != nullptr);
        pCaster->skills["AirMagic"] = {"AirMagic", 10, testCase.mastery};
        pCaster->spellPoints = 100;

        PartySpellCastRequest request = {};
        request.casterMemberIndex = 0;
        request.spellId = fly;
        const PartySpellCastResult result = PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request);

        REQUIRE_MESSAGE(result.succeeded(), result.statusText);
        CHECK_FALSE(party.hasPartyBuff(PartyBuffId::Fly));
        const PartyBuffState *pBuff = party.partyBuff(PartyBuffId::FleetFoot);
        REQUIRE(pBuff != nullptr);
        CHECK(pBuff->power == testCase.speedPercent);
        CHECK(pBuff->remainingSeconds == doctest::Approx(testCase.minutes * 60.0f));
        CHECK(PartySpellSystem::partyBuffOfSpell(party, fly) == PartyBuffId::FleetFoot);
        CHECK(PartySpellSystem::worldAllowsSpell(party, worldRuntime, fly));
    }

    // Any other world keeps Fly: outdoors only, its own buff.
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    worldRuntime.setIndoorMap(true);
    party.member(0)->skills["AirMagic"] = {"AirMagic", 10, SkillMastery::Master};
    party.member(0)->spellPoints = 100;
    PartySpellCastRequest request = {};
    request.casterMemberIndex = 0;
    request.spellId = fly;
    CHECK_FALSE(PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request).succeeded());
    CHECK(PartySpellSystem::partyBuffOfSpell(party, fly) == PartyBuffId::Fly);
    worldRuntime.setIndoorMap(false);
    REQUIRE(PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request).succeeded());
    CHECK(party.hasPartyBuff(PartyBuffId::Fly));
    CHECK_FALSE(party.hasPartyBuff(PartyBuffId::FleetFoot));
}

TEST_CASE("MM9 Fleet Foot replaces every Fly: the Dragon's Flight, a potion's or an event's")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const uint32_t flight = spellIdValue(SpellId::Flight);

    // The Dragon's Flight casts Fleet Foot in MM9 (MAW's dragons, the user 2026-11-09), Fly elsewhere.
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    CHECK(PartySpellSystem::partyBuffOfSpell(party, flight) == PartyBuffId::Fly);
    party.setFleetFootWorld(true);
    CHECK(castsFleetFoot(party, flight));
    CHECK(PartySpellSystem::partyBuffOfSpell(party, flight) == PartyBuffId::FleetFoot);

    // A Fly from anything else (a potion, an event: no skill) is Fleet Foot at Expert's speed for its own time; from a
    // skill, with MM9's time.
    party.applyPartyBuff(PartyBuffId::Fly, 600.0f, 0, 0, 0, SkillMastery::None, 0);
    CHECK_FALSE(party.hasPartyBuff(PartyBuffId::Fly));
    const PartyBuffState *pBuff = party.partyBuff(PartyBuffId::FleetFoot);
    REQUIRE(pBuff != nullptr);
    CHECK(pBuff->power == 125);
    CHECK(pBuff->remainingSeconds == doctest::Approx(600.0f));
    party.applyPartyBuff(PartyBuffId::Fly, 60.0f, 0, flight, 10, SkillMastery::Grandmaster, 0);
    CHECK(party.partyBuff(PartyBuffId::FleetFoot)->power == 175);
    CHECK(party.partyBuff(PartyBuffId::FleetFoot)->remainingSeconds == doctest::Approx(600.0f * 60.0f));

    // Elsewhere a Fly stays a Fly.
    Party other = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    other.applyPartyBuff(PartyBuffId::Fly, 600.0f, 0, 0, 0, SkillMastery::None, 0);
    CHECK(other.hasPartyBuff(PartyBuffId::Fly));
    CHECK_FALSE(other.hasPartyBuff(PartyBuffId::FleetFoot));

    // A Fly brought into MM9 (Town Portal, Lloyd's Beacon, dimensional travel) becomes Fleet Foot for its remaining
    // time at its mastery's speed; leaving MM9 ends a Fleet Foot.
    other.applyPartyBuff(PartyBuffId::Fly, 900.0f, 0, spellIdValue(SpellId::Fly), 10, SkillMastery::Master, 2);
    other.setFleetFootWorld(true);
    CHECK_FALSE(other.hasPartyBuff(PartyBuffId::Fly));
    REQUIRE(other.hasPartyBuff(PartyBuffId::FleetFoot));
    CHECK(other.partyBuff(PartyBuffId::FleetFoot)->power == 150);
    CHECK(other.partyBuff(PartyBuffId::FleetFoot)->remainingSeconds == doctest::Approx(900.0f));
    CHECK(other.partyBuff(PartyBuffId::FleetFoot)->casterMemberIndex == 2);
    other.setFleetFootWorld(false);
    CHECK_FALSE(other.hasPartyBuff(PartyBuffId::FleetFoot));
    CHECK_FALSE(other.hasPartyBuff(PartyBuffId::Fly));
}

TEST_CASE("MM9 Fleet Foot shows its own name and texts in Fly's slot")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    const SpellEntry *pFly = gameData.spellTable.findById(int(spellIdValue(SpellId::Fly)));
    const SpellEntry *pHaste = gameData.spellTable.findById(int(spellIdValue(SpellId::Haste)));
    REQUIRE(pFly != nullptr);
    REQUIRE(pHaste != nullptr);
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    const Character &caster = *party.member(0);

    CHECK(partySpellName(&party, caster, *pFly) == "Fly");
    CHECK(partySpellTooltip(party, caster, *pFly).name == "Fly");
    party.setFleetFootWorld(true);
    CHECK(partySpellName(&party, caster, *pFly) == "Fleet Foot");
    CHECK(partySpellName(&party, caster, *pHaste) == pHaste->name);
    CHECK(partySpellName(nullptr, caster, *pFly) == "Fly");
    const SpellTooltipText tooltip = partySpellTooltip(party, caster, *pFly);
    CHECK(tooltip.name == "Fleet Foot");
    CHECK(tooltip.description.find("Fleet Foot") != std::string::npos);
    CHECK(tooltip.masteryLines[3].find("+75") != std::string::npos);
    // The table keeps Fly's name: saves, quick spells and battle orders find the slot by it.
    CHECK(gameData.spellTable.findByName("Fly") == pFly);
}

TEST_CASE("MM9 Fleet Foot runs a quarter better in the green state, half as well in a fight, and ends outside MM9")
{
    using namespace OpenYAMM::Game;
    CHECK(fleetFootSpeedPercent(SkillMastery::Expert) == 125);
    CHECK(fleetFootSpeedMultiplier(125, FleetFootThreat::HostileNear) == doctest::Approx(1.25f));
    CHECK(fleetFootSpeedMultiplier(125, FleetFootThreat::None) == doctest::Approx(1.3125f));
    CHECK(fleetFootSpeedMultiplier(150, FleetFootThreat::None) == doctest::Approx(1.625f));
    CHECK(fleetFootSpeedMultiplier(175, FleetFootThreat::HostileNear) == doctest::Approx(1.75f));
    CHECK(fleetFootSpeedMultiplier(175, FleetFootThreat::None) == doctest::Approx(1.9375f));
    // OY-691: the full bonus let the party outrun every fight.
    CHECK(fleetFootSpeedMultiplier(125, FleetFootThreat::Alerted) == doctest::Approx(1.125f));
    CHECK(fleetFootSpeedMultiplier(150, FleetFootThreat::Alerted) == doctest::Approx(1.25f));
    CHECK(fleetFootSpeedMultiplier(175, FleetFootThreat::Alerted) == doctest::Approx(1.375f));

    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();
    Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
    OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
    worldRuntime.bindParty(&party);
    CHECK(partyHasGreenAlert(worldRuntime));

    // A hostile far beyond the yellow range leaves the party green; one inside it, seen or not, does not.
    GameplayRuntimeActorState actor = {};
    actor.preciseX = 9000.0f;
    actor.radius = 48;
    actor.hostileToParty = true;
    worldRuntime.addActor(actor);
    CHECK(partyHasGreenAlert(worldRuntime));
    actor.preciseX = 3000.0f;
    const size_t nearActor = worldRuntime.addActor(actor);
    CHECK_FALSE(partyHasGreenAlert(worldRuntime));

    // Only one that has noticed the party is a fight, and only from within the range the green state goes by.
    CHECK_FALSE(partyHasAlertedHostileNear(worldRuntime));
    worldRuntime.actor(nearActor).hasDetectedParty = true;
    CHECK(partyHasAlertedHostileNear(worldRuntime));
    worldRuntime.actor(nearActor).preciseX = 9000.0f;
    CHECK_FALSE(partyHasAlertedHostileNear(worldRuntime));

    party.setSpellMovementMultiplier(1.5f);
    party.setRulesMovementMultiplier(0.5f);
    CHECK(party.movementMultiplier() == doctest::Approx(0.75f));

    party.setFleetFootWorld(true);
    party.applyPartyBuff(PartyBuffId::FleetFoot, 600.0f, 150, spellIdValue(SpellId::Fly), 10, SkillMastery::Master, 0);
    CHECK(party.hasPartyBuff(PartyBuffId::FleetFoot));
    party.setFleetFootWorld(false);
    CHECK_FALSE(party.hasPartyBuff(PartyBuffId::FleetFoot));
    CHECK(party.movementMultiplier() == doctest::Approx(0.5f));
}

TEST_CASE("MM9 Fleet Foot slows at once and speeds up only when the threat has been over for a while")
{
    using namespace OpenYAMM::Game;
    FleetFootPace pace;
    CHECK(pace.update(FleetFootThreat::None, 0.1f) == FleetFootThreat::None);
    CHECK(pace.update(FleetFootThreat::Alerted, 0.1f) == FleetFootThreat::Alerted);

    // A hostile that steps over the edge of the range and back every second keeps the party slow.
    for (int second = 0; second < 10; ++second)
    {
        CHECK(pace.update(FleetFootThreat::None, 1.0f) == FleetFootThreat::Alerted);
        CHECK(pace.update(FleetFootThreat::Alerted, 1.0f) == FleetFootThreat::Alerted);
    }

    // Gone for good: the full speed is back after three seconds.
    CHECK(pace.update(FleetFootThreat::HostileNear, 2.0f) == FleetFootThreat::Alerted);
    CHECK(pace.update(FleetFootThreat::None, 0.9f) == FleetFootThreat::Alerted);
    CHECK(pace.update(FleetFootThreat::None, 0.2f) == FleetFootThreat::None);
}

TEST_CASE("area spells reach no farther than the party's hit reach")
{
    using namespace OpenYAMM::Game;
    const OpenYAMM::Tests::RegressionGameData &gameData = requireRegressionGameData();

    // Mass Fear takes every hostile within 4096; the party's hit reach (5120, MM9's 3800) cuts it shorter.
    const auto frightened = [&gameData](float partyHitReach)
    {
        Party party = OpenYAMM::Tests::makeSpellRegressionParty(gameData);
        OpenYAMM::Tests::PartySpellTestWorldRuntime worldRuntime = {};
        worldRuntime.bindParty(&party);
        worldRuntime.setPartyHitReach(partyHitReach);

        for (const float x : {3000.0f, 4000.0f})
        {
            GameplayRuntimeActorState actor = {};
            actor.preciseX = x;
            actor.radius = 48;
            actor.height = 160;
            actor.hostileToParty = true;
            actor.hasDetectedParty = true;
            worldRuntime.addActor(actor);
        }

        party.member(0)->spellPoints = 200;
        PartySpellCastRequest request = {};
        request.casterMemberIndex = 0;
        request.spellId = spellIdValue(SpellId::MassFear);
        request.skillLevelOverride = 10;
        request.skillMasteryOverride = SkillMastery::Grandmaster;
        request.bypassRequiredMastery = true;
        PartySpellSystem::castSpell(party, worldRuntime, gameData.spellTable, request);
        std::vector<size_t> actors;

        for (const auto &applied : worldRuntime.appliedSpellRequests())
        {
            actors.push_back(applied.actorIndex);
        }

        return actors;
    };

    CHECK(frightened(5120.0f) == std::vector<size_t>{0, 1});
    CHECK(frightened(3800.0f) == std::vector<size_t>{0});
}
