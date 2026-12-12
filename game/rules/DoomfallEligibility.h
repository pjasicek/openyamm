#pragma once

#include "game/tables/MonsterTable.h"

namespace OpenYAMM::Game
{
// Unique rows like the Hive's Reactor have no tier suffix. Some worlds extend families beyond A/B/C.
inline bool doomfallTieredMonster(const MonsterTable::MonsterStatsEntry &stats)
{
    const std::string &picture = stats.pictureName;
    return picture.size() > 2 && picture[picture.size() - 2] == ' '
        && picture.back() >= 'A' && picture.back() <= 'Z';
}
}
