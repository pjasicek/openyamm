#include "game/party/SpellSchool.h"

#include "game/party/SkillData.h"
#include "game/party/SpellIds.h"

#include <algorithm>
#include <unordered_map>

namespace OpenYAMM::Game
{
uint32_t spellTierSlot(uint32_t spellId)
{
    switch (spellIdFromValue(spellId))
    {
        case SpellId::RingOfFire: return spellIdValue(SpellId::Haste);
        case SpellId::FireBlast: return spellIdValue(SpellId::FireSpike);
        case SpellId::SpiritArrow: return spellIdValue(SpellId::DetectLife);
        case SpellId::GuardianAngel: return spellIdValue(SpellId::Bless);
        case SpellId::CreateFood: return spellIdValue(SpellId::DestroyUndead);
        case SpellId::FingerOfDeath: return spellIdValue(SpellId::DarkGrasp);
        case SpellId::MoonRay: return spellIdValue(SpellId::DragonBreath);
        default: return spellId;
    }
}

std::vector<uint32_t> schoolSpellIds(uint32_t first, uint32_t last)
{
    std::vector<uint32_t> result;
    for (uint32_t id = first; id <= last; ++id)
    {
        result.push_back(id);
    }

    for (uint32_t id = spellIdValue(SpellId::RingOfFire); id <= spellIdValue(SpellId::MoonRay); ++id)
    {
        const uint32_t slot = spellTierSlot(id);
        if (slot >= first && slot <= last)
        {
            result.push_back(id);
        }
    }
    return result;
}

std::optional<std::string> resolveMagicSkillName(uint32_t spellId)
{
    spellId = spellTierSlot(spellId);
    if (spellIdInRange(spellId, SpellId::TorchLight, SpellId::Incinerate))
    {
        return "FireMagic";
    }

    if (spellIdInRange(spellId, SpellId::WizardEye, SpellId::Starburst))
    {
        return "AirMagic";
    }

    if (spellIdInRange(spellId, SpellId::Awaken, SpellId::LloydsBeacon))
    {
        return "WaterMagic";
    }

    if (spellIdInRange(spellId, SpellId::Stun, SpellId::MassDistortion))
    {
        return "EarthMagic";
    }

    if (spellIdInRange(spellId, SpellId::DetectLife, SpellId::Resurrection))
    {
        return "SpiritMagic";
    }

    if (spellIdInRange(spellId, SpellId::Telepathy, SpellId::Enslave))
    {
        return "MindMagic";
    }

    if (spellIdInRange(spellId, SpellId::CureWeakness, SpellId::PowerCure))
    {
        return "BodyMagic";
    }

    if (spellIdInRange(spellId, SpellId::LightBolt, SpellId::DivineIntervention))
    {
        return "LightMagic";
    }

    if (spellIdInRange(spellId, SpellId::Reanimate, SpellId::SoulDrinker))
    {
        return "DarkMagic";
    }

    if (spellIdInRange(spellId, SpellId::ArcaneMagicArrow, SpellId::ArcaneTimeStop))
    {
        return "ArcaneMagic";
    }

    if (isSummoningSpell(spellId))
    {
        return "Summoning";
    }

    if (spellIdInRange(spellId, SpellId::FuryCleave, SpellId::FuryFrenzy)
        || spellIdInRange(spellId, SpellId::FuryTerrify, SpellId::FuryWhirlwind))
    {
        return "Fury";
    }

    if (spellIdInRange(spellId, SpellId::RunesThunderRune, SpellId::RunesThunderclap))
    {
        return "Runes";
    }

    if (spellIdInRange(spellId, SpellId::KreeganEmberLight, SpellId::KreeganAnnihilate))
    {
        return "Hellfire";
    }

    if (spellIdInRange(spellId, SpellId::KreeganHiveEye, SpellId::KreeganStarfall))
    {
        return "Void";
    }

    if (spellIdInRange(spellId, SpellId::KreeganMend, SpellId::KreeganRehatch))
    {
        return "Brood";
    }

    if (spellIdInRange(spellId, SpellId::KreeganMindLash, SpellId::KreeganQueensMercy))
    {
        return "Dominion";
    }

    if (spellIdInRange(spellId, SpellId::Glamour, SpellId::DarkfireBolt))
    {
        return "DarkElfAbility";
    }

    if (spellIdInRange(spellId, SpellId::Lifedrain, SpellId::Mistform))
    {
        return "VampireAbility";
    }

    if (spellIdInRange(spellId, SpellId::Fear, SpellId::WingBuffet))
    {
        return "DragonAbility";
    }

    return std::nullopt;
}

std::optional<std::pair<uint32_t, uint32_t>> spellIdRangeForMagicSkill(const std::string &skillName)
{
    const std::string canonicalSkillNameValue = canonicalSkillName(skillName);

    if (canonicalSkillNameValue == "FireMagic")
    {
        return {{spellIdValue(SpellId::TorchLight), spellIdValue(SpellId::Incinerate)}};
    }

    if (canonicalSkillNameValue == "AirMagic")
    {
        return {{spellIdValue(SpellId::WizardEye), spellIdValue(SpellId::Starburst)}};
    }

    if (canonicalSkillNameValue == "WaterMagic")
    {
        return {{spellIdValue(SpellId::Awaken), spellIdValue(SpellId::LloydsBeacon)}};
    }

    if (canonicalSkillNameValue == "EarthMagic")
    {
        return {{spellIdValue(SpellId::Stun), spellIdValue(SpellId::MassDistortion)}};
    }

    if (canonicalSkillNameValue == "SpiritMagic")
    {
        return {{spellIdValue(SpellId::DetectLife), spellIdValue(SpellId::Resurrection)}};
    }

    if (canonicalSkillNameValue == "MindMagic")
    {
        return {{spellIdValue(SpellId::Telepathy), spellIdValue(SpellId::Enslave)}};
    }

    if (canonicalSkillNameValue == "BodyMagic")
    {
        return {{spellIdValue(SpellId::CureWeakness), spellIdValue(SpellId::PowerCure)}};
    }

    if (canonicalSkillNameValue == "LightMagic")
    {
        return {{spellIdValue(SpellId::LightBolt), spellIdValue(SpellId::DivineIntervention)}};
    }

    if (canonicalSkillNameValue == "DarkMagic")
    {
        return {{spellIdValue(SpellId::Reanimate), spellIdValue(SpellId::SoulDrinker)}};
    }

    if (canonicalSkillNameValue == "ArcaneMagic")
    {
        return {{spellIdValue(SpellId::ArcaneMagicArrow), spellIdValue(SpellId::ArcaneTimeStop)}};
    }

    if (canonicalSkillNameValue == "Summoning")
    {
        return {{spellIdValue(SpellId::SummonBeast), spellIdValue(SpellId::SummonGreaterSummoning)}};
    }

    if (canonicalSkillNameValue == "Fury")
    {
        return {{spellIdValue(SpellId::FuryCleave), spellIdValue(SpellId::FuryFrenzy)}};
    }

    if (canonicalSkillNameValue == "Runes")
    {
        return {{spellIdValue(SpellId::RunesThunderRune), spellIdValue(SpellId::RunesThunderclap)}};
    }

    if (canonicalSkillNameValue == "Hellfire")
    {
        return {{spellIdValue(SpellId::KreeganEmberLight), spellIdValue(SpellId::KreeganAnnihilate)}};
    }

    if (canonicalSkillNameValue == "Void")
    {
        return {{spellIdValue(SpellId::KreeganHiveEye), spellIdValue(SpellId::KreeganStarfall)}};
    }

    if (canonicalSkillNameValue == "Brood")
    {
        return {{spellIdValue(SpellId::KreeganMend), spellIdValue(SpellId::KreeganRehatch)}};
    }

    if (canonicalSkillNameValue == "Dominion")
    {
        return {{spellIdValue(SpellId::KreeganMindLash), spellIdValue(SpellId::KreeganQueensMercy)}};
    }

    if (canonicalSkillNameValue == "DarkElfAbility")
    {
        return {{spellIdValue(SpellId::Glamour), spellIdValue(SpellId::DarkfireBolt)}};
    }

    if (canonicalSkillNameValue == "VampireAbility")
    {
        return {{spellIdValue(SpellId::Lifedrain), spellIdValue(SpellId::Mistform)}};
    }

    if (canonicalSkillNameValue == "DragonAbility")
    {
        return {{spellIdValue(SpellId::Fear), spellIdValue(SpellId::WingBuffet)}};
    }

    return std::nullopt;
}

bool isSummoningSpell(uint32_t spellId)
{
    return spellIdInRange(spellId, SpellId::SummonBeast, SpellId::SummonGreaterSummoning);
}

bool isSummonerPetSpell(uint32_t spellId)
{
    return isSpellId(spellId, SpellId::SummonBeast) || isSpellId(spellId, SpellId::SummonFiend);
}

std::optional<SkillMastery> summoningSpellMastery(uint32_t spellId)
{
    if (!isSummoningSpell(spellId))
    {
        return std::nullopt;
    }

    const uint32_t level = spellId - spellIdValue(SpellId::SummonBeast) + 1;

    if (level <= 3)
    {
        return SkillMastery::Normal;
    }

    if (level <= 6)
    {
        return SkillMastery::Expert;
    }

    return level <= 10 ? SkillMastery::Master : SkillMastery::Grandmaster;
}

std::vector<uint32_t> summoningSpellsKnownAt(SkillMastery mastery)
{
    std::vector<uint32_t> spellIds;

    for (uint32_t spellId = spellIdValue(SpellId::SummonBeast);
         spellId <= spellIdValue(SpellId::SummonGreaterSummoning);
         ++spellId)
    {
        if (mastery != SkillMastery::None && mastery >= *summoningSpellMastery(spellId))
        {
            spellIds.push_back(spellId);
        }
    }

    return spellIds;
}

bool isClassAbilitySpell(uint32_t spellId)
{
    return spellIdInRange(spellId, SpellId::FuryCleave, SpellId::FuryWhirlwind);
}

const std::vector<uint32_t> &classAbilitySpellIds()
{
    static const std::vector<uint32_t> Ids = []()
    {
        std::vector<uint32_t> ids;

        for (uint32_t spellId = spellIdValue(SpellId::FuryCleave); spellId <= spellIdValue(SpellId::FuryWhirlwind);
             ++spellId)
        {
            ids.push_back(spellId);
        }

        return ids;
    }();
    return Ids;
}

uint32_t classAbilityPageSlotSpell(uint32_t spellId)
{
    if (isSpellId(spellId, SpellId::FuryTerrify))
    {
        return spellIdValue(SpellId::FuryCleave);
    }

    if (isSpellId(spellId, SpellId::FuryWhirlwind))
    {
        return spellIdValue(SpellId::FuryFrenzy);
    }

    return spellId;
}

std::optional<SkillMastery> classAbilitySpellMastery(uint32_t spellId)
{
    if (!isClassAbilitySpell(spellId))
    {
        return std::nullopt;
    }

    // One ability a mastery step: the first of a page at Novice, the second at Expert, the third at Master; a solo
    // page's ability at the step of the one whose place it takes.
    const uint32_t slot = classAbilityPageSlotSpell(spellId);
    const uint32_t first = slot <= spellIdValue(SpellId::FuryFrenzy) ? spellIdValue(SpellId::FuryCleave)
                                                                     : spellIdValue(SpellId::RunesThunderRune);
    return SkillMastery(int(SkillMastery::Normal) + int(slot - first));
}

std::optional<MasteryKnownSpell> masteryKnownSpell(uint32_t spellId)
{
    if (const std::optional<SkillMastery> mastery = summoningSpellMastery(spellId))
    {
        return MasteryKnownSpell{.skillName = "Summoning", .mastery = *mastery};
    }

    if (const std::optional<SkillMastery> mastery = classAbilitySpellMastery(spellId))
    {
        return MasteryKnownSpell{.skillName = *resolveMagicSkillName(spellId), .mastery = *mastery};
    }

    return std::nullopt;
}

namespace
{
// castsAsSpellId's map, set by each data load from spells.txt's Casts As column (registerCastsAsSpells).
std::unordered_map<uint32_t, uint32_t> CastsAsSpells;
}

void registerCastsAsSpells(std::unordered_map<uint32_t, uint32_t> castsAs)
{
    CastsAsSpells = std::move(castsAs);
}

uint32_t castsAsSpellId(uint32_t spellId)
{
    const std::unordered_map<uint32_t, uint32_t>::const_iterator it = CastsAsSpells.find(spellId);
    return it != CastsAsSpells.end() ? it->second : spellId;
}

bool castsAsAnotherSpell(uint32_t spellId)
{
    return CastsAsSpells.contains(spellId);
}

std::vector<uint32_t> spellsCastingAs(uint32_t baseSpellId)
{
    std::vector<uint32_t> spells;

    for (const auto &[spellId, baseId] : CastsAsSpells)
    {
        if (baseId == baseSpellId)
        {
            spells.push_back(spellId);
        }
    }

    std::sort(spells.begin(), spells.end());
    return spells;
}

uint32_t spellLookFor(uint32_t mechanicSpellId, uint32_t lookSpellId)
{
    return lookSpellId != 0 && lookSpellId != mechanicSpellId && castsAsSpellId(lookSpellId) == mechanicSpellId
        ? lookSpellId : mechanicSpellId;
}
}
