#pragma once

#include "engine/TextCatalog.h"
#include "game/content/RulesetDefinition.h"

#include <cstdint>
#include <map>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// A class line's traits (devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md, "Class info"): the rules of the line that
// no skill table shows, one short sentence each, listed by party creation's Choose Class and the character screen's
// class view. They are the layers' data (layer.yml, `traits:` on a class entry): English, with {placeholders} that the
// class's own rule tables fill (ClassTraits::arguments), so a calibrated number shows as it plays. A trait for one
// ruleset (`ruleset:`) is kept only by a load under that ruleset (GameDataLoader). Each is a rule, a bonus or a malus
// (`bonus:` or `malus:` in place of `text:`), which the class view marks as the race card marks a race's strengths.
struct ClassTraitLine
{
    ClassTraitKind kind = ClassTraitKind::Rule;
    std::string text;

    bool operator==(const ClassTraitLine &other) const = default;
};

class ClassTraitTable
{
public:
    void setTraits(uint32_t classKind, std::vector<ClassTraitLine> traits);
    // The kind's traits in English, in order; empty for a kind with none.
    const std::vector<ClassTraitLine> &forClassKind(uint32_t classKind) const;

private:
    std::map<uint32_t, std::vector<ClassTraitLine>> m_traits;
};

// The loaded traits (GameDataLoader binds them with the class rules); an empty table when none is bound.
const ClassTraitTable &classTraitTable();
void bindClassTraitTable(const ClassTraitTable *pTable);

namespace ClassTraits
{
// The placeholders a trait of the class kind may use, with their values from the loaded class tables:
//   the class bar (class_resources.yml, ClassResources.h), when the kind has one: {bar} (its name), {bar_maximum},
//     {bar_per_kill}, {bar_kill_multiplier}, {bar_per_hit_taken}, {bar_low_health_percent},
//     {bar_low_health_multiplier}, {bar_limit_per_second}, {bar_drain_after}, {bar_damage_cap}, {bar_enrage_max}, {bar_enrage_seconds},
//     {bar_enrage_full} (Enrage's per cent for a full bar spent, rounded);
//   the weapon rules (class_weapons.yml, ClassWeapons.h), when the kind has them: {pair_share} and {pair_recovery}
//     (per cent), {damage_taken_percent}, {knockback_boss_share} (per cent), {interrupt_seconds} (Standard), {precision}, {infusion},
//     {infusion_elements} ("fire, air, water or earth"), {blaster_skill}, {blaster_divisor} (MAW),
//     {standard_pair_share} (per cent, Standard's paired maces).
// Numbers are written without a needless decimal ("60", "0.4", "1.5").
std::vector<Engine::TextArgument> arguments(uint32_t classKind);
// The placeholders of the trait that the kind does not fill, in order; empty when it fills them all.
std::vector<std::string> unknownPlaceholders(uint32_t classKind, const std::string &trait);
// The traits of the class's line in the interface language, placeholders filled; empty for an unknown class or a line
// without traits.
std::vector<ClassTraitLine> lines(const std::string &className);
}
}
