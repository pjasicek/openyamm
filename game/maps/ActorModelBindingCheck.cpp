#include "game/maps/ActorModelBindingCheck.h"

#include "game/StringUtils.h"

#include <cgltf/cgltf.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <memory>
#include <set>
#include <string_view>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
// Columns of monster_data.txt (MonsterTable::loadStatsFromRows).
constexpr size_t MonsterAiTypeColumn = 11;
constexpr size_t MonsterSpell1Column = 25;
constexpr size_t MonsterSpell2Column = 27;

constexpr std::array<const char *, 8> ClipRoles = {
    "standing", "walking", "attack_melee", "attack_ranged", "hit", "dying", "dead", "fidget"};

struct CgltfDeleter
{
    void operator()(cgltf_data *pData) const
    {
        cgltf_free(pData);
    }
};

bool isAttackRole(std::string_view role)
{
    return role == "attack_melee" || role == "attack_ranged";
}

// A map's child, or a null node: indexing a missing node throws.
YAML::Node childOf(const YAML::Node &node, const std::string &key)
{
    if (!node.IsDefined() || !node.IsMap())
    {
        return YAML::Node(YAML::NodeType::Undefined);
    }

    return node[key];
}

bool isPositive(const YAML::Node &node)
{
    const float value = node.IsDefined() && node.IsScalar()
        ? node.as<float>(std::numeric_limits<float>::quiet_NaN()) : std::numeric_limits<float>::quiet_NaN();
    return std::isfinite(value) && value > 0.0f;
}

// The keys of an event: an attack's or the cast's, or another clip's, which carries effects only.
std::string eventKeyProblem(const std::string &role, const YAML::Node &event)
{
    if (event.IsNull())
    {
        return {};
    }

    if (!event.IsMap())
    {
        return "animation events: " + role + " must be a map, such as {impact: 0.5}";
    }

    const bool action = role == "cast" || isAttackRole(role);

    for (const auto &key : event)
    {
        const std::string name = key.first.as<std::string>();
        const bool known = action
            ? name == "impact" || name == "glow" || name == "glow_effect" || name == "glow_scale" || name == "color"
                || name == "effect"
                || (name == "effects" && (!key.second.IsMap() || role == "attack_ranged"))
                || (name == "release" && role != "attack_melee")
            : name == "effect" || (name == "effects" && key.second.IsSequence());

        if (!known)
        {
            return "animation events: " + role + " takes no " + name
                + (action ? "" : " (an effect or a list of effects only)");
        }
    }

    // The effect stands in for the round glow, so it needs the glow's sockets.
    if (event["glow_effect"].IsDefined() && !event["glow_effect"].as<std::string>("").empty()
        && !event["glow"].IsDefined())
    {
        return "animation events: " + role + " glow_effect needs glow, the sockets it plays on";
    }

    return {};
}

// The values the loader reads as maps and numbers, whatever they name.
std::string shapeProblem(const YAML::Node &entry)
{
    const YAML::Node animation = childOf(entry, "animation");
    const std::array<std::pair<const char *, YAML::Node>, 4> maps = {{
        {"clips", childOf(entry, "clips")},
        {"script_clips", childOf(entry, "script_clips")},
        {"animation", animation},
        {"animation events", childOf(animation, "events")}}};

    for (const auto &[pName, node] : maps)
    {
        if (node.IsDefined() && !node.IsNull() && !node.IsMap())
        {
            return std::string(pName) + " must be a map of names, not a list or a single value";
        }
    }

    if (const YAML::Node scale = childOf(entry, "scale"); scale.IsDefined() && !isPositive(scale))
    {
        return "a binding needs a positive scale";
    }

    if (!animation.IsDefined() || !animation.IsMap())
    {
        return {};
    }

    if (!isPositive(childOf(animation, "stride_length")))
    {
        return "animation needs stride_length, the ground one walk cycle covers in model units (more than 0)";
    }

    if (childOf(animation, "sprint").IsDefined() && !isPositive(childOf(animation, "sprint_stride_length")))
    {
        return "animation sprint needs sprint_stride_length (more than 0)";
    }

    if (const YAML::Node look = childOf(animation, "look"); look.IsDefined())
    {
        const YAML::Node nodes = childOf(look, "nodes");

        if (!nodes.IsDefined() || !nodes.IsSequence() || nodes.size() == 0)
        {
            return "animation look needs nodes, a list of the model's nodes that turn";
        }
    }

    return {};
}
}

ActorModelMonster actorModelMonsterOfRow(const std::vector<std::string> &row)
{
    const auto hasSpell = [&row](size_t column)
    {
        return column < row.size() && !row[column].empty() && row[column] != "0";
    };
    ActorModelMonster monster;
    monster.wimp = MonsterAiTypeColumn < row.size() && toLowerCopy(row[MonsterAiTypeColumn]) == "wimp";
    monster.castsSpells = hasSpell(MonsterSpell1Column) || hasSpell(MonsterSpell2Column);
    return monster;
}

std::string modActorModelEntryProblem(const YAML::Node &entry)
{
    if (childOf(entry, "scale_reference").IsDefined())
    {
        return "scale_reference sizes a model by the game's sprites; a mod's binding gives its scale";
    }

    return {};
}

std::string actorModelTimingProblem(const YAML::Node &node)
{
    if (const YAML::Node timing = childOf(node, "attack_timing"); timing.IsDefined())
    {
        const std::string value = timing.as<std::string>("");

        if (value != "sprite" && value != "clip")
        {
            return "attack_timing must be sprite or clip";
        }
    }

    if (const YAML::Node gait = childOf(node, "gait"); gait.IsDefined())
    {
        const std::string value = gait.as<std::string>("");

        if (value != "speed" && value != "intent")
        {
            return "gait must be speed or intent";
        }
    }

    return {};
}

std::string actorModelRoleProblem(const YAML::Node &entry, const ActorModelMonster &monster)
{
    if (const std::string problem = shapeProblem(entry); !problem.empty())
    {
        return problem;
    }

    const YAML::Node clips = childOf(entry, "clips");
    const YAML::Node scriptClips = childOf(entry, "script_clips");
    const YAML::Node animation = childOf(entry, "animation");
    const bool hasCastClip = childOf(animation, "cast").IsDefined();

    for (const char *pRole : ClipRoles)
    {
        if (!childOf(clips, pRole).IsDefined() && !(monster.wimp && isAttackRole(pRole)))
        {
            return std::string("clips needs ") + pRole
                + (isAttackRole(pRole) ? " (only a monster whose ai_type is Wimp may omit it)" : "");
        }
    }

    if (const YAML::Node events = childOf(animation, "events"); events.IsDefined() && events.IsMap())
    {
        // The clips that events of other than an attack or the cast play: the loader takes one event a clip.
        std::set<std::string> effectClips;

        for (const auto &event : events)
        {
            const std::string role = event.first.as<std::string>();
            const bool state = std::find(ClipRoles.begin(), ClipRoles.end(), std::string_view(role))
                != ClipRoles.end();

            if (role != "cast" && !state && !childOf(scriptClips, role).IsDefined())
            {
                return "animation events: unknown role " + role;
            }

            if (role == "cast" ? !hasCastClip : isAttackRole(role) && !childOf(clips, role).IsDefined())
            {
                return "animation events: " + role + " has an event but no clip (" + (role == "cast"
                    ? "name it in animation cast" : "name it in clips") + ", or remove the event)";
            }

            if (const std::string problem = eventKeyProblem(role, event.second); !problem.empty())
            {
                return problem;
            }

            if (role != "cast" && !isAttackRole(role))
            {
                const YAML::Node script = childOf(scriptClips, role);
                const std::string clip = (script.IsDefined() ? script : childOf(clips, role)).as<std::string>("");

                if (!effectClips.insert(clip).second)
                {
                    return "animation events: two events play the clip " + clip + "; put their effects in one";
                }
            }
        }
    }

    if (monster.castsSpells && !hasCastClip)
    {
        return "the monster casts a spell, so animation needs a cast clip (its attack clip may be named)";
    }

    return {};
}

std::string actorModelClipProblem(const YAML::Node &entry, const std::function<bool(const std::string &)> &hasClip)
{
    std::vector<std::pair<std::string, std::string>> clips;

    for (const char *pKind : {"clips", "script_clips"})
    {
        const YAML::Node kind = childOf(entry, pKind);

        if (!kind.IsDefined() || !kind.IsMap())
        {
            continue;
        }

        for (const auto &clip : kind)
        {
            clips.emplace_back(std::string(pKind) + " " + clip.first.as<std::string>(),
                clip.second.as<std::string>());
        }
    }

    const YAML::Node animation = childOf(entry, "animation");

    if (!childOf(animation, "run").IsDefined())
    {
        return "animation needs its run clip";
    }

    for (const char *pKey : {"run", "cast", "sprint"})
    {
        if (const YAML::Node clip = childOf(animation, pKey); clip.IsDefined())
        {
            clips.emplace_back(std::string("animation ") + pKey, clip.as<std::string>());
        }
    }

    for (const auto &[what, clip] : clips)
    {
        if (!hasClip(clip))
        {
            return what + ": the model has no clip " + clip;
        }
    }

    return {};
}

std::optional<ActorModelNames> readActorModelNames(std::span<const uint8_t> glb, std::string &error)
{
    cgltf_options options = {};
    options.type = cgltf_file_type_glb;
    cgltf_data *pParsed = nullptr;

    if (cgltf_parse(&options, glb.data(), glb.size(), &pParsed) != cgltf_result_success || pParsed == nullptr)
    {
        error = "not a readable binary glTF (GLB)";
        return std::nullopt;
    }

    const std::unique_ptr<cgltf_data, CgltfDeleter> data(pParsed);
    ActorModelNames names;

    for (size_t index = 0; index < data->animations_count; ++index)
    {
        // An unnamed clip is called as the model loader calls it.
        const char *pName = data->animations[index].name;
        names.clips.push_back(pName != nullptr && pName[0] != '\0'
            ? std::string(pName) : "clip_" + std::to_string(index));
    }

    for (size_t index = 0; index < data->variants_count; ++index)
    {
        names.skins.emplace_back(data->variants[index].name != nullptr ? data->variants[index].name : "");
    }

    return names;
}
}
