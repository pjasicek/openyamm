#pragma once

#include <array>
#include <cstdint>
#include <optional>
#include <random>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
struct Character;
struct ItemDefinition;
struct ItemWield;
struct CharacterAttackResult;
class ItemTable;
enum class EquipmentSlot : uint8_t;
enum class CombatDamageType;
enum class CharacterAttackMode;

// The class weapon rules (docs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md phase 4; docs/hotn/CLASSES.md "Two
// maces", "Knockback on every blow", "A two-handed weapon in each hand", "Weapons and the drawback"): what a class line
// holds in which hand, the share and recovery of a pair of two-handers, its point-blank shots and the Jarl's knockback.
// The numbers are the layers' data (engine/layers/<id>/class_weapons.yml), the same under every ruleset, party or solo.
// The shared item rules read them (ItemRules::wield, GameMechanics' equip plan and refusal, Party::tryEquipItemOnMember,
// both rulesets' melee rows and recovery, the party attack's choice of a shot).

// The Jarl's knockback: every blow of a hand holding one of `weapons` shoves the monster `push` units, never past the
// monster's own melee reach of the party less `keepMargin` (it stays where it hits back), with the ordinary hit-reaction
// rules. A boss (SpellRules::ignoresCrowdControl) is pushed bossShare as far and never interrupted. A critical blow
// may interrupt a monster's wind-up: under MAW through the paralysis group's diminishing returns (interruptMawSeconds
// recorded, refused once the group's share of the last 20 s reaches its first step), under Standard once per
// interruptStandardCooldownSeconds per monster (the monster keeps the time).
struct ClassKnockback
{
    std::vector<std::string> weapons;
    float push = 0.0f;
    float keepMargin = 0.0f;
    float bossShare = 0.5f;
    float interruptStandardCooldownSeconds = 0.0f;
    float interruptMawSeconds = 0.0f;
};

// The Marksman's two passives (CLASSES.md "The two passives"), under every ruleset, on every arrow and blaster shot:
// Precision multiplies the shot's own damage (the roll, before MAW's crit; never the bow's enchantment, aura or
// artifact damage), and Elemental infusion adds infusionPercent of that damage as one element picked at random from
// infusionElements, resisted by the monster's resistance to it. They are the class's own and stay outside the class bar
// bonus cap (ClassResourceDefinition::damageCapPercent, the Barbarian's and the Jarl's).
struct ClassShotPassives
{
    float precisionPercent = 0.0f;
    float infusionPercent = 0.0f;
    std::vector<CombatDamageType> infusionElements;
};

// Under MAW only (CLASSES.md "Blasters under MAW"): the line's blasters train on `skill` (Bow) and shoot as a bow of
// the same item power: the bow's ranged rows and skill damage, its delay at the blaster's item level, divided by
// masterDelayDivisor from Master of the skill (the measured worth of the second arrow), with the blaster's own
// enchantment and Fire Aura. The shot stays energy, as every blaster's (user, 2026-12-11). `shootsAs` names the bow
// skill whose pace and speed row the blaster takes when it trains on another skill (the Kreegan lines: trained on
// Blaster, paced as a Bow; docs/kreegan/CLASSES_AND_MAGIC.md "Blasters"); empty: the skill itself.
struct ClassMawBlaster
{
    std::string skill;
    std::string shootsAs;
    float masterDelayDivisor = 1.0f;

    const std::string &paceSkill() const
    {
        return shootsAs.empty() ? skill : shootsAs;
    }
};

// Under Standard only: the line's blasters recover as a weapon of `shootsAs` (the Kreegan lines: a Bow), with that
// weapon's base recovery, its skill's speed from Expert (paid with the blaster's own skill level) and the missile
// floor, in place of Standard's flat blaster recovery and its setting's floor, which may be 0.
struct ClassStandardBlaster
{
    std::string shootsAs;
};

// Under MAW only: the line's weapons of `skill` speed up by perPoint[mastery] per cent a point of the skill, in place
// of MAW's own row for that skill (None, Novice, Expert, Master, Grandmaster; paid once for both hands, as MAW pays a
// skill). The Jarl's maces: MAW's Mace row has no speed, so his two maces swung at half the Champion's damage a second
// (phase 7, ADVANCED_CLASSES_IMPLEMENTATION.md; the deciders' ruling, 2026-12-12).
struct ClassMawSkillSpeed
{
    std::string skill;
    std::array<double, 5> perPoint = {};
};

// Under Standard only: with a one-handed weapon of `weapons` in each hand, each deals `share` of its damage rows (the
// Jarl's two maces; Standard's dual wield adds both hands' dice whole). Outside the class bar bonus cap, as the
// Barbarian's pair; no recovery change.
struct ClassStandardPair
{
    std::vector<std::string> weapons;
    float share = 1.0f;
};

struct ClassWeaponRule
{
    // The class kinds (class_extra.txt) the rule is for: every step of their lines.
    std::vector<uint32_t> classKinds;
    // Two-handed weapons of these skills go in either hand (the Barbarian: swords, axes and maces). With a weapon in
    // each hand such a two-hander deals pairShare of its damage rows (a penalty, outside the class bonus cap), and the
    // attack recovers at the slower weapon's pace plus pairRecoveryPercent.
    std::vector<std::string> eitherHandTwoHanders;
    float pairShare = 1.0f;
    float pairRecoveryPercent = 0.0f;
    // One-handed weapons of these skills also go in the off hand, at any mastery (the Jarl's mace).
    std::vector<std::string> offHandWeapons;
    // Whether the class may carry a shield and hold a melee weapon (the Marksman: neither).
    bool shield = true;
    bool meleeWeapons = true;
    // Whether the class may hold a wand (the Marksman: no; scrolls stay usable).
    bool wands = true;
    // A blaster and a bow exclude each other: wearing one puts the other in the bags (the Marksman).
    bool oneRangedWeapon = false;
    // Attack shoots even at melee range, in party play and turn-based combat too (PartyAttackConfig::preferBow).
    bool preferBow = false;
    std::optional<ClassKnockback> knockback;
    std::optional<ClassShotPassives> shotPassives;
    std::optional<ClassMawBlaster> mawBlaster;
    std::optional<ClassMawSkillSpeed> mawSkillSpeed;
    std::optional<ClassStandardPair> standardPair;
    std::optional<ClassStandardBlaster> standardBlaster;
    // Every damage the character takes, from any source, is this many per cent more (the Barbarian: 15; the user,
    // 2026-12-12), after resistances and armour, before shields take their share (Party::applyDamageToMember).
    float damageTakenPercent = 0.0f;
    // The line's own starting weapon for a skill (item id), in place of the creation kit's for that skill; a hired
    // member's generated weapon of the skill takes the same hold, one- or two-handed (the Barbarian: two-handers).
    std::vector<std::pair<std::string, uint32_t>> starterWeapons;
};

class ClassWeaponTable
{
public:
    // class_weapons.yml: `classes: [...]`; nothing (and `error`) when it does not read.
    static std::optional<ClassWeaponTable> parse(const std::string &yamlText, std::string &error);
    // Another layer's rules after these; a class kind both name keeps the later one.
    void append(const ClassWeaponTable &other);
    const std::vector<ClassWeaponRule> &rules() const;
    const ClassWeaponRule *forClassKind(uint32_t classKind) const;

private:
    std::vector<ClassWeaponRule> m_rules;
};

// The loaded rules (GameDataLoader binds them with the class bars); an empty table when none is bound.
const ClassWeaponTable &classWeaponTable();
void bindClassWeaponTable(const ClassWeaponTable *pTable);
// The rule of the character's class, by its kind in the class registry; null for a class with none.
const ClassWeaponRule *classWeaponRuleOf(const Character &character);

namespace ClassWeapons
{
// A melee weapon (sword to staff, spears; not a blaster, a bow or a shield).
bool meleeWeapon(const ItemDefinition &item);

// The class's last word on how the character holds the item (after the ruleset's wield): a two-hander of
// eitherHandTwoHanders in one hand and either, a one-handed offHandWeapons weapon in the off hand.
void applyWield(const Character &character, const ItemDefinition &item, ItemWield &wield);
// Why the character's class may not wear the item at all (a shield, a melee weapon), as the status line says it;
// nothing when it may.
std::optional<std::string> equipRefusal(const Character &character, const ItemDefinition &item);
// The slot whose item goes to the bags when the character wears the item: the other ranged weapon of a class with one
// (a blaster in the main hand and a bow); nothing when none must go.
std::optional<EquipmentSlot> excludedSlot(
    const Character &character, const ItemDefinition &item, const ItemTable *pItemTable);

// The share of a weapon's damage rows the hand deals: the pair share for an eitherHandTwoHanders two-hander while the
// other hand holds a melee weapon too, else 1.
float handShare(const Character &character, const ItemDefinition &hand, const ItemDefinition *pOtherHand);
// Standard's share of the hand's damage rows: handShare, times the standard_pair share while both hands hold its
// one-handed weapons (the Jarl's maces). Only the engine's (Standard's) damage rows read it.
float standardHandShare(const Character &character, const ItemDefinition &hand, const ItemDefinition *pOtherHand);
// What the slower weapon's recovery is multiplied by for such a pair (1: none).
float pairRecoveryScale(const Character &character, const ItemDefinition *pMainHand, const ItemDefinition *pOffHand);

// Whether Attack shoots even at melee range, unless a universal melee weapon is in hand.
bool prefersBow(const Character &character, const ItemTable *pItemTable);

// Whether the main hand holds an intact blaster that is the class's ranged weapon (a oneRangedWeapon class, the
// Marksman line: a blaster or a bow, never both). The solo bow talents count it as his bow; no other class's blaster.
bool classBlasterInHand(const Character &character, const ItemTable *pItemTable);
// Whether an attack of this mode is a bow shot to the solo bow talents: the bow's, or such a blaster's.
bool shootsAsBow(const Character &character, CharacterAttackMode mode, const ItemTable *pItemTable);
// The sentence the bow talents' card adds for such a class; empty for any other.
std::string classBlasterTooltip(const Character &character);

// What every damage the character takes is multiplied by (damageTakenPercent; 1 for a class without it).
float damageTakenScale(const Character &character);

// The class's shot passives (the Marksman's); null for a class without them.
const ClassShotPassives *shotPassives(const Character &character);
// Both applied to a resolved arrow or blaster shot (a ruleset's resolveCharacterAttack, before it adds the weapon's
// enchantment, aura and artifact damage): Precision scales attack.damage and its range, and Elemental infusion sets
// attack.infusionDamage to its share of the scaled damage in an element drawn from rng.
void applyShotPassives(const Character &character, CharacterAttackResult &attack, std::mt19937 &rng);
// The skill popup's paragraph on the passives (for the Bow and Blaster skills); empty without them.
std::string shotPassivesTooltip(const Character &character);
// The element's name as a hit line names an infusion ("fire").
std::string infusionElementName(CombatDamageType type);

// The class's MAW blaster rule (the Marksman's: blasters on the Bow skill); null for a class without one. Only MAW's
// rules read it.
const ClassMawBlaster *mawBlaster(const Character &character);
// The class's Standard blaster rule (the Kreegan lines': blasters recover as bows); null for a class without one. Only
// Standard's rules read it.
const ClassStandardBlaster *standardBlaster(const Character &character);
// The class's MAW speed row for weapons of `skill` (the Jarl's maces); null when the class has none for it. Only MAW's
// rules read it.
const ClassMawSkillSpeed *mawSkillSpeed(const Character &character, const std::string &skill);
// The class's own starting weapon (item id) for `skill`, in place of the creation kit's; nothing when it has none.
std::optional<uint32_t> starterWeapon(const Character &character, const std::string &skill);

// The knockback of the character's blows: its class's, while a hand holds one of its weapons; null otherwise.
const ClassKnockback *knockback(const Character &character, const ItemTable *pItemTable);
// How far a blow pushes a monsterCentreDistance away from the party (horizontal centres) whose melee reaches the party
// up to keepDistance: the push (bossShare of it for a boss), never past keepDistance less the margin; 0 when it is
// already there.
float pushDistance(const ClassKnockback &knockback, float keepDistance, float monsterCentreDistance, bool boss);
}
}
