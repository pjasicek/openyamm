#pragma once

#include "engine/AssetFileSystem.h"
#include "engine/Localization.h"
#include "game/content/ContentManifest.h"
#include "game/content/RulesetOptions.h"
#include "game/party/BattleOrders.h"

#include <cstddef>
#include <cstdint>
#include <map>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// What a ruleset offers at new game. A list with one entry is a fixed choice; empty lists mean the ruleset has no such
// option (Standard).
struct RulesetChoices
{
    std::vector<RulesetDifficulty> difficulties;
    RulesetDifficulty defaultDifficulty = RulesetDifficulty::Maw;
    std::vector<RulesetProgression> progressions;
    RulesetProgression defaultProgression = RulesetProgression::Free;
    std::vector<RulesetChallengeMode> challengeModes;
    bool randomizer = false;
    bool preferences = false;
};

// What the new-game Rules panel shows for a ruleset (`rulesPanel` in ruleset.yml); display text only.
struct RulesetPanelText
{
    struct Difficulty
    {
        // One cell per difficulty column.
        std::vector<std::string> values;
        std::string description;
        std::string warning;
    };

    std::string title;
    std::string subtitle;
    // The line beside the ruleset switch's Rules button and the continent screen's footer note.
    std::string summary;
    std::vector<std::string> difficultyColumns;
    std::map<RulesetDifficulty, Difficulty> difficulties;
    std::map<RulesetProgression, std::string> progressions;
    std::map<RulesetChallengeMode, std::string> challengeModes;
    std::string randomizer;
};

// One engine table the ruleset changes. `table` is the path below engine/data_tables/ ("class_skills.txt",
// "english/potion.txt"); `path` is inside the ruleset package.
// - Override: a tab-separated patch with a "key<TAB>column<TAB>value" header and one changed cell per line. The key
//   selects the single base row whose keyColumn cell matches (keyColumn "row": the row's zero-based number in the
//   file, where a number past the end adds rows); the column is a header name from headerRow or "#<index>". An
//   optional `append` file adds whole rows in the table's own layout after the overrides, and an optional
//   `appendColumns` file adds columns: its first row names them, each other row fills them for the base row of its
//   key. With an `append` or `appendColumns` file, `path` (the overrides) may be left out.
// - Replace: the patch file replaces the whole table.
struct RulesetTableContribution
{
    // An engine table below engine/data_tables/ (`table: items.txt`), or with `world` set, a table that world's
    // package adds, by its path in world.yml (`world: mm9`, `table: data_tables/monster_data.txt`). A world's
    // contribution applies only while that world's tables are read, so it does nothing when the world is not
    // installed.
    std::string world;
    std::string table;
    TableContributionMode mode = TableContributionMode::Override;
    std::string path;
    std::string appendPath;
    std::string appendColumnsPath;
    size_t keyColumn = 0;
    size_t headerRow = 0;
};

// A ruleset package, engine/rulesets/<id>/ruleset.yml (devdocs/maw/HANDOFF.md §3.2). The Standard ruleset has no
// package.
struct RulesetDefinition
{
    std::string id = StandardRulesetId;
    std::string name = std::string(Engine::trNoop("Standard MMMerge"));
    std::string description;
    std::vector<std::string> credits;
    // A web page explaining the ruleset to players (`guide_url`), linked from its Rules panel and its journal; empty
    // for none.
    std::string guideUrl;
    uint32_t contentSchemaVersion = 1;
    // The ids its tables add, by domain, like a world's (world.yml idRanges); they may not overlap a mounted world's.
    std::vector<ContentIdRangeDefinition> idRanges;
    RulesetChoices choices;
    RulesetPanelText panel;
    std::vector<RulesetTableContribution> tables;
    // Skills the ruleset shows under another name (`skillNames`: canonical skill name -> display name).
    std::map<std::string, std::string> skillNames;
    // The worlds the ruleset plays in (`worlds`: world ids), empty for every world. A world it leaves out is greyed
    // out at a new game, has no dimension door, and is never entered or loaded under it.
    std::vector<std::string> worlds;

    bool isStandard() const;
    bool supportsWorld(const std::string &worldId) const;
    RulesetOptions defaultOptions() const;
    // Whether these options are among the choices and agree with the chosen challenge mode (preferences are always
    // allowed).
    bool offers(const RulesetOptions &options) const;
    // The contributions to an engine table (engine/data_tables/...) or a world's table (worlds/<id>/...), in the
    // order they apply (a generated patch, then hand-written ones).
    std::vector<const RulesetTableContribution *> findTables(const std::string &tableVirtualPath) const;
};

// How the class view marks a class trait (ClassTraits.h): a rule, a bonus (a green star) or a malus (a red arrow).
enum class ClassTraitKind
{
    Rule,
    Bonus,
    Malus,
};

// A layer package, engine/layers/<id>/layer.yml (devdocs/GAME_MODES.md): content every game plays with beside its
// ruleset (rulesetLayers), such as the Summoner class. Its tables use ruleset.yml's format and apply after the active
// ruleset's, the layers in id order.
struct LayerDefinition
{
    // One of a class's traits (`traits`): English with {placeholders} (ClassTraits.h), a rule, bonus or malus, for every
    // ruleset or, with `ruleset`, only for that ruleset's games.
    struct ClassTrait
    {
        std::string text;
        ClassTraitKind kind = ClassTraitKind::Rule;
        std::string rulesetId;
    };

    // A class the layer adds to character creation (`classes`): offered on every continent to every race that may be
    // a `racesLike`. `traits`: the line's rules the class view lists (creation's Choose Class, the character
    // screen's class view). A new character of the class starts without battle orders, as every class (the
    // user, 2026-12-12).
    struct OfferedClass
    {
        std::string className;
        std::string racesLike;
        std::vector<ClassTrait> traits;
    };

    std::string id;
    std::string name;
    std::string description;
    // A patch whose path lies under rulesets/<ruleset id>/ applies only under that ruleset.
    std::vector<RulesetTableContribution> tables;
    // The class kinds the layer adds that follow another kind's promotion quests (`promotion_lines`: kind -> kind).
    std::map<uint32_t, uint32_t> promotionLines;
    std::vector<OfferedClass> classes;

    // The contributions to an engine or world table that apply under the ruleset, in order.
    std::vector<const RulesetTableContribution *> findTables(
        const std::string &tableVirtualPath,
        const std::string &rulesetId) const;
};

RulesetDefinition standardRulesetDefinition();
// The folder holding the ruleset packages.
inline constexpr const char *RulesetsRoot = "engine/rulesets";
// "engine/rulesets/<id>/", the package root of a ruleset. The rulesets live in the engine package so every released
// updater accepts their packs (devdocs/maw/AUDIT_20261024_PLAN.md, D15).
std::string rulesetPackageRoot(const std::string &rulesetId);
std::optional<RulesetDefinition> parseRulesetDefinition(
    const std::string &yamlText,
    const std::string &expectedId,
    std::string &errorMessage);
// The Standard definition for "mmerge"; otherwise the mounted package, or nullopt when it is missing or invalid.
std::optional<RulesetDefinition> loadRulesetDefinition(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &rulesetId,
    std::string &errorMessage);
// The folder holding the layer packages, and "engine/layers/<id>/", a layer's package root.
inline constexpr const char *LayersRoot = "engine/layers";
std::string layerPackageRoot(const std::string &layerId);
std::optional<LayerDefinition> parseLayerDefinition(
    const std::string &yamlText,
    const std::string &expectedId,
    std::string &errorMessage);
// The mounted package of a known layer (rulesetLayers), or nullopt when it is unknown, missing or invalid.
std::optional<LayerDefinition> loadLayerDefinition(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &layerId,
    std::string &errorMessage);
// Standard first, then every mounted ruleset package by id.
bool loadAvailableRulesets(
    const Engine::AssetFileSystem &assetFileSystem,
    std::vector<RulesetDefinition> &rulesets,
    std::string &errorMessage);
}
