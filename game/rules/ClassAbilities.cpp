#include "game/rules/ClassAbilities.h"

#include "engine/Localization.h"
#include "game/gameplay/GameMechanics.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/rules/ClassResources.h"
#include "game/rules/ClassRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/SkillRules.h"
#include "game/tables/ClassSkillTable.h"
#include "game/tables/ItemTable.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cmath>
#include <exception>

namespace OpenYAMM::Game
{
namespace
{
const ClassAbilityTable *g_pClassAbilityTable = nullptr;

bool readFloat(const YAML::Node &node, const char *pKey, float &value, std::string &error)
{
    const YAML::Node field = node[pKey];

    if (!field)
    {
        return true;
    }

    try
    {
        value = field.as<float>();
        return true;
    }
    catch (const std::exception &)
    {
        error = std::string("class_abilities.yml: '") + pKey + "' is not a number";
        return false;
    }
}

bool readInt(const YAML::Node &node, const char *pKey, int &value, std::string &error)
{
    float number = float(value);

    if (!readFloat(node, pKey, number, error))
    {
        return false;
    }

    value = int(std::lround(number));
    return true;
}

std::optional<ClassAbilityEffect> parseEffect(const std::string &text)
{
    if (text == "cleave") return ClassAbilityEffect::Cleave;
    if (text == "second_wind") return ClassAbilityEffect::SecondWind;
    if (text == "frenzy") return ClassAbilityEffect::Frenzy;
    if (text == "thunderclap") return ClassAbilityEffect::Thunderclap;
    if (text == "thunder_rune") return ClassAbilityEffect::ThunderRune;
    if (text == "thunder_bolt") return ClassAbilityEffect::ThunderBolt;
    if (text == "terrify") return ClassAbilityEffect::Terrify;
    if (text == "whirlwind") return ClassAbilityEffect::Whirlwind;
    return std::nullopt;
}

// The fields `node` gives over `numbers` (a Grandmaster block gives only what changes).
bool readNumbers(const YAML::Node &node, ClassAbilityNumbers &numbers, std::string &error)
{
    if (const YAML::Node spend = node["spend"])
    {
        const std::string text = spend.as<std::string>();

        if (text == "cost")
        {
            numbers.spend = ClassAbilitySpend::Cost;
        }
        else if (text == "whole_bar")
        {
            numbers.spend = ClassAbilitySpend::WholeBar;
        }
        else if (text == "full_bar")
        {
            numbers.spend = ClassAbilitySpend::FullBar;
        }
        else
        {
            error = "class_abilities.yml: 'spend' is cost, whole_bar or full_bar, not '" + text + "'";
            return false;
        }
    }

    if (const YAML::Node cooldown = node["cooldown"]; cooldown && cooldown.IsMap())
    {
        if (!readFloat(cooldown, "seconds", numbers.cooldownSeconds, error)
            || !readFloat(cooldown, "per_point", numbers.cooldownPerPoint, error)
            || !readFloat(cooldown, "minimum", numbers.cooldownMinimum, error))
        {
            return false;
        }
    }
    else if (!readFloat(node, "cooldown", numbers.cooldownSeconds, error))
    {
        return false;
    }

    if (const YAML::Node duration = node["duration"]; duration && duration.IsMap())
    {
        if (!readFloat(duration, "seconds", numbers.durationSeconds, error)
            || !readFloat(duration, "per_point", numbers.durationPerPoint, error)
            || !readFloat(duration, "maximum", numbers.durationMaximum, error))
        {
            return false;
        }
    }
    else if (!readFloat(node, "duration", numbers.durationSeconds, error))
    {
        return false;
    }

    if (const YAML::Node share = node["share"])
    {
        if (!readFloat(share, "base", numbers.shareBase, error)
            || !readFloat(share, "per_point", numbers.sharePerPoint, error)
            || !readFloat(share, "cap", numbers.shareCap, error))
        {
            return false;
        }
    }

    if (const YAML::Node lone = node["lone_share"])
    {
        if (!readFloat(lone, "base", numbers.loneShareBase, error)
            || !readFloat(lone, "per_point", numbers.loneSharePerPoint, error)
            || !readFloat(lone, "cap", numbers.loneShareCap, error))
        {
            return false;
        }
    }

    return readFloat(node, "cost", numbers.cost, error)
        && readInt(node, "blows", numbers.blows, error)
        && readInt(node, "targets", numbers.targets, error)
        && readFloat(node, "radius", numbers.radius, error)
        && readFloat(node, "heal_percent_per_bar_point", numbers.healPercentPerBarPoint, error)
        && readFloat(node, "seconds_per_bar_point", numbers.secondsPerBarPoint, error)
        && readFloat(node, "skill_percent", numbers.skillPercent, error)
        && readFloat(node, "maximum_skill_scale", numbers.maximumSkillScale, error)
        && readFloat(node, "damage_percent", numbers.damagePercent, error)
        && readFloat(node, "speed_percent", numbers.speedPercent, error)
        && readFloat(node, "kill_seconds", numbers.killSeconds, error)
        && readFloat(node, "kill_seconds_maximum", numbers.killSecondsMaximum, error)
        && readFloat(node, "cone_degrees", numbers.coneDegrees, error)
        && readFloat(node, "range", numbers.range, error)
        && readFloat(node, "blow_percent", numbers.blowPercent, error)
        && readFloat(node, "push", numbers.push, error)
        && readFloat(node, "stun_seconds", numbers.stunSeconds, error)
        && readFloat(node, "melee_recovery_divisor", numbers.meleeRecoveryDivisor, error)
        && readInt(node, "spins", numbers.spins, error)
        && readFloat(node, "spin_interval", numbers.spinInterval, error);
}

bool readAbility(const YAML::Node &node, ClassAbilityDefinition &ability, std::string &error)
{
    if (!node.IsMap() || !node["spell"] || !node["id"] || !node["effect"])
    {
        error = "class_abilities.yml: an ability needs a spell, an id and an effect";
        return false;
    }

    ability.spellId = node["spell"].as<uint32_t>();
    ability.id = node["id"].as<std::string>();
    const std::optional<ClassAbilityEffect> effect = parseEffect(node["effect"].as<std::string>());

    if (!effect || !isClassAbilitySpell(ability.spellId))
    {
        error = "class_abilities.yml: '" + ability.id + "' needs a known effect and a class ability spell (155-162)";
        return false;
    }

    ability.effect = *effect;

    if (const YAML::Node run = node["talent_run"])
    {
        const std::string text = run.as<std::string>();

        if (text == "only")
        {
            ability.run = ClassAbilityRun::OnlyWithTalents;
        }
        else if (text == "true" || text == "false")
        {
            ability.run = text == "true" ? ClassAbilityRun::Everywhere : ClassAbilityRun::NotWithTalents;
        }
        else
        {
            error = "class_abilities.yml: 'talent_run' is true, false or only, not '" + text + "'";
            return false;
        }
    }

    if (!readNumbers(node, ability.normal, error))
    {
        return false;
    }

    ability.grandmaster = ability.normal;

    if (const YAML::Node grandmaster = node["grandmaster"])
    {
        return readNumbers(grandmaster, ability.grandmaster, error);
    }

    return true;
}

std::string barName(const Character &character)
{
    const ClassResourceDefinition *pResource = classResourceOf(character);
    return pResource != nullptr ? Engine::localize(pResource->name) : Engine::tr("the class bar");
}

float barMaximum(const Character &character)
{
    const ClassResourceDefinition *pResource = classResourceOf(character);
    return pResource != nullptr ? pResource->maximum : 0.0f;
}
}

std::optional<ClassAbilityTable> ClassAbilityTable::parse(const std::string &yamlText, std::string &error)
{
    ClassAbilityTable table;

    try
    {
        const YAML::Node root = YAML::Load(yamlText);
        const YAML::Node abilities = root ? root["abilities"] : YAML::Node();

        if (!abilities || !abilities.IsSequence())
        {
            error = "class_abilities.yml: no 'abilities' list";
            return std::nullopt;
        }

        for (const YAML::Node &node : abilities)
        {
            ClassAbilityDefinition ability;

            if (!readAbility(node, ability, error))
            {
                return std::nullopt;
            }

            table.m_abilities.push_back(std::move(ability));
        }
    }
    catch (const std::exception &exception)
    {
        error = std::string("class_abilities.yml: ") + exception.what();
        return std::nullopt;
    }

    return table;
}

void ClassAbilityTable::append(const ClassAbilityTable &other)
{
    for (const ClassAbilityDefinition &ability : other.m_abilities)
    {
        std::erase_if(m_abilities, [&ability](const ClassAbilityDefinition &existing)
            { return existing.spellId == ability.spellId; });
        m_abilities.push_back(ability);
    }
}

const std::vector<ClassAbilityDefinition> &ClassAbilityTable::abilities() const
{
    return m_abilities;
}

const ClassAbilityDefinition *ClassAbilityTable::find(uint32_t spellId) const
{
    for (const ClassAbilityDefinition &ability : m_abilities)
    {
        if (ability.spellId == spellId)
        {
            return &ability;
        }
    }

    return nullptr;
}

const ClassAbilityTable &classAbilityTable()
{
    static const ClassAbilityTable Empty;
    return g_pClassAbilityTable != nullptr ? *g_pClassAbilityTable : Empty;
}

void bindClassAbilityTable(const ClassAbilityTable *pTable)
{
    g_pClassAbilityTable = pTable;
}

const ClassAbilityDefinition *classAbility(uint32_t spellId)
{
    return g_pClassAbilityTable != nullptr ? g_pClassAbilityTable->find(spellId) : nullptr;
}

namespace ClassAbilities
{
bool offered(const GameRules &rules, uint32_t spellId)
{
    const ClassAbilityDefinition *pAbility = classAbility(spellId);

    if (pAbility == nullptr)
    {
        return false;
    }

    switch (pAbility->run)
    {
    case ClassAbilityRun::Everywhere:
        return true;
    case ClassAbilityRun::NotWithTalents:
        return !rules.classes.talentsActive();
    case ClassAbilityRun::OnlyWithTalents:
        return rules.classes.talentsActive();
    }

    return false;
}

uint32_t pageSpell(const GameRules &rules, uint32_t slotSpellId)
{
    for (const uint32_t spellId : classAbilitySpellIds())
    {
        if (spellId != slotSpellId && classAbilityPageSlotSpell(spellId) == slotSpellId && offered(rules, spellId))
        {
            return spellId;
        }
    }

    return slotSpellId;
}

const ClassAbilityNumbers &numbersAt(const ClassAbilityDefinition &ability, SkillMastery mastery)
{
    return mastery >= SkillMastery::Grandmaster ? ability.grandmaster : ability.normal;
}

uint32_t skillLevel(const Character &character, uint32_t spellId)
{
    const std::optional<std::string> skillName = resolveMagicSkillName(spellId);
    const CharacterSkill *pSkill = skillName ? character.findSkillByCanonicalName(*skillName) : nullptr;
    return pSkill != nullptr ? pSkill->level : 0;
}

SkillMastery skillMastery(const Character &character, uint32_t spellId)
{
    const std::optional<std::string> skillName = resolveMagicSkillName(spellId);
    const CharacterSkill *pSkill = skillName ? character.findSkillByCanonicalName(*skillName) : nullptr;
    return pSkill != nullptr && pSkill->level > 0 ? pSkill->mastery : SkillMastery::None;
}

const ClassAbilityNumbers *numbersFor(const Character &character, uint32_t spellId)
{
    const ClassAbilityDefinition *pAbility = classAbility(spellId);
    return pAbility != nullptr ? &numbersAt(*pAbility, skillMastery(character, spellId)) : nullptr;
}

float sharePercent(const ClassAbilityNumbers &numbers, uint32_t skillLevel)
{
    const float share = numbers.shareBase + numbers.sharePerPoint * float(skillLevel);
    return numbers.shareCap > 0.0f ? std::min(share, numbers.shareCap) : share;
}

float cooldownSeconds(const Character &character, uint32_t spellId)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);

    if (pNumbers == nullptr)
    {
        return 0.0f;
    }

    const float seconds =
        pNumbers->cooldownSeconds + pNumbers->cooldownPerPoint * float(skillLevel(character, spellId));
    return std::max({seconds, pNumbers->cooldownMinimum, 0.0f});
}

float barNeeded(const Character &character, uint32_t spellId)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);

    if (pNumbers == nullptr)
    {
        return 0.0f;
    }

    return pNumbers->spend == ClassAbilitySpend::FullBar ? barMaximum(character) : pNumbers->cost;
}

std::string costText(const Character &character, uint32_t spellId)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);

    if (pNumbers == nullptr)
    {
        return {};
    }

    const std::string needed = std::to_string(int(std::lround(barNeeded(character, spellId))));
    const std::string maximum = std::to_string(int(std::lround(barMaximum(character))));
    return pNumbers->spend == ClassAbilitySpend::WholeBar && needed != maximum ? needed + "-" + maximum : needed;
}

float barSpent(const Character &character, uint32_t spellId)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);
    const float bar = ClassResources::amount(character);

    if (pNumbers == nullptr || classResourceOf(character) == nullptr || frenzyRunning(character)
        || whirlwindSpinning(character) || bar < barNeeded(character, spellId) || bar <= 0.0f)
    {
        return 0.0f;
    }

    return pNumbers->spend == ClassAbilitySpend::Cost ? pNumbers->cost : bar;
}

bool effectRunning(const Character &character, uint32_t spellId)
{
    const ClassAbilityDefinition *pAbility = classAbility(spellId);
    const ClassAbilityState &state = character.classAbilities;

    if (pAbility == nullptr)
    {
        return false;
    }

    switch (pAbility->effect)
    {
    case ClassAbilityEffect::Cleave:
        return state.cleaveBlows > 0;
    case ClassAbilityEffect::Frenzy:
        return state.frenzySeconds > 0.0f;
    case ClassAbilityEffect::ThunderRune:
        return state.thunderRuneSeconds > 0.0f;
    case ClassAbilityEffect::Whirlwind:
        return whirlwindSpinning(character);
    case ClassAbilityEffect::SecondWind:
    case ClassAbilityEffect::ThunderBolt:
    case ClassAbilityEffect::Thunderclap:
    case ClassAbilityEffect::Terrify:
        break;
    }

    return false;
}

std::vector<RunningAbility> runningAbilities(const Character &character)
{
    const ClassAbilityState &state = character.classAbilities;
    std::vector<RunningAbility> running;

    for (const ClassAbilityDefinition &ability : classAbilityTable().abilities())
    {
        if (!effectRunning(character, ability.spellId))
        {
            continue;
        }

        switch (ability.effect)
        {
        case ClassAbilityEffect::Cleave:
            running.push_back({ability.spellId, state.cleaveBlows, 0.0f});
            break;
        case ClassAbilityEffect::Whirlwind:
            running.push_back({ability.spellId, state.whirlwindSpinsLeft, state.whirlwindSeconds});
            break;
        case ClassAbilityEffect::ThunderRune:
            running.push_back({ability.spellId, 0, state.thunderRuneSeconds});
            break;
        case ClassAbilityEffect::Frenzy:
            running.push_back({ability.spellId, 0, state.frenzySeconds});
            break;
        case ClassAbilityEffect::SecondWind:
        case ClassAbilityEffect::ThunderBolt:
        case ClassAbilityEffect::Thunderclap:
        case ClassAbilityEffect::Terrify:
            break;
        }
    }

    return running;
}

std::optional<std::string> castRefusal(const Character &character, uint32_t spellId, const std::string &spellName)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);

    if (pNumbers == nullptr)
    {
        return std::nullopt;
    }

    if (effectRunning(character, spellId))
    {
        return Engine::tr("{spell} is still running", {{"spell", spellName}});
    }

    if (std::optional<std::string> spinning = spinRefusal(character))
    {
        return spinning;
    }

    // Frenzy's bar is its timer: nothing else spends it while Frenzy rages.
    if (frenzyRunning(character))
    {
        return Engine::tr("While Frenzy rages, {bar} is its timer", {{"bar", barName(character)}});
    }

    if (barSpent(character, spellId) > 0.0f)
    {
        return std::nullopt;
    }

    if (pNumbers->spend == ClassAbilitySpend::FullBar)
    {
        return Engine::tr("{spell} needs a full {bar}", {{"spell", spellName}, {"bar", barName(character)}});
    }

    return Engine::tr("{spell} needs {points} {bar}",
        {{"spell", spellName}, {"points", int(std::lround(pNumbers->cost))}, {"bar", barName(character)}});
}

std::optional<std::string> healthRefusal(const Character &character, uint32_t spellId, int maximumHealth)
{
    const ClassAbilityDefinition *pAbility = classAbility(spellId);

    if (pAbility == nullptr || pAbility->effect != ClassAbilityEffect::SecondWind || character.health < maximumHealth)
    {
        return std::nullopt;
    }

    return Engine::tr("{name} is not hurt", {{"name", character.displayName()}});
}

float spend(Character &character, uint32_t spellId)
{
    const float spent = barSpent(character, spellId);
    ClassResources::set(character, ClassResources::amount(character) - spent);
    ClassResources::enrage(character, spent);
    return spent;
}

void start(Character &character, uint32_t spellId, float barSpent)
{
    const ClassAbilityDefinition *pAbility = classAbility(spellId);
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);
    ClassAbilityState &state = character.classAbilities;

    if (pAbility == nullptr || pNumbers == nullptr)
    {
        return;
    }

    switch (pAbility->effect)
    {
    case ClassAbilityEffect::Cleave:
        state.cleaveBlows = uint8_t(std::clamp(pNumbers->blows, 0, 255));
        break;
    case ClassAbilityEffect::ThunderRune:
        state.thunderRuneSeconds = pNumbers->durationSeconds;
        break;
    case ClassAbilityEffect::Frenzy:
    {
        // The bar spent becomes the timer: full of what was spent, it drains over Frenzy's time.
        const float skillScale = std::min(pNumbers->maximumSkillScale,
            1.0f + pNumbers->skillPercent * float(skillLevel(character, spellId)) / 100.0f);
        state.frenzySeconds = pNumbers->secondsPerBarPoint * barSpent * skillScale;
        state.frenzyTotalSeconds = state.frenzySeconds;
        state.frenzyBar = barSpent;
        state.frenzyKillSeconds = 0.0f;
        ClassResources::set(character, barSpent);
        break;
    }
    case ClassAbilityEffect::Whirlwind:
        // The first spin strikes at once.
        state.whirlwindSpinsLeft = uint8_t(std::clamp(pNumbers->spins, 0, 255));
        state.whirlwindSeconds = float(state.whirlwindSpinsLeft) * std::max(pNumbers->spinInterval, 0.0f);
        break;
    case ClassAbilityEffect::SecondWind:
    case ClassAbilityEffect::ThunderBolt:
    case ClassAbilityEffect::Thunderclap:
    case ClassAbilityEffect::Terrify:
        break;
    }
}

int secondWindHeal(const Character &character, uint32_t spellId, float barSpent, int maximumHealth)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);
    return pNumbers != nullptr
        ? int(std::lround(double(maximumHealth) * pNumbers->healPercentPerBarPoint * barSpent / 100.0))
        : 0;
}

bool frenzyRunning(const Character &character)
{
    return character.classAbilities.frenzySeconds > 0.0f;
}

void advance(Character &character, float seconds)
{
    ClassAbilityState &state = character.classAbilities;

    if (seconds <= 0.0f)
    {
        return;
    }

    state.thunderRuneSeconds = std::max(0.0f, state.thunderRuneSeconds - seconds);
    state.enrageSeconds = std::max(0.0f, state.enrageSeconds - seconds);

    if (state.enrageSeconds <= 0.0f)
    {
        state.enragePercent = 0.0f;
    }

    if (state.whirlwindSpinsLeft > 0 || state.whirlwindSeconds > 0.0f)
    {
        // The spins are struck by the game whose player spins (GameplayInteractionController), the frame after the time
        // that makes them due; once its time was up a frame ago, any left are lost (the host's copy of a guest's
        // character, whose spins its guest strikes).
        const bool endedBefore = state.whirlwindSeconds <= 0.0f;
        state.whirlwindSeconds = std::max(0.0f, state.whirlwindSeconds - seconds);

        if (endedBefore)
        {
            state.whirlwindSpinsLeft = 0;
        }
    }

    if (state.frenzySeconds <= 0.0f)
    {
        return;
    }

    state.frenzySeconds = std::max(0.0f, state.frenzySeconds - seconds);

    if (state.frenzySeconds <= 0.0f)
    {
        state.frenzyTotalSeconds = 0.0f;
        state.frenzyBar = 0.0f;
        state.frenzyKillSeconds = 0.0f;
        ClassResources::set(character, 0.0f);
        return;
    }

    ClassResources::set(character, state.frenzyBar * state.frenzySeconds / std::max(state.frenzyTotalSeconds, 0.001f));
}

void killed(Character &character)
{
    ClassAbilityState &state = character.classAbilities;
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellIdValue(SpellId::FuryFrenzy));

    if (state.frenzySeconds <= 0.0f || pNumbers == nullptr)
    {
        return;
    }

    const float added = std::min(pNumbers->killSeconds, pNumbers->killSecondsMaximum - state.frenzyKillSeconds);

    if (added > 0.0f)
    {
        state.frenzySeconds += added;
        state.frenzyTotalSeconds += added;
        state.frenzyKillSeconds += added;
    }
}

float frenzyDamagePercent(const Character &character)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellIdValue(SpellId::FuryFrenzy));
    return frenzyRunning(character) && pNumbers != nullptr ? pNumbers->damagePercent : 0.0f;
}

float frenzyRecoveryScale(const Character &character)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellIdValue(SpellId::FuryFrenzy));
    return frenzyRunning(character) && pNumbers != nullptr ? 1.0f / (1.0f + pNumbers->speedPercent / 100.0f) : 1.0f;
}

float cleaveShare(const Character &character)
{
    const uint32_t spellId = spellIdValue(SpellId::FuryCleave);
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);
    return character.classAbilities.cleaveBlows > 0 && pNumbers != nullptr
        ? sharePercent(*pNumbers, skillLevel(character, spellId)) / 100.0f
        : 0.0f;
}

int cleaveTargets(const Character &character)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellIdValue(SpellId::FuryCleave));
    return character.classAbilities.cleaveBlows > 0 && pNumbers != nullptr ? pNumbers->targets : 0;
}

float cleaveRadius(const Character &character)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellIdValue(SpellId::FuryCleave));
    return pNumbers != nullptr ? pNumbers->radius : 0.0f;
}

void cleaveBlowUsed(Character &character)
{
    if (character.classAbilities.cleaveBlows > 0)
    {
        --character.classAbilities.cleaveBlows;
    }
}

float thunderRuneShare(const Character &character)
{
    const uint32_t spellId = spellIdValue(SpellId::RunesThunderRune);
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);
    return character.classAbilities.thunderRuneSeconds > 0.0f && pNumbers != nullptr
        ? sharePercent(*pNumbers, skillLevel(character, spellId)) / 100.0f
        : 0.0f;
}

float thunderRuneLoneShare(const Character &character)
{
    const uint32_t spellId = spellIdValue(SpellId::RunesThunderRune);
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);

    if (character.classAbilities.thunderRuneSeconds <= 0.0f || pNumbers == nullptr)
    {
        return 0.0f;
    }

    const float share = pNumbers->loneShareBase + pNumbers->loneSharePerPoint * float(skillLevel(character, spellId));
    return std::max(0.0f, pNumbers->loneShareCap > 0.0f ? std::min(share, pNumbers->loneShareCap) : share) / 100.0f;
}

float meleeRecoveryDivisor(const Character &character, uint32_t spellId)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);
    return pNumbers != nullptr ? std::max(0.0f, pNumbers->meleeRecoveryDivisor) : 0.0f;
}

float thunderRuneRadius(const Character &character)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellIdValue(SpellId::RunesThunderRune));
    return pNumbers != nullptr ? pNumbers->radius : 0.0f;
}

float targetRange(const Character &character, uint32_t spellId)
{
    const ClassAbilityDefinition *pAbility = classAbility(spellId);
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);
    return pAbility != nullptr && pNumbers != nullptr && pAbility->effect == ClassAbilityEffect::ThunderBolt
        ? pNumbers->range
        : 0.0f;
}

float thunderBoltShare(const Character &character)
{
    const uint32_t spellId = spellIdValue(SpellId::RunesThunderBolt);
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);
    return pNumbers != nullptr ? sharePercent(*pNumbers, skillLevel(character, spellId)) / 100.0f : 0.0f;
}

float thunderBoltStunSeconds(const Character &character)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellIdValue(SpellId::RunesThunderBolt));
    return pNumbers != nullptr ? pNumbers->stunSeconds : 0.0f;
}

float terrifyRadius(const Character &character)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellIdValue(SpellId::FuryTerrify));
    return pNumbers != nullptr ? pNumbers->radius : 0.0f;
}

float terrifySeconds(const Character &character)
{
    const uint32_t spellId = spellIdValue(SpellId::FuryTerrify);
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);

    if (pNumbers == nullptr)
    {
        return 0.0f;
    }

    const float seconds = pNumbers->durationSeconds + pNumbers->durationPerPoint * float(skillLevel(character, spellId));
    return std::max(0.0f, pNumbers->durationMaximum > 0.0f ? std::min(seconds, pNumbers->durationMaximum) : seconds);
}

bool whirlwindSpinning(const Character &character)
{
    const ClassAbilityState &state = character.classAbilities;
    return state.whirlwindSpinsLeft > 0 || state.whirlwindSeconds > 0.0f;
}

float whirlwindShare(const Character &character)
{
    const uint32_t spellId = spellIdValue(SpellId::FuryWhirlwind);
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellId);
    return pNumbers != nullptr ? sharePercent(*pNumbers, skillLevel(character, spellId)) / 100.0f : 0.0f;
}

float whirlwindReach(const Character &character)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellIdValue(SpellId::FuryWhirlwind));
    return pNumbers != nullptr ? pNumbers->radius : 0.0f;
}

float whirlwindSpinInterval(const Character &character)
{
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellIdValue(SpellId::FuryWhirlwind));
    return pNumbers != nullptr ? std::max(pNumbers->spinInterval, 0.0f) : 0.0f;
}

bool takeWhirlwindSpin(Character &character, bool allNow)
{
    ClassAbilityState &state = character.classAbilities;
    const ClassAbilityNumbers *pNumbers = numbersFor(character, spellIdValue(SpellId::FuryWhirlwind));
    const float interval = pNumbers != nullptr ? std::max(pNumbers->spinInterval, 0.0f) : 0.0f;

    // Spin i of n (from 0) is due i intervals after the cast: when no more than (n - i) intervals are left.
    constexpr float DueSlackSeconds = 0.0001f;

    if (state.whirlwindSpinsLeft == 0
        || (!allNow && state.whirlwindSeconds > float(state.whirlwindSpinsLeft) * interval + DueSlackSeconds))
    {
        return false;
    }

    --state.whirlwindSpinsLeft;

    // Turn-based combat's one action: the last spin ends it, no time left to walk.
    if (allNow && state.whirlwindSpinsLeft == 0)
    {
        state.whirlwindSeconds = 0.0f;
    }

    return true;
}

std::optional<std::string> spinRefusal(const Character &character)
{
    if (!whirlwindSpinning(character))
    {
        return std::nullopt;
    }

    return Engine::tr("{name} is spinning", {{"name", character.displayName()}});
}

std::string grantMasteries(Character &character, const SkillRules &skills, const ClassSkillTable *pClassSkillTable)
{
    std::string status;

    for (const char *pSkillName : SkillRules::AutomaticClassSkills)
    {
        CharacterSkill *pSkill = character.findSkillByCanonicalName(pSkillName);

        if (pSkill == nullptr || pSkill->level == 0)
        {
            continue;
        }

        const SkillMastery classCap = pClassSkillTable != nullptr
            ? pClassSkillTable->getEffectiveCap(character.className, character.raceId, pSkillName)
            : SkillMastery::Grandmaster;
        const SkillMastery cap = skills.masteryCap(character, pSkillName, classCap);
        SkillMastery reached = SkillMastery::Normal;

        for (const SkillMastery mastery : {SkillMastery::Expert, SkillMastery::Master, SkillMastery::Grandmaster})
        {
            if (pSkill->level >= skills.masteryRequiredLevel(pSkillName, mastery))
            {
                reached = mastery;
            }
        }

        const SkillMastery granted = std::min(reached, cap);

        if (granted <= pSkill->mastery)
        {
            continue;
        }

        pSkill->mastery = granted;
        status = Engine::tr("{mastery} {skill} learned", {{"mastery", Engine::tr(masteryDisplayName(granted))},
            {"skill", Engine::localize(displaySkillName(pSkillName), "skill")}});
    }

    return status;
}

std::string statusText(
    const Character &character, uint32_t spellId, const std::string &spellName, float barSpent, int amount)
{
    const ClassAbilityDefinition *pAbility = classAbility(spellId);
    const ClassAbilityState &state = character.classAbilities;

    if (pAbility == nullptr)
    {
        return {};
    }

    switch (pAbility->effect)
    {
    case ClassAbilityEffect::Cleave:
        return Engine::trn("{name}: the next blow cleaves", "{name}: the next {count} blows cleave",
            uint64_t(state.cleaveBlows), {{"name", character.displayName()}, {"count", int(state.cleaveBlows)}});
    case ClassAbilityEffect::SecondWind:
        return Engine::tr("{name} gets a second wind: {hp} HP from {points} {bar}",
            {{"name", character.displayName()}, {"hp", amount}, {"points", int(std::lround(barSpent))},
                {"bar", barName(character)}});
    case ClassAbilityEffect::Frenzy:
        return Engine::tr("{name} rages for {seconds} s",
            {{"name", character.displayName()}, {"seconds", int(std::lround(state.frenzySeconds))}});
    case ClassAbilityEffect::ThunderRune:
        return Engine::tr("{spell} burns for {seconds} s",
            {{"spell", spellName}, {"seconds", int(std::lround(state.thunderRuneSeconds))}});
    case ClassAbilityEffect::ThunderBolt:
        return Engine::tr("{name} hurls {spell}", {{"name", character.displayName()}, {"spell", spellName}});
    case ClassAbilityEffect::Terrify:
        if (amount <= 0)
        {
            return Engine::tr("{name} roars, but no monster is near", {{"name", character.displayName()}});
        }

        return Engine::trn("{name} roars: {count} monster flees", "{name} roars: {count} monsters flee",
            uint64_t(amount), {{"name", character.displayName()}, {"count", amount}});
    case ClassAbilityEffect::Whirlwind:
        return Engine::tr("{name} spins", {{"name", character.displayName()}});
    case ClassAbilityEffect::Thunderclap:
        break;
    }

    return {};
}
}
}
