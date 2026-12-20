#pragma once

#include <string>

namespace OpenYAMM::Game
{
// Starts this executable again with the arguments it was started with (the Mods screen's Restart now), as a process
// of its own, at the end of the shutdown. Linux and Windows; false with the reason elsewhere or when it cannot start.
bool startGameAgain(std::string &errorMessage);
}
