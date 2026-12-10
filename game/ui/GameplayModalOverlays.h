#pragma once

#include "game/gameplay/GameplayInputFrame.h"

#include <span>

namespace OpenYAMM::Game
{
class GameplayScreenRuntime;

// The windows over play that hold the world and take the pointer: the loot summary, the menu ring, the formation
// builder and the solo bar's slot selector. The one list of them: the input gate gives the open one its input
// (GameplayScreenController::gateStandardWorldInput), shared input stops the world under it and a touch screen gives
// it every touch (GameplayScreenRuntime::modalOverlayOpen). A window added anywhere else gets touches on no phone: a
// list of the touch controls' own had missed the loot summary, whose Close a tap could not reach (a Discord report
// after 3.14).
namespace GameplayModalOverlays
{
struct Overlay
{
    const char *pName;
    bool (*isOpen)(const GameplayScreenRuntime &context);
    void (*handleInput)(GameplayScreenRuntime &context, const GameplayInputFrame &input, int width, int height);
};

std::span<const Overlay> all();
// The first open window, in the order the input gate serves them; nullptr when none is.
const Overlay *open(const GameplayScreenRuntime &context);
bool anyOpen(const GameplayScreenRuntime &context);
}
}
