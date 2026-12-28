#include "game/content/StartParty.h"

#include "engine/Utf8Text.h"
#include "game/StringUtils.h"
#include "game/party/Party.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cstdio>
#include <ctime>
#include <fstream>
#include <iostream>
#include <iterator>
#include <random>
#include <stdexcept>
#include <system_error>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
constexpr int ReadyPartiesVersion = 1;
constexpr int SavedStartFormat = 1;
constexpr const char *LastStartFile = "last.yml";
constexpr const char *StartExtension = ".yml";
// A start takes about 3 KB; anything far larger is no start.
constexpr uintmax_t MaxStartBytes = 256 * 1024;
constexpr size_t MaxTextLength = 80;
constexpr size_t MaxSkills = 16;
constexpr size_t MaxMods = 64;
constexpr int MaxStatChange = 100;
constexpr std::array<const char *, StartStatCount> StatKeys = {
    "might", "intellect", "personality", "endurance", "accuracy", "speed", "luck"};

[[noreturn]] void fail(const std::string &reason)
{
    throw std::runtime_error(reason);
}

// Text a player's file holds: whole printable characters, at most `maximum` of them.
std::string readText(const YAML::Node &node, const char *pKey, size_t maximum = MaxTextLength)
{
    const YAML::Node value = node[pKey];

    if (!value)
    {
        return {};
    }

    std::string text;
    Engine::Utf8::appendPrintable(text, value.as<std::string>(), maximum);
    return text;
}

std::vector<std::string> readNames(const YAML::Node &node)
{
    std::vector<std::string> names;

    if (!node)
    {
        return names;
    }

    if (!node.IsSequence() || node.size() > MaxSkills)
    {
        fail("a list of names is expected");
    }

    for (const YAML::Node &name : node)
    {
        names.push_back(name.as<std::string>());
    }

    return names;
}

StartMember readMember(const YAML::Node &node)
{
    StartMember member;
    member.characterId = node["character"].as<uint32_t>();
    member.className = node["class"].as<std::string>();
    member.name = readText(node, "name");

    if (const YAML::Node voice = node["voice"])
    {
        member.voiceId = voice.as<int>();
    }

    if (const YAML::Node stats = node["stats"])
    {
        for (const auto &entry : stats)
        {
            const auto key = std::find(StatKeys.begin(), StatKeys.end(), entry.first.as<std::string>());

            if (key == StatKeys.end())
            {
                fail("unknown attribute " + entry.first.as<std::string>());
            }

            const int change = entry.second.as<int>();

            if (change < -MaxStatChange || change > MaxStatChange)
            {
                fail("an attribute change is out of range");
            }

            member.statChanges[size_t(key - StatKeys.begin())] = change;
        }
    }

    member.skills = readNames(node["skills"]);

    if (const YAML::Node skillsAs = node["skills_as"])
    {
        for (const auto &entry : skillsAs)
        {
            member.skillsAs[entry.first.as<std::string>()] = readNames(entry.second);
        }
    }

    return member;
}

std::vector<StartMember> readMembers(const YAML::Node &node)
{
    if (!node || !node.IsSequence() || node.size() == 0 || node.size() > Party::MaxMembers)
    {
        fail("a party of one to " + std::to_string(Party::MaxMembers) + " members is expected");
    }

    std::vector<StartMember> members;

    for (const YAML::Node &member : node)
    {
        members.push_back(readMember(member));
    }

    return members;
}

template <typename Value>
Value readNumber(const YAML::Node &node, const char *pKey, Value fallback)
{
    const YAML::Node value = node[pKey];
    return value ? value.as<Value>() : fallback;
}

// A small number of the options, refused rather than wrapped when it does not fit its byte.
uint8_t readByte(const YAML::Node &node, const char *pKey, uint8_t fallback)
{
    const int value = readNumber<int>(node, pKey, fallback);

    if (value < 0 || value > 255)
    {
        fail(std::string(pKey) + " is out of range");
    }

    return uint8_t(value);
}

template <typename Value>
Value readId(const YAML::Node &node, const char *pKey, std::optional<Value> (*pParse)(std::string_view), Value fallback)
{
    const YAML::Node value = node[pKey];

    if (!value)
    {
        return fallback;
    }

    const std::optional<Value> parsed = pParse(value.as<std::string>());

    if (!parsed)
    {
        fail(std::string("unknown ") + pKey + " " + value.as<std::string>());
    }

    return *parsed;
}

RulesetOptions readOptions(const YAML::Node &node, const std::string &rulesetId)
{
    RulesetOptions options = initialRulesetOptions(rulesetId);

    if (!node)
    {
        return options;
    }

    options.difficulty = readId(node, "difficulty", &parseRulesetDifficulty, options.difficulty);
    options.progression = readId(node, "progression", &parseRulesetProgression, options.progression);
    options.challengeMode = readId(node, "challenge", &parseRulesetChallengeMode, options.challengeMode);
    options.scenario = readId(node, "scenario", &parseAdventureScenario, options.scenario);
    options.randomizer = readNumber(node, "randomizer", options.randomizer);
    options.soloRun = readNumber(node, "solo_run", options.soloRun);

    if (const YAML::Node doomfall = node["doomfall"])
    {
        options.doomfall.difficulty = readByte(doomfall, "difficulty", options.doomfall.difficulty);
        options.doomfall.density = readByte(doomfall, "density", options.doomfall.density);
        options.doomfall.bosses = readByte(doomfall, "bosses", options.doomfall.bosses);
        options.doomfall.densityRewards = readNumber(doomfall, "density_rewards", options.doomfall.densityRewards);
    }

    if (const YAML::Node chosen = node["preferences"])
    {
        RulesetPreferences &preferences = options.preferences;
        preferences.homingProjectiles = readNumber(chosen, "homing_projectiles", preferences.homingProjectiles);
        preferences.friendlyFire = readNumber(chosen, "friendly_fire", preferences.friendlyFire);
        preferences.disintegration = readNumber(chosen, "disintegration", preferences.disintegration);
        preferences.trainerHints = readNumber(chosen, "trainer_hints", preferences.trainerHints);
        preferences.bowDisabled = readNumber(chosen, "bow_disabled", preferences.bowDisabled);

        if (const YAML::Node loot = chosen["loot_filter"])
        {
            RulesetLootFilter &filter = preferences.lootFilter;
            filter.preset = readId(loot, "preset", &parseRulesetLootFilterPreset, filter.preset);
            filter.goldKinds = readByte(loot, "gold_kinds", filter.goldKinds);
            filter.leaveOnGround = readNumber(loot, "leave_on_ground", filter.leaveOnGround);
            filter.keepSkillBonuses = readNumber(loot, "keep_skill_bonuses", filter.keepSkillBonuses);
            filter.otherwise = LootFilterAction(readByte(loot, "otherwise", uint8_t(filter.otherwise)));

            if (const YAML::Node rules = loot["rules"])
            {
                if (!rules.IsSequence() || rules.size() > RulesetLootFilterMaxRules)
                {
                    fail("too many loot filter rules");
                }

                for (const YAML::Node &rule : rules)
                {
                    filter.rules.push_back({
                        .types = readNumber<uint32_t>(rule, "types", 0),
                        .rarityAtMost = readByte(rule, "rarity", 2),
                        .levelsBelow = readByte(rule, "levels_below", 0),
                        .action = LootFilterAction(readByte(rule, "action", uint8_t(LootFilterAction::Gold))),
                    });
                }
            }
        }
    }

    if (!rulesetOptionsValid(options))
    {
        fail("an option is out of range");
    }

    return options;
}

void writeOptions(YAML::Emitter &out, const RulesetOptions &options)
{
    out << YAML::BeginMap;
    out << YAML::Key << "difficulty" << YAML::Value << std::string(rulesetDifficultyId(options.difficulty));
    out << YAML::Key << "progression" << YAML::Value << std::string(rulesetProgressionId(options.progression));
    out << YAML::Key << "challenge" << YAML::Value << std::string(rulesetChallengeModeId(options.challengeMode));
    out << YAML::Key << "scenario" << YAML::Value << std::string(adventureScenarioId(options.scenario));
    out << YAML::Key << "randomizer" << YAML::Value << options.randomizer;
    out << YAML::Key << "solo_run" << YAML::Value << options.soloRun;
    out << YAML::Key << "doomfall" << YAML::Value << YAML::Flow << YAML::BeginMap;
    out << YAML::Key << "difficulty" << YAML::Value << int(options.doomfall.difficulty);
    out << YAML::Key << "density" << YAML::Value << int(options.doomfall.density);
    out << YAML::Key << "bosses" << YAML::Value << int(options.doomfall.bosses);
    out << YAML::Key << "density_rewards" << YAML::Value << options.doomfall.densityRewards;
    out << YAML::EndMap;
    const RulesetPreferences &preferences = options.preferences;
    out << YAML::Key << "preferences" << YAML::Value << YAML::BeginMap;
    out << YAML::Key << "homing_projectiles" << YAML::Value << preferences.homingProjectiles;
    out << YAML::Key << "friendly_fire" << YAML::Value << preferences.friendlyFire;
    out << YAML::Key << "disintegration" << YAML::Value << preferences.disintegration;
    out << YAML::Key << "trainer_hints" << YAML::Value << preferences.trainerHints;
    out << YAML::Key << "bow_disabled" << YAML::Value << preferences.bowDisabled;
    const RulesetLootFilter &filter = preferences.lootFilter;
    out << YAML::Key << "loot_filter" << YAML::Value << YAML::BeginMap;
    out << YAML::Key << "preset" << YAML::Value << std::string(rulesetLootFilterPresetId(filter.preset));
    out << YAML::Key << "gold_kinds" << YAML::Value << int(filter.goldKinds);
    out << YAML::Key << "leave_on_ground" << YAML::Value << filter.leaveOnGround;
    out << YAML::Key << "keep_skill_bonuses" << YAML::Value << filter.keepSkillBonuses;
    out << YAML::Key << "otherwise" << YAML::Value << int(filter.otherwise);

    if (!filter.rules.empty())
    {
        out << YAML::Key << "rules" << YAML::Value << YAML::BeginSeq;

        for (const RulesetLootFilterRule &rule : filter.rules)
        {
            out << YAML::Flow << YAML::BeginMap;
            out << YAML::Key << "types" << YAML::Value << rule.types;
            out << YAML::Key << "rarity" << YAML::Value << int(rule.rarityAtMost);
            out << YAML::Key << "levels_below" << YAML::Value << int(rule.levelsBelow);
            out << YAML::Key << "action" << YAML::Value << int(rule.action);
            out << YAML::EndMap;
        }

        out << YAML::EndSeq;
    }

    out << YAML::EndMap << YAML::EndMap << YAML::EndMap;
}

// Two games may write at the same moment: each has a temporary file of its own.
std::string randomToken()
{
    std::random_device random;
    char token[16] = {};
    std::snprintf(token, sizeof(token), "%08x", unsigned(random()));
    return token;
}

// A new file name of the folder: the time, and a random part for two kept in one second.
std::filesystem::path freshStartPath(const std::filesystem::path &folder, int64_t createdAt)
{
    const std::time_t time = std::time_t(createdAt);
    std::tm utc = {};
#ifdef _WIN32
    gmtime_s(&utc, &time);
#else
    gmtime_r(&time, &utc);
#endif
    char stamp[32] = {};
    std::strftime(stamp, sizeof(stamp), "%Y%m%d-%H%M%S", &utc);
    const std::filesystem::path path = folder / ("start-" + std::string(stamp) + "-" + randomToken() + StartExtension);
    return path;
}
}

std::optional<ReadyPartyTable> parseReadyParties(const std::string &yamlText, std::string &error)
{
    try
    {
        const YAML::Node root = YAML::Load(yamlText);

        if (root["version"].as<int>() != ReadyPartiesVersion)
        {
            fail("unknown version");
        }

        ReadyPartyTable table;

        if (const YAML::Node promotions = root["promotions"])
        {
            for (const auto &entry : promotions)
            {
                table.promotedOn[entry.first.as<std::string>()] = readNames(entry.second);
            }
        }

        for (const YAML::Node &node : root["parties"])
        {
            table.parties.push_back({
                .id = node["id"].as<std::string>(),
                .rulesetId = node["ruleset"].as<std::string>(),
                .games = readText(node, "games"),
                .members = readMembers(node["members"]),
            });
        }

        return table;
    }
    catch (const std::exception &exception)
    {
        error = exception.what();
        return std::nullopt;
    }
}

bool SavedStart::isLast() const
{
    return name.empty();
}

std::string savedStartText(const SavedStart &start)
{
    YAML::Emitter out;
    out << YAML::BeginMap;
    out << YAML::Key << "format" << YAML::Value << SavedStartFormat;
    out << YAML::Key << "name" << YAML::Value << YAML::DoubleQuoted << start.name;
    out << YAML::Key << "created" << YAML::Value << start.createdAt;
    out << YAML::Key << "continent" << YAML::Value << start.continentKey;
    out << YAML::Key << "continent_name" << YAML::Value << YAML::DoubleQuoted << start.continentName;
    out << YAML::Key << "ruleset" << YAML::Value << start.ruleset.id;
    out << YAML::Key << "ruleset_name" << YAML::Value << YAML::DoubleQuoted << start.rulesetName;
    out << YAML::Key << "lone_hero" << YAML::Value << start.loneHero;
    out << YAML::Key << "options" << YAML::Value;
    writeOptions(out, start.ruleset.options);
    out << YAML::Key << "members" << YAML::Value << YAML::BeginSeq;

    for (const StartMember &member : start.members)
    {
        out << YAML::BeginMap;
        out << YAML::Key << "name" << YAML::Value << YAML::DoubleQuoted << member.name;
        out << YAML::Key << "character" << YAML::Value << member.characterId;
        out << YAML::Key << "class" << YAML::Value << member.className;

        if (member.voiceId)
        {
            out << YAML::Key << "voice" << YAML::Value << *member.voiceId;
        }

        out << YAML::Key << "stats" << YAML::Value << YAML::Flow << YAML::BeginMap;

        for (size_t index = 0; index < StartStatCount; ++index)
        {
            if (member.statChanges[index] != 0)
            {
                out << YAML::Key << StatKeys[index] << YAML::Value << member.statChanges[index];
            }
        }

        out << YAML::EndMap;
        out << YAML::Key << "skills" << YAML::Value << YAML::Flow << member.skills;
        out << YAML::EndMap;
    }

    out << YAML::EndSeq;

    if (!start.mods.empty())
    {
        out << YAML::Key << "mods" << YAML::Value << YAML::BeginSeq;

        for (const SavedStartMod &mod : start.mods)
        {
            out << YAML::BeginMap;
            out << YAML::Key << "id" << YAML::Value << mod.id;
            out << YAML::Key << "name" << YAML::Value << YAML::DoubleQuoted << mod.name;
            out << YAML::EndMap;
        }

        out << YAML::EndSeq;
    }

    out << YAML::EndMap;
    return std::string(out.c_str()) + "\n";
}

std::optional<SavedStart> parseSavedStart(const std::string &yamlText, std::string &error)
{
    try
    {
        const YAML::Node root = YAML::Load(yamlText);

        if (!root.IsMap() || root["format"].as<int>() != SavedStartFormat)
        {
            fail("made by another version of the game");
        }

        SavedStart start;
        start.name = readText(root, "name", SavedStartNameLength);
        start.createdAt = readNumber<int64_t>(root, "created", 0);
        start.continentKey = root["continent"].as<std::string>();
        start.continentName = readText(root, "continent_name");
        start.rulesetName = readText(root, "ruleset_name");
        start.ruleset.id = root["ruleset"].as<std::string>();

        if (!root["options"].IsMap())
        {
            fail("its options are missing");
        }

        start.ruleset.options = readOptions(root["options"], start.ruleset.id);
        start.loneHero = readNumber(root, "lone_hero", false);
        start.members = readMembers(root["members"]);

        for (StartMember &member : start.members)
        {
            if (member.name.empty())
            {
                fail("an adventurer has no name");
            }

            // A ready-made party's alone.
            member.skillsAs.clear();
        }

        if (start.loneHero && (start.ruleset.options.soloRun || start.ruleset.id != MawRulesetId))
        {
            fail("a lone hero is MAW's and no solo run");
        }

        if (start.members.size() > 1 && (start.loneHero || start.ruleset.options.soloRun))
        {
            fail("a solo run has one adventurer");
        }

        if (const YAML::Node mods = root["mods"])
        {
            if (!mods.IsSequence() || mods.size() > MaxMods)
            {
                fail("a list of mods is expected");
            }

            for (const YAML::Node &mod : mods)
            {
                start.mods.push_back({readText(mod, "id"), readText(mod, "name")});
            }
        }

        return start;
    }
    catch (const std::exception &exception)
    {
        error = exception.what();
        return std::nullopt;
    }
}

std::filesystem::path savedStartFolder()
{
    return std::filesystem::path("saves") / "starts";
}

std::vector<SavedStart> readSavedStarts(const std::filesystem::path &folder)
{
    std::vector<SavedStart> starts;
    std::error_code error;

    for (std::filesystem::directory_iterator it(folder, error), end; !error && it != end; it.increment(error))
    {
        const std::filesystem::path path = it->path();
        std::error_code fileError;

        if (path.extension() != StartExtension || !it->is_regular_file(fileError))
        {
            continue;
        }

        const uintmax_t size = std::filesystem::file_size(path, fileError);
        std::string problem = fileError ? fileError.message() : size > MaxStartBytes ? "too large" : "";
        std::optional<SavedStart> start;

        if (problem.empty())
        {
            std::ifstream file(path, std::ios::binary);
            const std::string text((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
            start = parseSavedStart(text, problem);
        }

        if (!start)
        {
            std::cerr << "Saved starts: " << path.generic_string() << " is left out: " << problem << '\n';
            continue;
        }

        // The file name decides which is the last start, so a copy of it under another name does not hide it.
        if ((toLowerCopy(path.filename().string()) == LastStartFile) != start->isLast())
        {
            start->name = start->isLast() ? path.stem().string() : std::string();
        }

        start->path = path;
        starts.push_back(std::move(*start));
    }

    std::sort(starts.begin(), starts.end(),
        [](const SavedStart &left, const SavedStart &right)
        {
            if (left.isLast() != right.isLast())
            {
                return left.isLast();
            }

            return left.createdAt != right.createdAt ? left.createdAt > right.createdAt : left.path > right.path;
        });
    return starts;
}

bool writeSavedStart(const std::filesystem::path &folder, SavedStart &start, std::string &error)
{
    std::error_code fileError;
    std::filesystem::create_directories(folder, fileError);

    if (fileError)
    {
        error = fileError.message();
        return false;
    }

    const std::filesystem::path path = !start.path.empty() ? start.path
        : start.isLast()                                   ? folder / LastStartFile
                                                           : freshStartPath(folder, start.createdAt);
    std::filesystem::path temporary = path;
    temporary += "." + randomToken() + ".tmp";
    {
        std::ofstream file(temporary, std::ios::binary | std::ios::trunc);
        file << savedStartText(start);
        file.close();

        if (!file)
        {
            error = "could not write " + temporary.generic_string();
            std::filesystem::remove(temporary, fileError);
            return false;
        }
    }

    std::filesystem::rename(temporary, path, fileError);

    if (fileError)
    {
        error = fileError.message();
        std::filesystem::remove(temporary, fileError);
        return false;
    }

    start.path = path;
    return true;
}
}
