#pragma once

#include <cstdint>
#include <string>

namespace OpenYAMM::Game
{
class Party;

class StoryTextFormatter
{
public:
    // Fills in the codes of a continent's history text: %30 the date, %31 the leader (the first member), %35 every
    // member. Jadame's history (continent 1) tells of its leader: %32, %33 and %34 are his or her, he or she, and him
    // or her. Elsewhere they are the other three members' names, as in Might and Magic VII.
    static std::string format(
        const std::string &text,
        const Party &party,
        int32_t unlockedGameMinutes,
        uint32_t historyContinentId);
};
}
