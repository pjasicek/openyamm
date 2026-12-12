#include "game/ui/GameplayClassInfoHeader.h"

#include <algorithm>
#include <utility>

namespace OpenYAMM::Game
{
namespace GameplayClassInfoHeader
{
std::optional<GameplayResolvedHudLayoutElement> rect(GameplayUiController::CharacterPage page, const Resolve &resolve)
{
    std::pair<const char *, const char *> labels;

    switch (page)
    {
    case GameplayUiController::CharacterPage::Stats:
        labels = {"CharacterStatsNameLabel", "CharacterStatsClassLabel"};
        break;
    case GameplayUiController::CharacterPage::Skills:
        labels = {"CharacterSkillsNameLabel", "CharacterSkillsClassLabel"};
        break;
    case GameplayUiController::CharacterPage::Awards:
        labels = {"CharacterAwardsNameLabel", "CharacterAwardsClassLabel"};
        break;
    default:
        return std::nullopt;
    }

    const std::optional<GameplayResolvedHudLayoutElement> name = resolve(labels.first);
    const std::optional<GameplayResolvedHudLayoutElement> className = resolve(labels.second);

    if (!name || !className)
    {
        return std::nullopt;
    }

    const float left = std::min(name->x, className->x);
    const float top = std::min(name->y, className->y);
    const float right = std::max(name->x + name->width, className->x + className->width);
    const float bottom = std::max(name->y + name->height, className->y + className->height);
    return GameplayResolvedHudLayoutElement{left, top, right - left, bottom - top, name->scale};
}

bool showsClassView(GameplayUiController::CharacterPage page, bool rightButtonHeld, float pointerX, float pointerY,
    const Resolve &resolve)
{
    if (!rightButtonHeld)
    {
        return false;
    }

    const std::optional<GameplayResolvedHudLayoutElement> header = rect(page, resolve);
    return header && pointerX >= header->x && pointerX < header->x + header->width && pointerY >= header->y
        && pointerY < header->y + header->height;
}
}
}
