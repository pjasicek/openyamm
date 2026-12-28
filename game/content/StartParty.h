#pragma once

#include "game/content/RulesetOptions.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <filesystem>
#include <map>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace OpenYAMM::Game
{
inline constexpr size_t StartStatCount = 7;

// One adventurer as party creation makes them, by the ids and English names its tables use.
struct StartMember
{
    // The portrait (character_data.txt), which also sets the race and the sex.
    uint32_t characterId = 0;
    std::string className;
    // Empty: a random one (ready-made parties).
    std::string name;
    // Unset: the portrait's own.
    std::optional<int> voiceId;
    // Changes to the race's starting attributes: Might, Intellect, Personality, Endurance, Accuracy, Speed, Luck.
    std::array<int, StartStatCount> statChanges = {};
    std::vector<std::string> skills;
    // Ready-made parties: the picks where the continent makes the class another (Jadame: Sorcerer to Necromancer).
    std::map<std::string, std::vector<std::string>> skillsAs;

    bool operator==(const StartMember &) const = default;
};

// A party of data_tables/start_parties.yml.
struct ReadyParty
{
    std::string id;
    std::string rulesetId;
    // The games whose promotion quests its classes have ("MM6, MM7"); empty for none to tell.
    std::string games;
    std::vector<StartMember> members;
};

struct ReadyPartyTable
{
    std::vector<ReadyParty> parties;
    // Standard's classes that are not promoted on every continent: the keys of the continents that promote them.
    std::map<std::string, std::vector<std::string>> promotedOn;
};

inline constexpr const char *ReadyPartiesPath = "engine/data_tables/start_parties.yml";
std::optional<ReadyPartyTable> parseReadyParties(const std::string &yamlText, std::string &error);

// A content mod a saved start uses something of (a portrait or a voice).
struct SavedStartMod
{
    std::string id;
    std::string name;

    bool operator==(const SavedStartMod &) const = default;
};

// Everything chosen at New Game, kept in a file of its own (saves/starts/*.yml) so the same game can be begun again.
struct SavedStart
{
    // The player's name for it; empty for the last start, which every new game replaces.
    std::string name;
    // Unix time in seconds.
    int64_t createdAt = 0;
    std::string continentKey;
    // As the continent's card had it, for when its world is missing.
    std::string continentName;
    std::string rulesetName;
    // options.soloRun is a solo run.
    RulesetSelection ruleset;
    bool loneHero = false;
    std::vector<StartMember> members;
    std::vector<SavedStartMod> mods;
    // Where it was read from or written to; not in the file.
    std::filesystem::path path;

    bool isLast() const;
};

inline constexpr size_t SavedStartNameLength = 40;

std::string savedStartText(const SavedStart &start);
std::optional<SavedStart> parseSavedStart(const std::string &yamlText, std::string &error);

// saves/starts, beside the saves.
std::filesystem::path savedStartFolder();
// The starts in the folder: the last one first, then the named ones, newest first. A file that cannot be read is
// left out and named in the log.
std::vector<SavedStart> readSavedStarts(const std::filesystem::path &folder);
// Writes the start to its path, or to a new file of the folder when it has none (last.yml for the last start). The
// old file stays whole when the write fails.
bool writeSavedStart(const std::filesystem::path &folder, SavedStart &start, std::string &error);
}
