#include "doctest/doctest.h"

#include "engine/Utf8Text.h"
#include "game/app/KeyboardBindings.h"
#include "game/content/RulesetOptions.h"
#include "game/gameplay/GameplayMouseLookPointer.h"
#include "game/gameplay/HouseInteraction.h"
#include "game/gameplay/PartyMemberCycle.h"

#include <array>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <vector>

using namespace OpenYAMM::Game;

TEST_CASE("dawn is five o'clock, and a whole day away at dawn itself (OY-675)")
{
    constexpr float DayMinutes = 1440.0f;
    CHECK_EQ(minutesUntilNextDawn(23.0f * 60.0f), 360.0f);
    CHECK_EQ(minutesUntilNextDawn(3.0f * DayMinutes + 4.0f * 60.0f + 59.0f), 1.0f);
    CHECK_EQ(minutesUntilNextDawn(5.0f * 60.0f), DayMinutes);
    CHECK_EQ(minutesUntilNextDawn(5.5f * 60.0f), DayMinutes - 30.0f);
}

TEST_CASE("a screen opened soon after another finds the pointer where it was left (OY-677)")
{
    using Share = GameplayMouseLookPointer::Share;
    const Share left = {0.25f, 0.75f};
    GameplayMouseLookPointer pointer;

    // The first screen starts in the middle.
    CHECK(pointer.mouseLookEnded(true, 1'000) == GameplayMouseLookPointer::Middle);
    pointer.overScreen({0.5f, 0.5f}, 1'016);
    pointer.overScreen(left, 5'000);
    CHECK(pointer.mouseLookEnded(true, 15'000) == left);

    // More than ten seconds of play, and it starts in the middle again.
    pointer.overScreen(left, 20'000);
    CHECK(pointer.mouseLookEnded(true, 30'001) == GameplayMouseLookPointer::Middle);

    // Over play itself (the right button held) the pointer starts at the crosshair and leaves nothing behind.
    pointer.overScreen(left, 40'000);
    CHECK(pointer.mouseLookEnded(false, 41'000) == GameplayMouseLookPointer::Middle);
    CHECK(pointer.mouseLookEnded(true, 43'000) == left);
}

TEST_CASE("Shift turns the member key round, except while the party walks (OY-862)")
{
    const InputBinding tab = keyboardInputBinding(SDL_SCANCODE_TAB);
    CHECK_FALSE(partyCycleGoesBackward(false, false, tab, false));
    CHECK(partyCycleGoesBackward(true, false, tab, false));
    CHECK(partyCycleGoesBackward(false, true, tab, false));
    CHECK_FALSE(partyCycleGoesBackward(true, false, tab, true));

    // Bound to a Shift key, that key alone steps forward.
    const InputBinding shift = keyboardInputBinding(SDL_SCANCODE_LSHIFT);
    CHECK_FALSE(partyCycleGoesBackward(true, false, shift, false));
    CHECK(partyCycleGoesBackward(true, true, shift, false));
}

TEST_CASE("a member who cannot act is passed over in both directions (OY-862)")
{
    const auto readyExcept = [](size_t blocked)
    {
        return [blocked](size_t index) { return index != blocked; };
    };
    CHECK_EQ(stepPartyMember(0, 4, false, readyExcept(9)), std::optional<size_t>(1));
    CHECK_EQ(stepPartyMember(0, 4, true, readyExcept(9)), std::optional<size_t>(3));
    CHECK_EQ(stepPartyMember(0, 4, false, readyExcept(1)), std::optional<size_t>(2));
    CHECK_EQ(stepPartyMember(2, 4, true, readyExcept(1)), std::optional<size_t>(0));
    CHECK_EQ(stepPartyMember(0, 1, true, readyExcept(9)), std::optional<size_t>(0));
    CHECK_FALSE(stepPartyMember(0, 3, true, [](size_t) { return false; }).has_value());
    CHECK_FALSE(stepPartyMember(0, 0, true, [](size_t) { return true; }).has_value());
}

TEST_CASE("a game's difficulty is named by its mode (OY-1178)")
{
    CHECK_EQ(rulesetDifficultyLabel(RulesetDifficulty::Nightmare, RulesetChallengeMode::None), "Nightmare");
    CHECK_EQ(rulesetDifficultyLabel(RulesetDifficulty::Nightmare, RulesetChallengeMode::Doom), "Doom");
    CHECK_EQ(rulesetDifficultyLabel(RulesetDifficulty::Nightmare, RulesetChallengeMode::BeyondMadness),
        "Beyond Madness");
    CHECK_EQ(rulesetDifficultyLabel(RulesetDifficulty::Hard, RulesetChallengeMode::Austerity), "Austerity, Hard");
}

namespace
{
using LayoutChanges = std::map<SDL_Scancode, uint32_t>;

// What SDL gives for a key without a character, such as a dead accent on X11.
constexpr uint32_t DeadKey = SDL_SCANCODE_TO_KEYCODE(SDL_SCANCODE_EQUALS);

bool windows1252Draws(uint32_t point)
{
    return OpenYAMM::Engine::Utf8::toCp1252(point).has_value();
}

// A layout as the US one with some keys changed; layouts are written with the signs their keys print unshifted.
uint32_t layoutCharacter(const LayoutChanges &changed, SDL_Scancode scancode)
{
    const auto found = changed.find(scancode);
    return found != changed.end() ? found->second : SDL_GetKeyFromScancode(scancode, SDL_KMOD_NONE, false);
}

std::array<std::string, SDL_SCANCODE_COUNT> namesOf(const LayoutChanges &changed)
{
    return keyboardDisplayNames(
        [&changed](SDL_Scancode scancode) { return layoutCharacter(changed, scancode); }, windows1252Draws);
}

const LayoutChanges GermanLayout = {{SDL_SCANCODE_Y, 'z'}, {SDL_SCANCODE_Z, 'y'}, {SDL_SCANCODE_SEMICOLON, 0xf6},
    {SDL_SCANCODE_APOSTROPHE, 0xe4}, {SDL_SCANCODE_LEFTBRACKET, 0xfc}, {SDL_SCANCODE_MINUS, 0xdf},
    {SDL_SCANCODE_EQUALS, DeadKey}, {SDL_SCANCODE_GRAVE, DeadKey}, {SDL_SCANCODE_SLASH, '-'},
    {SDL_SCANCODE_RIGHTBRACKET, '+'}, {SDL_SCANCODE_BACKSLASH, '#'}};
const LayoutChanges FrenchLayout = {{SDL_SCANCODE_Q, 'a'}, {SDL_SCANCODE_A, 'q'}, {SDL_SCANCODE_W, 'z'},
    {SDL_SCANCODE_Z, 'w'}, {SDL_SCANCODE_M, ','}, {SDL_SCANCODE_SEMICOLON, 'm'}, {SDL_SCANCODE_COMMA, ';'},
    {SDL_SCANCODE_PERIOD, ':'}, {SDL_SCANCODE_SLASH, '!'}, {SDL_SCANCODE_APOSTROPHE, 0xf9},
    {SDL_SCANCODE_BACKSLASH, '*'}, {SDL_SCANCODE_MINUS, ')'}, {SDL_SCANCODE_LEFTBRACKET, DeadKey},
    {SDL_SCANCODE_RIGHTBRACKET, '$'}, {SDL_SCANCODE_GRAVE, 0xb2}, {SDL_SCANCODE_1, '&'}, {SDL_SCANCODE_2, 0xe9}};
const LayoutChanges CzechLayout = {{SDL_SCANCODE_Y, 'z'}, {SDL_SCANCODE_Z, 'y'}, {SDL_SCANCODE_MINUS, '='},
    {SDL_SCANCODE_EQUALS, DeadKey}, {SDL_SCANCODE_LEFTBRACKET, 0xfa}, {SDL_SCANCODE_RIGHTBRACKET, ')'},
    {SDL_SCANCODE_SEMICOLON, 0x16f}, {SDL_SCANCODE_APOSTROPHE, 0xa7}, {SDL_SCANCODE_GRAVE, ';'},
    {SDL_SCANCODE_BACKSLASH, DeadKey}, {SDL_SCANCODE_SLASH, '-'}};
const LayoutChanges SpanishLayout = {{SDL_SCANCODE_GRAVE, 0xba}, {SDL_SCANCODE_MINUS, '\''},
    {SDL_SCANCODE_EQUALS, 0xa1}, {SDL_SCANCODE_LEFTBRACKET, DeadKey}, {SDL_SCANCODE_RIGHTBRACKET, '+'},
    {SDL_SCANCODE_SEMICOLON, 0xf1}, {SDL_SCANCODE_APOSTROPHE, DeadKey}, {SDL_SCANCODE_BACKSLASH, 0xe7},
    {SDL_SCANCODE_SLASH, '-'}};
const LayoutChanges PortugueseLayout = {{SDL_SCANCODE_GRAVE, '\\'}, {SDL_SCANCODE_MINUS, '\''},
    {SDL_SCANCODE_EQUALS, 0xab}, {SDL_SCANCODE_LEFTBRACKET, '+'}, {SDL_SCANCODE_RIGHTBRACKET, DeadKey},
    {SDL_SCANCODE_SEMICOLON, 0xe7}, {SDL_SCANCODE_APOSTROPHE, 0xba}, {SDL_SCANCODE_BACKSLASH, DeadKey},
    {SDL_SCANCODE_SLASH, '-'}};
const LayoutChanges TurkishLayout = {{SDL_SCANCODE_GRAVE, '"'}, {SDL_SCANCODE_MINUS, '*'}, {SDL_SCANCODE_EQUALS, '-'},
    {SDL_SCANCODE_I, 0x131}, {SDL_SCANCODE_LEFTBRACKET, 0x11f}, {SDL_SCANCODE_RIGHTBRACKET, 0xfc},
    {SDL_SCANCODE_SEMICOLON, 0x15f}, {SDL_SCANCODE_APOSTROPHE, 'i'}, {SDL_SCANCODE_BACKSLASH, ','},
    {SDL_SCANCODE_COMMA, 0xf6}, {SDL_SCANCODE_PERIOD, 0xe7}, {SDL_SCANCODE_SLASH, '.'}};
// Bépo moves nearly every key, and prints the same dead accent sign on none.
const LayoutChanges BepoLayout = {{SDL_SCANCODE_GRAVE, '$'}, {SDL_SCANCODE_MINUS, '='}, {SDL_SCANCODE_EQUALS, '%'},
    {SDL_SCANCODE_Q, 'b'}, {SDL_SCANCODE_W, 0xe9}, {SDL_SCANCODE_E, 'p'}, {SDL_SCANCODE_R, 'o'},
    {SDL_SCANCODE_T, 0xe8}, {SDL_SCANCODE_Y, DeadKey}, {SDL_SCANCODE_U, 'v'}, {SDL_SCANCODE_I, 'd'},
    {SDL_SCANCODE_O, 'l'}, {SDL_SCANCODE_P, 'j'}, {SDL_SCANCODE_LEFTBRACKET, 'z'}, {SDL_SCANCODE_RIGHTBRACKET, 'w'},
    {SDL_SCANCODE_A, 'a'}, {SDL_SCANCODE_S, 'u'}, {SDL_SCANCODE_D, 'i'}, {SDL_SCANCODE_F, 'e'},
    {SDL_SCANCODE_G, ','}, {SDL_SCANCODE_H, 'c'}, {SDL_SCANCODE_J, 't'}, {SDL_SCANCODE_K, 's'},
    {SDL_SCANCODE_L, 'r'}, {SDL_SCANCODE_SEMICOLON, 'n'}, {SDL_SCANCODE_APOSTROPHE, 'm'},
    {SDL_SCANCODE_BACKSLASH, 0xe7}, {SDL_SCANCODE_Z, 0xe0}, {SDL_SCANCODE_X, 'y'}, {SDL_SCANCODE_C, 'x'},
    {SDL_SCANCODE_V, '.'}, {SDL_SCANCODE_B, 'k'}, {SDL_SCANCODE_N, '\''}, {SDL_SCANCODE_M, 'q'},
    {SDL_SCANCODE_COMMA, 'g'}, {SDL_SCANCODE_PERIOD, 'h'}, {SDL_SCANCODE_SLASH, 'f'}};
} // namespace

TEST_CASE("a key name too long for the solo action bar's slot has its sign for the sign's word (GH-96)")
{
    CHECK_EQ(shortKeyName("Left_Bracket", 10), "[");
    CHECK_EQ(shortKeyName("Left_Bracket (US)", 10), "[ (US)");
    CHECK_EQ(shortKeyName("Semicolon (US)", 10), "; (US)");
    CHECK_EQ(shortKeyName("Equals (US)", 10), "= (US)");
    CHECK_EQ(shortKeyName("Backslash (US)", 10), "\\ (US)");
    // Those that fit keep their words, and a long name without a sign stays.
    CHECK_EQ(shortKeyName("Grave (US)", 10), "Grave (US)");
    CHECK_EQ(shortKeyName("Semicolon", 10), "Semicolon");
    CHECK_EQ(shortKeyName("\xc3\x96", 10), "\xc3\x96");
    CHECK_EQ(shortKeyName("Print_Screen", 10), "Print_Screen");
}

TEST_CASE("keys are named as the player's keyboard layout prints them (GH-96)")
{
    // No layout: the saved names.
    const std::array<std::string, SDL_SCANCODE_COUNT> us = namesOf({});

    for (int scancode = 0; scancode < SDL_SCANCODE_COUNT; ++scancode)
    {
        CHECK_EQ(us[scancode], keyboardBindingName(static_cast<SDL_Scancode>(scancode)));
    }

    const std::array<std::string, SDL_SCANCODE_COUNT> german = namesOf(GermanLayout);
    CHECK_EQ(german[SDL_SCANCODE_Y], "Z");
    CHECK_EQ(german[SDL_SCANCODE_Z], "Y");
    CHECK_EQ(german[SDL_SCANCODE_SEMICOLON], "\xc3\x96");
    CHECK_EQ(german[SDL_SCANCODE_MINUS], "\xc3\x9f");
    CHECK_EQ(german[SDL_SCANCODE_SLASH], "Minus");
    CHECK_EQ(german[SDL_SCANCODE_RIGHTBRACKET], "+");
    CHECK_EQ(german[SDL_SCANCODE_EQUALS], "Equals (US)");

    // French: letters move among punctuation keys, and the digit row keeps its digits.
    const std::array<std::string, SDL_SCANCODE_COUNT> french = namesOf(FrenchLayout);
    CHECK_EQ(french[SDL_SCANCODE_W], "Z");
    CHECK_EQ(french[SDL_SCANCODE_A], "Q");
    CHECK_EQ(french[SDL_SCANCODE_SEMICOLON], "M");
    CHECK_EQ(french[SDL_SCANCODE_M], "Comma");
    CHECK_EQ(french[SDL_SCANCODE_COMMA], "Semicolon");
    CHECK_EQ(french[SDL_SCANCODE_1], "1");
    CHECK_EQ(french[SDL_SCANCODE_2], "2");
    CHECK_EQ(french[SDL_SCANCODE_LEFTBRACKET], "Left_Bracket (US)");
    CHECK_EQ(french[SDL_SCANCODE_GRAVE], "\xc2\xb2");
    CHECK_EQ(french[SDL_SCANCODE_TAB], "Tab");

    // Russian: no Latin letter on any key, so every name stays.
    LayoutChanges cyrillic = {{SDL_SCANCODE_SLASH, '.'}, {SDL_SCANCODE_PERIOD, 0x44e}};

    for (int scancode = SDL_SCANCODE_A; scancode <= SDL_SCANCODE_Z; ++scancode)
    {
        cyrillic[static_cast<SDL_Scancode>(scancode)] = uint32_t(0x430 + scancode - SDL_SCANCODE_A);
    }

    CHECK(namesOf(cyrillic) == us);
}

TEST_CASE("a dead accent or a letter the fonts lack takes no name from the key that prints it (GH-96)")
{
    const std::array<std::string, SDL_SCANCODE_COUNT> czech = namesOf(CzechLayout);
    CHECK_EQ(czech[SDL_SCANCODE_EQUALS], "Equals (US)");
    CHECK_EQ(czech[SDL_SCANCODE_MINUS], "Equals");
    CHECK_EQ(czech[SDL_SCANCODE_SLASH], "Minus");
    CHECK_EQ(czech[SDL_SCANCODE_SEMICOLON], "Semicolon (US)");
    CHECK_EQ(czech[SDL_SCANCODE_GRAVE], "Semicolon");
    CHECK_EQ(czech[SDL_SCANCODE_APOSTROPHE], "\xc2\xa7");
    CHECK_EQ(czech[SDL_SCANCODE_RIGHTBRACKET], ")");

    const std::array<std::string, SDL_SCANCODE_COUNT> spanish = namesOf(SpanishLayout);
    CHECK_EQ(spanish[SDL_SCANCODE_SLASH], "Minus");
    CHECK_EQ(spanish[SDL_SCANCODE_MINUS], "Apostrophe");
    CHECK_EQ(spanish[SDL_SCANCODE_APOSTROPHE], "Apostrophe (US)");
    CHECK_EQ(spanish[SDL_SCANCODE_GRAVE], "\xc2\xba");
    CHECK_EQ(spanish[SDL_SCANCODE_SEMICOLON], "\xc3\x91");
}

TEST_CASE("on every layout key names are unique and none names a sign another key prints (GH-96)")
{
    const std::map<std::string, LayoutChanges> layouts = {{"US", {}}, {"German", GermanLayout},
        {"French", FrenchLayout}, {"Czech", CzechLayout}, {"Spanish", SpanishLayout},
        {"Portuguese", PortugueseLayout}, {"Turkish", TurkishLayout}, {"Bepo", BepoLayout}};
    std::vector<SDL_Scancode> keys = {SDL_SCANCODE_GRAVE, SDL_SCANCODE_MINUS, SDL_SCANCODE_EQUALS,
        SDL_SCANCODE_LEFTBRACKET, SDL_SCANCODE_RIGHTBRACKET, SDL_SCANCODE_BACKSLASH, SDL_SCANCODE_SEMICOLON,
        SDL_SCANCODE_APOSTROPHE, SDL_SCANCODE_COMMA, SDL_SCANCODE_PERIOD, SDL_SCANCODE_SLASH};

    for (int scancode = SDL_SCANCODE_A; scancode <= SDL_SCANCODE_Z; ++scancode)
    {
        keys.push_back(static_cast<SDL_Scancode>(scancode));
    }

    // The character each plain name stands for: the US key's own.
    std::map<std::string, uint32_t> characterOf;

    for (const SDL_Scancode key : keys)
    {
        characterOf[keyboardBindingName(key)] = layoutCharacter({}, key);
    }

    for (const auto &[layoutName, layout] : layouts)
    {
        CAPTURE(layoutName);
        const std::array<std::string, SDL_SCANCODE_COUNT> names = namesOf(layout);
        CHECK_EQ(std::set<std::string>(names.begin(), names.end()).size(), names.size());

        for (const SDL_Scancode key : keys)
        {
            const uint32_t printed = layoutCharacter(layout, key);
            const std::string &name = names[key];
            CAPTURE(name);
            const auto plain = characterOf.find(name);

            if (plain != characterOf.end())
            {
                CHECK_EQ(plain->second, printed);
            }

            // What the fonts draw is shown, never the US place.
            const bool marked = name == keyboardBindingName(key) + " (US)";
            CHECK_EQ(marked, !windows1252Draws(OpenYAMM::Engine::Utf8::upper(printed)));
        }
    }
}
