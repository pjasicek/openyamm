#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>

namespace OpenYAMM::Game
{
enum class SkillMastery;

// What a monster's Arcane debuffs add to a party spell or missile that strikes it (resolveDamageToMonster).
struct ArcaneHitModifiers
{
    // Arcane Mark: the percent more the monster takes from party spells (0: unmarked).
    int spellDamageTakenPercent = 0;
    // Spell Reaver: its nine magic resistances count half (ArcaneSpell::reavedResistance).
    bool magicResistancesHalved = false;
};

// Arcane Magic's phase 2A spells (devdocs/plans/SPELLBOOK_EXPANSION_STUDY.md section 4,
// devdocs/plans/arcane_implementation/PHASE2A_SPELLS.md): every number spells.txt has no column for, and the pure rules
// built on them. Costs, recovery and damage dice stay in spells.txt (MAW: rulesets/maw/content/spells_patch.txt); MAW's
// Silence and Cage durations are its crowd-control rows (mawCrowdControlSpell). Distances are world units, 105 to the
// metre as the effects are authored; durations are actor effect seconds with a game minute counted as 60, as
// GameplayActorService's minutesToSeconds counts every other monster debuff, except Arcane Cage's, which the study
// gives in seconds.
namespace ArcaneSpell
{
constexpr float UnitsPerMetre = 105.0f;
constexpr float SecondsPerGameMinute = 60.0f;

// Force Wave: a 90 degree cone within 4 m of the caster; pushed 2/3/4/5 m by mastery, staggered half a second.
constexpr float ForceWaveRange = 4.0f * UnitsPerMetre;
constexpr float ForceWaveHalfAngleDegrees = 45.0f;
constexpr float ForceWaveStaggerSeconds = 0.5f;
// Silence: 1 game minute a skill point at Novice, 1.5 from Expert; a Master Silence breaks a cast in progress with
// this stagger; a Grandmaster's also silences every monster within 5 m of its target.
constexpr float SilenceNoviceMinutesPerPoint = 1.0f;
constexpr float SilenceMinutesPerPoint = 1.5f;
constexpr float SilenceBreakCastSeconds = 0.5f;
constexpr float SilenceGrandmasterRadius = 5.0f * UnitsPerMetre;
// Arcane Mark: +10/15/20/25 % from spells for 1 game minute a skill point; at Grandmaster the mark of a monster that
// dies jumps to the nearest living hostile monster within this range (a choice: the study names no range).
constexpr float MarkMinutesPerPoint = 1.0f;
constexpr float MarkJumpRange = 15.0f * UnitsPerMetre;
// Spell Reaver: aimed at a monster like Implosion, a burst centred on it of radius 3/4/5 m (Expert/Master/
// Grandmaster), resistances halved for 1 game minute a skill point, energy shields take triple damage.
constexpr float ReaverMinutesPerPoint = 1.0f;
constexpr float ReaverShieldDamageMultiplier = 3.0f;
// Power Draw: the first hit on a spellcasting monster returns half its damage as spell points, at most 30 under
// Standard and at most twice the cast's cost under MAW (SpellRules::powerDrawRefundCap).
constexpr int PowerDrawStandardRefundCap = 30;
constexpr int PowerDrawMawRefundCostMultiple = 2;
// Arcane Cage: radius 3 m (Master) or 4 m (Grandmaster); holds 2 s plus 0.1 s (Master) or 0.15 s (Grandmaster) a
// skill point, at most 6 s.
constexpr float CageBaseSeconds = 2.0f;
constexpr float CageMasterSecondsPerPoint = 0.1f;
constexpr float CageGrandmasterSecondsPerPoint = 0.15f;
constexpr float CageMaximumSeconds = 6.0f;
// Mana Storm: a 60 degree cone up to 7 m, at Grandmaster 90 degrees up to 9 m: a short reach for a blow harder than
// Inferno's (spells.txt: 15 + 2-6 a point against Inferno's 12 + 2; MAW 10 + 1-11 against 10 + 1-5).
constexpr float ManaStormRange = 7.0f * UnitsPerMetre;
constexpr float ManaStormHalfAngleDegrees = 30.0f;
constexpr float ManaStormGrandmasterRange = 9.0f * UnitsPerMetre;
constexpr float ManaStormGrandmasterHalfAngleDegrees = 45.0f;

// Phase 2B (devdocs/plans/arcane_implementation/PHASE2B_SPELLS.md).
// Arcane Missiles: the count is the table's projectile column (3/5/7); one leaves every 0.4/0.35/0.3 s (Expert/Master/
// Grandmaster), the caster recovering the volley's flight plus the table's recovery. A solo hero channels it instead,
// paying each missile as it leaves, and recovers MissilesChannelRecoveryTicks once the channel ends.
constexpr int MissilesChannelRecoveryTicks = 30;
// Each missile aimed at a monster leaves turned MissilesWeaveDegrees off its line, seen from above, the first to the
// left, the next to the right and so on; it homes round at MissilesTurnRadiansPerSecond in every ruleset (MAW's own
// homing turns so fast it would fly straight), so the volley curves in from both sides. Nearer than
// MissilesWeaveFullDistance the turn shrinks, to none at MissilesWeaveMinDistance, so a missile never circles a monster
// close by.
constexpr float MissilesWeaveDegrees = 30.0f;
constexpr float MissilesWeaveMinDistance = 2.5f * UnitsPerMetre;
constexpr float MissilesWeaveFullDistance = 8.0f * UnitsPerMetre;
constexpr float MissilesTurnRadiansPerSecond = 6.2831853f;
// How far a missile whose target died looks for the nearest other monster.
constexpr float MissilesRetargetRange = 20.0f * UnitsPerMetre;
// ... and only ahead: within this angle, seen from above, of where the caster looks (a volley's next missile) or of
// where the missile flies, about the screen's half width (never a monster behind the hero).
constexpr float MissilesRetargetHalfAngleDegrees = 50.0f;
// Warding Rune: a monster within 2 m sets it off; the blast reaches 3 m. 1/2/3 runes a caster (the oldest goes),
// rooting 2/3/4 s (Expert/Master/Grandmaster).
constexpr float RuneTriggerRange = 2.0f * UnitsPerMetre;
constexpr float RuneBlastRadius = 3.0f * UnitsPerMetre;
constexpr int RuneDamageDiceSides = 6;
// Spell Reaver's burst where it strikes (sounds.txt arcane_reaver_impact).
constexpr uint32_t ReaverImpactSoundId = 47005;
// Arcane Cage's bars breaking where a cage ends (sounds.txt arcane_cage_break).
constexpr uint32_t CageBreakSoundId = 47013;
// The holds the worlds show on a monster while they last (showArcaneHolds): bits of its mask, each with the spell whose
// creature_hold look (spell_auras.yml) shows it: Arcane Cage (141), a Warding Rune's root (139) and Arcane Mark's
// sigil (136; it leaves a monster that dies and appears on the one a Grandmaster's mark jumps to).
constexpr uint8_t HoldCage = 1;
constexpr uint8_t HoldRoot = 2;
constexpr uint8_t HoldMark = 4;
struct HoldLook
{
    uint8_t hold;
    uint32_t spellId;
};
constexpr HoldLook HoldLooks[] = {{HoldCage, 141}, {HoldRoot, 139}, {HoldMark, 136}};
// Time Stop: 3 s plus 0.2 s a skill point, at most 10; bosses (and MAW's Unstoppable) freeze half as long. Once a day
// plus once per 10 points, at most 3 times. A party and a solo hero alike recover the table's 30 ticks (0.5 s) and
// wait out its 30 s cooldown (spells.txt, SpellCooldowns.h; user, 2026-12-08). A stop always runs in real time: cast
// in turn-based combat it ends turn-based mode, which cannot start again while it holds (GameSession,
// GameplayScreenRuntime::toggleTurnBasedMode; user, 2026-12-08). A frozen monster takes its damage but no hit
// reaction, sound or turn; one killed stays standing as it froze (dead to targeting by its 0 HP) and starts dying,
// with its death cry, killed event and drops, when its freeze ends (the worlds' updateTimeStop; user, 2026-12-08).
constexpr float TimeStopBaseSeconds = 3.0f;
constexpr float TimeStopSecondsPerPoint = 0.2f;
constexpr float TimeStopMaximumSeconds = 10.0f;
constexpr float TimeStopBossShare = 0.5f;

float missileIntervalSeconds(SkillMastery mastery);
// The point missile `shotIndex` of a volley leaves towards: the target turned about the source, seen from above, as
// MissilesWeaveDegrees says, at the same distance and height (the homing's aim height comes from it).
std::array<float, 3> missileWeaveAim(
    const std::array<float, 3> &source, const std::array<float, 3> &target, size_t shotIndex);
uint32_t runeLimit(SkillMastery mastery);
float runeRootSeconds(SkillMastery mastery);
float timeStopSeconds(uint32_t skillLevel);
uint32_t timeStopCastsPerDay(uint32_t skillLevel);
// A monster's freeze from a stop of `seconds`: half for a boss.
float timeStopActorSeconds(float seconds, bool boss);
// The day of the daily spell counters (Armageddon, Time Stop): it starts at 03:00, as the weather's.
int32_t dailySpellDay(float gameMinutes);

float forceWavePushDistance(SkillMastery mastery);
float silenceSeconds(SkillMastery mastery, uint32_t skillLevel);
int markDamagePercent(SkillMastery mastery);
float markSeconds(uint32_t skillLevel);
float reaverRadius(SkillMastery mastery);
float reaverSeconds(uint32_t skillLevel);
// A reaved resistance: the resistance as the rules cap it (0-200, MAW's coded values above 999 read modulo 1000),
// halved, so an immunity (200) becomes 100.
int reavedResistance(int resistance);
// The spell points a Power Draw hit returns: half the damage dealt, at most `cap`.
int powerDrawRefund(int damageDealt, int cap);
float cageRadius(SkillMastery mastery);
float cageSeconds(SkillMastery mastery, uint32_t skillLevel);
float manaStormRange(SkillMastery mastery);
float manaStormHalfAngleDegrees(SkillMastery mastery);
// Whether a body of `radius` at (x, y) is inside the flat cone from the source along yaw (forward = cos, sin): its
// near edge within range and its direction within the half angle, widened by the angle its radius covers.
bool insideCone(
    float sourceX,
    float sourceY,
    float yawRadians,
    float halfAngleDegrees,
    float range,
    float x,
    float y,
    float radius);
// Standard's hold of an Arcane crowd-control spell before diminishing returns and its diminishing-returns group
// (CrowdControlDiminishingReturns: Silence the control group, Cage paralysis); nothing for any other spell.
struct CrowdControl
{
    float seconds = 0.0f;
    int group = 0;
};
std::optional<CrowdControl> standardCrowdControl(uint32_t spellId, SkillMastery mastery, uint32_t skillLevel);
}
}
