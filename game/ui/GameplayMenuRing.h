#pragma once

namespace OpenYAMM::Game
{
class GameplayScreenRuntime;
struct GameplayInputFrame;

// The touch screen's menu ring (devdocs/plans/ANDROID_ACTION_GAPS.md "The menu ring"): one thumb-sized button in the
// touch layout's left column (OutdoorMobileButtonMenu) opens a ring of large buttons round the middle of the screen
// over the paused game, in place of the minimap's five small command studs: Books, Quick Reference, Statistics, Rest
// and Options, and the key-only commands a touch player has no key for: Quick Save, Quick Load, Game Speed and, under
// MAW, Unstuck. A tap on an entry acts on its release, as every button, and closes the ring (Game Speed steps and
// stays open); a tap off the ring, its middle button or Escape closes it.
namespace GameplayMenuRing
{
bool isOpen(const GameplayScreenRuntime &context);
void open(GameplayScreenRuntime &context);
// The same ring with the Summoner's pet orders (GameplayPetHud, T2): Defend, Stay, Follow and Recall on its diagonals,
// the party's pets in the middle, Close below. Opened by the touch compartment, a long press on the Pet button, a tap
// on a solo pet frame, or the pad's Back + D-pad left held.
void openPetOrders(GameplayScreenRuntime &context);
void close(GameplayScreenRuntime &context);
// Taps and Escape while it is open (the game is paused under it).
void handleInput(GameplayScreenRuntime &context, const GameplayInputFrame &input, int width, int height);
// The dimmed screen and the ring, over the HUD.
void render(GameplayScreenRuntime &context, int width, int height);
}
}
