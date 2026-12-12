#pragma once

#include <array>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
struct Character;
struct CharacterAttackResult;
class ItemTable;

// The class bars (devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md, phase 2; devdocs/hotn/CLASSES.md "Rage instead of
// SP", "Runic Power instead of SP"): a class line whose bar takes the place of spell points. Such a class has no SP
// pool at all (GameMechanics::calculateEffectiveCharacterMaxSpellPoints is 0, so no item, stat, potion, regeneration
// or Meditation gives any); its bar fills in fights and drains after them, and the HUD draws it where the SP bar is,
// in the bar's colour. The numbers are the layers' data (engine/layers/<id>/class_resources.yml), the same under
// every ruleset, party or solo, real time or turn-based. Character::classResource holds the bar (saved).
struct ClassResourceDefinition
{
    std::string id;
    // English, shown through Engine::localize: the bar's name where "SP" or "Spell Points" would show, and the
    // character sheet's explanation of it.
    std::string name;
    std::string description;
    // The class kinds (class_extra.txt) whose bar it is.
    std::vector<uint32_t> classKinds;
    // The fill's shading across its thickness, light to dark, 0xRRGGBB; the glow when full takes the first.
    std::array<uint32_t, 3> colors = {};
    float maximum = 100.0f;
    // A blow that landed (a melee hit): perRecoverySecond for each second of the swing's recovery (fast swings give
    // less each; WoW's rage rule, user 2026-12-12), for each hand that holds a weapon of blowWeapons (perHand: the off
    // hand offHandShare of the main hand's), else once; an empty blowWeapons takes any blow, unarmed too. A talent's
    // extra blow (Cleave's other monsters) gives none.
    float perRecoverySecond = 0.0f;
    std::vector<std::string> blowWeapons;
    bool perHand = false;
    float offHandShare = 1.0f;
    // blowNeedsDamage: only a blow that took the monster's HP fills (a miss or a fully absorbed hit gives nothing); a
    // killing blow's gain is multiplied by killMultiplier (the Jarl's Runic Power, the user 2026-12-12).
    bool blowNeedsDamage = false;
    float killMultiplier = 1.0f;
    // Every monster's hit that took HP: perHitTaken plus perHealthPercentTaken for each per cent of the character's
    // full HP it took, at most hitTakenCap (0: no cap; WoW's rage from damage taken, user 2026-12-12).
    float perHitTaken = 0.0f;
    float perHealthPercentTaken = 0.0f;
    float hitTakenCap = 0.0f;
    float perKill = 0.0f;
    // Every gain is multiplied by lowHealthMultiplier while the character's HP are below lowHealthShare of its full.
    float lowHealthShare = 0.0f;
    float lowHealthMultiplier = 1.0f;
    // All gains together give at most this many points in a second (0: no limit), counted a second at a time of the
    // game's frames, in turn-based combat too.
    float limitPerSecond = 0.0f;
    // The bar loses drainPerSecond once drainDelaySeconds passed since the last blow landed, hit taken or kill.
    float drainPerSecond = 0.0f;
    float drainDelaySeconds = 0.0f;
    // Built in: the class's own bonuses to a melee blow's roll (Enrage, Frenzy) add at most damageCapPercent
    // (CLASSES.md: +60 %).
    float damageCapPercent = 0.0f;
    // Enrage (the user, 2026-12-12; World of Warcraft Fury's: the bonus comes from spending the bar, never from holding
    // it): each spend enrages the character for enrageSeconds, its melee blows' roll +enrageMaxPercent x spent /
    // (spent + enrageHalfAt) per cent. A spend while enraged takes the larger of the two per cents, or with
    // enrageStacks adds them up to enrageMaxPercent, and the time starts again. None when enrageMaxPercent is 0.
    float enrageMaxPercent = 0.0f;
    float enrageHalfAt = 0.0f;
    float enrageSeconds = 0.0f;
    bool enrageStacks = false;
    // In a MAW solo run on the Arms path this bar is the Arms path's rage (one meter, armsRage): it fills and drains by
    // the Arms path's rules there (MawSoloTalents), not by these, and the Arms actives spend it (and enrage, as the
    // abilities' spends do); its maximum stays the bar's.
    bool armsRage = false;
};

class ClassResourceTable
{
public:
    // class_resources.yml: `resources: [...]`; nothing (and `error`) when it does not read.
    static std::optional<ClassResourceTable> parse(const std::string &yamlText, std::string &error);
    // Another layer's bars after these; a class kind both name keeps the later one.
    void append(const ClassResourceTable &other);
    const std::vector<ClassResourceDefinition> &resources() const;
    const ClassResourceDefinition *forClassKind(uint32_t classKind) const;
    const ClassResourceDefinition *find(const std::string &id) const;

private:
    std::vector<ClassResourceDefinition> m_resources;
};

// The loaded bars the rules and the HUD read (GameDataLoader binds them with the class registry); an empty table when
// none is bound, so tools and tests without data see no class bars.
const ClassResourceTable &classResourceTable();
void bindClassResourceTable(const ClassResourceTable *pTable);

// The bar of the character's class, by its kind in the class registry; null for a class with spell points.
const ClassResourceDefinition *classResourceOf(const Character &character);
const ClassResourceDefinition *classResourceOfClass(const std::string &className);

namespace ClassResources
{
// The bar held and its share of the bar's maximum (0 without a bar).
float amount(const Character &character);
float share(const Character &character);
bool full(const Character &character);
// Sets the bar, held within 0 and its maximum (a console command, a test).
void set(Character &character, float value);

// A melee blow of the character's that landed (`extraBlow`: a talent's extra blow), its swing's recovery, whether
// it killed and whether it took the monster's HP. The item table names the weapons in hand; without one, each blow
// counts once.
void blowLanded(Character &character, const ItemTable *pItemTable, float recoverySeconds, bool killed, bool extraBlow,
    bool dealtDamage = true);
// A kill by any other hit (a missile, a spell).
void killed(Character &character);
// A monster's hit that took the character's HP.
void hitTaken(Character &character, int damage);
// Whether the bar fills and drains by the Arms path's rules now (a MAW solo run on the Arms path, armsRage): then
// the class's own gains and drain leave it alone.
bool filledByArmsPath(const Character &character);
// The time that passed for the per-second limit on gains: the frame's seconds, in turn-based combat too.
void advanceGainLimit(Character &character, float seconds);
// Real time out of turn-based combat (Party::updateClassResources): the hold after the last fight, then the drain.
void update(Character &character, float seconds);

// A spend of the character's class bar (an ability, an Arms talent): Enrage from the points spent, when the bar has it.
void enrage(Character &character, float spent);
// Enrage's per cent for `spent` points of the bar (0 without Enrage), before any running Enrage counts.
float enragePercentFor(const ClassResourceDefinition &resource, float spent);

// The built-in bonuses: what a melee blow's damage is multiplied by, and a weapon attack's recovery (1: none).
double blowDamageScale(const Character &character);
float recoveryScale(const Character &character);
// Both applied to a weapon attack the rules resolved (any ruleset's CombatRules::resolveCharacterAttack): a melee
// blow's roll and its range (attack.damage, which holds the weapon's roll and MAW's crit and speed factors; the
// enchantments, auras and late damage are apart and stay as they are), and the recovery of any weapon attack.
void applyBuiltInBonuses(const Character &character, CharacterAttackResult &attack);

// The character sheet's explanation of the bar (its description, what it holds and gives now), as body text.
std::string tooltip(const Character &character);
}
}
