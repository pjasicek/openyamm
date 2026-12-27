#include "game/content/RulesetOptions.h"

#include "engine/Localization.h"

#include <algorithm>
#include <array>
#include <cstddef>

namespace OpenYAMM::Game
{
namespace
{
struct OptionNames
{
    std::string_view id;
    std::string_view name;
};

constexpr std::array<OptionNames, 3> ScenarioNames = {{
    {"original", Engine::trNoop("Original")},
    {"rise_of_baa", Engine::trNoop("Rise of Baa")},
    {"kreegan", Engine::trNoop("Mandate of the Hive")},
}};

constexpr std::array<OptionNames, 6> DifficultyNames = {{
    {"easy", Engine::trNoop("Easy")},
    {"normal", Engine::trNoop("Normal")},
    {"maw", Engine::trNoop("MAW")},
    {"hard", Engine::trNoop("Hard")},
    {"hell", Engine::trNoop("Hell")},
    {"nightmare", Engine::trNoop("Nightmare")},
}};

constexpr std::array<OptionNames, 7> DoomfallDifficultyNames = {{
    {"df_very_easy", Engine::trNoop("Very Easy")},
    {"df_easy", Engine::trNoop("Easy")},
    {"df_normal", Engine::trNoop("Normal")},
    {"df_hard", Engine::trNoop("Hard")},
    {"df_brutal", Engine::trNoop("Brutal")},
    {"df_nightmare", Engine::trNoop("Nightmare")},
    {"df_doom", Engine::trNoop("Doom")},
}};

constexpr std::array<OptionNames, 5> DensityNames = {{
    {"density_normal", Engine::trNoop("Normal")},
    {"density_light", Engine::trcNoop("doomfall", "Light")},
    {"density_plenty", Engine::trNoop("Plenty")},
    {"density_horde", Engine::trNoop("Horde")},
    {"density_legion", Engine::trNoop("Legion")},
}};

constexpr std::array<OptionNames, 5> BossNames = {{
    {"bosses_off", Engine::trNoop("Off")},
    {"bosses_rare", Engine::trNoop("Rare")},
    {"bosses_some", Engine::trNoop("Some")},
    {"bosses_many", Engine::trNoop("Many")},
    {"bosses_swarm", Engine::trcNoop("doomfall", "Swarm")},
}};

constexpr std::array<OptionNames, 2> ProgressionNames = {{
    {"free", Engine::trNoop("Free")},
    {"horizontal", Engine::trNoop("Horizontal")},
}};

constexpr std::array<OptionNames, 5> ChallengeModeNames = {{
    {"none", Engine::trNoop("None")},
    {"doom", Engine::trNoop("Doom")},
    {"road_to_insanity", Engine::trNoop("Road to Insanity")},
    {"beyond_madness", Engine::trNoop("Beyond Madness")},
    {"austerity", Engine::trNoop("Austerity")},
}};

constexpr std::array<OptionNames, 6> LootFilterPresetNames = {{
    {"off", Engine::trNoop("Off")},
    {"soft", Engine::trNoop("Soft")},
    {"regular", Engine::trNoop("Regular")},
    {"strict", Engine::trNoop("Strict")},
    {"very_strict", Engine::trNoop("Very strict")},
    {"custom", Engine::trNoop("Custom")},
}};
template <typename Enum, size_t Count>
std::optional<Enum> parseOption(const std::array<OptionNames, Count> &names, std::string_view id)
{
    for (size_t index = 0; index < names.size(); ++index)
    {
        if (names[index].id == id)
        {
            return Enum(index);
        }
    }

    return std::nullopt;
}

template <typename Enum, size_t Count>
const OptionNames &optionNames(const std::array<OptionNames, Count> &names, Enum value)
{
    const size_t index = static_cast<size_t>(value);
    return names[index < names.size() ? index : 0];
}
}

std::string_view doomfallDifficultyName(uint8_t difficulty)
{
    return optionNames(DoomfallDifficultyNames, difficulty).name;
}

std::string_view doomfallDensityName(uint8_t density)
{
    return optionNames(DensityNames, density).name;
}

std::string_view doomfallBossesName(uint8_t bosses)
{
    return optionNames(BossNames, bosses).name;
}

DoomfallDifficultyFactors DoomfallOptions::factors() const
{
    constexpr std::array<DoomfallDifficultyFactors, DoomfallDifficultyNames.size()> Factors = {{
        // Health, attack damage, movement speed, spell skill, bonus kill XP %, loot upgrade chance %.
        {0.5, 0.6, 1, 0.75},
        {0.75, 0.8, 1, 0.9},
        {1, 1, 1, 1},
        {1.5, 1.25, 1.05, 1.1, 10, 25},
        {2, 1.5, 1.1, 1.2, 20, 50},
        {3, 1.8, 1.15, 1.3, 35, 75},
        {4, 2.2, 1.2, 1.4, 50, 100},
    }};
    return Factors.at(difficulty);
}

double DoomfallOptions::encounterFactor() const
{
    constexpr std::array<double, DensityNames.size()> Factors = {1, 1.5, 2, 3, 4};
    return Factors.at(density);
}

double DoomfallOptions::reserveFactor() const
{
    constexpr std::array<double, DensityNames.size()> Factors = {1, 1.25, 1.5, 2, 2.5};
    return Factors.at(density);
}

double DoomfallOptions::rewardFactor() const
{
    constexpr std::array<double, DensityNames.size()> Factors = {1, 0.75, 0.55, 0.4, 0.3};
    return densityRewards ? Factors.at(density) : 1;
}

double DoomfallOptions::killExperienceFactor() const
{
    return rewardFactor() * (100 + factors().killXpBonusPercent) / 100;
}

std::string DoomfallOptions::optionIds() const
{
    std::string ids;
    if (difficulty != 2)
    {
        ids += " " + std::string(DoomfallDifficultyNames.at(difficulty).id);
    }
    if (density != 0)
    {
        ids += " " + std::string(DensityNames.at(density).id);
    }
    if (bosses != 0)
    {
        ids += " " + std::string(BossNames.at(bosses).id);
    }
    if (density != 0 && !densityRewards)
    {
        ids += " full_rewards";
    }
    return ids;
}

bool RulesetOptions::difficultyLocked() const
{
    return difficulty == RulesetDifficulty::Nightmare || rulesetChallengeModeDifficulty(challengeMode).has_value();
}

RulesetOptions initialRulesetOptions(std::string_view id)
{
    RulesetOptions options;
    options.preferences.friendlyFire = id == StandardRulesetId;
    return options;
}

bool RulesetSelection::isStandard() const
{
    return id == StandardRulesetId;
}

std::string_view adventureScenarioId(AdventureScenario scenario)
{
    return optionNames(ScenarioNames, scenario).id;
}

std::string_view adventureScenarioName(AdventureScenario scenario)
{
    return optionNames(ScenarioNames, scenario).name;
}

std::optional<AdventureScenario> parseAdventureScenario(std::string_view id)
{
    return parseOption<AdventureScenario>(ScenarioNames, id);
}

std::string_view adventureScenarioContinent(AdventureScenario scenario)
{
    return scenario == AdventureScenario::Kreegan ? "enroth" : "";
}

std::string_view rulesetDifficultyId(RulesetDifficulty difficulty)
{
    return optionNames(DifficultyNames, difficulty).id;
}

std::string_view rulesetDifficultyName(RulesetDifficulty difficulty)
{
    return optionNames(DifficultyNames, difficulty).name;
}

std::optional<RulesetDifficulty> parseRulesetDifficulty(std::string_view id)
{
    return parseOption<RulesetDifficulty>(DifficultyNames, id);
}

std::string_view rulesetProgressionId(RulesetProgression progression)
{
    return optionNames(ProgressionNames, progression).id;
}

std::string_view rulesetProgressionName(RulesetProgression progression)
{
    return optionNames(ProgressionNames, progression).name;
}

std::optional<RulesetProgression> parseRulesetProgression(std::string_view id)
{
    return parseOption<RulesetProgression>(ProgressionNames, id);
}

std::string_view rulesetChallengeModeId(RulesetChallengeMode challengeMode)
{
    return optionNames(ChallengeModeNames, challengeMode).id;
}

std::string_view rulesetChallengeModeName(RulesetChallengeMode challengeMode)
{
    return optionNames(ChallengeModeNames, challengeMode).name;
}

std::optional<RulesetChallengeMode> parseRulesetChallengeMode(std::string_view id)
{
    return parseOption<RulesetChallengeMode>(ChallengeModeNames, id);
}

std::optional<RulesetProgression> rulesetChallengeModeProgression(RulesetChallengeMode challengeMode)
{
    if (challengeMode == RulesetChallengeMode::BeyondMadness)
    {
        return RulesetProgression::Horizontal;
    }

    return std::nullopt;
}

std::optional<RulesetDifficulty> rulesetChallengeModeDifficulty(RulesetChallengeMode challengeMode)
{
    if (challengeMode == RulesetChallengeMode::Doom || challengeMode == RulesetChallengeMode::RoadToInsanity
        || challengeMode == RulesetChallengeMode::BeyondMadness)
    {
        return RulesetDifficulty::Nightmare;
    }

    return std::nullopt;
}

namespace
{
bool lootFilterRulesValid(const RulesetLootFilter &filter)
{
    const auto validAction = [](LootFilterAction action) { return action <= LootFilterAction::Ground; };

    if (filter.rules.size() > RulesetLootFilterMaxRules || !validAction(filter.otherwise))
    {
        return false;
    }

    for (const RulesetLootFilterRule &rule : filter.rules)
    {
        if (rule.types >= (1u << LootItemTypeCount) || rule.rarityAtMost < 1 || rule.rarityAtMost > 6
            || !validAction(rule.action))
        {
            return false;
        }
    }

    return true;
}
}

std::string_view rulesetLootFilterPresetId(RulesetLootFilterPreset preset)
{
    return optionNames(LootFilterPresetNames, preset).id;
}

std::string_view rulesetLootFilterPresetName(RulesetLootFilterPreset preset)
{
    return optionNames(LootFilterPresetNames, preset).name;
}

std::optional<RulesetLootFilterPreset> parseRulesetLootFilterPreset(std::string_view id)
{
    return parseOption<RulesetLootFilterPreset>(LootFilterPresetNames, id);
}

RulesetLootFilter rulesetLootFilterWithPreset(
    RulesetLootFilterPreset preset, bool leaveOnGround, bool keepSkillBonuses)
{
    // Strict turns scrolls into gold as well, Very strict wands and scrolls.
    const auto bit = [](RulesetLootKind kind) { return uint8_t(1u << unsigned(kind)); };
    RulesetLootFilter filter;
    filter.preset = preset;
    filter.leaveOnGround = leaveOnGround;
    filter.keepSkillBonuses = keepSkillBonuses;

    if (preset == RulesetLootFilterPreset::Strict || preset == RulesetLootFilterPreset::VeryStrict)
    {
        filter.goldKinds = bit(RulesetLootKind::Scrolls);
    }

    if (preset == RulesetLootFilterPreset::VeryStrict)
    {
        filter.goldKinds |= bit(RulesetLootKind::Wands);
    }

    return filter;
}

std::string rulesetLootFilterValue(const RulesetLootFilter &filter)
{
    std::string value = std::string(rulesetLootFilterPresetId(filter.preset)) + ":" + std::to_string(filter.goldKinds)
        + ":" + (filter.leaveOnGround ? "ground" : "gold") + (filter.keepSkillBonuses ? ":skills" : "");

    if (filter.preset == RulesetLootFilterPreset::Custom)
    {
        value += "|" + std::to_string(int(filter.otherwise));

        for (const RulesetLootFilterRule &rule : filter.rules)
        {
            value += ";" + std::to_string(rule.types) + "," + std::to_string(rule.rarityAtMost) + ","
                + std::to_string(rule.levelsBelow) + "," + std::to_string(int(rule.action));
        }
    }

    return value;
}

RulesetLootFilter rulesetLootFilterFromLegacyRarity(uint8_t rarity)
{
    // Off; Common: Soft; Uncommon: Regular; Rare: Strict; Epic and above: Very strict.
    constexpr std::array<RulesetLootFilterPreset, 7> Nearest = {RulesetLootFilterPreset::Off,
        RulesetLootFilterPreset::Soft, RulesetLootFilterPreset::Regular, RulesetLootFilterPreset::Strict,
        RulesetLootFilterPreset::VeryStrict, RulesetLootFilterPreset::VeryStrict, RulesetLootFilterPreset::VeryStrict};
    return rulesetLootFilterWithPreset(Nearest[std::min<size_t>(rarity, Nearest.size() - 1)]);
}

const std::vector<std::string_view> &rulesetLayers()
{
    static const std::vector<std::string_view> Layers = {AdvancedClassesLayerId, SummonerLayerId};
    return Layers;
}

std::vector<std::string_view> adventureScenarioLayers()
{
    std::vector<std::string_view> layers;

    for (const OptionNames &scenario : ScenarioNames)
    {
        if (scenario.id != adventureScenarioId(AdventureScenario::Original))
        {
            layers.push_back(scenario.id);
        }
    }

    return layers;
}

bool isRulesetLayer(std::string_view id)
{
    return std::find(rulesetLayers().begin(), rulesetLayers().end(), id) != rulesetLayers().end();
}

bool applyRulesetOptionIds(std::string_view ids, RulesetOptions &options)
{
    while (!ids.empty())
    {
        const size_t separator = ids.find(':');
        const std::string_view id = ids.substr(0, separator);
        ids = separator == std::string_view::npos ? std::string_view() : ids.substr(separator + 1);

        if (const std::optional<RulesetDifficulty> difficulty = parseRulesetDifficulty(id))
        {
            options.difficulty = *difficulty;
        }
        else if (const std::optional<RulesetProgression> progression = parseRulesetProgression(id))
        {
            options.progression = *progression;
        }
        else if (const std::optional<RulesetChallengeMode> challengeMode = parseRulesetChallengeMode(id))
        {
            options.challengeMode = *challengeMode;
        }
        else if (const std::optional<AdventureScenario> scenario = parseAdventureScenario(id))
        {
            options.scenario = *scenario;
        }
        else if (const auto level = parseOption<uint8_t>(DoomfallDifficultyNames, id))
        {
            options.doomfall.difficulty = *level;
        }
        else if (const auto density = parseOption<uint8_t>(DensityNames, id))
        {
            options.doomfall.density = *density;
        }
        else if (const auto bosses = parseOption<uint8_t>(BossNames, id))
        {
            options.doomfall.bosses = *bosses;
        }
        else if (id == "full_rewards")
        {
            options.doomfall.densityRewards = false;
        }
        else if (id == "randomizer")
        {
            options.randomizer = true;
        }
        else if (id == "solo")
        {
            options.soloRun = true;
        }
        else if (id == "friendlyfire" || id == "nofriendlyfire")
        {
            options.preferences.friendlyFire = id == "friendlyfire";
        }
        else if (id == "nobow" || id == "bow")
        {
            options.preferences.bowDisabled = id == "nobow";
        }
        else
        {
            return false;
        }
    }

    // A challenge mode's own difficulty and progression win over the ids given beside it.
    options.difficulty = rulesetChallengeModeDifficulty(options.challengeMode).value_or(options.difficulty);
    options.progression = rulesetChallengeModeProgression(options.challengeMode).value_or(options.progression);
    return true;
}

bool rulesetOptionsValid(const RulesetOptions &options)
{
    return static_cast<size_t>(options.difficulty) < DifficultyNames.size()
        && static_cast<size_t>(options.scenario) < ScenarioNames.size()
        && options.doomfall.difficulty < DoomfallDifficultyNames.size()
        && options.doomfall.density < DensityNames.size()
        && options.doomfall.bosses < BossNames.size()
        && static_cast<size_t>(options.progression) < ProgressionNames.size()
        && static_cast<size_t>(options.challengeMode) < ChallengeModeNames.size()
        && static_cast<size_t>(options.preferences.lootFilter.preset) < LootFilterPresetNames.size()
        && options.preferences.lootFilter.goldKinds < (1u << RulesetLootKindCount)
        && lootFilterRulesValid(options.preferences.lootFilter);
}

std::string rulesetDifficultyLabel(RulesetDifficulty difficulty, RulesetChallengeMode challengeMode)
{
    const std::string difficultyName = Engine::tr(rulesetDifficultyName(difficulty));

    if (challengeMode == RulesetChallengeMode::None)
    {
        return difficultyName;
    }

    const std::string modeName = Engine::tr(rulesetChallengeModeName(challengeMode));
    return rulesetChallengeModeDifficulty(challengeMode) ? modeName : modeName + ", " + difficultyName;
}

std::string describeRulesetSelection(const RulesetSelection &selection, const std::string &rulesetName, bool loneHero)
{
    std::string badge;
    if (!selection.isStandard())
    {
        badge = rulesetName.empty() ? selection.id : Engine::localizeKnown(rulesetName);
        badge += " · ";
        badge += Engine::tr("{difficulty} difficulty",
            {{"difficulty", Engine::tr(rulesetDifficultyName(selection.options.difficulty))}});
        badge += " · ";
        badge += Engine::tr("{progression} progression",
            {{"progression", Engine::tr(rulesetProgressionName(selection.options.progression))}});

        if (selection.options.challengeMode != RulesetChallengeMode::None)
        {
            badge += " · ";
            badge += Engine::tr(rulesetChallengeModeName(selection.options.challengeMode));
        }

        if (selection.options.randomizer)
        {
            badge += " · ";
            badge += Engine::tr("Randomizer");
        }
    }
    if (selection.options.soloRun || loneHero)
    {
        if (!badge.empty())
        {
            badge += " · ";
        }
        badge += selection.options.soloRun ? Engine::tr("Solo run") : Engine::tr("Lone hero");
    }

    if (selection.options.scenario != AdventureScenario::Original)
    {
        if (!badge.empty())
        {
            badge += " · ";
        }
        badge += Engine::tr(adventureScenarioName(selection.options.scenario));
    }

    const DoomfallOptions &doomfall = selection.options.doomfall;
    if (doomfall.active())
    {
        if (!badge.empty())
        {
            badge += " · ";
        }
        badge += Engine::tr("Doomfall {difficulty} / {density} / {bosses}",
            {{"difficulty", Engine::trc("doomfall", doomfallDifficultyName(doomfall.difficulty))},
                {"density", Engine::trc("doomfall", doomfallDensityName(doomfall.density))},
                {"bosses", Engine::trc("doomfall", doomfallBossesName(doomfall.bosses))}});
    }

    return badge;
}
}
