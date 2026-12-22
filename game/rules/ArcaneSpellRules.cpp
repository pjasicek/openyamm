#include "game/rules/ArcaneSpellRules.h"

#include "game/gameplay/ActorEffectTime.h"
#include "game/party/SkillData.h"
#include "game/party/SpellIds.h"
#include "game/rules/CrowdControlDiminishing.h"

#include <algorithm>
#include <cmath>
#include <numbers>

namespace OpenYAMM::Game::ArcaneSpell
{
std::array<float, 3> missileWeaveAim(
    const std::array<float, 3> &source, const std::array<float, 3> &target, size_t shotIndex)
{
    const float dx = target[0] - source[0];
    const float dy = target[1] - source[1];
    const float across = std::hypot(dx, dy);
    const float share = std::clamp(
        (across - MissilesWeaveMinDistance) / (MissilesWeaveFullDistance - MissilesWeaveMinDistance), 0.0f, 1.0f);

    if (share <= 0.0f)
    {
        return target;
    }

    constexpr float RadiansPerDegree = std::numbers::pi_v<float> / 180.0f;
    const float side = shotIndex % 2 == 0 ? 1.0f : -1.0f;
    const float yaw = std::atan2(dy, dx) + side * MissilesWeaveDegrees * RadiansPerDegree * share;
    return {source[0] + across * std::cos(yaw), source[1] + across * std::sin(yaw), target[2]};
}

float missileIntervalSeconds(SkillMastery mastery)
{
    switch (mastery)
    {
        case SkillMastery::Grandmaster:
            return 0.3f;
        case SkillMastery::Master:
            return 0.35f;
        default:
            return 0.4f;
    }
}

uint32_t runeLimit(SkillMastery mastery)
{
    return uint32_t(std::clamp(int(mastery) - 1, 1, 3));
}

float runeRootSeconds(SkillMastery mastery)
{
    return float(std::clamp(int(mastery), 2, 4));
}

float timeStopSeconds(uint32_t skillLevel)
{
    return std::min(TimeStopMaximumSeconds, TimeStopBaseSeconds + TimeStopSecondsPerPoint * float(skillLevel));
}

uint32_t timeStopCastsPerDay(uint32_t skillLevel)
{
    return std::min<uint32_t>(3, 1 + skillLevel / 10);
}

float timeStopActorSeconds(float seconds, bool boss)
{
    return boss ? seconds * TimeStopBossShare : seconds;
}

int32_t dailySpellDay(float gameMinutes)
{
    constexpr float DayStartMinutes = 3.0f * 60.0f;
    return int32_t(std::floor((gameMinutes - DayStartMinutes) / 1440.0f));
}

float forceWavePushDistance(SkillMastery mastery)
{
    const int metres = std::clamp(int(mastery), 1, 4) + 1;
    return float(metres) * UnitsPerMetre;
}

float silenceSeconds(SkillMastery mastery, uint32_t skillLevel)
{
    const float minutesPerPoint =
        mastery >= SkillMastery::Expert ? SilenceMinutesPerPoint : SilenceNoviceMinutesPerPoint;
    return actorEffectSecondsFromGameMinutes(minutesPerPoint * float(std::max<uint32_t>(1, skillLevel)));
}

int markDamagePercent(SkillMastery mastery)
{
    return 5 + 5 * std::clamp(int(mastery), 1, 4);
}

float markSeconds(uint32_t skillLevel)
{
    return actorEffectSecondsFromGameMinutes(MarkMinutesPerPoint * float(std::max<uint32_t>(1, skillLevel)));
}

float reaverRadius(SkillMastery mastery)
{
    const int metres = std::clamp(int(mastery), int(SkillMastery::Expert), int(SkillMastery::Grandmaster)) + 1;
    return float(metres) * UnitsPerMetre;
}

float reaverSeconds(uint32_t skillLevel)
{
    return actorEffectSecondsFromGameMinutes(ReaverMinutesPerPoint * float(std::max<uint32_t>(1, skillLevel)));
}

int reavedResistance(int resistance)
{
    return std::min(std::max(0, resistance) % 1000, 200) / 2;
}

int powerDrawRefund(int damageDealt, int cap)
{
    return std::clamp(damageDealt / 2, 0, std::max(0, cap));
}

float cageRadius(SkillMastery mastery)
{
    return (mastery >= SkillMastery::Grandmaster ? 4.0f : 3.0f) * UnitsPerMetre;
}

float cageSeconds(SkillMastery mastery, uint32_t skillLevel)
{
    const float perPoint =
        mastery >= SkillMastery::Grandmaster ? CageGrandmasterSecondsPerPoint : CageMasterSecondsPerPoint;
    return std::min(CageMaximumSeconds, CageBaseSeconds + perPoint * float(skillLevel));
}

float manaStormRange(SkillMastery mastery)
{
    return mastery >= SkillMastery::Grandmaster ? ManaStormGrandmasterRange : ManaStormRange;
}

float manaStormHalfAngleDegrees(SkillMastery mastery)
{
    return mastery >= SkillMastery::Grandmaster ? ManaStormGrandmasterHalfAngleDegrees : ManaStormHalfAngleDegrees;
}

bool insideCone(
    float sourceX,
    float sourceY,
    float yawRadians,
    float halfAngleDegrees,
    float range,
    float x,
    float y,
    float radius)
{
    const float deltaX = x - sourceX;
    const float deltaY = y - sourceY;
    const float distance = std::sqrt(deltaX * deltaX + deltaY * deltaY);
    const float edgeRadius = std::max(0.0f, radius);

    if (distance - edgeRadius > range)
    {
        return false;
    }

    // A body the source stands inside or touches is in front of it whichever way it faces.
    if (distance <= edgeRadius || distance <= 1.0f)
    {
        return true;
    }

    const float forward = (deltaX * std::cos(yawRadians) + deltaY * std::sin(yawRadians)) / distance;
    const float angle = std::acos(std::clamp(forward, -1.0f, 1.0f));
    const float widening = std::asin(std::min(1.0f, edgeRadius / distance));
    return angle <= halfAngleDegrees * std::numbers::pi_v<float> / 180.0f + widening;
}

std::optional<CrowdControl> standardCrowdControl(uint32_t spellId, SkillMastery mastery, uint32_t skillLevel)
{
    if (spellId == spellIdValue(SpellId::ArcaneSilence))
    {
        return CrowdControl{silenceSeconds(mastery, skillLevel), CrowdControlDiminishingReturns::ControlGroup};
    }

    if (spellId == spellIdValue(SpellId::ArcaneCage))
    {
        return CrowdControl{cageSeconds(mastery, skillLevel), CrowdControlDiminishingReturns::ParalyzeGroup};
    }

    if (spellId == spellIdValue(SpellId::ArcaneWardingRune))
    {
        return CrowdControl{runeRootSeconds(mastery), CrowdControlDiminishingReturns::ControlGroup};
    }

    return std::nullopt;
}
}
