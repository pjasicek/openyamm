// The names of MAW's boss affixes, apart from their rules: Map Studio checks a mod's balance file by them.
#include "game/rules/BossAffixes.h"

#include "engine/Localization.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <array>
#include <string_view>

namespace OpenYAMM::Game
{
std::string mawBossAffixName(MawBossAffix affix)
{
    // English identities (badges, actor names); shown through localizedActorName.
    static constexpr std::array<std::string_view, 22> Names = {
        "",
        Engine::trcNoop("monster affix", "Summoner"),
        Engine::trcNoop("monster affix", "Venomous"),
        Engine::trcNoop("monster affix", "Plagueborn"),
        Engine::trcNoop("monster affix", "Fixator"),
        Engine::trcNoop("monster affix", "Exploding"),
        Engine::trcNoop("monster affix", "Thorn"),
        Engine::trcNoop("monster affix", "Reflecting"),
        Engine::trcNoop("monster affix", "Adamantite"),
        Engine::trcNoop("monster affix", "Swapper"),
        Engine::trcNoop("monster affix", "Regenerating"),
        Engine::trcNoop("monster affix", "Puller"),
        Engine::trcNoop("monster affix", "Leecher"),
        Engine::trcNoop("monster affix", "Swift"),
        Engine::trcNoop("monster affix", "Shadow"),
        Engine::trcNoop("monster affix", "Broodlord"),
        Engine::trcNoop("monster affix", "Broodling"),
        Engine::trcNoop("monster affix", "Omnipotent"),
        Engine::trcNoop("monster affix", "Unstoppable"),
        Engine::trcNoop("monster affix", "Berserker"),
        Engine::trcNoop("monster affix", "Cryptic"),
        Engine::trcNoop("monster affix", "Skilled"),
    };
    return size_t(affix) < Names.size() ? std::string(Names[size_t(affix)]) : std::string();
}

std::string readExcludedBossAffixes(const YAML::Node &names, std::vector<MawBossAffix> &affixes)
{
    affixes.clear();

    if (!names.IsSequence())
    {
        return "excluded_affixes must be a list of affix names, such as [Swapper]";
    }

    for (const YAML::Node &node : names)
    {
        const std::string name = node.as<std::string>();
        const auto affix = std::find_if(RolledBossAffixes.begin(), RolledBossAffixes.end(),
            [&name](MawBossAffix candidate) { return mawBossAffixName(candidate) == name; });

        if (affix == RolledBossAffixes.end())
        {
            std::string known;

            for (const MawBossAffix candidate : RolledBossAffixes)
            {
                known += (known.empty() ? "" : ", ") + mawBossAffixName(candidate);
            }

            return "excluded_affixes: '" + name + "' is no affix a boss rolls (" + known + ")";
        }

        if (std::find(affixes.begin(), affixes.end(), *affix) != affixes.end())
        {
            return "excluded_affixes names " + name + " twice";
        }

        affixes.push_back(*affix);
    }

    // Something must be left to roll, and for a Cryptic boss to hide.
    const bool cryptic = std::find(affixes.begin(), affixes.end(), MawBossAffix::Cryptic) != affixes.end();
    return affixes.size() + (cryptic ? 0 : 1) >= RolledBossAffixes.size()
        ? "excluded_affixes leaves a boss no affix to roll" : std::string();
}
}
