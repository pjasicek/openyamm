#pragma once

#include "game/rules/MonsterRules.h"

#include <array>
#include <optional>
#include <string>

namespace OpenYAMM::Game
{
class GameplayScreenRuntime;
struct GameplayResolvedHudLayoutElement;

// The map progress bar (level_generation/ui/maw_map_progress_20261025, option A, the inlaid channel): a glowing
// channel in the party frame's top stone band filled by MonsterRules::mapProgress, the numbers on a tab rising from the
// frame's right corner (a dimension run's power on a second tab at the left), and the 65 % revival mark where the dead
// can rise. Drawn only while the rules give a progress and on plain gameplay; in Standard, while the Interface setting
// Map progress bar is on (GameplayScreenRuntime::mapProgressBarShown). On a touch screen so narrow that the thumb
// buttons stand above the party frame, only a tab to tap shows, at the left end and without a popup: a cleared map's
// loot-all, or "Gather Loot" where the rules gather at any time (MAW).
namespace GameplayMapProgressBar
{
// The channel and its tabs, over the party frame.
void renderHud(GameplayScreenRuntime &context, int width, int height);
// The tabs' bounds (left, top, right, bottom) while they show: a solo run's status plate rises above them, and its
// buff rows move down under the tab.
std::optional<std::array<float, 4>> tabBounds(GameplayScreenRuntime &context, int width, int height);
// Whether a tap or click on the tabs gathers the loot as the Gather Loot key does (MAW: the kills and crafting items
// come to the party; every ruleset: on a cleared map everything is looted). A touch player's way to it.
bool gathersOnTap(const GameplayScreenRuntime &context);
// Whether the point is on the tabs while they gather on a tap.
bool gatherTabAt(GameplayScreenRuntime &context, int width, int height, float x, float y);

// The hover popup over the channel or a tab: its title and body lines, and the rect it rises above.
struct Popup
{
    std::string title;
    std::string body;
    float x = 0;
    float y = 0;
    float width = 0;
    float height = 0;
    // Above that rect, or below it (a solo HUD's channel at the top of the screen).
    bool above = true;
};
std::optional<Popup> popupAt(GameplayScreenRuntime &context, int width, int height, float pointerX, float pointerY);

// The percent as the rules round it, without a trailing ".0" ("38.5 %", "100 %").
std::string percentText(double percent);
// The right tab's text: "38.5 % \xB7 112 / 292", "Cleared \xB7 292 / 300", "Endless Arena \xB7 Level 5 \xB7 60 %"; the
// percent alone when `percentOnly` (a tab too narrow for the whole).
std::string tabText(const RulesetMapProgress &progress, bool percentOnly);
// The popup's body lines, one per line.
std::string popupBody(const RulesetMapProgress &progress);
// Whether the journal map marks the map's living counted monsters as red dots: once fewer than 5 % of the counted are
// left, and always the last two (a small map's 5 % is less than one monster). Hidden ones are never marked.
bool showsRemainingMonsters(const RulesetMapProgress &progress);
}
}
