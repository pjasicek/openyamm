#include "game/items/InventoryItemUseRuntime.h"
#include "engine/Localization.h"

#include "game/gameplay/GameMechanics.h"
#include "game/items/PotionUpkeep.h"
#include "game/tables/ItemTable.h"
#include "game/tables/MergedBaseTables.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/rules/GameRules.h"

#include <algorithm>
#include <cctype>
#include <cmath>
#include <random>
#include <sstream>

namespace OpenYAMM::Game
{
namespace
{
constexpr int MinutesPerDay = 24 * 60;
constexpr int DaysPerMonth = 28;
constexpr uint32_t GreenAppleItemId = 655;
constexpr uint32_t HorseshoeItemId = 656;
// A spell scroll casts at skill 7, Master, as in MMerge (ExtraEvents.lua PlayerCastSpell; the original games used 5).
constexpr uint32_t ScrollSpellSkillLevel = 7;
constexpr uint32_t DeckOfFateItemId = 2067;
// MM7's Genie Lamp and MM6's Magic Lamp.
constexpr uint32_t GenieLampItemId = 1418;
constexpr uint32_t MagicLampItemId = 2103;
constexpr uint32_t ExtraPotionPlayerBitBase = 200000;

std::string lowerAscii(std::string value)
{
    std::transform(
        value.begin(),
        value.end(),
        value.begin(),
        [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
    return value;
}

bool itemNameEquals(const ItemDefinition &itemDefinition, const std::string &name)
{
    return lowerAscii(itemDefinition.name) == lowerAscii(name);
}

bool itemNameContains(const ItemDefinition &itemDefinition, const std::string &text)
{
    return lowerAscii(itemDefinition.name).find(lowerAscii(text)) != std::string::npos;
}

std::vector<std::string> pipeSeparatedSkills(const std::string &value)
{
    std::vector<std::string> result;
    size_t begin = 0;

    while (begin <= value.size())
    {
        const size_t end = value.find('|', begin);
        const std::string canonicalName = canonicalSkillName(value.substr(begin, end - begin));

        if (!canonicalName.empty()
            && std::find(result.begin(), result.end(), canonicalName) == result.end())
        {
            result.push_back(canonicalName);
        }

        if (end == std::string::npos)
        {
            break;
        }

        begin = end + 1;
    }

    return result;
}

int totalDaysFromGameMinutes(float gameMinutes)
{
    const int totalMinutes = std::max(0, static_cast<int>(std::floor(gameMinutes)));
    return totalMinutes / MinutesPerDay;
}

int monthIndexFromGameMinutes(float gameMinutes)
{
    return (totalDaysFromGameMinutes(gameMinutes) / DaysPerMonth) % 12;
}

int monthWeekFromGameMinutes(float gameMinutes)
{
    return (totalDaysFromGameMinutes(gameMinutes) % DaysPerMonth) / 7;
}

int dayOfMonthFromGameMinutes(float gameMinutes)
{
    return 1 + totalDaysFromGameMinutes(gameMinutes) % DaysPerMonth;
}

std::optional<uint32_t> tryParseSpellId(const ItemDefinition &itemDefinition)
{
    if (itemDefinition.mod1.size() < 2
        || (itemDefinition.mod1[0] != 'S' && itemDefinition.mod1[0] != 's'))
    {
        return std::nullopt;
    }

    for (size_t index = 1; index < itemDefinition.mod1.size(); ++index)
    {
        if (!std::isdigit(static_cast<unsigned char>(itemDefinition.mod1[index])))
        {
            return std::nullopt;
        }
    }

    try
    {
        return static_cast<uint32_t>(std::stoul(itemDefinition.mod1.substr(1)));
    }
    catch (...)
    {
        return std::nullopt;
    }
}

int maxSpellPointsForMember(const Character &member)
{
    return Party::effectiveMaximumSpellPoints(member);
}

bool restoreSpellPoints(Character &member, int amount)
{
    if (amount <= 0)
    {
        return false;
    }

    const int previousSpellPoints = member.spellPoints;
    member.spellPoints = std::clamp(member.spellPoints + amount, 0, maxSpellPointsForMember(member));
    return member.spellPoints > previousSpellPoints;
}

// What a cure-all potion (Divine Cure) clears.
constexpr std::array<CharacterCondition, 14> RestorableConditions = {
    CharacterCondition::Cursed,
    CharacterCondition::Weak,
    CharacterCondition::Asleep,
    CharacterCondition::Fear,
    CharacterCondition::Drunk,
    CharacterCondition::Insane,
    CharacterCondition::PoisonWeak,
    CharacterCondition::DiseaseWeak,
    CharacterCondition::PoisonMedium,
    CharacterCondition::DiseaseMedium,
    CharacterCondition::PoisonSevere,
    CharacterCondition::DiseaseSevere,
    CharacterCondition::Paralyzed,
    CharacterCondition::Zombie,
};

bool clearAllRestorableConditions(Party &party, size_t memberIndex)
{
    bool changed = false;

    for (CharacterCondition condition : RestorableConditions)
    {
        changed = party.clearMemberCondition(memberIndex, condition) || changed;
    }

    return changed;
}

bool markExtraPotionUsed(Character &member, uint32_t itemId)
{
    const uint32_t bit = ExtraPotionPlayerBitBase + itemId;

    if (member.playerBits.contains(bit))
    {
        return false;
    }

    member.playerBits.insert(bit);
    return true;
}

// MM8 keeps a buff that would outlast the potion's.
void applyPotionBuff(
    Party &party,
    size_t memberIndex,
    CharacterBuffId buffId,
    float durationSeconds,
    int buffPower)
{
    const CharacterBuffState *pActiveBuff = party.characterBuff(memberIndex, buffId);

    if (pActiveBuff != nullptr && pActiveBuff->remainingSeconds >= durationSeconds)
    {
        return;
    }

    party.applyCharacterBuff(
        memberIndex,
        buffId,
        durationSeconds,
        buffPower,
        0,
        0,
        SkillMastery::Master,
        static_cast<uint32_t>(memberIndex));
}

void decreaseBaseStat(uint32_t &stat, uint32_t amount)
{
    stat = stat > amount ? stat - amount : 0;
}

void addPotionStat(Character &member, PotionStat stat, int amount, bool intoBonus)
{
    uint32_t *pBase = nullptr;
    int *pBonus = nullptr;

    switch (stat)
    {
        case PotionStat::Might:
            pBase = &member.might;
            pBonus = &member.permanentBonuses.might;
            break;
        case PotionStat::Intellect:
            pBase = &member.intellect;
            pBonus = &member.permanentBonuses.intellect;
            break;
        case PotionStat::Personality:
            pBase = &member.personality;
            pBonus = &member.permanentBonuses.personality;
            break;
        case PotionStat::Endurance:
            pBase = &member.endurance;
            pBonus = &member.permanentBonuses.endurance;
            break;
        case PotionStat::Accuracy:
            pBase = &member.accuracy;
            pBonus = &member.permanentBonuses.accuracy;
            break;
        case PotionStat::Speed:
            pBase = &member.speed;
            pBonus = &member.permanentBonuses.speed;
            break;
        case PotionStat::Luck:
            pBase = &member.luck;
            pBonus = &member.permanentBonuses.luck;
            break;
    }

    if (intoBonus)
    {
        *pBonus += amount;
    }
    else if (amount >= 0)
    {
        *pBase += static_cast<uint32_t>(amount);
    }
    else
    {
        decreaseBaseStat(*pBase, static_cast<uint32_t>(-amount));
    }
}

int &potionResistance(Character &member, PotionResistance resistance)
{
    switch (resistance)
    {
        case PotionResistance::Fire:
            return member.baseResistances.fire;
        case PotionResistance::Air:
            return member.baseResistances.air;
        case PotionResistance::Water:
            return member.baseResistances.water;
        case PotionResistance::Earth:
            return member.baseResistances.earth;
        case PotionResistance::Mind:
            return member.baseResistances.mind;
        case PotionResistance::Body:
        default:
            return member.baseResistances.body;
    }
}

// Sets a timed potion effect, replacing one of the same kind and key (a new drink restarts it at its own strength).
void setTimedPotionEffect(Character &member, TimedPotionEffect::Kind kind, uint32_t key, int amount, float seconds)
{
    std::erase_if(
        member.rulesetState.potionEffects,
        [kind, key](const TimedPotionEffect &effect)
        {
            return effect.kind == kind && effect.key == key;
        });
    member.rulesetState.potionEffects.push_back({kind, key, amount, seconds});
}

// The step a best-step potion reaches at this power (MAW's black potions: one step per 50 power).
int potionStep(const PotionDefinition &potion, int power)
{
    for (const PotionEffect &effect : potion.effects)
    {
        if (effect.limit == PotionLimit::BestStep && effect.amount.divisor > 0)
        {
            return power / effect.amount.divisor;
        }
    }

    return 0;
}

// How much a best-step effect adds over the step the character reached before.
int bestStepGain(const PotionEffect &effect, int step, int bestStep)
{
    const int divisor = std::max(1, effect.amount.divisor);
    return effect.amount.evaluate(step * divisor) - effect.amount.evaluate(bestStep * divisor);
}

enum class PotionDrinkOutcome : uint8_t
{
    Drunk,
    // A once-per-character potion the character drank before, or a best-step potion that does not beat their best.
    NoBenefit,
};

// Drinks a potion defined in potion_effects.yml at `power` (already capped). Nothing changes on NoBenefit.
PotionDrinkOutcome applyPotionEffects(
    Party &party,
    size_t memberIndex,
    Character &member,
    const PotionDefinition &potion,
    float durationSeconds,
    int power,
    const PotionRules &potionRules)
{
    const int step = potionStep(potion, power);
    const auto bestStep = member.rulesetState.potionSteps.find(potion.itemId);
    const int previousStep = bestStep != member.rulesetState.potionSteps.end() ? bestStep->second : 0;
    const bool hasBestStep = std::any_of(
        potion.effects.begin(),
        potion.effects.end(),
        [](const PotionEffect &effect)
        {
            return effect.limit == PotionLimit::BestStep;
        });

    if (hasBestStep && step <= previousStep)
    {
        return PotionDrinkOutcome::NoBenefit;
    }

    if (potion.oncePerCharacter && !markExtraPotionUsed(member, potion.itemId))
    {
        return PotionDrinkOutcome::NoBenefit;
    }

    for (const PotionEffect &effect : potion.effects)
    {
        const int amount = effect.limit == PotionLimit::BestStep
            ? bestStepGain(effect, step, previousStep)
            : effect.amount.evaluate(power, potionRules.estimatedPool(effect.amount.pool, power));

        switch (effect.kind)
        {
            case PotionEffectKind::Restore:
                if (effect.pool == PotionPool::HitPoints)
                {
                    party.healMember(memberIndex, amount);
                }
                else
                {
                    restoreSpellPoints(member, amount);
                }
                break;
            case PotionEffectKind::Cure:
                for (CharacterCondition condition : effect.conditions)
                {
                    party.clearMemberCondition(memberIndex, condition);
                }
                break;
            case PotionEffectKind::CureAllRestorable:
                clearAllRestorableConditions(party, memberIndex);
                break;
            case PotionEffectKind::Buff:
                if (effect.conditions.empty()
                    || !member.conditions.test(static_cast<size_t>(effect.conditions.front())))
                {
                    applyPotionBuff(party, memberIndex, effect.buffId, durationSeconds, amount);
                }
                break;
            case PotionEffectKind::PartyBuff:
                party.applyPartyBuff(
                    effect.partyBuffId,
                    durationSeconds,
                    amount,
                    0,
                    static_cast<uint32_t>(effect.partyBuffSkillLevel),
                    effect.partyBuffMastery,
                    static_cast<uint32_t>(memberIndex));
                break;
            case PotionEffectKind::PermanentStat:
                for (PotionStat stat : effect.stats)
                {
                    addPotionStat(member, stat, amount, effect.intoBonus);
                }
                break;
            case PotionEffectKind::PermanentResistance:
                for (PotionResistance resistance : effect.resistances)
                {
                    potionResistance(member, resistance) += amount;
                }
                break;
            case PotionEffectKind::Age:
                if (effect.setYears > 0)
                {
                    member.birthYear = uint32_t(std::max(0, CharacterAgeReferenceYear - effect.setYears));
                    member.ageModifier = 0;
                }
                else if (!effect.younger)
                {
                    member.ageModifier += amount;
                }
                else if (effect.clearMagicAgeFirst && member.ageModifier > 0)
                {
                    member.ageModifier = 0;
                }
                else
                {
                    member.ageModifier -= std::max(1, amount);
                }
                break;
            case PotionEffectKind::LevelModifier:
                member.levelModifier += amount;
                break;
            case PotionEffectKind::Immunity:
                for (CharacterCondition condition : effect.conditions)
                {
                    setTimedPotionEffect(
                        member, TimedPotionEffect::Kind::Immunity, uint32_t(condition), 1, durationSeconds);
                }
                break;
            case PotionEffectKind::AuraBuff:
                setTimedPotionEffect(member, TimedPotionEffect::Kind::Aura, effect.spellId, power, durationSeconds);
                break;
            case PotionEffectKind::SkillBonus:
                setTimedPotionEffect(
                    member,
                    TimedPotionEffect::Kind::SkillBonus,
                    skillIdForSkillName(effect.skillName).value_or(0),
                    amount,
                    durationSeconds);
                break;
            case PotionEffectKind::Regeneration:
                setTimedPotionEffect(member, TimedPotionEffect::Kind::Regeneration, 0, amount, durationSeconds);
                break;
            case PotionEffectKind::SkillPoints:
                member.skillPoints += uint32_t(std::max(0, amount));
                break;
        }
    }

    if (hasBestStep)
    {
        member.rulesetState.potionSteps[potion.itemId] = step;
    }

    party.rebuildMagicalBonusesFromBuffs();
    return PotionDrinkOutcome::Drunk;
}

// Who pays a potion's recovery: the drinker when ready (MAW; not when the active member pays, as in the original
// games), else the active member, else the first ready one.
std::optional<size_t> potionRecoveryPayer(const Party &party, size_t drinkerIndex, bool activeMemberPays)
{
    const auto ready = [&party](size_t memberIndex)
    {
        const Character *pMember = party.member(memberIndex);
        return pMember != nullptr && GameMechanics::canTakeGameplayAction(*pMember);
    };

    if (!activeMemberPays && ready(drinkerIndex))
    {
        return drinkerIndex;
    }

    if (ready(party.activeMemberIndex()))
    {
        return party.activeMemberIndex();
    }

    for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
    {
        if (ready(memberIndex))
        {
            return memberIndex;
        }
    }

    return std::nullopt;
}

std::optional<CharacterCondition> majorCondition(const Character &member)
{
    constexpr CharacterCondition conditions[] = {
        CharacterCondition::Eradicated,
        CharacterCondition::Petrified,
        CharacterCondition::Dead,
        CharacterCondition::Unconscious,
        CharacterCondition::Paralyzed,
        CharacterCondition::Asleep,
        CharacterCondition::Insane,
        CharacterCondition::Fear,
        CharacterCondition::DiseaseSevere,
        CharacterCondition::DiseaseMedium,
        CharacterCondition::DiseaseWeak,
        CharacterCondition::PoisonSevere,
        CharacterCondition::PoisonMedium,
        CharacterCondition::PoisonWeak,
        CharacterCondition::Weak,
        CharacterCondition::Cursed,
        CharacterCondition::Drunk,
    };

    for (CharacterCondition condition : conditions)
    {
        if (member.conditions.test(static_cast<size_t>(condition)))
        {
            return condition;
        }
    }

    if (member.health <= 0)
    {
        return CharacterCondition::Unconscious;
    }

    return std::nullopt;
}

std::string conditionDisplayName(CharacterCondition condition)
{
    switch (condition)
    {
        case CharacterCondition::Cursed:
            return "Cursed";
        case CharacterCondition::Weak:
            return "Weak";
        case CharacterCondition::Asleep:
            return "Asleep";
        case CharacterCondition::Fear:
            return "Afraid";
        case CharacterCondition::Drunk:
            return "Drunk";
        case CharacterCondition::Insane:
            return "Insane";
        case CharacterCondition::PoisonWeak:
        case CharacterCondition::PoisonMedium:
        case CharacterCondition::PoisonSevere:
            return "Poisoned";
        case CharacterCondition::DiseaseWeak:
        case CharacterCondition::DiseaseMedium:
        case CharacterCondition::DiseaseSevere:
            return "Diseased";
        case CharacterCondition::Paralyzed:
            return "Paralyzed";
        case CharacterCondition::Unconscious:
            return "Unconscious";
        case CharacterCondition::Dead:
            return "Dead";
        case CharacterCondition::Petrified:
            return "Petrified";
        case CharacterCondition::Eradicated:
            return "Eradicated";
        case CharacterCondition::Zombie:
            return "Zombie";
        case CharacterCondition::Count:
            break;
    }

    return {};
}

bool canUseSpellItem(const Character &member)
{
    const std::optional<CharacterCondition> condition = majorCondition(member);
    return !condition.has_value()
        || (*condition != CharacterCondition::Asleep
            && *condition != CharacterCondition::Paralyzed
            && *condition != CharacterCondition::Unconscious
            && *condition != CharacterCondition::Dead
            && *condition != CharacterCondition::Petrified
            && *condition != CharacterCondition::Eradicated);
}

std::string inactiveCharacterStatusText(const Character &member)
{
    const std::optional<CharacterCondition> condition = majorCondition(member);

    if (condition)
    {
        return Engine::tr("That player is {condition}",
            {{"condition", Engine::localize(conditionDisplayName(*condition))}});
    }

    return Engine::tr("That player is not active");
}

std::string itemDisplayNameForStatus(const ItemDefinition &itemDefinition)
{
    return itemDefinition.name.empty()
        ? Engine::tr("Item")
        : Engine::localizeRecord(itemDefinition.name, "item", itemDefinition.itemId, "name");
}

std::string itemCannotBeUsedStatusText(const ItemDefinition &itemDefinition)
{
    return Engine::tr("{item} can not be used that way", {{"item", itemDisplayNameForStatus(itemDefinition)}});
}

bool isFoodItem(const InventoryItem &item, const ItemDefinition &itemDefinition)
{
    // Whole names only: "Labyrinth Grapple" is a polearm, not an apple.
    return item.objectDescriptionId == GreenAppleItemId
        || itemNameEquals(itemDefinition, "apple")
        || itemNameEquals(itemDefinition, "red apple")
        || itemNameEquals(itemDefinition, "green apple")
        || itemNameEquals(itemDefinition, "tobersk fruit");
}

std::optional<SoundId> instrumentSoundId(const ItemDefinition &itemDefinition)
{
    // The instruments of MM6-MM8.
    switch (itemDefinition.itemId)
    {
        case 634:  // Flute (MM8)
        case 2098: // Flute (MM6)
            return SoundId::Flute;
        case 1434: // Lute
            return SoundId::LuteGuitar;
        case 1435: // Faerie Pipes
            return SoundId::PanFlute;
        case 1436: // Gryphonheart's Trumpet
            return SoundId::Trumpet;
        case 2081: // Tanir's Bell
            return SoundId::Church;
        case 2082: // Temple Gong
            return SoundId::Gong;
        case 2095: // Chime of Harmony
            return SoundId::Chimes;
        case 2099: // Harp
            return SoundId::Harp;
        default:
            break;
    }

    // Other packages' instruments, by name. The flutes first: "flute" and "pan flute" contain "lute".
    if (itemNameContains(itemDefinition, "faerie pipes")
        || itemNameContains(itemDefinition, "pan flute")
        || itemNameContains(itemDefinition, "panflute"))
    {
        return SoundId::PanFlute;
    }

    if (itemNameEquals(itemDefinition, "flute"))
    {
        return SoundId::Flute;
    }

    if (itemNameContains(itemDefinition, "lute"))
    {
        return SoundId::LuteGuitar;
    }

    if (itemNameContains(itemDefinition, "trumpet"))
    {
        return SoundId::Trumpet;
    }

    return std::nullopt;
}

void addPermanentStatBonus(Character &member, int CharacterStatBonuses::*field, int value)
{
    member.permanentBonuses.*field += value;
}

void addPermanentResistanceBonus(Character &member, int CharacterResistanceSet::*field, int value)
{
    member.permanentBonuses.resistances.*field += value;
}

std::string applyGenieLampReward(Party &party, Character &member, size_t memberIndex, float gameMinutes)
{
    const int value = monthWeekFromGameMinutes(gameMinutes) + 1;

    switch (monthIndexFromGameMinutes(gameMinutes))
    {
        case 0:
            addPermanentStatBonus(member, &CharacterStatBonuses::might, value);
            return Engine::tr("+{value} Might Permanent", {{"value", int64_t(value)}});
        case 1:
            addPermanentStatBonus(member, &CharacterStatBonuses::intellect, value);
            return Engine::tr("+{value} Intellect Permanent", {{"value", int64_t(value)}});
        case 2:
            addPermanentStatBonus(member, &CharacterStatBonuses::personality, value);
            return Engine::tr("+{value} Personality Permanent", {{"value", int64_t(value)}});
        case 3:
            addPermanentStatBonus(member, &CharacterStatBonuses::endurance, value);
            return Engine::tr("+{value} Endurance Permanent", {{"value", int64_t(value)}});
        case 4:
            addPermanentStatBonus(member, &CharacterStatBonuses::accuracy, value);
            return Engine::tr("+{value} Accuracy Permanent", {{"value", int64_t(value)}});
        case 5:
            addPermanentStatBonus(member, &CharacterStatBonuses::speed, value);
            return Engine::tr("+{value} Speed Permanent", {{"value", int64_t(value)}});
        case 6:
            addPermanentStatBonus(member, &CharacterStatBonuses::luck, value);
            return Engine::tr("+{value} Luck Permanent", {{"value", int64_t(value)}});
        case 7:
        {
            const int gold = 1000 * value;
            party.addGold(gold, GoldReason::Other);
            return Engine::tr("+{value} Gold", {{"value", int64_t(gold)}});
        }
        case 8:
        {
            const int food = 5 * value;
            party.addFood(food);
            return Engine::tr("+{value} Food", {{"value", int64_t(food)}});
        }
        case 9:
            member.skillPoints += static_cast<uint32_t>(2 * value);
            return Engine::tr("+{value} Skill Points", {{"value", int64_t(2 * value)}});
        case 10:
            party.addExperienceToMember(memberIndex, 2500LL * value);
            return Engine::tr("+{value} Experience", {{"value", int64_t(2500 * value)}});
        case 11:
        {
            static thread_local std::mt19937 rng(std::random_device{}());
            const int resistanceIndex = std::uniform_int_distribution<int>(0, 5)(rng);

            switch (resistanceIndex)
            {
                case 0:
                    addPermanentResistanceBonus(member, &CharacterResistanceSet::fire, value);
                    return Engine::tr("+{value} Fire Permanent", {{"value", int64_t(value)}});
                case 1:
                    addPermanentResistanceBonus(member, &CharacterResistanceSet::air, value);
                    return Engine::tr("+{value} Air Permanent", {{"value", int64_t(value)}});
                case 2:
                    addPermanentResistanceBonus(member, &CharacterResistanceSet::water, value);
                    return Engine::tr("+{value} Water Permanent", {{"value", int64_t(value)}});
                case 3:
                    addPermanentResistanceBonus(member, &CharacterResistanceSet::earth, value);
                    return Engine::tr("+{value} Earth Permanent", {{"value", int64_t(value)}});
                case 4:
                    addPermanentResistanceBonus(member, &CharacterResistanceSet::mind, value);
                    return Engine::tr("+{value} Mind Permanent", {{"value", int64_t(value)}});
                default:
                    addPermanentResistanceBonus(member, &CharacterResistanceSet::body, value);
                    return Engine::tr("+{value} Body Permanent", {{"value", int64_t(value)}});
            }
        }
        default:
            break;
    }

    return {};
}

std::string applyDeckOfFateReward(Character &member, float gameMinutes)
{
    const int value = monthWeekFromGameMinutes(gameMinutes) + 1;

    switch (monthIndexFromGameMinutes(gameMinutes))
    {
        case 0:
            addPermanentStatBonus(member, &CharacterStatBonuses::might, value);
            return Engine::tr("+{value} Might!", {{"value", int64_t(value)}});
        case 1:
            addPermanentStatBonus(member, &CharacterStatBonuses::intellect, value);
            return Engine::tr("+{value} Intellect!", {{"value", int64_t(value)}});
        case 2:
            addPermanentStatBonus(member, &CharacterStatBonuses::personality, value);
            return Engine::tr("+{value} Personality!", {{"value", int64_t(value)}});
        case 3:
            addPermanentStatBonus(member, &CharacterStatBonuses::endurance, value);
            return Engine::tr("+{value} Endurance!", {{"value", int64_t(value)}});
        case 4:
            addPermanentStatBonus(member, &CharacterStatBonuses::accuracy, value);
            return Engine::tr("+{value} Accuracy!", {{"value", int64_t(value)}});
        case 5:
            addPermanentStatBonus(member, &CharacterStatBonuses::speed, value);
            return Engine::tr("+{value} Speed!", {{"value", int64_t(value)}});
        case 6:
            addPermanentStatBonus(member, &CharacterStatBonuses::luck, value);
            return Engine::tr("+{value} Luck!", {{"value", int64_t(value)}});
        case 7:
            addPermanentResistanceBonus(member, &CharacterResistanceSet::fire, value);
            return Engine::tr("+{value} Fire Resistance!", {{"value", int64_t(value)}});
        case 8:
            addPermanentResistanceBonus(member, &CharacterResistanceSet::air, value);
            return Engine::tr("+{value} Air Resistance!", {{"value", int64_t(value)}});
        case 9:
            addPermanentResistanceBonus(member, &CharacterResistanceSet::water, value);
            return Engine::tr("+{value} Water Resistance!", {{"value", int64_t(value)}});
        case 10:
            addPermanentResistanceBonus(member, &CharacterResistanceSet::earth, value);
            return Engine::tr("+{value} Earth Resistance!", {{"value", int64_t(value)}});
        case 11:
            addPermanentResistanceBonus(member, &CharacterResistanceSet::body, value);
            return Engine::tr("+{value} Body Resistance!", {{"value", int64_t(value)}});
        default:
            break;
    }

    return {};
}

InventoryItemUseResult makeFailure(
    InventoryItemUseAction action,
    const std::string &statusText,
    std::optional<SpeechId> speechId = std::nullopt)
{
    InventoryItemUseResult result = {};
    result.handled = true;
    result.action = action;
    result.statusText = statusText;
    result.speechId = speechId;
    return result;
}
}

SkillMastery InventoryItemUseRuntime::requiredMasteryForSpell(uint32_t spellId)
{
    // Standard lets novices learn Finger of Death. MAW keeps the Master requirement of its Dark Grasp slot.
    if (isSpellId(spellId, SpellId::FingerOfDeath) && &boundGameRules() == &standardGameRules())
    {
        return SkillMastery::Normal;
    }

    spellId = spellTierSlot(spellId);
    const std::optional<std::string> skillName = resolveMagicSkillName(spellId);

    if (!skillName)
    {
        return SkillMastery::None;
    }

    const std::optional<std::pair<uint32_t, uint32_t>> spellRange = spellIdRangeForMagicSkill(*skillName);

    if (!spellRange || spellId < spellRange->first || spellId > spellRange->second)
    {
        return SkillMastery::None;
    }

    const uint32_t spellCount = spellRange->second - spellRange->first + 1;

    if (spellCount < 11)
    {
        return SkillMastery::Normal;
    }

    const uint32_t spellOrdinal = spellId - spellRange->first + 1;

    if (spellOrdinal <= 4)
    {
        return SkillMastery::Normal;
    }

    if (spellOrdinal <= 7)
    {
        return SkillMastery::Expert;
    }

    if (spellOrdinal <= 10)
    {
        return SkillMastery::Master;
    }

    return SkillMastery::Grandmaster;
}

float InventoryItemUseRuntime::potionDurationSeconds(const Party &party, const PotionEffectTable &effects, int power)
{
    const float soloSeconds = party.soloRun() && !party.worldShared() ? effects.soloDurationSeconds() : 0.0f;

    if (effects.timedSecondsPerPower() > 0)
    {
        return std::max(effects.timedSecondsPerPower() * static_cast<float>(power), soloSeconds);
    }

    int bestGrandmasterSkill = 0;

    for (const Character &member : party.members())
    {
        const CharacterSkill *pAlchemy = member.findSkill("Alchemy");

        if (pAlchemy != nullptr && pAlchemy->mastery >= SkillMastery::Grandmaster)
        {
            bestGrandmasterSkill =
                std::max(bestGrandmasterSkill, static_cast<int>(pAlchemy->level) + member.skillBonus("Alchemy"));
        }
    }

    return std::max(effects.fixedDurationSeconds(), soloSeconds)
        + effects.grandmasterAlchemySecondsPerSkill() * static_cast<float>(bestGrandmasterSkill);
}

std::string InventoryItemUseRuntime::soloPotionDurationText(
    const Party &party,
    const PotionEffectTable &effects,
    const InventoryItem &item)
{
    const PotionDefinition *pPotion = effects.find(item.objectDescriptionId);

    if (!party.soloRun() || party.worldShared() || pPotion == nullptr || !PotionUpkeep::isUpkeepPotion(*pPotion)
        || effects.soloDurationSeconds() <= effects.fixedDurationSeconds())
    {
        return {};
    }

    const float hours = potionDurationSeconds(party, effects, PotionUpkeep::bottlePower(effects, item)) / 3600.0f;
    std::ostringstream text;
    text << std::round(hours * 10.0f) / 10.0f;
    return Engine::tr("In a solo game its effect lasts {hours} hours.", {{"hours", text.str()}});
}

bool InventoryItemUseRuntime::usedForGood(const InventoryItem &item, const ItemTable &itemTable)
{
    switch (classifyItemUse(item, itemTable))
    {
        case InventoryItemUseAction::UseHorseshoe:
        case InventoryItemUseAction::UseGenieLamp:
        case InventoryItemUseAction::UseDeckOfFate:
        case InventoryItemUseAction::GrantTechPoints:
        case InventoryItemUseAction::GrantSkillPoints:
            return true;

        default:
            return false;
    }
}

InventoryItemUseAction InventoryItemUseRuntime::classifyItemUse(
    const InventoryItem &item,
    const ItemTable &itemTable,
    const MergedPotionSettingTable *pPotionSettingTable,
    const MergedReagentSettingTable *pReagentSettingTable)
{
    const ItemDefinition *pItemDefinition = itemTable.get(item.objectDescriptionId);

    if (pItemDefinition == nullptr)
    {
        return InventoryItemUseAction::None;
    }

    if (lowerAscii(pItemDefinition->useAction) == "learnskill")
    {
        return InventoryItemUseAction::LearnSkill;
    }

    if (lowerAscii(pItemDefinition->useAction) == "readtext")
    {
        return InventoryItemUseAction::ReadMessageScroll;
    }

    if (lowerAscii(pItemDefinition->useAction) == "granttechpoints")
    {
        return InventoryItemUseAction::GrantTechPoints;
    }

    if (lowerAscii(pItemDefinition->useAction) == "grantskillpoints")
    {
        return InventoryItemUseAction::GrantSkillPoints;
    }

    if (lowerAscii(pItemDefinition->useAction) == "useshieldcell")
    {
        return InventoryItemUseAction::UseShieldCell;
    }

    if (lowerAscii(pItemDefinition->useAction) == "useshieldburst")
    {
        return InventoryItemUseAction::UseShieldBurst;
    }

    if (lowerAscii(pItemDefinition->useAction) == "throwempgrenade")
    {
        return InventoryItemUseAction::ThrowEmpGrenade;
    }

    if (lowerAscii(pItemDefinition->useAction) == "usestim")
    {
        return InventoryItemUseAction::UseStim;
    }

    if (lowerAscii(pItemDefinition->useAction) == "placebreachcharge")
    {
        return InventoryItemUseAction::PlaceBreachCharge;
    }

    if (lowerAscii(pItemDefinition->useAction) == "eatfood")
    {
        return InventoryItemUseAction::EatFoodItem;
    }

    if (pItemDefinition->equipStat == "Sscroll")
    {
        return InventoryItemUseAction::CastScroll;
    }

    if (pItemDefinition->equipStat == "Book")
    {
        return InventoryItemUseAction::LearnSpell;
    }

    const MergedPotionSettingEntry *pPotionSetting =
        pPotionSettingTable != nullptr ? pPotionSettingTable->getByItemId(item.objectDescriptionId) : nullptr;

    if (pPotionSetting != nullptr)
    {
        return pPotionSetting->drinkable ? InventoryItemUseAction::ConsumePotion : InventoryItemUseAction::None;
    }

    if (pItemDefinition->equipStat == "Bottle")
    {
        return InventoryItemUseAction::ConsumePotion;
    }

    if (pItemDefinition->equipStat == "Mscroll")
    {
        return InventoryItemUseAction::ReadMessageScroll;
    }

    if (item.objectDescriptionId == HorseshoeItemId || itemNameEquals(*pItemDefinition, "horseshoe"))
    {
        return InventoryItemUseAction::UseHorseshoe;
    }

    if (item.objectDescriptionId == GenieLampItemId || item.objectDescriptionId == MagicLampItemId)
    {
        return InventoryItemUseAction::UseGenieLamp;
    }

    if (item.objectDescriptionId == DeckOfFateItemId || itemNameEquals(*pItemDefinition, "deck of fate"))
    {
        return InventoryItemUseAction::UseDeckOfFate;
    }

    if (isFoodItem(item, *pItemDefinition))
    {
        return InventoryItemUseAction::EatFoodItem;
    }

    if (instrumentSoundId(*pItemDefinition).has_value())
    {
        return InventoryItemUseAction::PlayInstrument;
    }

    if (itemNameEquals(*pItemDefinition, "temple in a bottle"))
    {
        return InventoryItemUseAction::UseTempleInABottle;
    }

    if (pReagentSettingTable != nullptr
        && pReagentSettingTable->resultItemIdForReagent(item.objectDescriptionId).has_value())
    {
        return InventoryItemUseAction::UseReagent;
    }

    if (pItemDefinition->equipStat == "Reagent")
    {
        return InventoryItemUseAction::UseReagent;
    }

    if (!pItemDefinition->equipStat.empty()
        && pItemDefinition->equipStat != "0"
        && pItemDefinition->equipStat != "N / A"
        && pItemDefinition->equipStat != "Misc")
    {
        return InventoryItemUseAction::Equip;
    }

    return InventoryItemUseAction::None;
}

InventoryItemUseResult InventoryItemUseRuntime::useItemOnMember(
    Party &party,
    size_t targetMemberIndex,
    const InventoryItem &item,
    const ItemTable &itemTable,
    const ReadableScrollTable *pReadableScrollTable,
    const MergedPotionSettingTable *pPotionSettingTable,
    const MergedReagentSettingTable *pReagentSettingTable,
    const InventoryItemUseContext &context)
{
    InventoryItemUseResult result = {};
    result.action = classifyItemUse(item, itemTable, pPotionSettingTable, pReagentSettingTable);

    const ItemDefinition *pItemDefinition = itemTable.get(item.objectDescriptionId);
    Character *pTargetMember = party.member(targetMemberIndex);

    if (pItemDefinition == nullptr || pTargetMember == nullptr)
    {
        return makeFailure(result.action, Engine::tr("Item can not be used that way"));
    }

    switch (result.action)
    {
        case InventoryItemUseAction::CastScroll:
        {
            if (!canUseSpellItem(*pTargetMember))
            {
                return makeFailure(result.action, inactiveCharacterStatusText(*pTargetMember));
            }

            if (context.spellcastingForbidden)
            {
                return makeFailure(result.action,
                    context.underwater ? Engine::tr("You can not do that while you are underwater!")
                                       : Engine::tr("Spells do not work here"));
            }

            if (pTargetMember->recoverySecondsRemaining > 0.0f)
            {
                return makeFailure(result.action, Engine::tr("That player is not active"));
            }

            const std::optional<uint32_t> spellId = tryParseSpellId(*pItemDefinition);

            if (!spellId)
            {
                return makeFailure(result.action, itemCannotBeUsedStatusText(*pItemDefinition));
            }

            result.handled = true;
            result.consumed = true;
            result.spellId = *spellId;
            result.spellSkillLevelOverride = ScrollSpellSkillLevel;
            result.spellSkillMasteryOverride = SkillMastery::Master;
            result.spellBypassRequiredMastery = true;
            return result;
        }

        case InventoryItemUseAction::LearnSpell:
        {
            if (!canUseSpellItem(*pTargetMember))
            {
                return makeFailure(result.action, inactiveCharacterStatusText(*pTargetMember));
            }

            const std::optional<uint32_t> spellId = tryParseSpellId(*pItemDefinition);

            if (!spellId)
            {
                return makeFailure(
                    result.action,
                    itemCannotBeUsedStatusText(*pItemDefinition),
                    SpeechId::CantLearnSpell);
            }

            const std::optional<std::string> skillName = resolveMagicSkillName(*spellId);

            if (!skillName)
            {
                return makeFailure(
                    result.action,
                    itemCannotBeUsedStatusText(*pItemDefinition),
                    SpeechId::CantLearnSpell);
            }

            // The same check the markers under spellbooks show (spellbookKnowledge).
            const SpellbookLearnCheck check = checkSpellbookLearn(*pTargetMember, *spellId);

            if (check == SpellbookLearnCheck::ClassReadsNoBooks)
            {
                return makeFailure(
                    result.action,
                    Engine::tr("{class}s can't learn spells from books",
                        {{"class", Engine::localize(displayClassName(pTargetMember->className), "class")}}),
                    SpeechId::CantLearnSpell);
            }

            if (check == SpellbookLearnCheck::NoSkill || check == SpellbookLearnCheck::MasteryTooLow)
            {
                return makeFailure(
                    result.action,
                    Engine::tr("You don't have the skill to learn {item}",
                        {{"item", itemDisplayNameForStatus(*pItemDefinition)}}),
                    SpeechId::CantLearnSpell);
            }

            if (check == SpellbookLearnCheck::AlreadyKnown)
            {
                result = makeFailure(
                    result.action,
                    Engine::tr("You already know the {item} spell",
                        {{"item", itemDisplayNameForStatus(*pItemDefinition)}}));
                result.alreadyKnown = true;
                return result;
            }

            pTargetMember->learnSpell(*spellId);
            result.handled = true;
            result.consumed = true;
            result.spellId = *spellId;
            result.speechId = SpeechId::LearnSpell;
            return result;
        }

        case InventoryItemUseAction::LearnSkill:
        {
            const std::vector<std::string> targetSkills = pipeSeparatedSkills(pItemDefinition->useTarget);

            if (targetSkills.empty())
            {
                return makeFailure(result.action, itemCannotBeUsedStatusText(*pItemDefinition));
            }

            // A book of several skills (MM9's Armor, Blade and Elemental books, one skill each in MM9) teaches the ones
            // the reader lacks and may learn, and is refused only when none of them is left (OY-1095).
            std::vector<std::string> learnableSkills;
            bool hasAlreadyKnownSkill = false;

            for (const std::string &skillName : targetSkills)
            {
                hasAlreadyKnownSkill = hasAlreadyKnownSkill || pTargetMember->hasSkill(skillName);

                if (party.canMemberLearnSkill(targetMemberIndex, skillName))
                {
                    learnableSkills.push_back(skillName);
                }
            }

            if (learnableSkills.empty() && hasAlreadyKnownSkill)
            {
                result = makeFailure(
                    result.action,
                    Engine::tr("You already know one or more skills in {item}",
                        {{"item", itemDisplayNameForStatus(*pItemDefinition)}}));
                result.alreadyKnown = true;
                return result;
            }

            if (learnableSkills.empty())
            {
                result = makeFailure(
                    result.action,
                    Engine::tr("This character cannot learn the skills in {item}",
                        {{"item", itemDisplayNameForStatus(*pItemDefinition)}}));
                return result;
            }

            for (const std::string &skillName : learnableSkills)
            {
                if (!party.learnMemberSkill(targetMemberIndex, skillName))
                {
                    return makeFailure(result.action, Engine::tr("The skill could not be learned"));
                }
            }

            result.handled = true;
            result.consumed = true;
            result.learnedSkills = learnableSkills;
            result.statusText = learnableSkills.size() == 1
                ? Engine::tr("Learned {skill}",
                    {{"skill", Engine::localize(displaySkillName(learnableSkills.front()), "skill")}})
                : Engine::tr("Learned the skills in {item}", {{"item", itemDisplayNameForStatus(*pItemDefinition)}});
            return result;
        }

        case InventoryItemUseAction::ConsumePotion:
        {
            const PotionDefinition *pPotion = pPotionSettingTable != nullptr
                ? pPotionSettingTable->effects().find(item.objectDescriptionId)
                : nullptr;

            if (pPotion == nullptr || pPotion->effects.empty())
            {
                return makeFailure(result.action, itemCannotBeUsedStatusText(*pItemDefinition), SpeechId::PotionFail);
            }

            const PotionEffectTable &effects = pPotionSettingTable->effects();
            int potionPower = std::max(1, static_cast<int>(item.standardEnchantPower));

            if (effects.powerCap() > 0)
            {
                potionPower = std::min(potionPower, effects.powerCap());
            }

            if (potionPower < pPotion->minimumPower)
            {
                return makeFailure(result.action, Engine::tr("This potion has not enough power"), SpeechId::PotionFail);
            }

            // A drink needs a ready member, who pays its recovery (the active member in Standard, as in the original
            // games; MAW's drinker, near monsters only, AL:86-110); nobody ready, no drink.
            std::optional<size_t> recoveryPayer;

            if (effects.combatRecoveryTicks() > 0.0f)
            {
                // In turn-based combat every member's recovery is zero; the turn queue says who may act.
                recoveryPayer = context.turnBased
                    ? context.turnBasedReadyMember
                    : potionRecoveryPayer(party, targetMemberIndex, effects.combatRecoveryActiveMemberPays());

                if (!recoveryPayer)
                {
                    return makeFailure(result.action, Engine::tr("Player must be active to consume the potion"));
                }

                // Turn-based combat is a fight whatever the alert says (monsters in the queue may not have seen the
                // party yet), so a drink there always spends the ready member's turn.
                if (effects.combatRecoveryOnlyNearEnemies() && !context.enemiesNear && !context.turnBased)
                {
                    recoveryPayer.reset();
                }
            }

            const PotionDrinkOutcome outcome = applyPotionEffects(
                party,
                targetMemberIndex,
                *pTargetMember,
                *pPotion,
                potionDurationSeconds(party, effects, potionPower),
                potionPower,
                gameRulesFor(&party).potions);

            if (outcome == PotionDrinkOutcome::NoBenefit)
            {
                const std::optional<std::string> text = gameRulesFor(&party).potions.noBenefitText();
                return makeFailure(
                    result.action, text ? *text : itemCannotBeUsedStatusText(*pItemDefinition), SpeechId::PotionFail);
            }

            if (recoveryPayer)
            {
                result.recoveryPayer = recoveryPayer;
                // In turn-based combat a drink takes at least a whole turn (100 ticks, as Standard's), also where the
                // rules' real-time drink is quicker (MAW's 60), so a member drinks once a turn (user, 2026-11-14).
                static constexpr float TurnBasedDrinkTicks = 100.0f;
                const float ticks = context.turnBased
                    ? std::max(effects.combatRecoveryTicks(), TurnBasedDrinkTicks)
                    : effects.combatRecoveryTicks();
                result.recoverySeconds = ticksToRecoverySeconds(static_cast<int>(ticks));
                party.applyRecoveryToMember(*recoveryPayer, result.recoverySeconds);
            }

            // A bottle of several drinks keeps its uses in its charges, 0 meaning a full bottle. A potion of one drink
            // is gone after it, whatever charges a mix carried over from a bottle of several (audit ALC-5).
            const int usesBefore = pPotion->charges <= 1 ? 1
                : item.currentCharges > 0                ? static_cast<int>(item.currentCharges)
                                                         : pPotion->charges;
            result.handled = true;
            result.consumed = usesBefore <= 1;

            if (!result.consumed)
            {
                result.potionUsesLeft = static_cast<uint32_t>(usesBefore - 1);
            }

            return result;
        }

        case InventoryItemUseAction::ReadMessageScroll:
        {
            const ReadableScrollEntry *pEntry =
                pReadableScrollTable != nullptr ? pReadableScrollTable->get(item.objectDescriptionId) : nullptr;

            if (pEntry == nullptr || pEntry->text.empty())
            {
                return makeFailure(result.action, itemCannotBeUsedStatusText(*pItemDefinition));
            }

            if (!canUseSpellItem(*pTargetMember))
            {
                return makeFailure(result.action, inactiveCharacterStatusText(*pTargetMember));
            }

            result.handled = true;
            // The scroll and book tables stay English; their text is shown in the interface language.
            result.readableTitle =
                pItemDefinition->name.empty()
                    ? Engine::localize(pEntry->itemName)
                    : Engine::localizeRecord(pItemDefinition->name, "item", pItemDefinition->itemId, "name");
            result.readableBody = Engine::localizeRecord(pEntry->text, "scroll", pEntry->itemId, "text");
            return result;
        }

        case InventoryItemUseAction::UseHorseshoe:
        {
            pTargetMember->skillPoints += 2;
            result.handled = true;
            result.consumed = true;
            result.statusText = Engine::tr("+2 Skill Points!");
            result.soundId = SoundId::Quest;
            result.speechId = SpeechId::QuestGot;
            return result;
        }

        case InventoryItemUseAction::GrantTechPoints:
        {
            const uint32_t techPoints = static_cast<uint32_t>(std::max(1, pItemDefinition->varA));
            pTargetMember->techPoints += techPoints;
            result.handled = true;
            result.consumed = true;
            result.statusText = Engine::tr("+{points} Tech Points!", {{"points", int64_t(techPoints)}});
            result.soundId = SoundId::Quest;
            result.speechId = SpeechId::QuestGot;
            return result;
        }

        case InventoryItemUseAction::GrantSkillPoints:
        {
            const uint32_t skillPoints = static_cast<uint32_t>(std::max(1, pItemDefinition->varA));
            pTargetMember->skillPoints += skillPoints;
            result.handled = true;
            result.consumed = true;
            result.statusText = Engine::trn("+{count} Skill Point!", "+{count} Skill Points!", skillPoints,
                                            {{"count", skillPoints}});
            result.soundId = SoundId::Quest;
            result.speechId = SpeechId::QuestGot;
            return result;
        }

        case InventoryItemUseAction::UseShieldCell:
        {
            result.handled = true;
            result.consumed = party.chargePersonalShield(targetMemberIndex);
            result.statusText = result.consumed ? Engine::tr("Shield charged") : "";
            result.soundId = result.consumed ? SoundId::Drink : SoundId::Error;
            return result;
        }

        case InventoryItemUseAction::UseShieldBurst:
        {
            result.handled = true;
            result.consumed = party.burstPersonalShields();
            result.statusText = Engine::tr(result.consumed ? "Shields charged" : "No shields to charge");
            result.soundId = result.consumed ? SoundId::Drink : SoundId::Error;
            return result;
        }

        case InventoryItemUseAction::UseStim:
        {
            if (pTargetMember->conditions.test(static_cast<size_t>(CharacterCondition::Dead))
                || pTargetMember->conditions.test(static_cast<size_t>(CharacterCondition::Eradicated)))
            {
                return makeFailure(result.action, inactiveCharacterStatusText(*pTargetMember));
            }

            const int percent = pItemDefinition->varA > 0 ? pItemDefinition->varA : 30;
            party.healMember(targetMemberIndex,
                std::max(1, party.member(targetMemberIndex)->maxHealth * percent / 100));
            pTargetMember->conditions.reset(static_cast<size_t>(CharacterCondition::Weak));
            result.handled = true;
            result.consumed = true;
            result.soundId = SoundId::Drink;
            return result;
        }

        case InventoryItemUseAction::PlaceBreachCharge:
        {
            if (!canUseSpellItem(*pTargetMember))
            {
                return makeFailure(result.action, inactiveCharacterStatusText(*pTargetMember));
            }

            result.handled = true;
            result.consumed = true;
            result.statusText = Engine::tr("The charge blows!");
            return result;
        }

        case InventoryItemUseAction::ThrowEmpGrenade:
        {
            if (!canUseSpellItem(*pTargetMember))
            {
                return makeFailure(result.action, inactiveCharacterStatusText(*pTargetMember));
            }

            result.handled = true;
            result.consumed = true;
            result.statusText = Engine::tr("EMP!");
            return result;
        }

        case InventoryItemUseAction::UseGenieLamp:
        {
            result.handled = true;
            result.consumed = true;
            result.statusText = applyGenieLampReward(party, *pTargetMember, targetMemberIndex, context.gameMinutes);
            result.soundId = SoundId::Chimes;
            result.speechId = SpeechId::QuestGot;

            const int dayOfMonth = dayOfMonthFromGameMinutes(context.gameMinutes);

            if (dayOfMonth == 6 || dayOfMonth == 20)
            {
                party.applyUnblockableMemberCondition(
                    targetMemberIndex, CharacterCondition::Eradicated, context.gameMinutes);
                result.soundId = SoundId::Gong;
            }
            else if (dayOfMonth == 12 || dayOfMonth == 26)
            {
                party.applyUnblockableMemberCondition(targetMemberIndex, CharacterCondition::Dead, context.gameMinutes);
                result.soundId = SoundId::Gong;
            }
            else if (dayOfMonth == 4 || dayOfMonth == 25)
            {
                party.applyMemberCondition(targetMemberIndex, CharacterCondition::Petrified, context.gameMinutes);
                result.soundId = SoundId::Gong;
            }

            return result;
        }

        case InventoryItemUseAction::UseDeckOfFate:
        {
            result.handled = true;
            result.consumed = true;
            result.statusText = applyDeckOfFateReward(*pTargetMember, context.gameMinutes);
            return result;
        }

        case InventoryItemUseAction::EatFoodItem:
        {
            // An eatFood item (Hesper's rations) adds its VarA in food; MM's food items one.
            party.addFood(lowerAscii(pItemDefinition->useAction) == "eatfood" ? std::max(1, pItemDefinition->varA) : 1);
            result.handled = true;
            result.consumed = true;
            result.soundId = SoundId::Eat;
            return result;
        }

        case InventoryItemUseAction::PlayInstrument:
        {
            result.handled = true;
            result.soundId = instrumentSoundId(*pItemDefinition);
            return result;
        }

        case InventoryItemUseAction::UseTempleInABottle:
        {
            result.handled = true;
            return result;
        }

        case InventoryItemUseAction::UseReagent:
        {
            return makeFailure(result.action, itemCannotBeUsedStatusText(*pItemDefinition));
        }

        case InventoryItemUseAction::Equip:
        case InventoryItemUseAction::None:
        default:
        {
            return makeFailure(result.action, itemCannotBeUsedStatusText(*pItemDefinition));
        }
    }
}

std::optional<SoundId> InventoryItemUseRuntime::instrumentSound(const ItemDefinition &itemDefinition)
{
    return instrumentSoundId(itemDefinition);
}

std::optional<uint32_t> InventoryItemUseRuntime::scrollSpellId(const ItemDefinition &itemDefinition)
{
    return tryParseSpellId(itemDefinition);
}

std::optional<uint32_t> InventoryItemUseRuntime::spellbookSpellId(const ItemDefinition &itemDefinition)
{
    if (itemDefinition.equipStat != "Book")
    {
        return std::nullopt;
    }

    const std::optional<uint32_t> spellId = tryParseSpellId(itemDefinition);
    return spellId && resolveMagicSkillName(*spellId) ? spellId : std::nullopt;
}

std::optional<std::string> InventoryItemUseRuntime::spellbookDescription(const ItemDefinition &itemDefinition)
{
    const std::optional<uint32_t> spellId = spellbookSpellId(itemDefinition);
    if (!spellId)
    {
        return std::nullopt;
    }

    const std::string skill = Engine::localize(displaySkillName(*resolveMagicSkillName(*spellId)), "skill");
    const SkillMastery mastery = requiredMasteryForSpell(*spellId);
    if (mastery == SkillMastery::Normal)
    {
        return Engine::tr("A spell book. Pick up the book and left-click your character's picture in the inventory. "
                          "Your character must know the {skill} skill to learn this spell.", {{"skill", skill}});
    }

    return Engine::tr("A spell book. Pick up the book and left-click your character's picture in the inventory. "
                      "Your character must know {mastery} {skill} to learn this spell.",
                      {{"mastery", Engine::localize(masteryDisplayName(mastery), "mastery")}, {"skill", skill}});
}

SpellbookLearnCheck InventoryItemUseRuntime::checkSpellbookLearn(const Character &member, uint32_t spellId)
{
    // Classes whose spells come from their school masteries or from casting (MAW) read no books.
    if (!boundGameRules().classes.learnsSpellsFromBooks(member))
    {
        return SpellbookLearnCheck::ClassReadsNoBooks;
    }

    const std::optional<std::string> skillName = resolveMagicSkillName(spellId);
    const CharacterSkill *pSkill = skillName ? member.findSkill(*skillName) : nullptr;

    if (pSkill == nullptr || pSkill->mastery == SkillMastery::None || pSkill->level == 0)
    {
        return SpellbookLearnCheck::NoSkill;
    }

    const SkillMastery requiredMastery = requiredMasteryForSpell(spellId);

    if (requiredMastery != SkillMastery::None && pSkill->mastery < requiredMastery)
    {
        return SpellbookLearnCheck::MasteryTooLow;
    }

    return member.knowsSpell(spellId) ? SpellbookLearnCheck::AlreadyKnown : SpellbookLearnCheck::CanLearn;
}

std::vector<SpellbookKnowledge> InventoryItemUseRuntime::spellbookKnowledge(
    const Party &party,
    const ItemDefinition &itemDefinition)
{
    const std::optional<uint32_t> spellId = spellbookSpellId(itemDefinition);

    if (!spellId)
    {
        return {};
    }

    const std::string skillName = resolveMagicSkillName(*spellId).value_or("");
    const SkillMastery requiredMastery = std::max(SkillMastery::Normal, requiredMasteryForSpell(*spellId));
    const ClassSkillTable *pClassSkillTable = party.classSkillTable();
    std::vector<SpellbookKnowledge> knowledge;
    knowledge.reserve(party.memberCount());

    for (const Character &member : party.members())
    {
        // A spell known by any means counts, also for a class that reads no books.
        if (member.knowsSpell(*spellId))
        {
            knowledge.push_back(SpellbookKnowledge::Known);
            continue;
        }

        switch (checkSpellbookLearn(member, *spellId))
        {
            case SpellbookLearnCheck::CanLearn:
            case SpellbookLearnCheck::AlreadyKnown:
                knowledge.push_back(SpellbookKnowledge::CanLearn);
                break;

            case SpellbookLearnCheck::NoSkill:
            case SpellbookLearnCheck::MasteryTooLow:
            {
                const bool classReaches = pClassSkillTable != nullptr
                    && (pClassSkillTable->getEffectiveCap(member.className, member.raceId, skillName) >= requiredMastery
                        || pClassSkillTable->getHighestPromotionEffectiveCap(
                               member.className, member.raceId, skillName) >= requiredMastery);
                knowledge.push_back(classReaches ? SpellbookKnowledge::NeedsTraining : SpellbookKnowledge::CannotLearn);
                break;
            }

            case SpellbookLearnCheck::ClassReadsNoBooks:
            default:
                knowledge.push_back(SpellbookKnowledge::CannotLearn);
                break;
        }
    }

    return knowledge;
}

PotionPreview InventoryItemUseRuntime::previewPotion(
    const Party &party,
    size_t memberIndex,
    const InventoryItem &item,
    const MergedPotionSettingTable &potionSettingTable)
{
    PotionPreview preview;
    const Character *pMember = party.member(memberIndex);
    const PotionDefinition *pPotion = potionSettingTable.effects().find(item.objectDescriptionId);

    if (pMember == nullptr || pPotion == nullptr || pPotion->effects.empty())
    {
        return preview;
    }

    preview.known = true;
    const PotionEffectTable &effects = potionSettingTable.effects();
    int power = std::max(1, static_cast<int>(item.standardEnchantPower));

    if (effects.powerCap() > 0)
    {
        power = std::min(power, effects.powerCap());
    }

    const PotionRules &potionRules = gameRulesFor(&party).potions;
    const auto addCure = [&preview, pMember](CharacterCondition condition)
    {
        if (pMember->conditions.test(static_cast<size_t>(condition))
            && std::find(preview.cures.begin(), preview.cures.end(), condition) == preview.cures.end())
        {
            preview.cures.push_back(condition);
        }
    };

    for (const PotionEffect &effect : pPotion->effects)
    {
        if (effect.limit == PotionLimit::BestStep)
        {
            preview.otherEffects = true;
            continue;
        }

        const int amount = effect.amount.evaluate(power, potionRules.estimatedPool(effect.amount.pool, power));

        switch (effect.kind)
        {
            case PotionEffectKind::Restore:
                if (effect.pool == PotionPool::HitPoints)
                {
                    // As Party::healMember: up to the reachable maximum, nothing for the dead.
                    const bool dead = pMember->conditions.test(static_cast<size_t>(CharacterCondition::Dead))
                        || pMember->conditions.test(static_cast<size_t>(CharacterCondition::Eradicated));

                    if (!dead && amount > 0)
                    {
                        const int cap = std::max(pMember->health, party.reachableMaximumHealth(memberIndex));
                        preview.healthBefore = pMember->health;
                        preview.healthMaximum = Party::effectiveMaximumHealth(*pMember);
                        preview.healthGain += std::max(0, std::min(pMember->health + amount, cap) - pMember->health);
                    }
                }
                else
                {
                    const int maximum = maxSpellPointsForMember(*pMember);
                    preview.spellPointsBefore = pMember->spellPoints;
                    preview.spellPointsMaximum = maximum;
                    preview.spellPointGain +=
                        std::max(0, std::clamp(pMember->spellPoints + amount, 0, maximum) - pMember->spellPoints);
                }
                break;
            case PotionEffectKind::Cure:
                for (CharacterCondition condition : effect.conditions)
                {
                    addCure(condition);
                }
                break;
            case PotionEffectKind::CureAllRestorable:
                for (CharacterCondition condition : RestorableConditions)
                {
                    addCure(condition);
                }
                break;
            default:
                preview.otherEffects = true;
                break;
        }
    }

    return preview;
}

bool InventoryItemUseRuntime::drinkRecoveryApplies(const MergedPotionSettingTable *pPotionSettingTable)
{
    return pPotionSettingTable != nullptr && pPotionSettingTable->effects().combatRecoveryTicks() > 0.0f;
}

std::optional<size_t> InventoryItemUseRuntime::drinkRecoveryPayer(
    const MergedPotionSettingTable &potionSettingTable,
    const Party &party,
    size_t drinkerIndex)
{
    return potionRecoveryPayer(
        party, drinkerIndex, potionSettingTable.effects().combatRecoveryActiveMemberPays());
}
}
