#pragma once

#include "game/rules/SpellbookSkin.h"
#include "game/ui/GameplayOverlayTypes.h"
#include "game/ui/GameplayUiController.h"

#include <array>
#include <cstdint>
#include <functional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
using SpellbookSchool = GameplayUiController::SpellbookSchool;

// The book edge a school's tab is on: the right edge (the nine schools and the racial pages, as the original book) or
// the left page's edge strip above the book's buttons (the schools added since: Arcane, Summoning and later ones).
enum class SpellbookTabColumn
{
    Right,
    Left
};

struct SpellbookSchoolUiDefinition
{
    SpellbookSchoolUiDefinition(SpellbookSchool school, const char *page, const char *button, uint32_t first,
        uint32_t count, SpellbookTabColumn column = SpellbookTabColumn::Right);
    SpellbookSchool school = SpellbookSchool::Fire;
    const char *pPageLayoutId = "";
    const char *pButtonLayoutId = "";
    uint32_t firstSpellId = 0;
    std::vector<uint32_t> spellIds;
    SpellbookTabColumn column = SpellbookTabColumn::Right;
};

inline constexpr size_t SpellbookSchoolCount = 20;

// In tab order: the right column top-down (Fire to Dark, the racial pages), then the left column top-down (Arcane,
// Summoning, the class ability pages Fury and Runes, the Kreegan schools Hellfire, Void, Brood and Dominion). MAW's Tab key and the page a member first sees follow it.
const std::array<SpellbookSchoolUiDefinition, SpellbookSchoolCount> &spellbookSchoolUiDefinitions();

const SpellbookSchoolUiDefinition *findSpellbookSchoolUiDefinition(SpellbookSchool school);

const SpellbookSchoolUiDefinition *findSpellbookSchoolUiDefinitionForSpellId(uint32_t spellId);

const char *spellbookSchoolDisplayName(SpellbookSchool school);

std::string spellbookSpellLayoutId(SpellbookSchool school, uint32_t spellOrdinal);
// The layout element of a spell: its school's place for it, or for a solo page's class ability its own element in the
// place it takes (SpellbookPageFurySpellTerrify in Cleave's).
std::string spellbookSpellLayoutIdForSpell(uint32_t spellId);
// The spell a page shows in a place (its first spell plus the place's offset): a solo page's class ability that takes
// the place where the member knows it (the Barbarian's Terrify for Cleave, Whirlwind for Frenzy, in a MAW solo run),
// else the place's own spell.
uint32_t spellbookPlaceSpellId(uint32_t placeSpellId, const std::function<bool(uint32_t)> &knowsSpell);

// The active member's class spellbook look (SpellRules::spellbookSkin), or null for the standard book.
const SpellbookSkin *activeSpellbookSkin(const Party *pParty);
// The active member's class page of a school, or null: the school's standard page.
const SpellbookSkinPage *activeSpellbookSkinPage(const Party *pParty, SpellbookSchool school);

// A school tab of a member with a class spellbook. The class's pages stack from the top of the right column in their
// order, then any other school the member has in the standard order with its standard art (pPage null): a racial
// page below them, a left-column school (Arcane, Summoning) in the left column from its top. The class books share
// the standard book's frame, left strip included.
struct SpellbookSkinTab
{
    SpellbookSchool school = SpellbookSchool::Fire;
    const SpellbookSkinPage *pPage = nullptr;
    SpellbookSkinRect rect;
};

std::vector<SpellbookSkinTab> spellbookSkinTabs(
    const SpellbookSkin &skin,
    const std::function<bool(SpellbookSchool)> &memberHasSchool);

// The first schools in tab order (Fire to Dark) keep a fixed place in the standard book's right column, so a school's
// tab is where it always is; the right column's pages after them (the racial pages) stack below in that order, only
// those the member has. The left column's schools stack from its top in order, only those the member has. With no
// school at all the member sees the Fire tab.
inline constexpr size_t SpellbookFixedTabCount = 9;

// The standard book's school tabs of a member (pPage null, the art is the school's button layout's), the right column
// first. Tabs that would run past a column's end close up to fit, each still shown.
std::vector<SpellbookSkinTab> spellbookStandardTabs(const std::function<bool(SpellbookSchool)> &memberHasSchool);

// The layout element of the whole book; class spellbook rectangles are placed in it.
inline constexpr const char *SpellbookRootLayoutId = "SpellbookRoot";
// A rectangle of the 640 x 480 book on screen, given the book's resolved root element.
GameplayResolvedHudLayoutElement spellbookSkinScreenRect(
    const GameplayResolvedHudLayoutElement &root,
    const SpellbookSkinRect &rect);
}
