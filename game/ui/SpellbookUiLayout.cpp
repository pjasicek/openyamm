#include "game/ui/SpellbookUiLayout.h"

#include "engine/Localization.h"
#include "game/party/Party.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/rules/GameRules.h"
#include "game/rules/SpellRules.h"

#include <algorithm>
#include <array>
#include <iomanip>
#include <sstream>
#include <string>
#include <utility>

namespace OpenYAMM::Game
{
SpellbookSchoolUiDefinition::SpellbookSchoolUiDefinition(SpellbookSchool school, const char *page, const char *button,
    uint32_t first, uint32_t count, SpellbookTabColumn column)
    : school(school), pPageLayoutId(page), pButtonLayoutId(button), firstSpellId(first),
      spellIds(schoolSpellIds(first, first + count - 1)), column(column)
{
}

namespace
{
const std::array<SpellbookSchoolUiDefinition, SpellbookSchoolCount> SpellbookSchoolUiDefinitions = {{
    {SpellbookSchool::Fire, "SpellbookPageFire", "SpellbookSchoolButtonFire", spellIdValue(SpellId::TorchLight), 11},
    {SpellbookSchool::Air, "SpellbookPageAir", "SpellbookSchoolButtonAir", spellIdValue(SpellId::WizardEye), 11},
    {SpellbookSchool::Water, "SpellbookPageWater", "SpellbookSchoolButtonWater", spellIdValue(SpellId::Awaken), 11},
    {SpellbookSchool::Earth, "SpellbookPageEarth", "SpellbookSchoolButtonEarth", spellIdValue(SpellId::Stun), 11},
    {
        SpellbookSchool::Spirit,
        "SpellbookPageSpirit",
        "SpellbookSchoolButtonSpirit",
        spellIdValue(SpellId::DetectLife),
        11
    },
    {SpellbookSchool::Mind, "SpellbookPageMind", "SpellbookSchoolButtonMind", spellIdValue(SpellId::Telepathy), 11},
    {SpellbookSchool::Body, "SpellbookPageBody", "SpellbookSchoolButtonBody", spellIdValue(SpellId::CureWeakness), 11},
    {SpellbookSchool::Light, "SpellbookPageLight", "SpellbookSchoolButtonLight", spellIdValue(SpellId::LightBolt), 11},
    {SpellbookSchool::Dark, "SpellbookPageDark", "SpellbookSchoolButtonDark", spellIdValue(SpellId::Reanimate), 11},
    {
        SpellbookSchool::DarkElf,
        "SpellbookPageDarkElf",
        "SpellbookSchoolButtonDarkElf",
        spellIdValue(SpellId::Glamour),
        4
    },
    {
        SpellbookSchool::Vampire,
        "SpellbookPageVampire",
        "SpellbookSchoolButtonVampire",
        spellIdValue(SpellId::Lifedrain),
        4
    },
    {SpellbookSchool::Dragon, "SpellbookPageDragon", "SpellbookSchoolButtonDragon", spellIdValue(SpellId::Fear), 4},
    {
        SpellbookSchool::Arcane,
        "SpellbookPageArcane",
        "SpellbookSchoolButtonArcane",
        spellIdValue(SpellId::ArcaneMagicArrow),
        11,
        SpellbookTabColumn::Left
    },
    {
        SpellbookSchool::Summoning,
        "SpellbookPageSummoning",
        "SpellbookSchoolButtonSummoning",
        spellIdValue(SpellId::SummonBeast),
        11,
        SpellbookTabColumn::Left
    },
    {
        SpellbookSchool::Fury,
        "SpellbookPageFury",
        "SpellbookSchoolButtonFury",
        spellIdValue(SpellId::FuryCleave),
        3,
        SpellbookTabColumn::Left
    },
    {
        SpellbookSchool::Runes,
        "SpellbookPageRunes",
        "SpellbookSchoolButtonRunes",
        spellIdValue(SpellId::RunesThunderRune),
        3,
        SpellbookTabColumn::Left
    },
    {
        SpellbookSchool::Hellfire,
        "SpellbookPageHellfire",
        "SpellbookSchoolButtonHellfire",
        spellIdValue(SpellId::KreeganEmberLight),
        11,
        SpellbookTabColumn::Left
    },
    {
        SpellbookSchool::Void,
        "SpellbookPageVoid",
        "SpellbookSchoolButtonVoid",
        spellIdValue(SpellId::KreeganHiveEye),
        11,
        SpellbookTabColumn::Left
    },
    {
        SpellbookSchool::Brood,
        "SpellbookPageBrood",
        "SpellbookSchoolButtonBrood",
        spellIdValue(SpellId::KreeganMend),
        11,
        SpellbookTabColumn::Left
    },
    {
        SpellbookSchool::Dominion,
        "SpellbookPageDominion",
        "SpellbookSchoolButtonDominion",
        spellIdValue(SpellId::KreeganMindLash),
        11,
        SpellbookTabColumn::Left
    },
}};
}

const std::array<SpellbookSchoolUiDefinition, SpellbookSchoolCount> &spellbookSchoolUiDefinitions()
{
    return SpellbookSchoolUiDefinitions;
}

const SpellbookSchoolUiDefinition *findSpellbookSchoolUiDefinition(SpellbookSchool school)
{
    for (const SpellbookSchoolUiDefinition &definition : SpellbookSchoolUiDefinitions)
    {
        if (definition.school == school)
        {
            return &definition;
        }
    }

    return nullptr;
}

const SpellbookSchoolUiDefinition *findSpellbookSchoolUiDefinitionForSpellId(uint32_t spellId)
{
    // A solo page's class ability is on the page of the place it takes.
    spellId = classAbilityPageSlotSpell(spellId);

    for (const SpellbookSchoolUiDefinition &definition : SpellbookSchoolUiDefinitions)
    {
        if (std::ranges::find(definition.spellIds, spellId) != definition.spellIds.end())
        {
            return &definition;
        }
    }

    return nullptr;
}

// English names (the display translates them); each view is of a literal, so data() ends with its terminator.
const char *spellbookSchoolDisplayName(SpellbookSchool school)
{
    switch (school)
    {
        case SpellbookSchool::Fire:
            return Engine::trNoop("Fire Magic").data();
        case SpellbookSchool::Air:
            return Engine::trNoop("Air Magic").data();
        case SpellbookSchool::Water:
            return Engine::trNoop("Water Magic").data();
        case SpellbookSchool::Earth:
            return Engine::trNoop("Earth Magic").data();
        case SpellbookSchool::Spirit:
            return Engine::trNoop("Spirit Magic").data();
        case SpellbookSchool::Mind:
            return Engine::trNoop("Mind Magic").data();
        case SpellbookSchool::Body:
            return Engine::trNoop("Body Magic").data();
        case SpellbookSchool::Light:
            return Engine::trNoop("Light Magic").data();
        case SpellbookSchool::Dark:
            return Engine::trNoop("Dark Magic").data();
        case SpellbookSchool::Arcane:
            return Engine::trNoop("Arcane Magic").data();
        case SpellbookSchool::DarkElf:
            return Engine::trNoop("Dark Elf Ability").data();
        case SpellbookSchool::Vampire:
            return Engine::trNoop("Vampire Ability").data();
        case SpellbookSchool::Dragon:
            return Engine::trNoop("Dragon Ability").data();
        case SpellbookSchool::Summoning:
            return Engine::trNoop("Summoning").data();
        case SpellbookSchool::Fury:
            return Engine::trNoop("Fury").data();
        case SpellbookSchool::Runes:
            return Engine::trNoop("Runes").data();
        case SpellbookSchool::Hellfire:
            return Engine::trNoop("Hellfire").data();
        case SpellbookSchool::Void:
            return Engine::trNoop("Void").data();
        case SpellbookSchool::Brood:
            return Engine::trNoop("Brood").data();
        case SpellbookSchool::Dominion:
            return Engine::trNoop("Dominion").data();
    }

    return "";
}

std::string spellbookSpellLayoutIdForSpell(uint32_t spellId)
{
    if (isSpellId(spellId, SpellId::FuryTerrify))
    {
        return "SpellbookPageFurySpellTerrify";
    }

    if (isSpellId(spellId, SpellId::FuryWhirlwind))
    {
        return "SpellbookPageFurySpellWhirlwind";
    }

    const SpellbookSchoolUiDefinition *pDefinition = findSpellbookSchoolUiDefinitionForSpellId(spellId);
    if (pDefinition == nullptr)
    {
        return {};
    }
    const auto &ids = pDefinition->spellIds;
    return spellbookSpellLayoutId(pDefinition->school, uint32_t(std::ranges::find(ids, spellId) - ids.begin()) + 1);
}

uint32_t spellbookPlaceSpellId(uint32_t placeSpellId, const std::function<bool(uint32_t)> &knowsSpell)
{
    for (const uint32_t spellId : classAbilitySpellIds())
    {
        if (spellId != placeSpellId && classAbilityPageSlotSpell(spellId) == placeSpellId && knowsSpell(spellId))
        {
            return spellId;
        }
    }

    return placeSpellId;
}

std::string spellbookSpellLayoutId(SpellbookSchool school, uint32_t spellOrdinal)
{
    const SpellbookSchoolUiDefinition *pDefinition = findSpellbookSchoolUiDefinition(school);

    if (pDefinition == nullptr)
    {
        return "";
    }

    const auto spellLayoutIdForSuffixes =
        [pDefinition, spellOrdinal](const auto &suffixes) -> std::string
        {
            if (spellOrdinal >= 1 && spellOrdinal <= suffixes.size())
            {
                return std::string(pDefinition->pPageLayoutId) + "Spell" + suffixes[spellOrdinal - 1];
            }

            return "";
        };

    if (school == SpellbookSchool::Fire)
    {
        static constexpr std::array<const char *, 13> suffixes = {{
            "Torchlight",
            "Firebolt",
            "Fireresistance",
            "Fireaura",
            "Haste",
            "Fireball",
            "Firespike",
            "Immolation",
            "Meteorshower",
            "Inferno",
            "Incinerate",
            "Ringoffire",
            "Fireblast",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Air)
    {
        static constexpr std::array<const char *, 11> suffixes = {{
            "Wizardeye",
            "Featherfall",
            "Airresistance",
            "Sparks",
            "Jump",
            "Shield",
            "Lightningbolt",
            "Invisibility",
            "Implosion",
            "Fly",
            "Starburst",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Water)
    {
        static constexpr std::array<const char *, 11> suffixes = {{
            "Awaken",
            "Poisonspray",
            "Waterresistance",
            "Icebolt",
            "Waterwalk",
            "Rechargeitem",
            "Acidburst",
            "Enchantitem",
            "Townportal",
            "Iceblast",
            "Lloydsbeacon",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Earth)
    {
        static constexpr std::array<const char *, 11> suffixes = {{
            "Stun",
            "Slow",
            "Earthresistance",
            "Deadlyswarm",
            "Stoneskin",
            "Blades",
            "Stonetoflesh",
            "Rockblast",
            "Telekinesis",
            "Deathblossom",
            "Massdistortion",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Spirit)
    {
        static constexpr std::array<const char *, 13> suffixes = {{
            "Detectlife",
            "Bless",
            "Fate",
            "Turnundead",
            "Removecurse",
            "Preservation",
            "Heroism",
            "Spiritlash",
            "Raisedead",
            "Sharedlife",
            "Resurrection",
            "Spiritarrow",
            "Guardianangel",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Mind)
    {
        static constexpr std::array<const char *, 11> suffixes = {{
            "Telepathy",
            "Removefear",
            "Mindresistance",
            "Mindblast",
            "Charm",
            "Cureparalysis",
            "Berserk",
            "Massfear",
            "Cureinsanity",
            "Psychicshock",
            "Enslave",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Body)
    {
        static constexpr std::array<const char *, 11> suffixes = {{
            "Cureweakness",
            "Heal",
            "Bodyresistance",
            "Harm",
            "Regeneration",
            "Curepoison",
            "Hammerhands",
            "Curedisease",
            "Protectionfrommagic",
            "Flyingfist",
            "Powercure",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Light)
    {
        static constexpr std::array<const char *, 12> suffixes = {{
            "Lightbolt",
            "Destroyundead",
            "Dispelmagic",
            "Paralyze",
            "Summonwisp",
            "Dayofthegods",
            "Prismaticlight",
            "Dayofprotection",
            "Hourofpower",
            "Sunray",
            "Divineintervention",
            "Createfood",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Dark)
    {
        static constexpr std::array<const char *, 13> suffixes = {{
            "Reanimate",
            "Toxiccloud",
            "Vampiricweapon",
            "Shrinkingray",
            "Shrapmetal",
            "Controlundead",
            "Painreflection",
            "Darkgrasp",
            "Dragonbreath",
            "Armageddon",
            "Souldrinker",
            "Fingerofdeath",
            "Moonray",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Arcane)
    {
        static constexpr std::array<const char *, 11> suffixes = {{
            "Magicarrow",
            "Forcewave",
            "Silence",
            "Arcanemark",
            "Spellreaver",
            "Arcanemissiles",
            "Wardingrune",
            "Powerdraw",
            "Arcanecage",
            "Manastorm",
            "Timestop",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Summoning)
    {
        static constexpr std::array<const char *, 11> suffixes = {{
            "Summonbeast",
            "Wardally",
            "Mendally",
            "Summonfiend",
            "Empowerally",
            "Swap",
            "Spiritlink",
            "Bulwark",
            "Sacrificeally",
            "Conjureswarm",
            "Greatersummoning",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Fury)
    {
        static constexpr std::array<const char *, 3> suffixes = {{
            "Cleave",
            "Secondwind",
            "Frenzy",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Runes)
    {
        static constexpr std::array<const char *, 3> suffixes = {{
            "Thunderrune",
            "Thunderbolt",
            "Thunderclap",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Hellfire)
    {
        static constexpr std::array<const char *, 11> suffixes = {{
            "Emberlight",
            "Hellbolt",
            "Ashward",
            "Burningclaws",
            "Bloodrage",
            "Hellfireorb",
            "Brimstonespikes",
            "Pyre",
            "Rainofruin",
            "Helltide",
            "Annihilate",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Void)
    {
        static constexpr std::array<const char *, 11> suffixes = {{
            "Hiveeye",
            "Drift",
            "Voidsparks",
            "Frostshard",
            "Voidward",
            "Voidlash",
            "Acidspit",
            "Soar",
            "Hivegate",
            "Voidanchor",
            "Starfall",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Brood)
    {
        static constexpr std::array<const char *, 11> suffixes = {{
            "Mend",
            "Purgevenom",
            "Broodblessing",
            "Rot",
            "Regrow",
            "Cleanse",
            "Hardenshell",
            "Rebirth",
            "Sharedblood",
            "Massmend",
            "Rehatch",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Dominion)
    {
        static constexpr std::array<const char *, 11> suffixes = {{
            "Mindlash",
            "Steelthemind",
            "Unbind",
            "Hivefury",
            "Hold",
            "Clearmind",
            "Dread",
            "Dayofthehive",
            "Queensglare",
            "Hourofdominion",
            "Queensmercy",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::DarkElf)
    {
        static constexpr std::array<const char *, 4> suffixes = {{
            "Glamour",
            "Travelersboon",
            "Blind",
            "Darkfirebolt",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Vampire)
    {
        static constexpr std::array<const char *, 4> suffixes = {{
            "Lifedrain",
            "Levitate",
            "Charm",
            "Mistform",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    if (school == SpellbookSchool::Dragon)
    {
        static constexpr std::array<const char *, 4> suffixes = {{
            "Fear",
            "Flameblast",
            "Flight",
            "Wingbuffet",
        }};

        return spellLayoutIdForSuffixes(suffixes);
    }

    std::ostringstream stream;
    stream << pDefinition->pPageLayoutId << "Spell" << std::setw(2) << std::setfill('0') << spellOrdinal;
    return stream.str();
}

const SpellbookSkin *activeSpellbookSkin(const Party *pParty)
{
    const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    return pMember != nullptr ? gameRulesFor(pParty).spells.spellbookSkin(*pMember) : nullptr;
}

const SpellbookSkinPage *activeSpellbookSkinPage(const Party *pParty, SpellbookSchool school)
{
    const SpellbookSkin *pSkin = activeSpellbookSkin(pParty);
    const SpellbookSchoolUiDefinition *pDefinition = findSpellbookSchoolUiDefinition(school);
    return pSkin != nullptr && pDefinition != nullptr ? pSkin->page(pDefinition->firstSpellId) : nullptr;
}

namespace
{
// A tab column of the 640 x 480 book: its tabs' left edge and size, the first tab's top and the column's end.
struct SpellbookTabColumnGeometry
{
    float x = 0;
    float tabWidth = 0;
    float tabHeight = 0;
    float top = 0;
    float bottomLimit = 0;
};

// The right column: the original 48 x 39 tabs at the book's right edge, the first 2 from the top, one every 39;
// twelve fit the 480 book.
constexpr SpellbookTabColumnGeometry RightTabColumn = {640 - 48, 48, 39, 2, 478};
// The left column: the left page's edge strip (the book's left 38, the tab's flat side 2 over the page's edge), from
// the top to the book's buttons (the Battle Orders button's top is 294); eight 40 x 35 tabs fit.
constexpr SpellbookTabColumnGeometry LeftTabColumn = {0, 40, 35, 2, 292};

const SpellbookTabColumnGeometry &tabColumnGeometry(SpellbookTabColumn column)
{
    return column == SpellbookTabColumn::Left ? LeftTabColumn : RightTabColumn;
}

// Tabs of one column at places 0, 1, 2... (a place is a tab's height); places past the column's end close it up
// evenly. Appended to tabs.
void placeTabs(
    const std::vector<std::pair<SpellbookSkinTab, size_t>> &tabsAtPlaces,
    SpellbookTabColumn column,
    std::vector<SpellbookSkinTab> &tabs)
{
    const SpellbookTabColumnGeometry &geometry = tabColumnGeometry(column);
    size_t lastPlace = 0;

    for (const auto &[tab, place] : tabsAtPlaces)
    {
        lastPlace = std::max(lastPlace, place);
    }

    const float fullPitchBottom = geometry.top + geometry.tabHeight * float(lastPlace + 1);
    const float pitch = fullPitchBottom <= geometry.bottomLimit || lastPlace == 0
        ? geometry.tabHeight
        : (geometry.bottomLimit - geometry.top - geometry.tabHeight) / float(lastPlace);

    for (const auto &[tab, place] : tabsAtPlaces)
    {
        SpellbookSkinTab placed = tab;
        placed.rect = {geometry.x, geometry.top + pitch * float(place), geometry.tabWidth, geometry.tabHeight};
        tabs.push_back(placed);
    }
}

// Both columns, the right one first.
std::vector<SpellbookSkinTab> placedTabs(
    const std::vector<std::pair<SpellbookSkinTab, size_t>> &rightTabs,
    const std::vector<std::pair<SpellbookSkinTab, size_t>> &leftTabs)
{
    std::vector<SpellbookSkinTab> tabs;
    tabs.reserve(rightTabs.size() + leftTabs.size());
    placeTabs(rightTabs, SpellbookTabColumn::Right, tabs);
    placeTabs(leftTabs, SpellbookTabColumn::Left, tabs);
    return tabs;
}
}

std::vector<SpellbookSkinTab> spellbookStandardTabs(const std::function<bool(SpellbookSchool)> &memberHasSchool)
{
    std::vector<std::pair<SpellbookSkinTab, size_t>> rightTabs;
    std::vector<std::pair<SpellbookSkinTab, size_t>> leftTabs;
    size_t nextStackedPlace = SpellbookFixedTabCount;

    for (size_t index = 0; index < SpellbookSchoolUiDefinitions.size(); ++index)
    {
        const SpellbookSchoolUiDefinition &definition = SpellbookSchoolUiDefinitions[index];

        if (!memberHasSchool(definition.school))
        {
            continue;
        }

        if (definition.column == SpellbookTabColumn::Left)
        {
            leftTabs.push_back({{definition.school, nullptr, {}}, leftTabs.size()});
        }
        else
        {
            rightTabs.push_back({{definition.school, nullptr, {}},
                index < SpellbookFixedTabCount ? index : nextStackedPlace++});
        }
    }

    if (rightTabs.empty() && leftTabs.empty())
    {
        rightTabs.push_back({{SpellbookSchool::Fire, nullptr, {}}, 0});
    }

    return placedTabs(rightTabs, leftTabs);
}

std::vector<SpellbookSkinTab> spellbookSkinTabs(
    const SpellbookSkin &skin,
    const std::function<bool(SpellbookSchool)> &memberHasSchool)
{
    std::vector<std::pair<SpellbookSkinTab, size_t>> rightTabs;
    std::vector<std::pair<SpellbookSkinTab, size_t>> leftTabs;

    for (const SpellbookSkinPage &page : skin.pages)
    {
        const SpellbookSchoolUiDefinition *pDefinition = findSpellbookSchoolUiDefinitionForSpellId(page.firstSpellId);

        if (pDefinition != nullptr && memberHasSchool(pDefinition->school))
        {
            rightTabs.push_back({{pDefinition->school, &page, {}}, rightTabs.size()});
        }
    }

    for (const SpellbookSchoolUiDefinition &definition : SpellbookSchoolUiDefinitions)
    {
        if (skin.page(definition.firstSpellId) != nullptr || !memberHasSchool(definition.school))
        {
            continue;
        }

        std::vector<std::pair<SpellbookSkinTab, size_t>> &column =
            definition.column == SpellbookTabColumn::Left ? leftTabs : rightTabs;
        column.push_back({{definition.school, nullptr, {}}, column.size()});
    }

    return placedTabs(rightTabs, leftTabs);
}

GameplayResolvedHudLayoutElement spellbookSkinScreenRect(
    const GameplayResolvedHudLayoutElement &root,
    const SpellbookSkinRect &rect)
{
    const float scale = root.width / 640;
    GameplayResolvedHudLayoutElement resolved;
    resolved.x = root.x + rect.x * scale;
    resolved.y = root.y + rect.y * scale;
    resolved.width = rect.width * scale;
    resolved.height = rect.height * scale;
    resolved.scale = root.scale;
    return resolved;
}
}
