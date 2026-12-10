#include "game/ui/GameplayModalOverlays.h"

#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/ui/GameplayFormationBuilder.h"
#include "game/ui/GameplayLootSummaryRenderer.h"
#include "game/ui/GameplayMenuRing.h"
#include "game/ui/GameplaySoloBarSelector.h"

#include <array>

namespace OpenYAMM::Game::GameplayModalOverlays
{
namespace
{
const std::array<Overlay, 4> Overlays = {{
    {
        "loot summary",
        [](const GameplayScreenRuntime &context)
        {
            return context.lootSummaryOverlayReadOnly().active;
        },
        [](GameplayScreenRuntime &context, const GameplayInputFrame &input, int width, int height)
        {
            GameplayLootSummaryRenderer::handleInput(context, input, width, height);
        },
    },
    // The touch menu ring pauses the game and takes the pointer.
    {"menu ring", GameplayMenuRing::isOpen, GameplayMenuRing::handleInput},
    {"formation builder", GameplayFormationBuilder::isOpen, GameplayFormationBuilder::handleInput},
    // The solo bar's slot selector takes the keys as well (its search field).
    {"solo bar slot selector", GameplaySoloBarSelector::isOpen, GameplaySoloBarSelector::handleInput},
}};
}

std::span<const Overlay> all()
{
    return Overlays;
}

const Overlay *open(const GameplayScreenRuntime &context)
{
    for (const Overlay &overlay : Overlays)
    {
        if (overlay.isOpen(context))
        {
            return &overlay;
        }
    }

    return nullptr;
}

bool anyOpen(const GameplayScreenRuntime &context)
{
    return open(context) != nullptr;
}
}
