#pragma once

#include "game/content/ContentModTables.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <functional>
#include <optional>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
// The tables format 2 mods can contribute to: one descriptor per logical table (docs/plans/MOD_TABLES.md), the
// source of what the game composes, what Map Studio checks and what the reference lists. A table without a descriptor
// here has no public write contract.

// map_stats: a row by canonical world and map stem ("world.mm6.map.oute3"); its map number, lower case file name and
// bare stem are reserved too. `worldMapFiles` are the (world, file name) pairs of the maps the mm6, mm7 and mm8
// packages ship, which give a row without a world column its world as MapStats::applyWorldOwnership does.
ContentModTableDescriptor mapStatsModTable(const std::vector<std::pair<std::string, std::string>> &worldMapFiles = {});

// placed_monster_names: english/place_mon.txt, the names of placed monsters, a row by its number
// ("engine:placed_name/162"), which map files embed. A mod adds a name under a fixed number or patches a name.
ContentModTableDescriptor placedMonsterNamesModTable();

// The quest and dialogue tables, a row by number each ("engine:qbit/10001", "engine:npc/786",
// "engine:npc_topic/1501", "engine:npc_text/1501", "engine:house/1601"): english/quests.txt, npc.txt (with the
// `topics` group to attach to), npc_topic.txt, npc_topic_text.txt, house_data.txt.
ContentModTableDescriptor questsModTable();
ContentModTableDescriptor npcsModTable();
ContentModTableDescriptor npcTopicsModTable();
ContentModTableDescriptor npcTextsModTable();
// houses: house_data.txt's columns, and past them three cells only a mod's new house fills (HouseTable::loadFromRows):
// its still picture (an icon of the mod), the sound played on entering (a sound's name) and its speech sounds' base
// number (base + 1 greets). Not patchable: a shipped house takes them from its house_animations row.
ContentModTableDescriptor housesModTable();
inline constexpr size_t ContentModHousePictureColumn = 26;
inline constexpr size_t ContentModHouseEnterSoundColumn = 27;
inline constexpr size_t ContentModHouseSoundBaseColumn = 28;
inline constexpr size_t ContentModHouseColumnCount = 29;
// items.txt, a row by item number ("engine:item/1201"), its first columns published.
ContentModTableDescriptor itemsModTable();
// transport_locations.txt ("engine:transport_location/120"), and the destinations of a boat or a stable
// (house_rules.txt's Boats or Stables section, "engine:boat/7"): attach adds a destination to a row, append adds the
// row of a mod's own boat or stable (destination_1..4) inside its houses range.
ContentModTableDescriptor transportLocationsModTable();
ContentModTableDescriptor transportRoutesModTable(const std::string &table, const std::string &kind);

// The tables over the sections of house_rules.txt, each composed on its own section's rows (the loader cuts it out):
// a house's service reads the row its type_index names in the section of its type. Every table but the routes is
// append only, rows numbered inside the mod's idRanges houses.
enum class ContentModHouseRuleKind
{
    Routes,
    WeaponStock,
    ArmorStock,
    Quality,
    Spellbooks,
    Training,
    Arcomage
};

struct ContentModHouseRuleSection
{
    const char *table;
    const char *section;
    ContentModHouseRuleKind kind;
};

inline constexpr std::array<ContentModHouseRuleSection, 13> ContentModHouseRuleSections = {{
    {"boat_routes", "Boats", ContentModHouseRuleKind::Routes},
    {"stable_routes", "Stables", ContentModHouseRuleKind::Routes},
    {"weapon_shop_standard", "Weapon shops Standart", ContentModHouseRuleKind::WeaponStock},
    {"weapon_shop_special", "Weapon shops Special", ContentModHouseRuleKind::WeaponStock},
    {"armor_shop_standard", "Armor shops Standart", ContentModHouseRuleKind::ArmorStock},
    {"armor_shop_special", "Armor shops Special", ContentModHouseRuleKind::ArmorStock},
    {"magic_shop_standard", "Magic shops Standart", ContentModHouseRuleKind::Quality},
    {"magic_shop_special", "Magic shops Special", ContentModHouseRuleKind::Quality},
    {"alchemist_standard", "Alchem shops Standart", ContentModHouseRuleKind::Quality},
    {"alchemist_special", "Alchem shops Special", ContentModHouseRuleKind::Quality},
    {"spellbook_shops", "Spellbook shops", ContentModHouseRuleKind::Spellbooks},
    {"training_halls", "Training halls", ContentModHouseRuleKind::Training},
    {"arcomage_taverns", "Arcomage in taverns", ContentModHouseRuleKind::Arcomage},
}};

// The game and Studio resolve a house's service against the same sections of house_rules.txt.
std::optional<std::pair<std::string, std::string>> stockSectionNamesForHouseType(const std::string &houseType);
bool isSpellbookHouseType(const std::string &houseType);
void checkContentModHouseRules(const ContentModSource &writer, uint32_t houseId, const std::string &type,
    uint32_t typeIndex, uint32_t mapId, float priceMultiplier,
    const std::function<bool(const std::string &, uint32_t)> &hasRule, std::vector<std::string> &problems);

// The descriptor of a house_rules section table other than the routes (weapon_shop_standard, ..., arcomage_taverns).
ContentModTableDescriptor houseRulesModTable(const std::string &table);
ContentModTableDescriptor bolsterMapsModTable();
// map_navigation over map_navigation.txt, append only: a row by map file ("engine:map_navigation/isle.odm") for one of
// the mod's own new outdoor maps: its edge box (min_x, max_x, min_y, max_y) and, per edge (north, south, east, west),
// the map the party travels to over it (another of the mod's new maps; 0 none), the days, the heading and the arrival
// point (x, y, z together, or none: the map's start). The selection checks the maps (contentModOwnedRecordProblems).
ContentModTableDescriptor mapNavigationModTable();
inline constexpr size_t ContentModNavigationMapColumn = 0;
inline constexpr size_t ContentModNavigationBoundsColumn = 1;
inline constexpr size_t ContentModNavigationFirstEdgeColumn = 5;
inline constexpr size_t ContentModNavigationFirstArrivalColumn = 17;
inline constexpr size_t ContentModNavigationColumnCount = 29;
inline constexpr std::array<const char *, 4> ContentModNavigationEdges = {"north", "south", "east", "west"};
// The problem of a mod's new map that neither its bolster_maps row nor its world (the continent of the world's start
// map) puts on a continent: the game's loader and oymap mod check refuse such a map with it.
std::string contentModMapWithoutContinentProblem(const std::string &modId, const std::string &mapFile, int mapId);
// hand_ins: a mod's own table, one hand-in per topic (ContentModHandIns.h); `recruit` names a roster row.
ContentModTableDescriptor handInsModTable();
inline constexpr size_t ContentModHandInRecruitColumn = 13;
inline constexpr size_t ContentModHandInColumnCount = 14;

// The flags an item's content_flags may join with |: those the item code reads (ItemDefinition::hasContentFlag), in
// their spelling. Any other is refused (contentModTableProblem).
const std::vector<std::string> &contentModItemContentFlags();

// item_effects: a mod's own table, composed on no rows of the game, one row per item of the mod's own items range
// (the selection checks the range) with signed bonuses; the cells are those of a world's item_effects.txt
// (ItemTable::loadContentEffectRows), the profile cell left empty for the loader to fill with
// contentModItemEffectProfile and to set on the item's row. Append only.
ContentModTableDescriptor itemEffectsModTable();
inline constexpr size_t ContentModItemEffectItemColumn = 0;
inline constexpr size_t ContentModItemEffectProfileColumn = 1;
// "<mod>:item_effect/<item>", the profile a mod's item_effects row and its item share.
std::string contentModItemEffectProfile(const std::string &modId, uint32_t itemId);

// kill_credits: a mod's own table, composed on no rows of the game, for its own new maps: when an actor of `group`
// on `map` dies by the party, set_qbits are set and clear_qbits cleared (QBits of the mod's own range; the selection
// checks the map and the range). One row per map and group; the cells below, the QBit cells numbers apart by spaces.
// The loader turns the rows into ContentModKillCredit (ContentModMapAdditions.h). Append only.
ContentModTableDescriptor killCreditsModTable();
inline constexpr size_t ContentModKillCreditMapColumn = 0;
inline constexpr size_t ContentModKillCreditGroupColumn = 1;
inline constexpr size_t ContentModKillCreditSetColumn = 2;
inline constexpr size_t ContentModKillCreditClearColumn = 3;

// The monster tables, append only (a change to a shipped monster is a balance mod): monster_stats over
// monster_data.txt and monster_descriptors over monster_descriptors.txt, a row by number each ("engine:monster/20002");
// a stats row's picture and a descriptor's internal name are reserved too. The two rows of a number come together,
// in complete families A, B and C, inside the mod's idRanges monsters, each drawn by the mod's model binding (the
// loader checks it: GameDataLoader::checkContentModMonsters). monster_drops over monster_death_drops.txt: a row by
// monster and item ("engine:monster_drop/20002/14101").
ContentModTableDescriptor monsterStatsModTable();
ContentModTableDescriptor monsterDescriptorsModTable();
ContentModTableDescriptor monsterDropsModTable();
inline constexpr size_t ContentModMonsterStatsColumnCount = 39;
inline constexpr size_t ContentModMonsterPictureColumn = 2;
inline constexpr size_t ContentModMonsterAttack1MissileColumn = 19;
inline constexpr size_t ContentModMonsterAttack2MissileColumn = 23;
inline constexpr size_t ContentModMonsterDescriptorColumnCount = 23;
inline constexpr size_t ContentModMonsterInternalNameColumn = 1;
inline constexpr size_t ContentModMonsterDropMonsterColumn = 0;
inline constexpr size_t ContentModMonsterDropItemColumn = 2;
// The number of a monster_stats or monster_descriptors key, and the monster and item of a monster_drops key; nullopt
// for another key.
std::optional<uint32_t> contentModMonsterNumber(const std::string &key);
std::optional<std::pair<uint32_t, uint32_t>> contentModMonsterDropKey(const std::string &key);

// sounds over sounds.txt, append only: a row by number ("engine:sound/64001") whose name is reserved too; the clip is
// the mod's own assets/audio/<name>.wav (SoundCatalog: composeContentModSounds checks range, prefix and clip).
ContentModTableDescriptor soundsModTable();
inline constexpr size_t ContentModSoundNameColumn = 0;
inline constexpr size_t ContentModSoundNumberColumn = 1;
inline constexpr size_t ContentModSoundPositionalColumn = 3;
std::optional<uint32_t> contentModSoundNumber(const std::string &key);

// music: a mod's own table, composed on no rows of the game, append only: a track by number ("engine:music/100001")
// inside the mod's idRanges music, from 100000 up, whose name is reserved too; its file is the mod's own
// assets/music/<name>.mp3. The map_stats music_track of the mod's own maps may name it (ContentModMedia.h).
ContentModTableDescriptor musicModTable();
inline constexpr size_t ContentModMusicNumberColumn = 0;
inline constexpr size_t ContentModMusicNameColumn = 1;

// loading_pictures: a mod's own table, composed on no rows of the game, append only: a loading picture of one of the
// mod's own new maps ("engine:loading_picture/<map>/<picture>"), a mod icon by name (ContentModMedia.h).
ContentModTableDescriptor loadingPicturesModTable();
inline constexpr size_t ContentModLoadingPictureMapColumn = 0;
inline constexpr size_t ContentModLoadingPictureNameColumn = 1;

// decorations over decoration_data.txt, append only: a row by number ("engine:decoration/5101") whose internal name
// is reserved too, each with a sprite of its own from the mod's sprites range (WorldDecorations:
// contentModDecorationProblems).
ContentModTableDescriptor decorationsModTable();
inline constexpr size_t ContentModDecorationNameColumn = 1;
inline constexpr size_t ContentModDecorationFlagsColumn = 11;
inline constexpr size_t ContentModDecorationSpriteColumn = 12;
// The words a decorations row's flags may join with commas.
const std::vector<std::string> &contentModDecorationFlags();
std::optional<uint32_t> contentModDecorationNumber(const std::string &key);

// The adventurers (docs/modding/PCS_AND_PAPERDOLLS.md): character_data over character_data.txt, a portrait by
// number ("engine:character/7001") inside the mod's idRanges characters, on an existing doll type (0-5) with the
// doll's layers reused and the face frames found through the icon lookup; roster over roster.txt, an adventurer by
// number ("engine:roster/7001") inside idRanges roster, whose picture is a character_data number minus one. Append and
// patch. A hand-in's `recruit` brings a roster adventurer into the party (contentModCharacterProblems checks both).
ContentModTableDescriptor characterDataModTable();
ContentModTableDescriptor rosterModTable();
inline constexpr size_t ContentModCharacterColumnCount = 26;
inline constexpr size_t ContentModCharacterDollTypeColumn = 1;
inline constexpr size_t ContentModCharacterVoiceColumn = 3;
inline constexpr size_t ContentModCharacterAvailableColumn = 5;
inline constexpr size_t ContentModCharacterBackgroundColumn = 8;
inline constexpr size_t ContentModCharacterBodyColumn = 9;
inline constexpr size_t ContentModCharacterHeadColumn = 10;
inline constexpr size_t ContentModCharacterFacePrefixColumn = 19;
inline constexpr size_t ContentModCharacterWorldColumn = 25;
// The original's 125 columns, then the optional ones: 18 skills of two cells and five spell counts.
inline constexpr size_t ContentModRosterColumnCount = 166;
inline constexpr size_t ContentModRosterClassColumn = 2;
inline constexpr size_t ContentModRosterPictureColumn = 4;
inline constexpr size_t ContentModRosterVoiceColumn = 5;
inline constexpr size_t ContentModRosterFirstSkillColumn = 22;
inline constexpr size_t ContentModRosterUnlockQBitColumn = 112;
inline constexpr size_t ContentModRosterFirstItemColumn = 113;
inline constexpr size_t ContentModRosterFirstOptionalColumn = 125;
// The doll layer cells of a character_data row: background, body, head, the hands (CharacterDollTable).
inline constexpr std::array<size_t, 9> ContentModCharacterLayerColumns = {8, 9, 10, 11, 12, 13, 14, 17, 18};
// The number of a character_data or roster key; nullopt for another key.
std::optional<uint32_t> contentModCharacterNumber(const std::string &key);
std::optional<uint32_t> contentModRosterNumber(const std::string &key);

// The descriptor of a logical table as a manifest names it (its fields and operations; identities that need the
// mounted game are built by the table's own function above). Null for a table this build does not publish.
const ContentModTableDescriptor *findContentModTable(const std::string &table);
std::vector<std::string> contentModTableNames();
// The numbered table (one with an id domain) whose rows a world's table contribution adds to: the one whose source file
// has the contribution's file name (world.yml's data_tables/npc_topic_text.txt adds npc_texts rows, in the base
// table's layout). Null when no such table reads that file. A world's range of the contribution's own id domain holds
// these rows, so the mods keep clear of it under the table's id domain (Xeen's npc_topics range under npc_texts too).
const ContentModTableDescriptor *findContentModTableOfWorldFile(const std::string &contributionPath);

// Why this build cannot apply one of the manifest's `tables` entries (an unknown table, an operation it does not
// take, an API minor below the one that published it, an item content flag it does not know), or empty.
std::string contentModTableProblem(const ContentModManifest &manifest);
}
