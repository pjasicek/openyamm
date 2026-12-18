#include "game/gameplay/ActorNameText.h"

#include "engine/Localization.h"
#include "game/rules/BossAffixes.h"
#include "game/rules/DoomfallAffixes.h"

#include <string_view>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
// Every boss affix's English name, MAW's and Doomfall's.
std::vector<std::string> allBossAffixNames()
{
    std::vector<std::string> names;

    for (uint8_t affix = 1; affix <= uint8_t(MawBossAffix::Skilled); ++affix)
    {
        names.push_back(mawBossAffixName(MawBossAffix(affix)));
    }

    for (const DoomfallAffixEntry &entry : doomfallAffixes())
    {
        names.emplace_back(entry.name);
    }

    return names;
}
}

std::string localizedActorName(const std::string &englishName)
{
    const std::string whole = Engine::localizeKnown(englishName);

    if (whole != englishName)
    {
        return whole;
    }

    constexpr std::string_view Risen = "Resurrected ";

    if (englishName.starts_with(Risen))
    {
        return Engine::tr("Resurrected {monster}", {{"monster", localizedActorName(englishName.substr(Risen.size()))}});
    }

    static const std::vector<std::string> AffixNames = allBossAffixNames();

    for (const std::string &affixName : AffixNames)
    {
        if (englishName.size() > affixName.size() + 1 && englishName.starts_with(affixName + " "))
        {
            return Engine::tr("{affix} {monster}",
                              {{"affix", Engine::trc("monster affix", affixName)},
                               {"monster", Engine::localize(englishName.substr(affixName.size() + 1))}});
        }
    }

    return Engine::localize(englishName);
}
}
