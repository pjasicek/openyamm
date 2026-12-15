#include "game/rules/SpellRules.h"

#include "game/party/Party.h"
#include "game/party/SpellCooldowns.h"
#include "game/party/SpellIds.h"
#include "game/rules/ArcaneSpellRules.h"
#include "game/rules/BossAffixes.h"
#include "game/rules/CrowdControlDiminishing.h"
#include "game/rules/GameRules.h"
#include "game/tables/SpellTable.h"

#include <functional>
#include <random>

namespace OpenYAMM::Game
{
std::string SpellRules::spellName(const Character &, const SpellEntry &spell) const
{
    return spell.name;
}

std::optional<std::string> SpellRules::castRefusal(const Party &, size_t, uint32_t) const
{
    return std::nullopt;
}

std::optional<SkillMastery> SpellRules::classSpellMastery(const Character &, uint32_t) const
{
    return std::nullopt;
}

void SpellRules::afterCast(Party &, size_t, uint32_t, const SpellTable &, bool, bool) const
{
}

std::optional<bool> SpellRules::spellRotation(const Character &) const
{
    return std::nullopt;
}

std::optional<bool> SpellRules::toggleSpellRotation(Character &) const
{
    return std::nullopt;
}

int SpellRules::manaCost(const CharacterSpellCast &, int tableCost) const
{
    return tableCost;
}

int SpellRules::recoveryTicks(const CharacterSpellCast &, int tableTicks) const
{
    return tableTicks;
}

std::optional<int> SpellRules::healAmount(const CharacterSpellCast &) const
{
    return std::nullopt;
}

std::optional<AuraCastResult> SpellRules::castAura(Party &, size_t, uint32_t) const
{
    return std::nullopt;
}

void SpellRules::updateAuras(Party &, float) const
{
}

std::vector<LentAura> SpellRules::aurasToLend(const Party &) const
{
    return {};
}

void SpellRules::setLentAuras(const std::vector<LentAura> &) const
{
}

int SpellRules::reservedSpellPoints(const Party &, size_t) const
{
    return 0;
}

int SpellRules::reservedHitPoints(const Party &, size_t) const
{
    return 0;
}

void SpellRules::afterHeal(Party &, size_t, int, int, int, float &) const
{
}

SpellSplash SpellRules::spellSplash(uint32_t, SkillMastery) const
{
    return {};
}

bool SpellRules::ignoresCrowdControl(const ActorRulesetFacts &target) const
{
    return mawIgnoresCrowdControl(target);
}

bool SpellRules::castSourceBuff(Party &, uint32_t, BuffSource) const
{
    return false;
}

bool SpellRules::immolationRequiresSight() const
{
    return false;
}

std::optional<int> SpellRules::auraDamage(const Party &, uint32_t) const
{
    return std::nullopt;
}

std::optional<float> SpellRules::partyBuffSeconds(const Party &, uint32_t, uint32_t, SkillMastery, bool) const
{
    return std::nullopt;
}

bool SpellRules::keepsScroll(const Party &, uint32_t) const
{
    return false;
}

bool SpellRules::castsAsAura(const Party &, size_t, uint32_t) const
{
    return false;
}

bool SpellRules::shareLife(Party &, int) const
{
    return false;
}

void SpellRules::memberLeaving(Party &, size_t) const
{
}

std::optional<std::string> SpellRules::heldBuffText(const Party &, uint32_t) const
{
    return std::nullopt;
}

std::vector<uint32_t> SpellRules::heldAurasWithoutBuffSlot(const Party &) const
{
    return {};
}

std::optional<std::string> SpellRules::removeAllBuffs(Party &) const
{
    return std::nullopt;
}

std::optional<AuraReport> SpellRules::auraReport(const Party &) const
{
    return std::nullopt;
}

bool SpellRules::tabCyclesSpellbookSchools() const
{
    return false;
}

const SpellbookSkin *SpellRules::spellbookSkin(const Character &) const
{
    return nullptr;
}

bool SpellRules::sunrayWorksIndoors() const
{
    return false;
}

float SpellRules::spiritLashRadius(SkillMastery) const
{
    return 768.0f;
}

bool SpellRules::raiseDeadLiftsEradication(SkillMastery) const
{
    return true;
}

bool SpellRules::quickCastSpreadsDebuff(uint32_t) const
{
    return false;
}

size_t SpellRules::extraPermanentWisps(SkillMastery) const
{
    return 0;
}

bool SpellRules::protectionFromMagicRaisesResistances() const
{
    return true;
}

PetBuffs SpellRules::petBuffs(const Party &party, size_t memberIndex, int) const
{
    PetBuffs buffs;
    if (const PartyBuffState *pBuff = party.partyBuff(PartyBuffId::Heroism))
    {
        buffs.meleeDamage += pBuff->power;
    }
    for (CharacterBuffId id : {CharacterBuffId::Heroism, CharacterBuffId::Hammerhands})
    {
        if (const CharacterBuffState *pBuff = party.characterBuff(memberIndex, id))
        {
            buffs.meleeDamage += pBuff->power;
        }
    }
    if (party.partyBuff(PartyBuffId::Haste) || party.characterBuff(memberIndex, CharacterBuffId::Haste))
    {
        buffs.haste = 1.5f;
    }
    if (party.partyBuff(PartyBuffId::Shield) || party.characterBuff(memberIndex, CharacterBuffId::Shield))
    {
        buffs.missileDamageTaken = 0.5;
    }
    if (const CharacterBuffState *pBuff = party.characterBuff(memberIndex, CharacterBuffId::Regeneration))
    {
        // Spread the owner's five-minute tick across the pet's continuous regeneration.
        buffs.regeneration = 5.0 * std::max(1, pBuff->power) * GameSecondsPerCooldownSecond / 300.0;
    }
    return buffs;
}

bool SpellRules::fireSpikeReplacesOldest() const
{
    return false;
}

SpellTooltipText SpellRules::spellTooltip(const Party &, const Character &caster, const SpellEntry &spell) const
{
    SpellTooltipText text;
    text.name = spellName(caster, spell);
    text.description = spell.description;
    text.masteryLines = {spell.normalText, spell.expertText, spell.masterText, spell.grandmasterText};
    return text;
}

std::optional<float> SpellRules::crowdControlSeconds(const CrowdControlCast &cast) const
{
    if (cast.pTargetFacts != nullptr && ignoresCrowdControl(*cast.pTargetFacts))
    {
        return 0.0f;
    }

    // A boss-modifier monster: MAW's durations and diminishing returns.
    if (cast.pBossHistory != nullptr)
    {
        static thread_local std::mt19937 rng(std::random_device{}());
        return bossCrowdControlSeconds(cast, rng);
    }

    // The Arcane spells' Standard holds, through diminishing returns where the world keeps a history.
    if (const std::optional<ArcaneSpell::CrowdControl> arcane =
            ArcaneSpell::standardCrowdControl(cast.spellId, cast.mastery, cast.skillLevel))
    {
        return cast.pHistory != nullptr
            ? float(cast.pHistory->apply(cast.targetKey, arcane->group, cast.nowSeconds, arcane->seconds, cast.boss))
            : arcane->seconds;
    }

    return std::nullopt;
}

float SpellRules::classAbilityHoldSeconds(const CrowdControlCast &cast, float seconds, int group) const
{
    (void)group;
    return cast.pTargetFacts != nullptr && ignoresCrowdControl(*cast.pTargetFacts) ? seconds * 0.5f : seconds;
}

std::optional<float> SpellRules::classAbilityInterruptCooldown(
    const CrowdControlCast &cast, float standardCooldownSeconds, float mawSeconds) const
{
    (void)cast;
    (void)mawSeconds;
    return standardCooldownSeconds;
}

int SpellRules::powerDrawRefundCap(int manaCost) const
{
    (void)manaCost;
    return ArcaneSpell::PowerDrawStandardRefundCap;
}

const SpellRules &standardSpellRules()
{
    static const SpellRules Rules;
    return Rules;
}

std::optional<float> partyCrowdControlSeconds(
    const Party *pParty,
    uint32_t casterIndex,
    uint32_t spellId,
    uint32_t skillLevel,
    SkillMastery mastery,
    int resistance,
    const ActorRulesetFacts &targetFacts,
    int targetTableLevel,
    bool targetUndead,
    const std::string &mapName,
    size_t actorIndex,
    double gameMinutes,
    CrowdControlDiminishingReturns *pBossHistory,
    CrowdControlDiminishingReturns *pHistory)
{
    if (!targetUndead && (spellId == spellIdValue(SpellId::TurnUndead) || spellId == spellIdValue(SpellId::ControlUndead)))
    {
        return std::nullopt;
    }

    CrowdControlCast cast;
    cast.spellId = spellId;
    cast.mastery = mastery;
    cast.skillLevel = skillLevel;
    cast.pCaster = pParty != nullptr ? pParty->member(casterIndex) : nullptr;
    cast.resistance = resistance;
    cast.targetLevel = targetFacts.level > 0 ? targetFacts.level : targetTableLevel;
    cast.tableLevel = targetTableLevel;
    cast.boss = targetFacts.bossAffix != 0;
    cast.pTargetFacts = &targetFacts;
    cast.targetKey = mapActorKey(mapName, actorIndex);
    cast.partySize = pParty != nullptr ? pParty->members().size() : 1;
    // A game minute is two real seconds.
    cast.nowSeconds = gameMinutes * 2.0;
    cast.pBossHistory = pBossHistory;
    cast.pHistory = pHistory;
    return gameRulesFor(pParty).spells.crowdControlSeconds(cast);
}
}
