#pragma once

#include "game/app/KeyboardBindings.h"
#include "game/party/SummonedPetTypes.h"
#include "game/ui/GameplayOverlayTypes.h"
#include "game/ui/PetHudLayout.h"

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class GameplayScreenRuntime;
struct GameplayInputFrame;
struct Character;
class Party;

// The Summoner's pet HUD (devdocs/plans/summoner_implementation/PHASE5_HUD.md, the user's picks of 2026-12-10; geometry
// in PetHudLayout.h). Party play: a pet badge (face, HP ring, a dead pet's cooldown, an aggro mark) beside each
// Summoner's portrait, and while the party has a pet the basebar's compartment with the five orders: the lit button is
// the mode, Recall shows its cooldown, Attack shows pressed while an Attack runs. Solo: pet frames under the unit frame
// and the orders as a row under them. Touch screens: the compartment at the bar's left end as one tap target, and the
// Pet button over the Attack/Spell pair (a tap is Attack, a long press the orders' ring, GameplayMenuRing's pet page).
// Everything is read from the party's pet records where it is drawn; every order goes through its key's action.
namespace GameplayPetHud
{
// One pet as the HUD shows it: a living record, or a Summoner's dead pet while its summon cools down.
struct PetView
{
    // Its record in Party::summonedPets; none for a dead pet.
    std::optional<size_t> record;
    SummonedPetKind kind = SummonedPetKind::None;
    std::string face;
    std::string name;
    int currentHp = 0;
    int maxHp = 0;
    float health = 1.0f;
    bool dead = false;
    float cooldownSeconds = 0.0f;
    float cooldownTotal = 0.0f;
    // Hit within the last seconds (its HP fell).
    bool underAttack = false;
    // A timed pet (Swarm, champion): the seconds left and the share of its time left; how many it stands for (a Swarm's
    // minions show as one).
    float timerSeconds = 0.0f;
    float timerShare = 0.0f;
    size_t count = 1;
};

// A member's pets: the lasting ones (a Beast or a Fiend) and, up to the member's cap, the dead ones cooling down;
// `timed` adds the timed ones (the solo frames). Oldest first, the dead last.
std::vector<PetView> memberPets(GameplayScreenRuntime &context, size_t memberIndex, bool timed);
// Whether the party's pets are in the Aggressive stance: Defend's button then shows Aggressive's name, picture and
// light.
bool aggressiveStance(const Party *pParty);
// The order's key action and name ("Attack", ...; Defend's "Aggressive" in that stance), and its line for the status
// plate: its name, what it does, its key.
KeyboardAction orderAction(size_t order);
std::string orderName(size_t order, bool aggressive = false);
// What the order does, one short sentence (the solo bar selector's detail, the bar key's card).
std::string orderDescription(size_t order);
std::string orderTooltip(GameplayScreenRuntime &context, size_t order);
// Whether a member can give pet orders: the Summoning skill.
bool memberCommandsPets(const Party &party, const Character &member);
// The order's picture (obsidian_pet_glyph_*; Defend's the Aggressive one in that stance), for slots that show it.
const char *orderGlyph(size_t order, bool aggressive = false);
// Whether the order's button shows lit (the mode; Defend's in Defend and Aggressive) or pressed (an Attack running).
bool orderLit(const Party &party, size_t order);
bool orderPressed(const Party &party, size_t order);
// Gives the order as its key would (the action pulsed for the next frame).
void issueOrder(GameplayScreenRuntime &context, size_t order);

// The compartment's rect on the screen (its bar units at the bar's scale); none without one.
struct PlacedCompartment
{
    PetHud::Compartment layout;
    float x = 0;
    float y = 0;
    float scale = 1;

    PetHud::Rect onScreen(const PetHud::Rect &rect) const
    {
        return {x + rect.x * scale, y + rect.y * scale, rect.width * scale, rect.height * scale};
    }
};
std::optional<PlacedCompartment> placedCompartment(GameplayScreenRuntime &context, int width, int height);
// An order's button on the screen, in the compartment, the solo row or (touch) none; for clicks and scenarios.
std::optional<PetHud::Rect> orderButtonRect(GameplayScreenRuntime &context, int width, int height, size_t order);

// Drawing, each in passes of one texture where they repeat.
void renderCompartment(GameplayScreenRuntime &context, int width, int height);
void renderBadges(GameplayScreenRuntime &context, int width, int height);
void renderSoloPets(GameplayScreenRuntime &context, int width, int height);
void renderTouchPetButton(GameplayScreenRuntime &context, int width, int height);
// A pet's round face with its HP ring (screen pixels: the face's box), greyed with its cooldown when dead, the aggro
// mark while it is hit; the ring's width and gap in pixels. Shared by the badges, the solo frames and the ring.
void renderPetFace(GameplayScreenRuntime &context, const PetView &pet, const PetHud::Rect &face, float ringGap,
    float ringWidth, float scale);
// The lit mode's gold halo round a round plate (screen pixels: the plate's box), drawn before the plate.
void renderLitHalo(GameplayScreenRuntime &context, const PetHud::Rect &plate);
// A cooldown's dark sweep over a circle (screen pixels) with the seconds left in its middle.
void renderCooldownSweep(GameplayScreenRuntime &context, float centerX, float centerY, float radius, float share,
    float seconds, float scale);

// What the pointer is on: the hit's target (GameplayHudPointerTargetType Pet*), for clicks, hover text and gamepad
// targets.
std::optional<GameplayHudPointerTarget> targetAt(GameplayScreenRuntime &context, int width, int height, float x,
    float y);
// Acts on a released click (GameplayHudInputController): an order, the touch compartment or a solo frame (the ring),
// the Pet button (Attack). A badge takes the click and does nothing.
void activate(GameplayScreenRuntime &context, const GameplayHudPointerTarget &target);
// A long press (a touch screen's right button) on the Pet button or a solo pet frame opens the orders' ring; true when
// it did.
bool handleLongPress(GameplayScreenRuntime &context, const GameplayInputFrame &input, int width, int height);
// The status plate's text for a hover (empty off the pet HUD).
std::string hoverText(GameplayScreenRuntime &context, int width, int height, float x, float y);
// Whether the touch Pet button shows (touch layout, play, the party has a pet) and its rect.
std::optional<PetHud::Rect> touchPetButtonRect(GameplayScreenRuntime &context, int width, int height);
}
}
