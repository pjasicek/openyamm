#pragma once

namespace OpenYAMM::Game
{
class GameplayScreenRuntime;

// The character screen's class view (user request 2026-12-11; devdocs/plans/ADVANCED_CLASSES_IMPLEMENTATION.md, "Class
// info"): while the right button is held on the name and class at the top of the Stats, Skills or Awards page
// (GameplayClassInfoHeader.h), the character's race and class show over the screen, read-only and fitted to the
// window, in larger lines than party creation's (the user, 2026-12-12): first the race's name and its race card's lines
// (attributes, skill rules, the ruleset's notes; PartyCreationSheet.h characterRaceCardLines), then the line's picture,
// the class's name and the line's traits (ClassInfoPanel.h); a class without traits shows its description in their
// place. Released, it is gone, as every held inspection; nothing of it is drawn or worked out while it is closed.
namespace GameplayClassInfoView
{
// Draws the view for the character screen's character when the character inspect overlay asks for it.
void render(GameplayScreenRuntime &context, int width, int height);
}
}
