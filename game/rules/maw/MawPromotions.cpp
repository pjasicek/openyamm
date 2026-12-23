#include "game/rules/maw/MawPromotions.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <exception>
#include <stdexcept>

namespace OpenYAMM::Game
{
namespace
{
// [bit, [bit, bit], ...]: a bit alone counts by itself, a list of two or more only with all of its bits.
std::vector<std::vector<uint32_t>> questBitGroups(const YAML::Node &node, const std::string &where)
{
    std::vector<std::vector<uint32_t>> groups;

    if (!node)
    {
        return groups;
    }

    if (!node.IsSequence())
    {
        throw std::runtime_error(where + " is no list of quest bits");
    }

    for (const YAML::Node &entry : node)
    {
        if (!entry.IsScalar() && (!entry.IsSequence() || entry.size() < 2))
        {
            throw std::runtime_error(where + ": an entry is a quest bit or a list of two or more that count together");
        }

        std::vector<uint32_t> group =
            entry.IsScalar() ? std::vector<uint32_t> {entry.as<uint32_t>()} : entry.as<std::vector<uint32_t>>();

        if (std::find(group.begin(), group.end(), 0u) != group.end())
        {
            throw std::runtime_error(where + ": 0 is no quest bit");
        }

        groups.push_back(std::move(group));
    }

    return groups;
}
}

bool MawPromotionData::loadFromYaml(const std::string &text, std::string &errorMessage)
{
    try
    {
        for (const auto &entry : YAML::Load(text)["kinds"])
        {
            const YAML::Node &node = entry.second;
            MawPromotionKind kind;
            kind.mm6 = node["mm6"].as<std::vector<uint32_t>>();
            kind.mm7 = node["mm7"].as<std::vector<uint32_t>>();
            kind.mm8 = node["mm8"].as<uint32_t>();
            kind.mm8Award = node["mm8_award"] ? node["mm8_award"].as<uint32_t>() : 0;
            kind.mm8SecondBit = node["mm8_qbit2"] ? node["mm8_qbit2"].as<uint32_t>() : 0;
            kind.mm9 = node["mm9"] ? node["mm9"].as<std::vector<uint32_t>>() : std::vector<uint32_t> {};
            kind.xeen = questBitGroups(node["xeen"], "kind " + entry.first.as<std::string>() + " xeen");
            kind.mid = node["mid"] ? node["mid"].as<std::vector<uint32_t>>() : std::vector<uint32_t> {};
            kinds[entry.first.as<uint32_t>()] = std::move(kind);
        }
    }
    catch (const std::exception &exception)
    {
        errorMessage = exception.what();
        return false;
    }

    return true;
}

int mawPromotionWorlds(
    const MawPromotionKind &kind,
    const std::function<bool(uint32_t)> &hasQuestBit,
    const std::function<bool(uint32_t)> &hasAward)
{
    const auto any = [&hasQuestBit](const std::vector<uint32_t> &bits)
    {
        return std::any_of(bits.begin(), bits.end(), hasQuestBit);
    };
    const bool xeen = std::any_of(kind.xeen.begin(), kind.xeen.end(), [&hasQuestBit](const std::vector<uint32_t> &group)
    {
        return std::all_of(group.begin(), group.end(), hasQuestBit);
    });
    const bool mm8 = hasQuestBit(kind.mm8) || (kind.mm8Award != 0 && hasAward(kind.mm8Award))
        || (kind.mm8SecondBit != 0 && hasQuestBit(kind.mm8SecondBit));
    return int(any(kind.mm6)) + int(any(kind.mm7)) + int(mm8) + int(any(kind.mm9)) + int(xeen);
}
}
