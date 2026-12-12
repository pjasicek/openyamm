#pragma once

#include "game/ui/GameplayOverlayTypes.h"
#include "game/ui/GameplayUiController.h"

#include <functional>
#include <optional>
#include <string>

namespace OpenYAMM::Game
{
// Where the character screen's class view opens (GameplayClassInfoView.h): the name and class at the top of the
// Stats, Skills and Awards pages, held with the right button (a touch screen's long press and a pad's X hold it too,
// GameInputSystem). No drawing here.
namespace GameplayClassInfoHeader
{
// A layout element's rect on the screen, as GameplayScreenRuntime::resolveHudLayoutElement gives it.
using Resolve = std::function<std::optional<GameplayResolvedHudLayoutElement>(const std::string &layoutId)>;

// The name and class labels of the page together; nothing on a page without them (the inventory).
std::optional<GameplayResolvedHudLayoutElement> rect(GameplayUiController::CharacterPage page, const Resolve &resolve);
// Whether the class view shows this frame: the right button held with the pointer on the page's header.
bool showsClassView(GameplayUiController::CharacterPage page, bool rightButtonHeld, float pointerX, float pointerY,
    const Resolve &resolve);
}
}
