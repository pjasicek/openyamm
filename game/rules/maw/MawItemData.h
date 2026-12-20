#pragma once

#include <cstdint>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

namespace YAML
{
class Node;
}

namespace OpenYAMM::Game
{
// One artifact a MAW drop can turn into (rulesets/maw/data/items.yml, devdocs/maw/data/artifacts.yml).
struct MawArtifact
{
    enum class Base : uint8_t
    {
        // A top-rung weapon of its kind at the party's level.
        Weapon,
        // Printed armour class plus the reference armour class x power / 40.
        Armor,
        // The printed armour class only.
        Flat,
    };

    uint32_t itemId = 0;
    // Slots in MAW's drop list (the pick favours artifacts found less often per slot).
    int dropWeight = 1;
    Base base = Base::Weapon;
    double slotMultiplier = 1;
    bool twoHanded = false;
    // The weapon ladder rung it counts as (6, the top, but for a few ladder artifacts).
    double rung = 6;
    int diceCount = 1;
    int printedArmorClass = 0;
    int referenceArmorClass = 0;
    // Stat and skill budgets in units of one perfect Epic enchant at the party's level; flat numbers outside it.
    std::vector<std::pair<std::string, double>> stats;
    std::vector<std::pair<std::string, double>> skills;
    std::vector<std::pair<std::string, double>> flat;
    // On a hit (artifactOnHit, zzzMaw_Artifacts.lua): extra damage of `onHitType` worth `onHitDamage` times the
    // range of the reference enchantment at the artifact's level, doubled (or more) against the listed monster kinds;
    // Slow on the target.
    std::string onHitType;
    double onHitDamage = 0;
    std::vector<std::pair<std::string, double>> onHitVersus;
    bool onHitSlow = false;
    // Schools whose skill it raises by half the trained level (artifactSpellBonus); its attack delay multiplier.
    std::vector<std::string> spellBonus;
    double attackDelayMultiplier = 1;
    // A world's artifact a step stronger than MM6-MM8's (as MawBaseItem::strength, 1-1.25): its weapon damage and
    // armour.
    double strength = 1;
    // A world's artifact that keeps its own item's effects whole (`own_effects: true`: MM9's artifact, relic and set
    // weapons, whose row only gives the weapon its damage at the party's level): the stats, resistances and skills its
    // item gives are not replaced by a budget, and its description keeps its "(Effects: ...)" note.
    bool ownEffects = false;
};

// A base item MAW rolls (the enchantable equipment of the three games): its rung in its family (1-6), the weapon dice
// count and hands, and the armour class at item power 0 and of the family's top rung.
struct MawBaseItem
{
    double rung = 3.5;
    int diceCount = 0;
    bool twoHanded = false;
    int baseArmorClass = 0;
    int referenceArmorClass = 0;
    // A world's item a step stronger than its MM6-MM8 peers (MM9's: up to 1.15): its weapon damage and armour.
    double strength = 1;
};

// The MAW ruleset's item data: base items, legendary affix texts and the artifacts.
class MawItemData
{
public:
    bool loadFromYaml(const std::string &text, std::string &errorMessage);
    // A world's base items (rulesets/maw/worlds/<world>/item_bases.yml, written by tools/maw/mm9_balance.py from
    // its balance.yml), after items.yml: `bases` as there, with an optional sixth value, the strength, and
    // `artifacts` as there, never dropped by MAW's list (`drop: 0`), with an optional `strength` and `own_effects`.
    // An id items.yml or another world already gives is an error.
    bool loadWorldBases(const std::string &text, std::string &errorMessage);
    // A content mod's derived entries (ContentModMaw.h) for an item no file gives: the base of the shipped item it
    // borrows, or an artifact (drop 0). False when the item has an entry already.
    bool addDerivedBase(uint32_t itemId, const MawBaseItem &base);
    bool addDerivedArtifact(const MawArtifact &artifact);
    const std::vector<MawArtifact> &artifacts() const;
    const MawArtifact *artifact(uint32_t itemId) const;
    // Null for anything but a base item MAW rolls.
    const MawBaseItem *baseItem(uint32_t itemId) const;
    // Where the Emerald of Power takes the item when it is not the next item id (`emerald_steps` in items.yml: a found
    // blaster, an artifact, becomes the top of its ladder); 0 for none.
    uint32_t emeraldStep(uint32_t itemId) const;
    // The tooltip text of a legendary affix (MAW id 11-35); empty for an unknown id.
    const std::string &legendaryAffixText(int affixId) const;

private:
    bool loadBases(const YAML::Node &bases, bool worldBases, std::string &errorMessage);
    bool loadArtifacts(const YAML::Node &artifacts, bool worldArtifacts, std::string &errorMessage);
    bool loadEmeraldSteps(const YAML::Node &steps, std::string &errorMessage);

    std::vector<MawArtifact> m_artifacts;
    std::unordered_map<uint32_t, size_t> m_artifactIndex;
    std::unordered_map<int, std::string> m_legendaryAffixTexts;
    std::unordered_map<uint32_t, MawBaseItem> m_baseItems;
    std::unordered_map<uint32_t, uint32_t> m_emeraldSteps;
};

inline constexpr int MawFirstLegendaryAffix = 11;
// Legendary affixes 11-36 (MAW added 36 in aecde600).
inline constexpr int MawLegendaryAffixCount = 26;
}
