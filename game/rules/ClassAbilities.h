#pragma once

#include "game/party/BattleOrders.h"

#include <cstdint>
#include <map>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
struct Character;
struct CharacterAttackResult;
struct GameRules;
class ClassSkillTable;
class ItemTable;
class SkillRules;
enum class SkillMastery;

// The class ability pages (devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md phase 3; devdocs/hotn/CLASSES.md "The Runes
// page", "The Fury page"): the Barbarian's Fury (Cleave, Second Wind, Frenzy; in a MAW solo run Terrify, Second Wind,
// Whirlwind) and the Jarl's Runes (Thunder Rune, Thunder Bolt, Thunderclap). Each is a spell row (155-162, SpellIds.h)
// known from its skill's mastery alone (SpellSchool.h masteryKnownSpell), cast through the shared spell path
// (PartySpellSystem::castSpell), which checks and pays the class bar (ClassResources.h) in place of spell points. The
// numbers are the layer's data
// (engine/layers/advanced_classes/class_abilities.yml), the same under every ruleset, party or solo, real time or
// turn-based; Grandmaster changes some of them. Character::classAbilities holds what runs (ClassAbilityState.h).
enum class ClassAbilityEffect : uint8_t
{
    Cleave,
    SecondWind,
    Frenzy,
    ThunderRune,
    // A thrown hammer at one monster (a class ability's missile, PartySpellSystem): a share of a blow and a stun.
    ThunderBolt,
    Thunderclap,
    // The Barbarian's solo page (offered only where talents are active): a roar that frightens the monsters around
    // him, and a spin that strikes everything in reach several times.
    Terrify,
    Whirlwind,
};

// Where the rules offer an ability (class_abilities.yml `talent_run`): everywhere (true), not where talents are active
// (false: a MAW solo run, whose talents repeat it), or only there (only: the Barbarian's solo page).
enum class ClassAbilityRun : uint8_t
{
    Everywhere,
    NotWithTalents,
    OnlyWithTalents,
};

// What a cast takes from the bar.
enum class ClassAbilitySpend : uint8_t
{
    // `cost` points.
    Cost,
    // The whole bar, at least `cost` of it.
    WholeBar,
    // The whole bar, which must be full.
    FullBar,
};

// One mastery's numbers; the per-point values are per point of the page's skill, a share is in per cent.
struct ClassAbilityNumbers
{
    ClassAbilitySpend spend = ClassAbilitySpend::Cost;
    float cost = 0.0f;
    // seconds + perPoint x skill, at least minimum.
    float cooldownSeconds = 0.0f;
    float cooldownPerPoint = 0.0f;
    float cooldownMinimum = 0.0f;
    // seconds + perPoint x skill, at most maximum (0: no cap).
    float durationSeconds = 0.0f;
    float durationPerPoint = 0.0f;
    float durationMaximum = 0.0f;
    // base + perPoint x skill, at most cap: the share of a blow the ability adds or strikes with.
    float shareBase = 0.0f;
    float sharePerPoint = 0.0f;
    float shareCap = 0.0f;
    // Thunder Rune on a lone target (no other monster within radius): base + perPoint x skill per cent of the blow,
    // at most cap, strikes the struck monster itself (0: nothing).
    float loneShareBase = 0.0f;
    float loneSharePerPoint = 0.0f;
    float loneShareCap = 0.0f;
    // The cast's recovery: the caster's current melee recovery divided by this (the Runes page: a third), in place of
    // the spell row's recovery; 0 keeps the row's.
    float meleeRecoveryDivisor = 0.0f;
    // Cleave: the blows it lasts, the monsters each strikes beside the target and how near the target they stand.
    int blows = 0;
    int targets = 0;
    float radius = 0.0f;
    // Second Wind: the heal, in per cent of maximum HP, per bar point spent.
    float healPercentPerBarPoint = 0.0f;
    // Frenzy: secondsPerBarPoint x the bar spent x (1 + skillPercent x skill / 100), the skill's factor at most
    // maximumSkillScale; damage and attack speed up by their per cent; each kill adds killSeconds, all kills at most
    // killSecondsMaximum.
    float secondsPerBarPoint = 0.0f;
    float skillPercent = 0.0f;
    float maximumSkillScale = 1.0f;
    float damagePercent = 0.0f;
    float speedPercent = 0.0f;
    float killSeconds = 0.0f;
    float killSecondsMaximum = 0.0f;
    // Thunderclap: a cone from the caster along its view (the whole angle, its reach), each monster in it struck for
    // blowPercent of the caster's blow, pushed and stunned. Thunder Bolt: a monster within `range` struck by its
    // missile for the share of a blow and stunned stunSeconds.
    float coneDegrees = 0.0f;
    float range = 0.0f;
    float blowPercent = 0.0f;
    float push = 0.0f;
    float stunSeconds = 0.0f;
    // Whirlwind: its spins, one each spinInterval seconds from the cast (the first at once), each striking every monster
    // within `radius` all around for the share of a whole blow. Terrify's radius is its roar's, its duration the fear's.
    int spins = 0;
    float spinInterval = 0.0f;
};

struct ClassAbilityDefinition
{
    uint32_t spellId = 0;
    std::string id;
    ClassAbilityEffect effect = ClassAbilityEffect::Cleave;
    // Where talents are active (a MAW solo run) the Barbarian's page has Terrify, Second Wind and Whirlwind instead of
    // Cleave, Second Wind and Frenzy (CLASSES.md "Where talents are active"), a fixed mode check, not a look at the
    // talents learned.
    ClassAbilityRun run = ClassAbilityRun::Everywhere;
    ClassAbilityNumbers normal;
    ClassAbilityNumbers grandmaster;
};

class ClassAbilityTable
{
public:
    // class_abilities.yml: `abilities: [...]`; nothing (and `error`) when it does not read.
    static std::optional<ClassAbilityTable> parse(const std::string &yamlText, std::string &error);
    // Another layer's abilities after these; a spell both name keeps the later one.
    void append(const ClassAbilityTable &other);
    const std::vector<ClassAbilityDefinition> &abilities() const;
    const ClassAbilityDefinition *find(uint32_t spellId) const;

private:
    std::vector<ClassAbilityDefinition> m_abilities;
};

// The loaded abilities (GameDataLoader binds them with the class bars); an empty table when none is bound.
const ClassAbilityTable &classAbilityTable();
void bindClassAbilityTable(const ClassAbilityTable *pTable);
const ClassAbilityDefinition *classAbility(uint32_t spellId);

namespace ClassAbilities
{
// Whether the rules offer the ability: not the Barbarian's Cleave and Frenzy where talents are active, his Terrify and
// Whirlwind only there.
bool offered(const GameRules &rules, uint32_t spellId);
// The spell a page shows in a place (classAbilityPageSlotSpell): the solo page's ability that takes it where the rules
// offer that one, else the place's own spell.
uint32_t pageSpell(const GameRules &rules, uint32_t slotSpellId);
// The ability's numbers at a mastery (Grandmaster's own from Grandmaster).
const ClassAbilityNumbers &numbersAt(const ClassAbilityDefinition &ability, SkillMastery mastery);
// The skill's level and mastery the character has of the ability's page (0 and None without it).
uint32_t skillLevel(const Character &character, uint32_t spellId);
SkillMastery skillMastery(const Character &character, uint32_t spellId);
// The numbers for the character's own mastery; null for a spell that is no class ability.
const ClassAbilityNumbers *numbersFor(const Character &character, uint32_t spellId);

// A share (per cent) at the skill's level, capped.
float sharePercent(const ClassAbilityNumbers &numbers, uint32_t skillLevel);
// The cooldown a cast starts, at the character's skill.
float cooldownSeconds(const Character &character, uint32_t spellId);
// The bar a cast needs at least, and what it would spend now (0 when it cannot).
float barNeeded(const Character &character, uint32_t spellId);
float barSpent(const Character &character, uint32_t spellId);
// The cost as the interface shows it beside the bar's name: "15", "30-100" for a whole bar of at least 30, "100" for a
// full bar; empty for a spell that is no class ability.
std::string costText(const Character &character, uint32_t spellId);
// Whether the ability's effect still runs on the character (a rune burns, Cleave has blows left, Frenzy rages): its
// battle order waits for it to end.
bool effectRunning(const Character &character, uint32_t spellId);
// An ability whose effect runs on the character, as the portrait popup lists it with the spell buffs: Cleave's blows
// left, Whirlwind's spins left, or the seconds Thunder Rune and Frenzy have left (zero for the counted ones).
struct RunningAbility
{
    uint32_t spellId = 0;
    uint32_t count = 0;
    float seconds = 0.0f;
};
// The character's running abilities in the table's order (Terrify runs on monsters, so it is never one).
std::vector<RunningAbility> runningAbilities(const Character &character);
// Why the character cannot use the ability now beyond its cooldown: its effect still runs, Frenzy holds the bar as
// its timer, or the bar cannot pay. Nothing when it can.
std::optional<std::string> castRefusal(const Character &character, uint32_t spellId, const std::string &spellName);
// Second Wind at full health: refused, so its heal is not lost with the bar it would spend. Nothing for others.
std::optional<std::string> healthRefusal(const Character &character, uint32_t spellId, int maximumHealth);
// Takes what the cast spends from the bar and returns it; the spend enrages the character (ClassResources::enrage).
float spend(Character &character, uint32_t spellId);

// The effects that run on the caster, after the bar was paid (`barSpent`): Cleave's blows, a rune's seconds, Frenzy's
// timer. Second Wind's heal is the party's (secondWindHeal); Thunderclap strikes the world (PartySpellSystem).
void start(Character &character, uint32_t spellId, float barSpent);
// Second Wind's heal for the bar spent.
int secondWindHeal(const Character &character, uint32_t spellId, float barSpent, int maximumHealth);

bool frenzyRunning(const Character &character);
// Runs the character's ability timers down by seconds (cooldown seconds), Enrage's too; Frenzy's bar follows its
// timer.
void advance(Character &character, float seconds);
// A kill by the character: Frenzy runs longer (to its cap).
void killed(Character &character);

// Frenzy's built-in part of the class bonuses: its own damage per cent (0 when it does not run) and what a weapon
// attack's recovery is multiplied by.
float frenzyDamagePercent(const Character &character);
float frenzyRecoveryScale(const Character &character);

// The share (0..1) of a blow a running Cleave strikes each monster beside the target with, and how many; 0 when none.
float cleaveShare(const Character &character);
int cleaveTargets(const Character &character);
float cleaveRadius(const Character &character);
// A blow that landed while Cleave runs: one of its blows is used.
void cleaveBlowUsed(Character &character);
// A burning Thunder Rune: the share (0..1) of a blow its lightning strikes one more monster with, and the reach of the
// jump from the target; 0 when none.
float thunderRuneShare(const Character &character);
float thunderRuneRadius(const Character &character);
// A burning Thunder Rune with no other monster within its radius: the share (0..1) of the blow its lightning strikes
// the struck monster itself with (phase 7's ruling, 2026-12-12); 0 when none.
float thunderRuneLoneShare(const Character &character);
// The divisor of the caster's melee recovery that the ability's cast recovers in (meleeRecoveryDivisor); 0 when the
// spell row's recovery applies.
float meleeRecoveryDivisor(const Character &character, uint32_t spellId);

// Thunder Bolt: how far its monster may stand (0 for another ability: no reach of its own), the share (0..1) of a
// blow its hammer strikes with at the character's skill (capped), and its stun's seconds before the rules'
// crowd-control limits (SpellRules::classAbilityHoldSeconds).
float targetRange(const Character &character, uint32_t spellId);
float thunderBoltShare(const Character &character);
float thunderBoltStunSeconds(const Character &character);

// Terrify: the roar's radius and the fear's seconds at the character's skill (capped), before the rules' crowd-control
// limits (SpellRules::classAbilityHoldSeconds: MAW's diminishing returns, a boss or an Unstoppable monster half).
float terrifyRadius(const Character &character);
float terrifySeconds(const Character &character);

// Whirlwind (ADVANCED_CLASSES_IMPLEMENTATION.md, "The Barbarian's solo page"): while it spins the character walks but
// neither attacks nor uses an ability or a talent; the full bar it spent enrages him (ClassResources::enrage).
bool whirlwindSpinning(const Character &character);
// The share (0..1) of a whole blow each spin strikes every monster within whirlwindReach with, capped; 0 when none.
float whirlwindShare(const Character &character);
float whirlwindReach(const Character &character);
// The seconds from one spin to the next (and one spin's length); 0 when none.
float whirlwindSpinInterval(const Character &character);
// Takes the next spin when it is due (the first at the cast, then one each interval): true when one is to be struck
// now; call again for another overdue. allNow: every spin left (turn-based combat's one action), the last ending it.
bool takeWhirlwindSpin(Character &character, bool allNow = false);
// What the spinning character is refused (an attack, an ability, a talent), or nothing.
std::optional<std::string> spinRefusal(const Character &character);

// The class ability pages' masteries without a teacher (CLASSES.md "Masteries come by themselves"): each mastery the
// page's skill level reached at the rules' levels (SkillRules::masteryRequiredLevel: Standard 4, 7 and 10; MAW its
// mode's), never past the class step's cap. Every ability the new mastery unlocks gets its default order. The status
// line's text, or empty when nothing changed.
std::string grantMasteries(Character &character, const SkillRules &skills, const ClassSkillTable *pClassSkillTable);

// What the status line says after a cast (`amount`: Second Wind's HP, the monsters Terrify frightened).
std::string statusText(
    const Character &character, uint32_t spellId, const std::string &spellName, float barSpent, int amount);
}
}
