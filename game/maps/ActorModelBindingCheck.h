#pragma once

#include <yaml-cpp/yaml.h>

#include <cstdint>
#include <functional>
#include <optional>
#include <span>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// The rules of an actors.yml entry (ActorModelManifest) that need neither a loaded model nor a renderer. The game
// builds every binding by them (WorldFxSystem::buildActorModelBinding), refuses a content mod that breaks one before
// it starts (ActorModelManifest::checkBindingFiles), and `oymap mod check` reports them to the modder.

// What the rules ask of the monster a model draws.
struct ActorModelMonster
{
    // A wimp never fights back: its model may omit the attack clips.
    bool wimp = false;
    // A monster with a spell needs a cast clip.
    bool castsSpells = false;
};

// The same from a row of monster_data.txt, as MonsterTable::loadStatsFromRows reads it.
ActorModelMonster actorModelMonsterOfRow(const std::vector<std::string> &row);

// Why a content mod's entry is refused whatever its monster is, or empty.
std::string modActorModelEntryProblem(const YAML::Node &entry);

// What is wrong with the attack_timing or the gait of a manifest or of one entry, or empty.
std::string actorModelTimingProblem(const YAML::Node &node);

// The first problem of the entry's clip roles and animation events, or empty: a value of the wrong kind, a missing
// stride, a role without its clip, an event of an unknown role, with an unknown key or on a clip the entry omits, a
// spellcaster without a cast clip.
std::string actorModelRoleProblem(const YAML::Node &entry, const ActorModelMonster &monster);

// The first clip the entry names (clips, script_clips, animation run, cast and sprint) that its model lacks, or empty.
std::string actorModelClipProblem(const YAML::Node &entry, const std::function<bool(const std::string &)> &hasClip);

// The names a GLB file gives its clips and its skins (material variants), without reading its buffers.
struct ActorModelNames
{
    std::vector<std::string> clips;
    std::vector<std::string> skins;
};

std::optional<ActorModelNames> readActorModelNames(std::span<const uint8_t> glb, std::string &error);
}
