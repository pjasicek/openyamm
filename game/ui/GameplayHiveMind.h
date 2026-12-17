#pragma once

#include "game/ui/GameplayOverlayTypes.h"

#include <optional>
#include <string>

namespace OpenYAMM::Game
{
class GameplayScreenRuntime;
struct GameplayInputFrame;

// The hive mind (devdocs/kreegan/HIVE_MIND.md; the mockups level_generation/ui/kreegan_hive_mind_20261216/links.html
// and directives.html): a page of the Quick Reference overlay, drawn over the 640 x 480 frame above the party bar.
// Links: the Queen in the middle of the chart, the minds on a ring round her, threads from the active member to every
// mind they learned from, and the rail with the clicked mind's offers (or the Queen's training). Directives: the
// Queen's quests by group, the selected one's words, objectives and reward, and Report. Shown only where a loaded
// layer has a hive_mind.yml (the Kreegan scenario); what it does is HiveMindServices'.
namespace GameplayHiveMind
{
// Whether this game has a hive mind.
bool available(const GameplayScreenRuntime &context);
// Why it does not open now ("The Hive is silent. Enemies are near."), or nothing.
std::string refusal(const GameplayScreenRuntime &context);
// The Hive mind key and the minimap stud: opens it, or says why not; closes it when open.
void toggle(GameplayScreenRuntime &context);
// Whether a directive can be reported now (the stud's brood-light).
bool reportWaiting(const GameplayScreenRuntime &context);
// The stud on the minimap's rim (MinimapCluster::hiveMindStud) on screen, and its drawing: dark while an enemy is
// near (the HUD's own nearest-hostile distance), lit with the number of directives to report.
std::optional<GameplayResolvedHudLayoutElement> studRect(const GameplayScreenRuntime &context, int width, int height);
void renderStud(GameplayScreenRuntime &context, int width, int height, float pointerX, float pointerY, bool danger);

void render(GameplayScreenRuntime &context, int width, int height);
// A click on the page; true when it did something.
bool handleInput(GameplayScreenRuntime &context, const GameplayInputFrame &input);
}
}
