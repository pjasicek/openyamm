#include "game/tables/HiveMindTable.h"

#include "game/party/SkillData.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <exception>
#include <stdexcept>

namespace OpenYAMM::Game
{
namespace
{
std::string text(const YAML::Node &node, const char *pKey)
{
    const YAML::Node value = node[pKey];
    return value && value.IsScalar() ? value.as<std::string>() : std::string();
}

template <typename Value>
std::vector<Value> list(const YAML::Node &node, const char *pKey)
{
    std::vector<Value> values;
    const YAML::Node value = node[pKey];

    if (!value)
    {
        return values;
    }

    if (!value.IsSequence())
    {
        throw std::runtime_error(std::string("'") + pKey + "' is not a list");
    }

    for (const YAML::Node &item : value)
    {
        values.push_back(item.as<Value>());
    }

    return values;
}

template <typename Value>
Value number(const YAML::Node &node, const char *pKey, Value fallback)
{
    const YAML::Node value = node[pKey];
    return value ? value.as<Value>() : fallback;
}

HiveMindObjective parseObjective(const YAML::Node &node)
{
    HiveMindObjective objective;
    objective.text = text(node, "text");
    objective.qbits = list<uint32_t>(node, "qbits");

    if (const uint32_t qbit = number<uint32_t>(node, "qbit", 0))
    {
        objective.qbits.push_back(qbit);
    }

    objective.need = number<uint32_t>(node, "need", uint32_t(objective.qbits.size()));
    objective.itemId = number<uint32_t>(node, "item", 0);
    objective.count = std::max(1u, number<uint32_t>(node, "count", 1));
    objective.followerNpcId = number<uint32_t>(node, "follower", 0);
    objective.autonote = number<uint32_t>(node, "autonote", 0);

    if (objective.qbits.empty() && objective.itemId == 0 && objective.followerNpcId == 0 && objective.autonote == 0)
    {
        throw std::runtime_error("objective '" + objective.text + "' needs qbits, item, follower or autonote");
    }

    return objective;
}

HiveMindDirective parseDirective(const YAML::Node &node)
{
    HiveMindDirective directive;
    directive.id = text(node, "id");

    if (directive.id.empty())
    {
        throw std::runtime_error("a directive has no id");
    }

    const std::string group = text(node, "group");

    if (group == "mandate")
    {
        directive.group = HiveMindDirectiveGroup::Mandate;
    }
    else if (group == "requests")
    {
        directive.group = HiveMindDirectiveGroup::Requests;
    }
    else if (group == "queen" || group.empty())
    {
        directive.group = HiveMindDirectiveGroup::Queen;
    }
    else
    {
        throw std::runtime_error("directive " + directive.id + ": group is mandate, queen or requests");
    }

    directive.giver = text(node, "giver");
    directive.title = text(node, "title");
    directive.text = text(node, "text");
    directive.qbit = number<uint32_t>(node, "qbit", 0);
    directive.doneQBit = number<uint32_t>(node, "done_qbit", 0);

    if (directive.qbit == 0 || directive.doneQBit == 0)
    {
        throw std::runtime_error("directive " + directive.id + " needs qbit and done_qbit");
    }

    const std::string handIn = text(node, "hand_in");

    if (handIn == "secretary")
    {
        directive.handIn = HiveMindHandIn::Secretary;
    }
    else if (handIn != "report" && !handIn.empty())
    {
        throw std::runtime_error("directive " + directive.id + ": hand_in is report or secretary");
    }

    if (const YAML::Node objectives = node["objectives"])
    {
        for (const YAML::Node &objective : objectives)
        {
            directive.objectives.push_back(parseObjective(objective));
        }
    }

    if (const YAML::Node reward = node["reward"])
    {
        directive.reward.gold = number<int>(reward, "gold", 0);
        directive.reward.experience = number<int>(reward, "experience", 0);
        directive.reward.items = list<uint32_t>(reward, "items");
        directive.reward.mailQBit = number<uint32_t>(reward, "mail_qbit", 0);

        if (directive.handIn == HiveMindHandIn::Report && !directive.reward.items.empty()
            && directive.reward.mailQBit == 0)
        {
            throw std::runtime_error("directive " + directive.id + ": a report's items need mail_qbit");
        }
    }

    directive.repeatable = number<bool>(node, "repeatable", false);
    directive.start = number<bool>(node, "start", false);
    directive.maps = list<std::string>(node, "maps");
    directive.after = text(node, "after");
    directive.givenLine = text(node, "given_line");
    directive.doneLine = text(node, "done_line");

    if (const YAML::Node promote = node["promote"])
    {
        directive.promoteFrom = list<std::string>(promote, "from");
        directive.promoteTo = text(promote, "to");
    }

    return directive;
}
}

std::optional<HiveMindTable> HiveMindTable::parse(const std::string &yamlText, std::string &errorMessage)
{
    HiveMindTable table;

    try
    {
        const YAML::Node root = YAML::Load(yamlText);

        if (!root.IsMap())
        {
            errorMessage = "hive_mind.yml: not a map";
            return std::nullopt;
        }

        table.m_silenceQBit = number<uint32_t>(root, "silence_qbit", 0);
        table.m_startedQBit = number<uint32_t>(root, "started_qbit", 0);

        if (const YAML::Node training = root["training"])
        {
            table.m_purgeQBits = list<uint32_t>(training, "purge_qbits");
            table.m_trainingPriceMultiplier = number<float>(training, "price_multiplier", 1.0f);

            if (const YAML::Node limits = training["limits"])
            {
                for (const auto &entry : limits)
                {
                    TrainingRow row;
                    row.rulesetId = entry.first.as<std::string>();

                    for (const YAML::Node &limit : entry.second)
                    {
                        row.limits.push_back(limit.as<uint32_t>());
                    }

                    if (row.limits.size() != table.m_purgeQBits.size() + 1)
                    {
                        errorMessage = "hive_mind.yml: training.limits." + row.rulesetId
                            + " needs one limit per number of purged cities (0 to "
                            + std::to_string(table.m_purgeQBits.size()) + ")";
                        return std::nullopt;
                    }

                    table.m_trainingRows.push_back(std::move(row));
                }
            }
        }

        if (const YAML::Node prices = root["prices"])
        {
            table.m_skillPriceMultiplier = number<float>(prices, "skill_multiplier", 1.0f);
            table.m_spellPrices = list<int>(prices, "spells");
        }

        if (const YAML::Node minds = root["minds"])
        {
            for (const YAML::Node &node : minds)
            {
                HiveMindMind mind;
                mind.id = text(node, "id");
                mind.name = text(node, "name");
                mind.title = text(node, "title");
                mind.line = text(node, "line");
                mind.portrait = text(node, "portrait");
                mind.angle = number<float>(node, "angle", 0.0f);
                mind.training = number<bool>(node, "training", false);
                mind.skills = list<std::string>(node, "skills");

                for (std::string &skill : mind.skills)
                {
                    skill = canonicalSkillName(skill);
                }
                mind.spells = list<uint32_t>(node, "spells");

                if (mind.id.empty() || mind.name.empty())
                {
                    errorMessage = "hive_mind.yml: a mind needs id and name";
                    return std::nullopt;
                }

                table.m_minds.push_back(std::move(mind));
            }
        }

        if (const YAML::Node directives = root["directives"])
        {
            for (const YAML::Node &node : directives)
            {
                table.m_directives.push_back(parseDirective(node));
            }
        }

        for (const HiveMindDirective &directive : table.m_directives)
        {
            if (!directive.after.empty() && table.findDirective(directive.after) == nullptr)
            {
                errorMessage = "hive_mind.yml: directive " + directive.id + " follows unknown " + directive.after;
                return std::nullopt;
            }

            if (!directive.giver.empty() && table.findMind(directive.giver) == nullptr)
            {
                errorMessage = "hive_mind.yml: directive " + directive.id + " has unknown giver " + directive.giver;
                return std::nullopt;
            }
        }
    }
    catch (const std::exception &exception)
    {
        errorMessage = std::string("hive_mind.yml: ") + exception.what();
        return std::nullopt;
    }

    return table;
}

bool HiveMindTable::empty() const
{
    return m_minds.empty();
}

const std::vector<HiveMindMind> &HiveMindTable::minds() const
{
    return m_minds;
}

const HiveMindMind *HiveMindTable::findMind(const std::string &id) const
{
    const auto found =
        std::find_if(m_minds.begin(), m_minds.end(), [&id](const HiveMindMind &mind) { return mind.id == id; });
    return found != m_minds.end() ? &*found : nullptr;
}

const std::vector<HiveMindDirective> &HiveMindTable::directives() const
{
    return m_directives;
}

const HiveMindDirective *HiveMindTable::findDirective(const std::string &id) const
{
    const auto found = std::find_if(m_directives.begin(), m_directives.end(),
        [&id](const HiveMindDirective &directive) { return directive.id == id; });
    return found != m_directives.end() ? &*found : nullptr;
}

const std::vector<uint32_t> &HiveMindTable::purgeQBits() const
{
    return m_purgeQBits;
}

uint32_t HiveMindTable::trainingLimit(const std::string &rulesetId, size_t purgedCities) const
{
    if (m_trainingRows.empty())
    {
        return 0;
    }

    const auto row = std::find_if(m_trainingRows.begin(), m_trainingRows.end(),
        [&rulesetId](const TrainingRow &candidate) { return candidate.rulesetId == rulesetId; });
    const std::vector<uint32_t> &limits = row != m_trainingRows.end() ? row->limits : m_trainingRows.front().limits;
    return limits[std::min(purgedCities, limits.size() - 1)];
}

float HiveMindTable::trainingPriceMultiplier() const
{
    return m_trainingPriceMultiplier;
}

float HiveMindTable::skillPriceMultiplier() const
{
    return m_skillPriceMultiplier;
}

int HiveMindTable::spellPrice(uint32_t slot) const
{
    if (m_spellPrices.empty())
    {
        return 0;
    }

    return m_spellPrices[std::min<size_t>(slot, m_spellPrices.size() - 1)];
}

uint32_t HiveMindTable::silenceQBit() const
{
    return m_silenceQBit;
}

uint32_t HiveMindTable::startedQBit() const
{
    return m_startedQBit;
}
}
